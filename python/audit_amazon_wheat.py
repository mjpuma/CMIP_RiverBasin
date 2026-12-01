"""Diagnose closure independently of exactextract, using identical raster support."""
import json
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import shapely
from rasterio.windows import from_bounds,Window,bounds
from exactextract import exact_extract
from exactextract.raster import NumPyRasterSource
from food_production import BASE,DEST
from audit_basin_geometries import OUT
from basin_country_overlay import area,poly

def main():
    b=gpd.read_file(OUT/"amazon.geojson")
    g=gpd.read_file(DEST/"intersections.geojson").query("basin == 'amazon'").reset_index(drop=True)
    basin=b.geometry.iloc[0]
    g.geometry=g.geometry.map(lambda z:poly(shapely.make_valid(z)))
    assert g.is_valid.all()
    union=shapely.union_all(g.geometry.values)
    topology=dict(basin_valid=bool(basin.is_valid),parts_valid=bool(g.is_valid.all()),missing_km2=area(basin.difference(union)),outside_km2=area(union.difference(basin)),overlap_km2=sum(map(area,g.geometry))-area(union))
    print("Topology",topology,flush=True)
    with rasterio.open(BASE+"spam2020-production-all.tif") as src:
        band=[i+1 for i,d in enumerate(src.descriptions) if d and ("whea" in d.lower())]
        assert len(band)==1
        w=from_bounds(*basin.bounds,transform=src.transform).round_offsets().round_lengths()
        w=Window(w.col_off-2,w.row_off-2,w.width+4,w.height+4).intersection(Window(0,0,src.width,src.height))
        a=src.read(band[0],window=w,masked=True).astype("float64").filled(np.nan)
        a[(~np.isfinite(a))|(a < -1e30)]=np.nan
        assert np.all(a[np.isfinite(a)]>=0)
        tr=src.window_transform(w)
        assert tr.b==0 and tr.d==0
        rr,cc=np.where(np.isfinite(a))
        x=tr.c+cc*tr.a;y=tr.f+rr*tr.e
        cells=shapely.box(x,y+tr.e,x+tr.a,y)
        cellarea=abs(tr.a*tr.e)
        f=shapely.area(shapely.intersection(cells,basin))/cellarea
        parts=np.zeros(len(rr))
        part_fractions={}
        for ident,geom in zip(g.intersection_id,g.geometry):
            pf=shapely.area(shapely.intersection(cells,geom))/cellarea
            part_fractions[ident]=pf
            parts+=pf
        # Reproduce the failing cells from the exact failed run and compare
        # unsnapped and fixed-precision intersections on the same grid.
        failure=pd.read_csv(DEST/"closure_failure_amazon_wheat_production_all.csv")
        ix=pd.MultiIndex.from_arrays([rr+int(w.row_off),cc+int(w.col_off)])
        target=ix.isin(pd.MultiIndex.from_frame(failure[["row","col"]]))
        assert target.sum()==len(failure)
        print("Original failing cells",failure.to_string(index=False),flush=True)
        for precision in [0,1e-10,1e-9,1e-8]:
            def frac(geom):
                return shapely.area(shapely.intersection(cells[target],geom,grid_size=precision))/cellarea
            base=frac(basin)
            detail={ident:frac(geom) for ident,geom in zip(g.intersection_id,g.geometry)}
            summed=np.sum(list(detail.values()),axis=0)
            print("Precision",precision,"max error",float(np.max(np.abs(summed-base))),flush=True)
            print(pd.DataFrame(dict(row=rr[target]+int(w.row_off),col=cc[target]+int(w.col_off),basin=base,parts=summed,**detail)).to_string(index=False),flush=True)
        rs=NumPyRasterSource(a,*bounds(w,src.transform),srs_wkt=src.crs.to_wkt(),nodata=np.nan)
        def extract(frame):
            return float(exact_extract(rs,frame,["sum"],output="pandas")["sum"].sum())
        vals=a[rr,cc]
        d=pd.DataFrame(dict(row=rr+int(w.row_off),col=cc+int(w.col_off),longitude=x+tr.a/2,latitude=y+tr.e/2,wheat_t=vals,basin_fraction=f,parts_fraction=parts,delta_t=vals*(parts-f)))
        for ident,pf in part_fractions.items():
            d[ident]=pf
        d["fraction_error"]=parts-f
        d=d.loc[(f>0)|(parts>0)].copy()
        d["abs_delta_t"]=d.delta_t.abs()
        d.sort_values("abs_delta_t",ascending=False).to_csv(DEST/"amazon_wheat_cell_audit.csv",index=False)
        result=dict(topology=topology,independent_basin_t=float(np.dot(vals,f)),independent_parts_t=float(np.dot(vals,parts)),exactextract_basin_t=extract(b),exactextract_parts_t=extract(g),exactextract_union_t=extract(gpd.GeoDataFrame(geometry=[union],crs=4326)),intersecting_valid_cells=len(d))
        print(json.dumps(result,indent=2),flush=True)
        print(d.loc[d.fraction_error.abs()>1e-8].to_string(index=False),flush=True)
        print(d.nlargest(20,"abs_delta_t").to_string(index=False),flush=True)
        (DEST/"amazon_wheat_audit.json").write_text(json.dumps(result,indent=2))
if __name__=="__main__":main()
