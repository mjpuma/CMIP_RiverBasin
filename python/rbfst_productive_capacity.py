"""Compare MapSPAM reported agricultural production with GHS-POP modeled residents.

Descriptive accounting only: 46 crop categories include nonfood crops, and
reported tonnes cannot be interpreted as calories, consumption or food access.
"""
import json
import os
from pathlib import Path
import numpy as np
import pandas as pd
DEST=Path(os.environ.get('MAPSPAM_DEST','results/food_typology'))

def main():
    pop=pd.read_csv(DEST/"rbfst_basin_population.csv")
    crops=pd.read_csv(DEST/"basin_crop_indicators.csv")
    div=pd.read_csv(DEST/"rbfst_diversity_partition.csv")
    assert len(pop)==12 and pop.basin.is_unique
    assert pop.population_closure_pass.all() and pop.valid_support_closure_pass.all()
    assert pop.population_reported.gt(0).all()
    assert pop.valid_cell_fraction.ge(.999).all()
    assert len(crops)==552 and crops.basin.nunique()==12 and crops.crop.nunique()==46
    assert not crops.duplicated(["basin","crop"]).any()
    assert crops[["harvested_area_ha","production_t"]].notna().all().all()
    assert crops[["harvested_area_ha","production_t"]].ge(0).all().all()
    assert len(div)==12 and div.basin.is_unique
    summary=(crops.groupby("basin",as_index=False)
        .agg(reported_harvested_area_ha=("harvested_area_ha","sum"),
             reported_production_t=("production_t","sum"),
             positive_crop_categories=("harvested_area_ha",lambda x:int((x>0).sum()))))
    summary=summary.merge(pop[["basin","population_reported","valid_cell_fraction"]],on="basin",validate="one_to_one")
    summary=summary.merge(div[["basin","alpha","beta","gamma","reported_area_ha"]],on="basin",validate="one_to_one")
    assert np.allclose(summary.reported_harvested_area_ha,summary.reported_area_ha,rtol=.001,atol=.01)
    summary["reported_harvested_ha_per_resident"]=summary.reported_harvested_area_ha/summary.population_reported
    summary["reported_production_kg_per_resident"]=1000*summary.reported_production_t/summary.population_reported
    assert np.isfinite(summary[["reported_harvested_ha_per_resident","reported_production_kg_per_resident"]]).all().all()
    summary["harvested_area_rank_desc"]=summary.reported_harvested_ha_per_resident.rank(ascending=False,method="min").astype(int)
    summary["production_mass_rank_desc"]=summary.reported_production_kg_per_resident.rank(ascending=False,method="min").astype(int)
    summary.sort_values("reported_harvested_ha_per_resident",ascending=False).to_csv(DEST/"rbfst_productive_capacity_basins.csv",index=False)
    selected=["wheat","maize","rice","soybean"]
    sub=crops[crops.crop.isin(selected)].copy()
    assert len(sub)==48
    sub=sub.merge(pop[["basin","population_reported"]],on="basin",validate="many_to_one")
    sub["reported_harvested_ha_per_resident"]=sub.harvested_area_ha/sub.population_reported
    sub["reported_production_kg_per_resident"]=1000*sub.production_t/sub.population_reported
    sub.sort_values(["basin","crop"]).to_csv(DEST/"rbfst_productive_capacity_four_crops.csv",index=False)
    with (DEST/"rbfst_productive_capacity_manifest.json").open("w") as f:
        json.dump(dict(source_crop_run=46786755986,source_population_run=46934153172,source_diversity_run=46891356294,
          crop_universe="all 46 MapSPAM categories, including nonfood",year=2020,
          interpretations=["reported crop mass per modeled resident, NOT calories or consumption",
          "reported harvested hectares per modeled resident, NOT physical cropland or food availability",
          "46-category mass totals mix crops with different moisture and economic uses; compare cautiously",
          "beta is jurisdictional crop-composition differentiation, NOT a resilience index"]),f,indent=2)
    print(summary.sort_values("reported_harvested_ha_per_resident",ascending=False).to_string(index=False),flush=True)
    print("PASS: 12 basins; 46 categories; 4-crop comparison; population closure; diversity area closure",flush=True)
if __name__=="__main__":main()
