"""GHS-POP residential population accounting, native 30 arc-second WGS84 grid."""
import hashlib,json,zipfile,tempfile
from pathlib import Path
import requests,rasterio,numpy as np,pandas as pd,geopandas as gpd
from exactextract import exact_extract
from food_production import DEST
from audit_basin_geometries import OUT
NAME="GHS_POP_E2020_GLOBE_R2023A_4326_30ss_V1_0"
URL="https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/GHS_POP_E2020_GLOBE_R2023A_4326_30ss/V1-0/"+NAME+".zip"
def extract(path,g):
    from exactextract.raster import NumPyRasterSource
    from rasterio.windows import from_bounds, Window, bounds
    with rasterio.open(path) as src:
        assert src.count==1 and src.crs.to_epsg()==4326
        assert abs(src.transform.a-1/120)<1e-9 and abs(src.transform.e+1/120)<1e-9
        print('Population metadata:',src.nodata,src.mask_flag_enums,src.tags(),flush=True)
        assert src.nodata is None or src.nodata==-200,src.nodata
        q=g.to_crs(src.crs)
        assert q.is_valid.all()
        before=q.geometry.area.to_numpy()
        empty=q.is_empty
        assert np.all(before[empty.to_numpy()]<=1.0),"Nontrivial polygon collapsed"
        if empty.any():
            print("Collapsed sub-square-metre geometries:",q.loc[empty,"region_id"].tolist(),flush=True)
        nonempty=q.loc[~empty].copy()
        # Read bounded windows, honour intrinsic masks and test raw values.
        # The geographic release may omit the NoData metadata tag.
        results=[]; diagnostics=[]
        for _,region in nonempty.iterrows():
            w=from_bounds(*region.geometry.bounds,transform=src.transform).round_offsets().round_lengths()
            w=Window(w.col_off-2,w.row_off-2,w.width+4,w.height+4).intersection(Window(0,0,src.width,src.height))
            raw=src.read(1,window=w)
            mask=src.read_masks(1,window=w)==0
            invalid=mask|~np.isfinite(raw)
            negative=(raw<0)&~invalid
            negative_values=np.unique(raw[negative])
            assert np.all(negative_values==-200),(region.region_id,negative_values)
            invalid|=negative
            arr=raw.astype("float64")
            arr[invalid]=np.nan
            diagnostics.append(dict(region_id=region.region_id,window_cells=int(raw.size),intrinsic_masked=int(mask.sum()),nonfinite=int((~np.isfinite(raw)).sum()),untagged_minus200=int(negative.sum()),valid_zero=int(((raw==0)&~invalid).sum()),valid_positive=int(((raw>0)&~invalid).sum())))
            rs=NumPyRasterSource(arr,*bounds(w,src.transform),srs_wkt=src.crs.to_wkt(),nodata=np.nan)
            single=gpd.GeoDataFrame({"region_id":[region.region_id]},geometry=[region.geometry],crs=src.crs)
            results.append(exact_extract(rs,single,["sum","count","min"],include_cols=["region_id"],output="pandas"))
        audit=pd.DataFrame(diagnostics)
        audit.to_csv(DEST/("rbfst_population_mask_audit_"+("basins" if len(q)==12 else "intersections")+".csv"),index=False)
        print("Window mask audit:",audit.to_string(index=False),flush=True)
        result=pd.concat(results,ignore_index=True)
        if empty.any():
            result=pd.concat([result,pd.DataFrame({"region_id":q.loc[empty,"region_id"],"sum":0.0,"count":0.0,"min":np.nan})],ignore_index=True)
        assert (result["count"]>=0).all()
        assert (result.loc[result["count"]>0,"min"]>=0).all()
        result["population_reported"]=result["sum"].where(result["count"]>0)
        result["valid_cell_equivalents"]=result["count"]
        result["polygon_area_km2"]=q.to_crs(6933).set_index("region_id").geometry.area.reindex(result.region_id).to_numpy()/1e6
        result["polygon_cell_equivalents"]=q.set_index("region_id").geometry.area.reindex(result.region_id).to_numpy()/abs(src.transform.a*src.transform.e)
        result["valid_cell_fraction"]=result["count"]/result["polygon_cell_equivalents"].where(result["polygon_cell_equivalents"]>0)
        # A small denominator can amplify floating-point coverage error.
        # Recompute suspicious regions independently with explicit cell intersections.
        bad=result.index[result["count"]>1.001*result["polygon_cell_equivalents"]]
        independent=[]
        if len(bad):
            import shapely
            from rasterio.features import rasterize
            print("Coverage exceptions before independent audit:",result.loc[bad].to_string(index=False),flush=True)
            for idx in bad:
                ident=result.at[idx,"region_id"]
                geom=q.loc[q.region_id==ident,"geometry"].iloc[0]
                w=from_bounds(*geom.bounds,transform=src.transform).round_offsets().round_lengths()
                w=Window(w.col_off-2,w.row_off-2,w.width+4,w.height+4).intersection(Window(0,0,src.width,src.height))
                tr=src.window_transform(w)
                candidate=rasterize([(geom,1)],out_shape=(int(w.height),int(w.width)),transform=tr,all_touched=True,dtype="uint8")
                rr,cc=np.nonzero(candidate)
                raw=src.read(1,window=w,masked=True).astype("float64").filled(np.nan)
                raw[raw==-200]=np.nan
                assert np.all(raw[np.isfinite(raw)]>=0)
                x=tr.c+cc*tr.a;y=tr.f+rr*tr.e
                cells=shapely.box(x,y+tr.e,x+tr.a,y)
                f=shapely.area(shapely.intersection(cells,geom,grid_size=0))/abs(tr.a*tr.e)
                assert np.all((f>=0)&(f<=1+1e-9))
                expected=result.at[idx,"polygon_cell_equivalents"]
                assert np.isclose(f.sum(),expected,rtol=1e-6,atol=1e-8),(ident,float(f.sum()),expected)
                valid=np.isfinite(raw[rr,cc])
                count=float(f[valid].sum())
                pop=float(np.dot(f[valid],raw[rr[valid],cc[valid]]))
                independent.append(dict(region_id=ident,original_count=result.at[idx,"count"],independent_count=count,original_population=result.at[idx,"population_reported"],independent_population=pop,polygon_cell_equivalents=expected))
                result.at[idx,"count"]=count
                result.at[idx,"valid_cell_equivalents"]=count
                result.at[idx,"population_reported"]=pop if count>0 else np.nan
                result.at[idx,"valid_cell_fraction"]=count/expected if expected>=1e-8 else np.nan
            pd.DataFrame(independent).to_csv(DEST/"rbfst_population_independent_coverage_audit.csv",index=False)
            print("Independent coverage audit:",pd.DataFrame(independent).to_string(index=False),flush=True)
        assert np.all(result["count"]<=1.001*result["polygon_cell_equivalents"]+1e-8)
        result.loc[result.polygon_cell_equivalents<1e-8,"valid_cell_fraction"]=np.nan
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
            meta=dict(url=URL,archive_sha256=digest.hexdigest(),member=names[0],shape=src.shape,transform=list(src.transform),crs=src.crs.to_wkt(),nodata=src.nodata,dtype=src.dtypes[0],unit="persons per native cell",mask_policy="honour raster mask; exclude nonfinite and known -200 sentinel; reject any other negative; retain explicit zero",epoch=2020,weighting="native planar longitude-latitude fractional coverage; approximate physical within-cell fraction",source_crop_run=46786755986)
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
    d=pd.read_csv(DEST/"basin_crop_indicators.csv").merge(b[["basin","population_reported","valid_cell_fraction"]],on="basin",validate="many_to_one")
    assert len(d)==552
    d["reported_harvested_ha_per_resident"]=d.harvested_area_ha/d.population_reported
    d["reported_production_kg_per_resident"]=1000*d.production_t/d.population_reported
    d.to_csv(DEST/"rbfst_crop_per_resident.csv",index=False)
    x=pd.read_csv(DEST/"intersection_crops.csv")
    x=x[(x.variable=="production")&(x.technology=="all") | (x.variable=="harvested_area")&(x.technology=="all")]
    assert not x.duplicated(["intersection_id","crop","variable"]).any()
    j=x.pivot(index=["basin","intersection_id","crop"],columns="variable",values="value").reset_index()
    j=j.merge(p[["intersection_id","population_reported","valid_cell_fraction"]],on="intersection_id",validate="many_to_one")
    denom=j.population_reported.where(j.population_reported>0)
    j["reported_production_kg_per_resident"]=1000*j.production/denom
    j["reported_harvested_ha_per_resident"]=j.harvested_area/denom
    j.to_csv(DEST/"rbfst_intersection_crop_per_resident.csv",index=False)
if __name__=="__main__":main()
