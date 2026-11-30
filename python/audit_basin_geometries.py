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
"yellow":(["yellow river","huang he","huanghe","hwang ho","huang ho"],.65,.9,110,36),
"ganges_brahmaputra":(["ganges brahmaputra","ganges brahmaputra meghna","ganga brahmaputra"],1.4,2.1,88,25),
"indus":(["indus"],.8,1.3,71,30),
"murray_darling":(["murray darling","murray"],.85,1.2,145,-33),
"yenisei":(["yenisei","yenisey","enisey","enisei","jenissei","jenissej"],2.2,2.9,93,60)}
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
        hits=set()
        for col in attrs:
            hits.update(attrs.index[attrs[col].map(norm).isin(aliases)])
        rec={"source_rows":sorted(hits),"role":"legacy" if key=="yenisei" else "research"}
        results[key]=rec
        if key=="colorado":
            hits={i for i in hits if "North America" in str(attrs.loc[i,"CONTINENT"])}
        if len(hits)!=1:
            rec["status"]="unresolved_name";continue
        row=g.loc[list(hits)]
        geom=row.geometry.iloc[0]
        area=float(row.to_crs(6933).area.iloc[0])/1e6
        w,s,e,n=row.total_bounds
        rec.update(area_km2=area,bounds=[w,s,e,n],attributes=attrs.loc[list(hits)].to_dict("records"))
        rec.update(original_valid=bool(geom.is_valid),original_type=geom.geom_type,validity_reason=explain_validity(geom))
        if not geom.is_valid:
            fixed=make_valid(geom)
            def polygons(q):
                if q.geom_type=="Polygon": return [q]
                return [p for part in getattr(q,"geoms",[]) for p in polygons(part)]
            fixed=unary_union(polygons(fixed))
            repaired_area=float(gpd.GeoSeries([fixed],crs=4326).to_crs(6933).area.iloc[0])/1e6
            change=abs(repaired_area-area)/area
            rec.update(repaired_area_km2=repaired_area,repair_relative_area_change=change,repair_method="make_valid; polygonal components only")
            if change<=0.001 and fixed.is_valid and not fixed.is_empty:
                row=row.copy(); row.geometry=[fixed]; geom=fixed; area=repaired_area
                w,s,e,n=row.total_bounds
        if geom.is_empty or not geom.is_valid or geom.geom_type not in ("Polygon","MultiPolygon") or not lo*1e6<=area<=hi*1e6 or not(w<x<e and s<y<n):
            rec["status"]="failed_geometry_qc";continue
        dest=OUT/(key+".geojson")
        row.to_file(dest,driver="GeoJSON")
        rec.update(status="passed_initial_qc",polygon_sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
    p.unlink()
    report={"source":URL,"archive_sha256":digest,"basins":results}
    (OUT/"audit.json").write_text(json.dumps(report,indent=2,default=str))
    print(json.dumps(report,indent=2,default=str))
    if any(r["status"]!="passed_initial_qc" for r in results.values()): raise SystemExit("Unresolved basins; inspect inventory before selecting or combining polygons")
if __name__=="__main__": main()
