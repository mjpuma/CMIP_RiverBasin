"""Descriptive MapSPAM 2020 basin crop indicators; no empirical typology assignment."""
import os
import numpy as np
import pandas as pd
from food_production import DEST,CROPS
from audit_basin_geometries import IDS

def main():
    d=pd.read_csv(DEST/"production.csv")
    keys=["basin","crop","variable","technology"]
    crops=set(d.crop)
    if os.environ.get('MAPSPAM_ALL_CROPS')=='1':
        assert len(crops)==46 and set(CROPS).issubset(crops)
    else:
        assert crops==set(CROPS)
    assert len(d)==(len(IDS)-1)*len(crops)*3 and not d.duplicated(keys).any()
    assert set(d.basin)==set(IDS)-{"yenisei"}
    assert np.isfinite(d.value).all() and (d.value>=0).all()
    p=d.pivot(index=["basin","crop"],columns=["variable","technology"],values="value")
    c=d.pivot(index=["basin","crop"],columns=["variable","technology"],values="valid_cell_equivalents")
    out=pd.DataFrame(index=p.index)
    out["production_t"]=p["production","all"]
    out["harvested_area_ha"]=p["harvested_area","all"]
    out["irrigated_production_t"]=p["production","irrigated"]
    for name,key in [("production",("production","all")),("area",("harvested_area","all")),("irrigated",("production","irrigated"))]:
        out[name+"_valid_cell_equivalents"]=c[key]
    assert (out.irrigated_production_t<=out.production_t*1.001+0.01).all()
    out["production_observed_support"]=out.production_valid_cell_equivalents>0
    out["area_observed_support"]=out.area_valid_cell_equivalents>0
    out["irrigated_observed_support"]=out.irrigated_valid_cell_equivalents>0
    out["yield_t_ha"]=out.production_t/out.harvested_area_ha.where(out.harvested_area_ha>0)
    out["irrigated_production_share"]=out.irrigated_production_t/out.production_t.where((out.production_t>0)&(out.irrigated_valid_cell_equivalents>0))
    out.loc[(out.production_valid_cell_equivalents<=0)|(out.area_valid_cell_equivalents<=0),"yield_t_ha"]=np.nan
    assert len(out)==(len(IDS)-1)*len(crops)
    out.reset_index().to_csv(DEST/"basin_crop_indicators.csv",index=False)
    print(out.to_string(),flush=True)
if __name__=="__main__":main()
