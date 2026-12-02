"""Pilot overlay: Natural Earth de facto boundaries; preserve unmapped residuals."""
import hashlib,json
from pathlib import Path
import geopandas as gpd
import pandas as pd
import numpy as np
import requests,rasterio
from shapely import make_valid
from shapely.ops import unary_union
from food_production import BASE,DEST,crop_bands
from audit_basin_geometries import IDS,OUT
URL="https://raw.githubusercontent.com/nvkelso/natural-earth-vector/v5.1.1/geojson/ne_10m_admin_0_countries.geojson"
def poly(g):
    if g.geom_type in ("Polygon","MultiPolygon"): return g
    return unary_union([poly(x) for x in getattr(g,"geoms",[])])
def area(g):
    return float(gpd.GeoSeries([g],crs=4326).to_crs(6933).area.iloc[0])/1e6
def main():
    DEST.mkdir(parents=True,exist_ok=True)
    r=requests.get(URL,timeout=120);r.raise_for_status()
    p=DEST/"countries.geojson";p.write_bytes(r.content)
    countries=gpd.read_file(p).to_crs(4326)
    countries.geometry=countries.geometry.map(lambda g:poly(make_valid(g)))
    rows=[];audit=[]
    for k in IDS:
        if k=="yenisei":continue
        b=gpd.read_file(OUT/(k+".geojson")).geometry.iloc[0]
        parts=[]
        remaining=b
        for _,c in countries.loc[countries.intersects(b)].sort_values("ADM0_A3").iterrows():
            g=poly(make_valid(remaining.intersection(c.geometry)))
            if g.is_empty or area(g)<=0:continue
            parts.append(g)
            remaining=poly(make_valid(remaining.difference(g)))
            rows.append(dict(basin=k,intersection_id=k+"__"+c.ADM0_A3,admin_code=c.ADM0_A3,iso3=c.ISO_A3,country=c.ADMIN,area_km2=area(g),geometry=g))
        u=unary_union(parts)
        overlap=max(0,sum(map(area,parts))-area(u))
        residual=remaining
        if not residual.is_empty and area(residual)>0:
            rows.append(dict(basin=k,intersection_id=k+"__UNASSIGNED",admin_code="UNASSIGNED",iso3=None,country="Unassigned boundary residual",area_km2=area(residual),geometry=residual))
        audit.append(dict(basin=k,basin_area_km2=area(b),assigned_area_km2=area(u),residual_area_km2=area(residual),overlap_km2=overlap))
        assert overlap/area(b)<0.001,(k,overlap)
        assert abs(area(u)+area(residual)-area(b))/area(b)<0.001
    g=gpd.GeoDataFrame(rows,crs=4326)
    assert g.intersection_id.is_unique
    # Repair polygonal output before raster operations; reject remaining invalidity.
    g.geometry=g.geometry.map(lambda geom:poly(make_valid(geom)))
    assert g.is_valid.all() and not g.is_empty.any(), "Invalid or empty country partition"
    g.to_file(DEST/"intersections.geojson",driver="GeoJSON")
    # Use the serialized geometry representation verified in both targeted audits.
    g=gpd.read_file(DEST/"intersections.geojson")
    g.geometry=g.geometry.map(lambda geom:poly(make_valid(geom)))
    assert g.is_valid.all() and not g.is_empty.any()
    g["area_km2"]=g.geometry.map(area)
    g.drop(columns="geometry").to_csv(DEST/"intersections.csv",index=False)
    pd.DataFrame(audit).to_csv(DEST/"intersection_audit.csv",index=False)
    (DEST/"boundary_manifest.json").write_text(json.dumps(dict(url=URL,sha256=hashlib.sha256(r.content).hexdigest(),convention="Natural Earth de facto; overlapping claims assigned in deterministic ADM0_A3 order for pilot only; ISO crosswalk unresolved where ISO_A3=-99"),indent=2))
    p.unlink()
    print(g.drop(columns="geometry").to_string(index=False),flush=True)
    records=[]
    weight_cache={}
    geometry_audit=[]
    expected=None
    from rasterio.windows import from_bounds,Window,bounds
    for v,t in [("production","all"),("harvested_area","all"),("production","irrigated")]:
        with rasterio.open(BASE+f"spam2020-{v}-{t}.tif") as src:
            bands=crop_bands(src)
            if expected is None:expected=set(bands)
            assert set(bands)==expected
            for crop,band in bands.items():
                for k,group in g.groupby("basin"):
                    basin=gpd.read_file(OUT/(k+".geojson")).geometry.iloc[0]
                    w=from_bounds(*basin.bounds,transform=src.transform).round_offsets().round_lengths()
                    w=Window(w.col_off-2,w.row_off-2,w.width+4,w.height+4).intersection(Window(0,0,src.width,src.height))
                    a=src.read(band,window=w,masked=True).astype("float64")
                    a=np.asarray(a.filled(np.nan),dtype=np.float64)
                    a[(~np.isfinite(a)) | (a < -1e30)]=np.nan
                    assert np.all(a[np.isfinite(a)]>=0)
                    # Independent geometric fractions on the original raster grid.
                    # Use a common set of cells for all country parts and verify
                    # partition closure before multiplying by crop quantities.
                    import shapely
                    tr=src.window_transform(w)
                    assert tr.b==0 and tr.d==0 and tr.a>0 and tr.e<0
                    # Geometry must be independent of crop-specific missing-data masks.
                    rr,cc=np.indices(a.shape).reshape(2,-1)
                    x=tr.c+cc*tr.a
                    y=tr.f+rr*tr.e
                    cells=shapely.box(x,y+tr.e,x+tr.a,y)
                    cellarea=abs(tr.a*tr.e)
                    def fractions(geom):
                        # Direct intersections, as in the successful independent audits.
                        f=shapely.area(shapely.intersection(cells,geom,grid_size=0))/cellarea
                        assert np.all((f>=-1e-9)&(f<=1+1e-9))
                        return np.clip(f,0,1)
                    key=(k,tuple(tr),a.shape)
                    if key not in weight_cache:
                        fb=fractions(basin)
                        detail={item.intersection_id:fractions(item.geometry) for _,item in group.iterrows()}
                        fp=np.sum(list(detail.values()),axis=0)
                        bad=np.flatnonzero(np.abs(fp-fb)>1e-8)
                        # Repeat exceptional vectorized intersections individually.
                        for i in bad:
                            fb[i]=shapely.intersection(cells[i],basin,grid_size=0).area/cellarea
                            for _,item in group.iterrows():
                                detail[item.intersection_id][i]=shapely.intersection(cells[i],item.geometry,grid_size=0).area/cellarea
                        fp=np.sum(list(detail.values()),axis=0)
                        # Only use a tiny fixed precision when independently
                        # computed fractions close and basin support is unchanged.
                        snapped=0
                        for i in np.flatnonzero(np.abs(fp-fb)>1e-8):
                            trial=shapely.intersection(cells[i],basin,grid_size=1e-10).area/cellarea
                            trial_parts={item.intersection_id:shapely.intersection(cells[i],item.geometry,grid_size=1e-10).area/cellarea for _,item in group.iterrows()}
                            if abs(sum(trial_parts.values())-trial)<=1e-8 and abs(trial-fb[i])<=1e-8:
                                fb[i]=trial
                                for ident,f in trial_parts.items():detail[ident][i]=f
                                snapped+=1
                        fp=np.sum(list(detail.values()),axis=0)
                        geometry_audit.append(dict(basin=k,grid=list(tr),cells=len(cells),scalar_retries=len(bad),snapped=snapped,max_error=float(np.max(np.abs(fp-fb),initial=0))))
                        (DEST/"cell_geometry_audit.json").write_text(json.dumps(geometry_audit,indent=2))
                        weight_cache[key]=(fb,fp,detail)
                    fb,fp,detail=weight_cache[key]
                    valid=np.isfinite(a[rr,cc])
                    for ident,f in detail.items():
                        records.append(dict(basin=k,intersection_id=ident,crop=crop,variable=v,technology=t,value=float(np.dot(a[rr[valid],cc[valid]],f[valid])),valid_cell_equivalents=float(f[valid].sum())))
                    err=np.abs(fp-fb)
                    if np.any(err>1e-8):
                        bad=err>1e-8
                        pd.DataFrame(dict(row=rr[bad]+int(w.row_off),col=cc[bad]+int(w.col_off),value=a[rr[bad],cc[bad]],basin_fraction=fb[bad],parts_fraction=fp[bad],**{ident:f[bad] for ident,f in detail.items()})).to_csv(DEST/f"closure_failure_{k}_{crop}_{v}_{t}.csv",index=False)
                    assert np.allclose(fp,fb,rtol=0,atol=1e-8),(k,crop,v,t,float(np.max(err,initial=0)))
                    print("Cell closure passed",k,crop,v,t,float(np.max(err,initial=0)),flush=True)
    d=pd.DataFrame(records)
    d.to_csv(DEST/"intersection_crops.csv",index=False)
    prior=pd.read_csv(DEST/"production.csv")
    sums=d.groupby(["basin","crop","variable","technology"],as_index=False).value.sum(min_count=1)
    check=prior.merge(sums,on=["basin","crop","variable","technology"],suffixes=("_basin","_parts"))
    assert len(check)==(len(IDS)-1)*len(expected)*3
    assert len(prior)==len(check) and not prior.duplicated(['basin','crop','variable','technology']).any()
    check["difference"]=check.value_parts-check.value_basin
    check.to_csv(DEST/"crop_closure.csv",index=False)
    check["relative_difference"]=check.difference/check.value_basin.replace(0,np.nan)
    bad=~np.isclose(check.value_parts,check.value_basin,rtol=.001,atol=.01)
    print("Crop closure failures:",check.loc[bad].to_string(index=False),flush=True)
    check.to_csv(DEST/"crop_closure.csv",index=False)
    assert not bad.any(), "Crop allocation does not conserve basin totals"
if __name__=="__main__":main()
