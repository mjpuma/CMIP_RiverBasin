"""GHS-POP residential population accounting, native 30 arc-second WGS84 grid."""
import hashlib,json,zipfile,tempfile
from pathlib import Path
import requests,rasterio,numpy as np,pandas as pd,geopandas as gpd
from exactextract import exact_extract
from food_production import DEST
from audit_basin_geometries import OUT
NAME="GHS_POP_E2020_GLOBE_R2023A_4326_30ss_V1_0"
URL="https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_POP_GLOBE_R2023A/GHS_POP_E2020_GLOBE_R2023A_4326_30ss/V1-0/"+NAME+".zip"
def extract_partition(path,basins,parts):
    """Common native grid, exact boundary fractions, independent cell closure."""
    import shapely
    from rasterio.features import rasterize
    from rasterio.windows import from_bounds,Window
    rows=[];audit=[]
    with rasterio.open(path) as src:
        assert src.count==1 and src.crs.to_epsg()==4326
        assert abs(src.transform.a-1/120)<1e-9 and abs(src.transform.e+1/120)<1e-9
        assert src.nodata in (None,-200)
        for _,basin in basins.iterrows():
            group=parts[parts.basin==basin.basin]
            geometries=[basin.geometry]+list(group.geometry)
            ids=[basin.region_id]+list(group.region_id)
            w=from_bounds(*basin.geometry.bounds,transform=src.transform).round_offsets().round_lengths()
            w=Window(w.col_off-2,w.row_off-2,w.width+4,w.height+4).intersection(Window(0,0,src.width,src.height))
            totals=np.zeros(len(ids));counts=np.zeros(len(ids));areas=np.zeros(len(ids))
            maxerr=0.; retries=0;snapped=0
            for offset in range(0,int(w.height),128):
                tw=Window(w.col_off,w.row_off+offset,w.width,min(128,int(w.height)-offset))
                tr=src.window_transform(tw)
                shape=(int(tw.height),int(tw.width))
                raw=src.read(1,window=tw,masked=True).astype("float64").filled(np.nan)
                assert np.all(raw[np.isfinite(raw)&(raw<0)]==-200)
                raw[raw==-200]=np.nan
                valid=np.isfinite(raw)
                cellarea=abs(tr.a*tr.e)
                def cell_at(rr,cc):
                    x=tr.c+cc*tr.a;y=tr.f+rr*tr.e
                    return shapely.box(x,y+tr.e,x+tr.a,y)
                def fractions(geom):
                    # Interior cells use binary center membership; boundary cells
                    # are independently intersected as native cell polygons.
                    f=rasterize([(geom,1)],out_shape=shape,transform=tr,dtype="uint8").astype("float64")
                    edge=rasterize([(geom.boundary,1)],out_shape=shape,transform=tr,all_touched=True,dtype="uint8")
                    rr,cc=np.nonzero(edge)
                    cells=cell_at(rr,cc)
                    z=shapely.area(shapely.intersection(cells,geom,grid_size=0))/cellarea
                    assert np.all((z>=-1e-9)&(z<=1+1e-9))
                    f[rr,cc]=np.clip(z,0,1)
                    return f
                fs=np.stack([fractions(g) for g in geometries])
                bad=np.argwhere(np.abs(fs[1:].sum(axis=0)-fs[0])>1e-8)
                retries+=len(bad)
                for rr,cc in bad:
                    cell=cell_at(rr,cc)
                    z=np.array([shapely.intersection(cell,g,grid_size=0).area/cellarea for g in geometries])
                    if abs(z[1:].sum()-z[0])>1e-8:
                        trial=np.array([shapely.intersection(cell,g,grid_size=1e-10).area/cellarea for g in geometries])
                        if abs(trial[1:].sum()-trial[0])<=1e-8 and abs(trial[0]-z[0])<=1e-8:
                            z=trial;snapped+=1
                    fs[:,rr,cc]=z
                err=float(np.max(np.abs(fs[1:].sum(axis=0)-fs[0]),initial=0))
                maxerr=max(maxerr,err)
                assert err<=1e-8,(basin.basin,offset,err)
                assert np.all((fs>=-1e-9)&(fs<=1+1e-9))
                areas+=fs.sum(axis=(1,2))
                counts+=fs[:,valid].sum(axis=1)
                totals+=fs[:,valid]@raw[valid]
            expected=np.array([g.area for g in geometries])/abs(src.transform.a*src.transform.e)
            audit.append(dict(basin=basin.basin,max_cell_error=maxerr,scalar_retries=retries,snapped=snapped,max_area_error=float(np.max(np.abs(areas-expected)))))
            print("Cell partition audit",audit[-1],flush=True)
            assert np.allclose(areas,expected,rtol=1e-6,atol=1e-8),(basin.basin,[(i,a,e) for i,a,e in zip(ids,areas,expected) if not np.isclose(a,e,rtol=1e-6,atol=1e-8)])
            for ident,g,n,c,e in zip(ids,geometries,totals,counts,expected):
                rows.append(dict(region_id=ident,population_reported=n if c>0 else np.nan,valid_cell_equivalents=c,polygon_cell_equivalents=e,valid_cell_fraction=c/e if e>=1e-8 else np.nan))
            pd.DataFrame(audit).to_csv(DEST/"rbfst_population_cell_partition_audit.csv",index=False)
    result=pd.DataFrame(rows)
    geo=pd.concat([basins[["region_id","geometry"]],parts[["region_id","geometry"]]])
    result["polygon_area_km2"]=result.region_id.map(geo.to_crs(6933).set_index("region_id").geometry.area/1e6)
    assert np.all(result.valid_cell_equivalents<=1.001*result.polygon_cell_equivalents+1e-8)
    return result[result.region_id.isin(basins.region_id)].rename(columns={"region_id":"basin"}),result[result.region_id.isin(parts.region_id)].rename(columns={"region_id":"intersection_id"})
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
        b,p=extract_partition(path,basins,parts)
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
