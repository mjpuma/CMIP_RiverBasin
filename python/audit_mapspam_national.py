"""National consistency pilot; not independent ground truth or a global zero rule."""
import hashlib,json,zipfile,tempfile
from pathlib import Path
import requests,rasterio,numpy as np,pandas as pd,geopandas as gpd
from rasterio.features import rasterize
from food_production import BASE,DEST
from basin_country_overlay import URL
FAO="https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_All_Data_(Normalized).zip"
# Explicit primary commodity and reporting entity mappings; expand only after review.
CROPS={"whea":"Wheat","maiz":"Maize (corn)","rice":"Rice","soyb":"Soya beans"}
COUNTRIES={"USA":"United States of America","CAN":"Canada","BRA":"Brazil","ARG":"Argentina","CHN":"China, mainland","IND":"India","PAK":"Pakistan","AUS":"Australia","EGY":"Egypt","THA":"Thailand","VNM":"Viet Nam","DEU":"Germany","MEX":"Mexico","BGD":"Bangladesh"}
def main():
    DEST.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        paths={}
        for name,url in [("faostat",FAO),("boundaries",URL)]:
            path=tmp/(name+(".zip" if name=="faostat" else ".geojson"))
            with requests.get(url,stream=True,timeout=(30,120)) as r:
                r.raise_for_status()
                with path.open("wb") as f:
                    for chunk in r.iter_content(1024*1024):f.write(chunk)
            paths[name]=path
        manifest={name:dict(url=url,sha256=hashlib.file_digest(paths[name].open("rb"),"sha256").hexdigest()) for name,url in [("faostat",FAO),("boundaries",URL)]}
        (DEST/"national_source_manifest.json").write_text(json.dumps(manifest,indent=2))
        countries=gpd.read_file(paths["boundaries"]).to_crs(4326)
        countries=countries[countries.ADM0_A3.isin(COUNTRIES)].copy()
        assert set(countries.ADM0_A3)==set(COUNTRIES)
        countries=countries.sort_values("ADM0_A3")
        countries.geometry=countries.geometry.make_valid()
        # Center-cell attribution is a diagnostic convention, not exact national boundaries.
        rows=[]
        for variable,element,unit in [("harvested_area","Area harvested","ha"),("production","Production","t")]:
            with rasterio.open(BASE+f"spam2020-{variable}-all.tif") as src:
                ids={code:i+1 for i,code in enumerate(countries.ADM0_A3)}
                mask=rasterize([(g,ids[c]) for c,g in zip(countries.ADM0_A3,countries.geometry)],out_shape=src.shape,transform=src.transform,fill=0,dtype="uint16")
                for crop,item in CROPS.items():
                    a=src.read(src.descriptions.index(crop)+1,masked=True).astype("float64").filled(np.nan)
                    valid=np.isfinite(a)&(a>=0)
                    for iso,idx in ids.items():
                        select=mask==idx; v=select&valid
                        rows.append(dict(iso3=iso,Area=COUNTRIES[iso],crop=crop,Item=item,Element=element,Unit=unit,modeled_total=float(a[v].sum()),valid_cells=int(v.sum()),positive_cells=int((v&(a>0)).sum()),national_grid_cells=int(select.sum())))
        modeled=pd.DataFrame(rows)
        modeled.to_csv(DEST/"national_modeled_totals.csv",index=False)
        with zipfile.ZipFile(paths["faostat"]) as z:
            names=[n for n in z.namelist() if n.lower().endswith(".csv") and "all_data" in n.lower()]
            assert len(names)==1,names
            with z.open(names[0]) as f:
                parts=[]
                for chunk in pd.read_csv(f,encoding="latin1",chunksize=200000,low_memory=False):
                    m=chunk.Year.between(2019,2021)&chunk.Area.isin(COUNTRIES.values())&chunk.Element.isin(["Area harvested","Production"])
                    parts.append(chunk.loc[m,["Area","Item","Element","Year","Unit","Value","Flag"]])
        fao=pd.concat(parts,ignore_index=True)
        fao.to_csv(DEST/"faostat_reference_inventory.csv",index=False)
        keys=["Area","Item","Element","Unit"]
        f=fao[fao.Item.isin(CROPS.values())]
        assert not f.duplicated(keys+["Year"]).any()
        expected=modeled.merge(pd.DataFrame({"Year":[2019,2020,2021]}),how="cross")
        check=expected.merge(f,on=keys+["Year"],how="left",validate="one_to_one")
        check["comparison_status"]=np.where(check.Value.isna(),"reference_missing",np.where(check.valid_cells==0,"no_modeled_support","comparable"))
        check["difference"]=check.modeled_total-check.Value
        check["relative_difference"]=check.difference/check.Value.where(check.Value>0)
        check.to_csv(DEST/"national_reconciliation.csv",index=False)
        print(check[check.Year==2020].to_string(index=False),flush=True)
        print(check.groupby(["Year","comparison_status"]).size().to_string(),flush=True)
        print("Available FAOSTAT item labels:",sorted(fao.Item.unique()),flush=True)
if __name__=="__main__":main()
