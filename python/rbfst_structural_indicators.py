"""Structural indicators from validated MapSPAM profiles, not empirical types."""
import json
import numpy as np
import pandas as pd
from food_production import DEST

def main():
    d=pd.read_csv(DEST/"basin_crop_indicators.csv")
    a=pd.read_csv(DEST/"crop_closure.csv")
    x=pd.read_csv(DEST/"intersection_crops.csv")
    assert len(d)==552 and d.basin.nunique()==12 and d.crop.nunique()==46
    assert not d.duplicated(["basin","crop"]).any()
    assert len(a)==1656 and np.isclose(a.value_basin,a.value_parts,rtol=.001,atol=.01).all()
    rows=[]; crop_rows=[]; jurisdictions=[]
    for basin,g in d.groupby("basin"):
        g=g.copy()
        valid=g.area_valid_cell_equivalents>0
        h=g.harvested_area_ha.where(valid)
        total=h.sum(min_count=1)
        shares=h/total if total>0 else h*np.nan
        hhi=float((shares**2).sum(min_count=1))
        complete=bool(valid.all())
        # Conditional diversity across supported categories only.
        # Do not interpret missing-support crops as absent.
        top=g.loc[shares.notna()].assign(area_share=shares.dropna()).sort_values(["area_share","crop"],ascending=[False,True])
        rows.append(dict(basin=basin,crop_categories=len(g),supported_categories=int(valid.sum()),positive_area_categories=int((h>0).sum()),harvested_area_supported_ha=total,complete_area_support=complete,hhi_supported=hhi,effective_crop_categories_supported=1/hhi if hhi>0 else np.nan,dominant_crop=top.crop.iloc[0] if len(top) else None,dominant_area_share=top.area_share.iloc[0] if len(top) else np.nan))
        g["harvested_area_share_supported"]=shares
        crop_rows.append(g)
        for crop,z in x.loc[(x.basin==basin)&(x.variable=="production")&(x.technology=="all")].groupby("crop"):
            assert z.intersection_id.is_unique and (z.value>=0).all()
            total_p=z.value.sum()
            assigned=z.loc[~z.intersection_id.str.endswith("__UNASSIGNED")]
            assigned_total=assigned.value.sum()
            w=assigned.value/assigned_total if assigned_total>0 else assigned.value*np.nan
            concentration=float((w**2).sum(min_count=1))
            jurisdictions.append(dict(basin=basin,crop=crop,production_t=total_p,assigned_production_t=assigned_total,unassigned_production_t=total_p-assigned_total,assigned_fraction=assigned_total/total_p if total_p>0 else np.nan,production_hhi_assigned_admin_units=concentration,effective_admin_units=1/concentration if concentration>0 else np.nan,supported_admin_units=int((assigned.valid_cell_equivalents>0).sum())))
    summary=pd.DataFrame(rows)
    j=pd.DataFrame(jurisdictions)
    assert len(summary)==12 and len(j)==552
    summary.to_csv(DEST/"rbfst_basin_structure.csv",index=False)
    pd.concat(crop_rows).to_csv(DEST/"rbfst_crop_structure.csv",index=False)
    j.to_csv(DEST/"rbfst_jurisdiction_structure.csv",index=False)
    print(summary.to_string(index=False),flush=True)
    (DEST/"rbfst_structure_manifest.json").write_text(json.dumps(dict(source_run=46786755986,crop_categories=46,basins=12,interpretation="Conditional harvested-area diversity over supported crop categories; no-support is not observed zero. Jurisdiction concentration uses assigned Natural Earth administrative units, not necessarily sovereign states. Nonfood categories included; no calorie or diet inference."),indent=2))
if __name__=="__main__":main()
