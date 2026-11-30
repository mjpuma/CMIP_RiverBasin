"""Audit GRDC watershed inventory and export only unambiguous verified polygons."""
import hashlib,json,re,zipfile
from pathlib import Path
import geopandas as gpd
import requests
from shapely.ops import unary_union
from shapely.validation import explain_validity
from shapely import make_valid
OUT=Path("results/basin_geometry")
URL="https://grdc.bafg.de/downloads/GRDC_Major_River_Basins_shp.zip"
# Approximate independent area sanity ranges (million km2); not acceptance of exact boundaries.
SPECS={
"mississippi":(["mississippi"],2.7,3.5, -90,38),
"colorado":(["colorado"],.5,.8,-111,36),
"la_plata":(["la plata","rio de la plata","parana la plata","paraná la plata","plata"],2.5,3.5,-59,-29),
"amazon":(["amazon","amazonas"],5.3,7.5,-62,-5),
"danube":(["danube","donau"],.7,.9,20,46),
"nile":(["nile"],2.5,3.6,32,19),
"zambezi":(["zambezi","zambesi"],1.1,1.7,28,-16),
"mekong":(["mekong"],.65,.9,105,15),
"yellow":(["yellow river","huang he","huanghe","hwang ho","huang ho"],.65,1.05,110,36),
"ganges_brahmaputra":(["ganges brahmaputra","ganges brahmaputra meghna","ganga brahmaputra"],1.4,2.1,88,25),
"indus":(["indus"],.8,1.3,71,30),
"murray_darling":(["murray darling","murray"],.85,1.2,145,-33),
"yenisei":(["yenisei","yenisey","enisey","enisei","jenissei","jenissej"],2.2,2.9,93,60)}
IDS={"mississippi":[4219],"colorado":[4405],"la_plata":[3238,3243,3248],"amazon":[3203],"danube":[6202],"nile":[1229],"zambezi":[1325],"mekong":[2421],"yellow":[2434],"ganges_brahmaputra":[2306,2302,2315],"indus":[2309],"murray_darling":[5309],"yenisei":[2117]}
# Candidate expansion is opt-in to preserve pilot reproducibility.
import os
if os.environ.get("EXPAND_BASINS")=="1":
    SPECS.update({"juba_shabelle":(["jubba"],.5,.9,42,5),"niger":(["niger"],1.7,2.4,5,13),"dnieper":(["dnieper"],.45,.6,31,50)})
    IDS.update({"juba_shabelle":[1308],"niger":[1228],"dnieper":[6204]})
EXPECTED_ARCHIVE="24734928860cbb3d5be735ede8e0ad5a34d4cd7df6908e9f448fc07f30c9b9ea"
def norm(s):
    return re.sub(r"[^\w]+"," ",str(s).casefold()).strip().removesuffix(" river")
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    p=OUT/"grdc.zip"
    with requests.get(URL,stream=True,timeout=(30,180)) as r:
        r.raise_for_status()
        with p.open("wb") as f:
            for chunk in r.iter_content(1024*1024): f.write(chunk)
    digest=hashlib.sha256(p.read_bytes()).hexdigest()
    if digest!=EXPECTED_ARCHIVE: raise ValueError("GRDC archive changed; re-audit identifiers")
    with zipfile.ZipFile(p) as z:
        names=[n for n in z.namelist() if Path(n).stem.lower() in {"mrb_basin","mrb_basins"} and n.lower().endswith(".shp")]
    if len(names)!=1: raise ValueError(names)
    g=gpd.read_file(f"zip://{p.resolve()}!{names[0]}").to_crs(4326)
    attrs=g.drop(columns=g.geometry.name)
    inventory=attrs.copy()
    inventory["area_km2"]=g.to_crs(6933).area/1e6
    inventory["bounds"]=g.geometry.bounds.values.tolist()
    inventory.to_csv(OUT/"inventory.csv",index_label="source_row")
    print("GRDC inventory:", inventory[["MRBID","RIVERBASIN","CONTINENT","SEA","area_km2","bounds"]].to_json(orient="records"),flush=True)
    results={}
    for key,(aliases,lo,hi,x,y) in SPECS.items():
        ids=IDS[key]
        row=g.loc[g.MRBID.isin(ids)].copy()
        rec={"source_ids":ids,"role":"legacy" if key=="yenisei" else "research","components":[]}
        results[key]=rec
        if len(row)!=len(ids) or set(row.MRBID)!=set(ids):
            rec["status"]="unresolved_id";continue
        def polygons(q):
            if q.geom_type=="Polygon": return [q]
            return [p for part in getattr(q,"geoms",[]) for p in polygons(part)]
        def area_of(q):
            return float(gpd.GeoSeries([q],crs=4326).to_crs(6933).area.iloc[0])/1e6
        parts=[]
        for _,item in row.iterrows():
            geom=item.geometry
            area=area_of(geom)
            fixed=geom if geom.is_valid else unary_union(polygons(make_valid(geom)))
            repaired=area_of(fixed)
            change=abs(repaired-area)/area
            component=dict(mrbid=int(item.MRBID),name=item.RIVERBASIN,sea=item.SEA,original_area_km2=area,repaired_area_km2=repaired,validity_reason=explain_validity(geom),repair_relative_area_change=change)
            rec["components"].append(component)
            if fixed.is_empty or not fixed.is_valid or fixed.geom_type not in ("Polygon","MultiPolygon") or change>0.001:
                break
            parts.append(fixed)
        if len(parts)!=len(ids):
            rec["status"]="failed_component_qc";continue
        geom=unary_union(parts) if len(parts)>1 else parts[0]
        area=area_of(geom)
        summed=sum(area_of(q) for q in parts)
        overlap=max(0,(summed-area)/summed)
        w,s,e,n=geom.bounds
        # Source polygons can meet at points or share boundaries. Record adjacency;
        # geometric adjacency is not proof of river-network connectivity.
        edges=[]
        for i,a in enumerate(parts):
            for j,b in enumerate(parts):
                if j>i:
                    edges.append(dict(a=int(row.iloc[i].MRBID),b=int(row.iloc[j].MRBID),distance_degrees=a.distance(b),intersection_area_km2=area_of(a.intersection(b))))
        rec.update(area_km2=area,bounds=[w,s,e,n],component_sum_km2=summed,overlap_fraction=overlap,adjacency=edges)
        if geom.is_empty or not geom.is_valid or geom.geom_type not in ("Polygon","MultiPolygon") or overlap>0.001 or not lo*1e6<=area<=hi*1e6 or not(w<x<e and s<y<n):
            rec["status"]="failed_geometry_qc";continue
        row=gpd.GeoDataFrame({"basin":[key],"source_ids":[",".join(map(str,ids))]},geometry=[geom],crs=4326)
        dest=OUT/(key+".geojson")
        row.to_file(dest,driver="GeoJSON")
        rec.update(status="passed_initial_qc",polygon_sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    p.unlink()
    report={"source":URL,"archive_sha256":digest,"basins":results}
    (OUT/"audit.json").write_text(json.dumps(report,indent=2,default=str))
    print(json.dumps(report,indent=2,default=str))
    if any(r["status"]!="passed_initial_qc" for r in results.values()): raise SystemExit("Unresolved basins; inspect inventory before selecting or combining polygons")
if __name__=="__main__": main()
