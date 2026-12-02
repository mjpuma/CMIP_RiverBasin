"""Source-semantics audit. No imputation or change to validated extraction."""
import json
import numpy as np
import pandas as pd
import rasterio
import geopandas as gpd
from rasterio.windows import from_bounds
from shapely import box
import shapely
from food_production import BASE,DEST
from audit_basin_geometries import IDS,OUT

def main():
    DEST.mkdir(parents=True,exist_ok=True)
    fields=["physical_area-all","harvested_area-all","production-all","yield-all","production-irrigated"]
    sources=[rasterio.open(BASE+"spam2020-"+f+".tif") for f in fields]
    ref=sources[0]
    metadata=[dict(name=name,url=s.name,crs=str(s.crs),transform=list(s.transform),shape=list(s.shape),bands=list(s.descriptions),nodata=s.nodata) for name,s in zip(fields,sources)]
    (DEST/"source_metadata.json").write_text(json.dumps(metadata,indent=2))
    print(json.dumps(metadata,indent=2),flush=True)
    # Match by crop identity, never by positional band number.
    for name,s in zip(fields,sources):
        assert len(set(s.descriptions))==s.count and set(s.descriptions)==set(ref.descriptions),(name,"crop identity mismatch")
        assert s.crs==ref.crs and s.shape==ref.shape,(name,"CRS or dimensions mismatch")
        # Compare all four outer pixel corners. For affine grids this bounds
        # component-wise displacement at every corresponding interior pixel.
        corners=[(0,0),(ref.width,0),(0,ref.height),(ref.width,ref.height)]
        delta=max(abs(a-b) for ij in corners for a,b in zip(s.transform*ij,ref.transform*ij))
        assert ref.crs.to_epsg()==4326 and delta<=1e-6,(name,"grid displacement exceeds 1e-6 degrees",delta)
        print(name,"maximum grid corner coordinate difference (degrees)",delta,flush=True)
        # Same row/column identity; no reprojection, interpolation or resampling.
    rows=[]
    for k in IDS:
        if k=="yenisei":continue
        geom=gpd.read_file(OUT/(k+".geojson")).geometry.iloc[0]
        w=from_bounds(*geom.bounds,transform=ref.transform).round_offsets().round_lengths()
        w=rasterio.windows.Window(w.col_off-2,w.row_off-2,w.width+4,w.height+4).intersection(rasterio.windows.Window(0,0,ref.width,ref.height))
        tr=ref.window_transform(w)
        rr,cc=np.indices((int(w.height),int(w.width)))
        x=tr.c+cc.ravel()*tr.a;y=tr.f+rr.ravel()*tr.e
        cells=shapely.box(x,y+tr.e,x+tr.a,y)
        f=shapely.area(shapely.intersection(cells,geom,grid_size=0))/abs(tr.a*tr.e)
        inside=f>1e-12
        weights=f[inside]
        arrays={}
        for name,s in zip(fields,sources):
            a=s.read(indexes=[s.descriptions.index(c)+1 for c in ref.descriptions],window=w,masked=True).astype("float64").filled(np.nan).reshape(s.count,-1)[:,inside]
            a[(~np.isfinite(a))|(a < -1e30)]=np.nan
            assert np.all(a[np.isfinite(a)]>=0)
            arrays[name]=a
        pa=arrays["physical_area-all"];ha=arrays["harvested_area-all"];pr=arrays["production-all"];yi=arrays["yield-all"];irr=arrays["production-irrigated"]
        agricultural=np.any(pa>0,axis=0)|np.any(ha>0,axis=0)|np.any(pr>0,axis=0)
        any_support=np.any(np.isfinite(pa)|np.isfinite(ha)|np.isfinite(pr),axis=0)
        for j,c in enumerate(ref.descriptions):
            h=ha[j];p=pr[j];a=pa[j];y=yi[j];ir=irr[j]
            row=dict(basin=k,crop=c,basin_cell_equiv=float(weights.sum()),agricultural_cell_equiv=float(weights[agricultural].sum()),any_crop_support_cell_equiv=float(weights[any_support].sum()))
            for name,v in [("physical",a),("harvested",h),("production",p),("yield",y),("irrigated",ir)]:
                row[name+"_positive_cells"]=int((v>0).sum())
                row[name+"_zero_cells"]=int((v==0).sum())
                row[name+"_nodata_cells"]=int((~np.isfinite(v)).sum())
                row[name+"_nodata_on_agricultural_cells"]=int((~np.isfinite(v)&agricultural).sum())
            row.update(positive_production_without_area=int(((p>0)&(~np.isfinite(h)|(h<=0))).sum()),positive_area_without_production=int(((h>0)&~np.isfinite(p)).sum()),positive_irrigated_without_total=int(((ir>0)&(~np.isfinite(p)|(p<=0))).sum()),all_extensive_nodata=bool(not np.any(np.isfinite(a)|np.isfinite(h)|np.isfinite(p))))
            rows.append(row)
        print(k,"crop categories",len(ref.descriptions),"agricultural cells",int(agricultural.sum()),flush=True)
    d=pd.DataFrame(rows)
    assert len(d)==552
    d.to_csv(DEST/"mapspam_support_audit.csv",index=False)
    print(d.groupby("basin")[["all_extensive_nodata","positive_production_without_area","positive_area_without_production","positive_irrigated_without_total"]].sum().to_string(),flush=True)
    (DEST/"mapspam_support_manifest.json").write_text(json.dumps(dict(sources=[s.name for s in sources],nodata=[s.nodata for s in sources],bands=ref.descriptions,interpretation="Mask patterns are diagnostic evidence only; absent values are not automatically structural zeros."),indent=2))
    for s in sources:s.close()
if __name__=="__main__":main()
