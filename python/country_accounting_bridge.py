"""Country-boundary accounting bridge for a future national supply/trade layer.

No national self-sufficiency, trade balance, or import-dependence ratios are
inferred from watershed totals. Natural Earth ADM0_A3 is a geometry key, not
an automatically accepted FAOSTAT country ID.
"""
import json,os
from pathlib import Path
import numpy as np
import pandas as pd
DEST=Path(os.environ.get("MAPSPAM_DEST","results/food_typology_all_crops"))
OUT=DEST/"country_accounting"
def main():
    OUT.mkdir(parents=True,exist_ok=True)
    geo=pd.read_csv(DEST/"intersections.csv",keep_default_na=False)
    crops=pd.read_csv(DEST/"intersection_crops.csv")
    pop=pd.read_csv(DEST/"rbfst_intersection_population.csv")
    basins=pd.read_csv(DEST/"rbfst_basin_population.csv")
    assert geo.intersection_id.is_unique and set(geo.intersection_id)==set(pop.intersection_id)
    assert not crops.duplicated(["intersection_id","crop","variable","technology"]).any()
    assert len(crops.basin.unique())==12 and crops.crop.nunique()==46
    assert pop.intersection_id.is_unique and basins.basin.is_unique
    required=["intersection_id","basin","admin_code","iso3","country","area_km2"]
    assert all(c in geo.columns for c in required)
    geo["is_residual"]=geo.admin_code.eq("UNASSIGNED")
    geo["iso3_clean"]=geo.iso3.where(geo.iso3.astype(str).str.fullmatch(r"[A-Z]{3}") & ~geo.iso3.isin(["-99",""]),pd.NA)
    geo["crosswalk_status"]=np.where(geo.is_residual,"unassigned_boundary_residual",
        np.where(geo.iso3_clean.notna(),"iso3_candidate_unverified","missing_iso3_review_required"))
    # ISO codes may reflect de facto boundaries, and a usable ISO code is not
    # evidence of equivalence to a FAOSTAT reporting entity.
    geo=geo.merge(pop[["intersection_id","population_reported","valid_cell_fraction"]],on="intersection_id",validate="one_to_one")
    geo=geo.merge(basins[["basin","population_reported"]],on="basin",suffixes=("_part","_basin"),validate="many_to_one")
    geo["share_of_basin_residents"]=geo.population_reported_part/geo.population_reported_basin
    assert np.isclose(geo.groupby("basin").share_of_basin_residents.sum(),1,rtol=.001,atol=1).all()
    geo.to_csv(OUT/"jurisdiction_inventory.csv",index=False)
    quantities=crops[((crops.variable=="production")&(crops.technology=="all")) |
                     ((crops.variable=="harvested_area")&(crops.technology=="all"))].copy()
    assert not quantities.duplicated(["intersection_id","crop","variable"]).any()
    quantities=quantities.merge(geo[["intersection_id","admin_code","iso3_clean","country","crosswalk_status","population_reported_part","is_residual"]],on="intersection_id",validate="many_to_one")
    totals=quantities.groupby(["basin","crop","variable"],as_index=False).value.sum().rename(columns={"value":"basin_reported_total"})
    quantities=quantities.merge(totals,on=["basin","crop","variable"],validate="many_to_one")
    quantities["share_of_basin_reported_quantity"]=np.where(quantities.basin_reported_total>0,quantities.value/quantities.basin_reported_total,np.nan)
    assert np.isclose(quantities.groupby(["basin","crop","variable"]).share_of_basin_reported_quantity.sum(min_count=1).dropna(),1,rtol=.001,atol=.001).all()
    quantities.to_csv(OUT/"basin_country_crop_contributions.csv",index=False)
    # Grouping by source country keys across selected basins is NOT a share
    # of national production, nor a complete coverage of the country's basins.
    key=quantities[~quantities.is_residual]
    rollup=key.groupby(["admin_code","iso3_clean","country","crop","variable"],dropna=False,as_index=False).value.sum()
    rollup.rename(columns={"value":"selected_basins_reported_quantity"},inplace=True)
    rollup["national_production_denominator_t"]=np.nan
    rollup["national_supply_denominator_t"]=np.nan
    rollup["share_of_national_production"]=np.nan
    rollup["national_import_dependency"]=np.nan
    rollup.to_csv(OUT/"national_join_template_UNVALIDATED.csv",index=False)
    exceptions=geo[geo.crosswalk_status!="iso3_candidate_unverified"]
    exceptions.to_csv(OUT/"country_crosswalk_review.csv",index=False)
    qc=dict(basins=int(geo.basin.nunique()),intersection_rows=int(len(geo)),
        countries_by_admin_code=int(geo.loc[~geo.is_residual,"admin_code"].nunique()),
        iso3_candidates=int((geo.crosswalk_status=="iso3_candidate_unverified").sum()),
        crosswalk_review_rows=int(len(exceptions)),crop_categories=int(crops.crop.nunique()),
        source_mapspam_run=46786755986,source_population_run=46934153172,
        source_country_boundary="Natural Earth 10m de facto ADM0_A3/ISO_A3",
        national_denominators="intentionally absent; obtain and independently match national production/utilization/trade data",
        caveat="Do not add selected basin intersections into national shares without checking overlapping basins, incomplete coverage and differing crop nomenclature.")
    (OUT/"audit.json").write_text(json.dumps(qc,indent=2))
    print(json.dumps(qc,indent=2),flush=True)
    print("Crosswalk exceptions:",flush=True)
    print(exceptions[["basin","country","admin_code","iso3","crosswalk_status"]].to_string(index=False),flush=True)
    print("PASS: country accounting bridge; national measures deliberately undefined",flush=True)
if __name__=="__main__":main()
