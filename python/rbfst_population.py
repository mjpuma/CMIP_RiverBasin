"""GHS-POP residential population accounting, native 1 km Mollweide grid."""
import hashlib,json,zipfile,tempfile
from pathlib import Path
import requests,rasterio,numpy as np,pandas as pd,geopandas as gpd
from exactextract import exact_extract
from food_production import DEST
from audit_basin_geometries import OUT
NAME="GHS_POP_E2020_GLOBE_R2023A_54009_1000_V1_0"
URL="https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/GHS_POP_E2020_GLOBE_R2023A_54009_1000/V1-0/"+NAME+".zip"
def extract(path,g):
    from exactextract.raster import RasterioRasterSource
    with rasterio.open(path) as src:
        assert src.count==1 and src.crs.is_projected
        assert "mollweide" in src.crs.to_wkt().lower()
        assert abs(src.transform.a-1000)<1e-6 and abs(src.transform.e+1000)<1e-6
        assert src.nodata==-200,src.nodata
        q=g.to_crs(src.crs)
        # Projection can introduce self-intersections in tiny boundary slivers.
        # Repair in the target CRS and quantify area changes before extraction.
        from shapely import make_valid
        from shapely.validation import explain_validity
        from basin_country_overlay import poly
        before=q.geometry.area.to_numpy()
        invalid=q.loc[~q.is_valid]
        print("Projected invalid geometries:",[(z.region_id,explain_validity(z.geometry)) for _,z in invalid.iterrows()],flush=True)
        q.geometry=q.geometry.map(lambda geom:poly(make_valid(geom)) if not geom.is_valid else geom)
        after=q.geometry.area.to_numpy()
        delta=np.abs(after-before)
        audit=pd.DataFrame(dict(region_id=q.region_id,projected_area_before_m2=before,projected_area_after_m2=after,absolute_change_m2=delta))
        audit.to_csv(DEST/("rbfst_projection_repair_"+("basins" if len(q)==12 else "intersections")+".csv"),index=False)
        assert np.all(delta<=np.maximum(1.0,1e-6*np.abs(before))),"Projected repair changes polygon area materially"
        assert q.is_valid.all(), "Invalid geometry after projected repair"
        # A collapsed zero-area residual is retained as an explicit zero-footprint row;
        # nontrivial empty polygons are forbidden.
        empty=q.is_empty
        assert np.all(before[empty.to_numpy()]<=1.0),"Nontrivial polygon collapsed"
        if empty.any():
            print("Collapsed sub-square-metre geometries:",q.loc[empty,"region_id"].tolist(),flush=True)
        nonempty=q.loc[~empty].copy()
        result=exact_extract(RasterioRasterSource(src),nonempty,["sum","count","min"],include_cols=["region_id"],output="pandas")
        if empty.any():
            result=pd.concat([result,pd.DataFrame({"region_id":q.loc[empty,"region_id"],"sum":0.0,"count":0.0,"min":np.nan})],ignore_index=True)
        assert (result["count"]>=0).all()
        assert (result.loc[result["count"]>0,"min"]>=0).all()
        result["population_reported"]=result["sum"].where(result["count"]>0)
        result["valid_cell_equivalents"]=result["count"]
        result["polygon_area_km2"]=q.set_index("region_id").geometry.area.reindex(result.region_id).to_numpy()/1e6
        result["valid_area_fraction"]=result["count"]/result["polygon_area_km2"].where(result["polygon_area_km2"]>0)
        assert (result.valid_area_fraction.dropna()<=1.001).all()
        return result.drop(columns=["sum","count","min"])
