"""Reproducible descriptive RBFST atlas for the 12 validated pilot basins."""
import json,os
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import geopandas as gpd
from audit_basin_geometries import OUT,IDS
DEST=Path(os.environ.get("MAPSPAM_DEST","results/food_typology_all_crops"))
ATLAS=DEST/"rbfst_atlas"
def save(name):
    plt.tight_layout()
    plt.savefig(ATLAS/name,dpi=180,bbox_inches="tight")
    plt.close()
def main():
    ATLAS.mkdir(parents=True,exist_ok=True)
    s=pd.read_csv(DEST/"rbfst_productive_capacity_basins.csv")
    d=pd.read_csv(DEST/"rbfst_diversity_partition.csv")
    j=pd.read_csv(DEST/"rbfst_diversity_jurisdictions.csv")
    c=pd.read_csv(DEST/"basin_crop_indicators.csv")
    assert len(s)==12 and s.basin.is_unique and len(d)==12 and d.basin.is_unique
    assert len(c)==552 and c.crop.nunique()==46
    assert np.allclose(s.alpha*s.beta,s.gamma,rtol=1e-9)
    assert s.population_reported.gt(0).all()
    assert s.valid_cell_fraction.ge(.999).all()
    assert s.reported_harvested_ha_per_resident.ge(0).all()
    a=s.merge(d[["basin","unassigned_area_fraction"]],on="basin",validate="one_to_one")
    a["harvested_area_mha"]=a.reported_harvested_area_ha/1e6
    a["population_millions"]=a.population_reported/1e6
    a["reported_harvested_m2_per_resident"]=a.reported_harvested_ha_per_resident*1e4
    a.to_csv(ATLAS/"basin_statistics.csv",index=False)
    # Descriptive rank tables, not resilience rankings.
    metrics=["population_millions","harvested_area_mha","reported_harvested_m2_per_resident","reported_production_kg_per_resident","alpha","beta","gamma"]
    rows=[]
    for metric in metrics:
        vals=a[["basin",metric]].sort_values(metric,ascending=False)
        for rank,(_,r) in enumerate(vals.iterrows(),1):
            rows.append(dict(metric=metric,basin=r.basin,rank_desc=rank,value=r[metric]))
    pd.DataFrame(rows).to_csv(ATLAS/"metric_rankings.csv",index=False)
    labels=a.basin.str.replace("_"," ",regex=False)
    fig,axes=plt.subplots(2,2,figsize=(13,10))
    for ax,metric,title in zip(axes.flat,["population_millions","harvested_area_mha","reported_harvested_m2_per_resident","reported_production_kg_per_resident"],["Population (millions)","Reported harvested area (million ha)","Reported harvested area (m²/resident)","Reported production mass (kg/resident)"]):
        v=a.sort_values(metric)
        ax.barh(v.basin.str.replace("_"," ",regex=False),v[metric])
        ax.set_title(title)
        ax.grid(axis="x",alpha=.2)
    save("01_basin_scale_capacity.png")
    fig,axes=plt.subplots(1,3,figsize=(16,6))
    for ax,metric,title in zip(axes,["alpha","beta","gamma"],["Within-jurisdiction diversity (alpha)","Between-jurisdiction differentiation (beta)","Basin-wide diversity (gamma)"]):
        v=a.sort_values(metric)
        ax.barh(v.basin.str.replace("_"," ",regex=False),v[metric])
        ax.set_title(title)
    save("02_crop_diversity.png")
    fig,ax=plt.subplots(figsize=(9,7))
    ax.scatter(a.reported_harvested_m2_per_resident,a.gamma,s=35+np.sqrt(a.population_millions)*12)
    for _,r in a.iterrows():
        ax.annotate(r.basin.replace("_"," "),(r.reported_harvested_m2_per_resident,r.gamma),xytext=(4,4),textcoords="offset points",fontsize=8)
    ax.set_xlabel("Reported harvested area (m²/resident)")
    ax.set_ylabel("Effective crop categories (gamma)")
    ax.set_title("Diversity versus productive area; marker size reflects population")
    save("03_diversity_vs_capacity.png")
    nile=j[j.basin=="nile"].sort_values("area_weight",ascending=False).copy()
    assert len(nile)>0
    nile.to_csv(ATLAS/"nile_jurisdictions.csv",index=False)
    fig,ax=plt.subplots(figsize=(10,6))
    top=nile.head(12).iloc[::-1]
    ax.barh(top.country.fillna(top.intersection_id).astype(str),top.area_weight*100)
    ax.set_xlabel("Share of reported harvested area (%)")
    ax.set_title("Nile: leading basin–jurisdiction contributions")
    save("04_nile_jurisdictions.png")
    # Actual audited watershed polygons, never centroid-only maps.
    g=gpd.GeoDataFrame(pd.concat([gpd.read_file(OUT/(k+".geojson")) for k in IDS if k!="yenisei"],ignore_index=True),crs=4326)
    assert len(g)==12 and set(g.basin)==set(a.basin)
    g=g.merge(a[["basin","gamma","beta","reported_harvested_m2_per_resident","population_millions"]],on="basin",validate="one_to_one")
    for metric,title,file in [("gamma","Effective crop diversity (gamma)","05_map_diversity.png"),("beta","Between-jurisdiction differentiation (beta)","06_map_differentiation.png"),("reported_harvested_m2_per_resident","Reported harvested area (m²/resident)","07_map_capacity.png")]:
        fig,ax=plt.subplots(figsize=(15,7))
        g.plot(ax=ax,column=metric,legend=True,cmap="viridis",edgecolor="black",linewidth=.5,missing_kwds={"color":"lightgray"})
        for _,r in g.iterrows():
            p=r.geometry.representative_point()
            ax.annotate(r.basin.replace("_"," "),xy=(p.x,p.y),fontsize=7,ha="center")
        ax.set_xlim(-180,180);ax.set_ylim(-60,80)
        ax.set_xlabel("Longitude");ax.set_ylabel("Latitude")
        ax.set_title(title+" — 12 research basins only")
        save(file)
    summary=a[metrics].describe().T
    summary.to_csv(ATLAS/"summary_statistics.csv")
    corr=a[metrics].corr(method="spearman")
    corr.to_csv(ATLAS/"spearman_exploratory.csv")
    (ATLAS/"README.txt").write_text("RBFST descriptive atlas, 2020 structural snapshot. Source: MapSPAM 2020 v2r2, GHS-POP 2020, audited GRDC basins. No food-security, calorie, consumption, or resilience inference. Production mass mixes nonfood crops and commodities with unlike moisture contents; treat mass comparisons as descriptive only. All maps show 12 selected basins, not global coverage. Rank and Spearman outputs are exploratory (n=12), not statistical significance claims. Basin polygons are geographic WGS84 and are not equal-area cartographic comparisons.\\n")
    print(a[["basin","population_millions","reported_harvested_m2_per_resident","gamma","beta"]].to_string(index=False),flush=True)
    print("ATLAS PASS: 12 basins; 7 figures; summary statistics, rankings, correlations",flush=True)
if __name__=="__main__":main()
