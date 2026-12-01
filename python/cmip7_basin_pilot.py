"""CMIP7 historical pilot; select a shared member/grid for tas and pr."""
import argparse,json,sys
from pathlib import Path
import xarray as xr
import numpy as np
from intake_esgf import ESGFCatalog,conf
import yenisei_benchmark as b
import cmip5_basin_suite as s
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model",required=True,choices=["CanESM6-0-MR","UKESM1-3-LL"])
    args=p.parse_args()
    model=args.model
    conf.set(no_indices=True,indices={"discovery.east.esgf.io":True,"discovery.west.esgf.io":True})
    q=dict(project="CMIP7",source_id=model,experiment_id="historical",frequency="mon",region="glb",file_start="1980-01-01",file_end="2004-12-31")
    cats={v:ESGFCatalog().search(variable_id=v,**q) for v in ("tas","pr")}
    out=Path("results/harmonized/CMIP7")/model
    out.mkdir(parents=True,exist_ok=True)
    for v,cat in cats.items():
        (out/f"{v}_catalog.json").write_text(cat.df.to_json(orient="records",indent=2))
        print(v,cat.df.to_string(),flush=True)
        # Monthly time mean only; reject ambiguity instead of silently selecting an alternate diagnostic.
        cat.df=cat.df.loc[cat.df.variable_branding_suffix.str.startswith("tavg-")].copy()
    keys=["variant_label","grid_label"]
    common=set(map(tuple,cats["tas"].df[keys].values)) & set(map(tuple,cats["pr"].df[keys].values))
    if not common: raise ValueError("No shared monthly member/grid")
    member,grid=sorted(common,key=lambda x:(x[0]!="r1i1p1f1",x))[0]
    for v,cat in cats.items():
        cat.df=cat.df.loc[(cat.df.variant_label==member)&(cat.df.grid_label==grid)].copy()
        if len(cat.df)!=1: raise ValueError(f"Ambiguous {v} branding or dataset: {cat.df}")
        def climate():
            b.save("selected_dataset.json",json.loads(cat.df.to_json(orient="records"))[0])
            paths=cat.to_path_dict(prefer_streaming=False,minimal_keys=False)
            assert len(paths)==1
            files=sorted(Path(f) for f in next(iter(paths.values())))
            assert files
            meta=[]; months=[]
            for f in files:
                with xr.open_dataset(f) as ds:
                    assert ds[v].attrs["units"]=={"tas":"K","pr":"kg m-2 s-1"}[v]
                    assert set(ds[v].dims)=={"time","lat","lon"}
                    assert "time: mean" in ds[v].attrs.get("cell_methods","")
                    months.extend(zip(ds.time.dt.year.values.tolist(),ds.time.dt.month.values.tolist()))
                    meta.append(dict(file=f.name,sha256=b.sha(f),attrs=dict(ds.attrs)))
            assert sorted((y,m) for y,m in months if 1980<=y<=2004)==[(y,m) for y in range(1980,2005) for m in range(1,13)]
            b.save("climate_provenance.json",meta)
            return files
        b.climate=climate
        sys.argv=[sys.argv[0],"--project","CMIP7","--model",model,"--member",member,"--variable",v,"--start-year","1980","--end-year","2004"]
        s.main()
if __name__=="__main__": main()