def main():
    DEST.mkdir(parents=True,exist_ok=True)
    parts=gpd.read_file(DEST/"intersections.geojson")
    assert parts.intersection_id.is_unique and parts.basin.nunique()==12
    # Repeat the exact repair used after serialization in basin_country_overlay.
    from basin_country_overlay import poly
    from shapely import make_valid
    from shapely.validation import explain_validity
    invalid=parts.loc[~parts.is_valid]
    print("Reloaded invalid intersections:",[(z.intersection_id,explain_validity(z.geometry)) for _,z in invalid.iterrows()],flush=True)
    parts.geometry=parts.geometry.map(lambda g:poly(make_valid(g)))
    assert parts.is_valid.all() and not parts.is_empty.any()
    reference=pd.read_csv(DEST/"intersections.csv").set_index("intersection_id").area_km2
    repaired=parts.to_crs(6933).set_index("intersection_id").geometry.area/1e6
    assert set(reference.index)==set(repaired.index)
    assert np.allclose(reference.reindex(repaired.index),repaired,rtol=1e-8,atol=1e-8),"Repaired partition differs from audited crop geometry"
    basins=gpd.GeoDataFrame(pd.concat([gpd.read_file(OUT/(k+".geojson")) for k in sorted(parts.basin.unique())],ignore_index=True),crs=4326)
    basins["region_id"]=basins.basin
    parts["region_id"]=parts.intersection_id
    with tempfile.TemporaryDirectory() as tmp:
        archive=Path(tmp)/"population.zip"
        digest=hashlib.sha256()
        with requests.get(URL,stream=True,timeout=(30,180)) as r:
            r.raise_for_status()
            with archive.open("wb") as f:
                for chunk in r.iter_content(1024*1024):
                    f.write(chunk);digest.update(chunk)
        with zipfile.ZipFile(archive) as z:
            names=[n for n in z.namelist() if Path(n).name==NAME+".tif"]
            assert len(names)==1,z.namelist()
            path=Path(tmp)/"population.tif"
            import shutil
            with z.open(names[0]) as a,path.open("wb") as b:shutil.copyfileobj(a,b)
        with rasterio.open(path) as src:
            meta=dict(url=URL,archive_sha256=digest.hexdigest(),member=names[0],shape=src.shape,transform=list(src.transform),crs=src.crs.to_wkt(),nodata=src.nodata,dtype=src.dtypes[0],unit="persons per native cell",epoch=2020,source_crop_run=46786755986)
            (DEST/"rbfst_population_manifest.json").write_text(json.dumps(meta,indent=2))
        b=extract(path,basins).rename(columns={"region_id":"basin"})
        p=extract(path,parts).rename(columns={"region_id":"intersection_id"})
    p=p.merge(parts.drop(columns="geometry")[["intersection_id","basin","country","admin_code"]],on="intersection_id",validate="one_to_one")
    b["population_parts_reported"]=b.basin.map(p.groupby("basin").population_reported.sum(min_count=1))
    b["population_closure_difference"]=b.population_parts_reported-b.population_reported
    b["population_closure_pass"]=np.isclose(b.population_parts_reported,b.population_reported,rtol=.001,atol=1)
    b["valid_parts_cell_equivalents"]=b.basin.map(p.groupby("basin").valid_cell_equivalents.sum())
    b["valid_support_closure_pass"]=np.isclose(b.valid_parts_cell_equivalents,b.valid_cell_equivalents,rtol=.001,atol=1)
    b.to_csv(DEST/"rbfst_basin_population.csv",index=False)
    p.to_csv(DEST/"rbfst_intersection_population.csv",index=False)
    print(b.to_string(index=False),flush=True)
    assert b.population_closure_pass.all() and b.valid_support_closure_pass.all()
    assert b.population_reported.gt(0).all()
    # Ratios refer to reported modeled population; preserve coverage diagnostics.
    d=pd.read_csv(DEST/"basin_crop_indicators.csv").merge(b[["basin","population_reported","valid_area_fraction"]],on="basin",validate="many_to_one")
    assert len(d)==552
    d["reported_harvested_ha_per_resident"]=d.harvested_area_ha/d.population_reported
    d["reported_production_kg_per_resident"]=1000*d.production_t/d.population_reported
    d.to_csv(DEST/"rbfst_crop_per_resident.csv",index=False)
    x=pd.read_csv(DEST/"intersection_crops.csv")
    x=x[(x.variable=="production")&(x.technology=="all") | (x.variable=="harvested_area")&(x.technology=="all")]
    assert not x.duplicated(["intersection_id","crop","variable"]).any()
    j=x.pivot(index=["basin","intersection_id","crop"],columns="variable",values="value").reset_index()
    j=j.merge(p[["intersection_id","population_reported","valid_area_fraction"]],on="intersection_id",validate="many_to_one")
    denom=j.population_reported.where(j.population_reported>0)
    j["reported_production_kg_per_resident"]=1000*j.production/denom
    j["reported_harvested_ha_per_resident"]=j.harvested_area/denom
    j.to_csv(DEST/"rbfst_intersection_crop_per_resident.csv",index=False)
if __name__=="__main__":main()
