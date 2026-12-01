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
from basin_country_overlay import area

def main():
    b=gpd.read_file(OUT/"mekong.geojson")
    g=gpd.read_file(DEST/"intersections.geojson").query("basin == 'mekong'").reset_index(drop=True)
    basin=b.geometry.iloc[0]
    union=shapely.union_all(g.geometry.values)
    topology=dict(basin_valid=bool(basin.is_valid),parts_valid=bool(g.is_valid.all()),missing_km2=area(basin.difference(union)),outside_km2=area(union.difference(basin)),overlap_km2=sum(map(area,g.geometry))-area(union))
    print("Topology",topology,flush=True)
    with rasterio.open(BASE+"spam2020-harvested_area-all.tif") as src:
        band=[i+1 for i,d in enumerate(src.descriptions) if d and ("maiz" in d.lower())]
        assert len(band)==1
        w=from_bounds(*basin.bounds,transform=src.transform).round_offsets().round_lengths()
        w=Window(w.col_off-2,w.row_off-2,w.width+4,w.height+4).intersection(Window(0,0,src.width,src.height))
        a=src.read(band[0],window=w,masked=True).astype("float64").filled(np.nan)
        a[(~np.isfinite(a))|(a < -1e30)]=np.nan
        assert np.all(a[np.isfinite(a)]>=0)
        tr=src.window_transform(w)
        assert tr.b==0 and tr.d==0
        rr,cc=np.where(np.isfinite(a)&(a>0))
        x=tr.c+cc*tr.a;y=tr.f+rr*tr.e
        cells=shapely.box(x,y+tr.e,x+tr.a,y)
        cellarea=abs(tr.a*tr.e)
        f=shapely.area(shapely.intersection(cells,basin))/cellarea
        parts=np.zeros(len(rr))
        for geom in g.geometry:
            parts+=shapely.area(shapely.intersection(cells,geom))/cellarea
        rs=NumPyRasterSource(a,*bounds(w,src.transform),srs_wkt=src.crs.to_wkt(),nodata=np.nan)
        def extract(frame):
            return float(exact_extract(rs,frame,["sum"],output="pandas")["sum"].sum())
        vals=a[rr,cc]
        d=pd.DataFrame(dict(row=rr+int(w.row_off),col=cc+int(w.col_off),longitude=x+tr.a/2,latitude=y+tr.e/2,maize_ha=vals,basin_fraction=f,parts_fraction=parts,delta_ha=vals*(parts-f)))
        d=d.loc[(f>0)|(parts>0)].copy()
        d["abs_delta_ha"]=d.delta_ha.abs()
        d.sort_values("abs_delta_ha",ascending=False).to_csv(DEST/"mekong_maize_cell_audit.csv",index=False)
        result=dict(topology=topology,independent_basin_ha=float(np.dot(vals,f)),independent_parts_ha=float(np.dot(vals,parts)),exactextract_basin_ha=extract(b),exactextract_parts_ha=extract(g),exactextract_union_ha=extract(gpd.GeoDataFrame(geometry=[union],crs=4326)),positive_cells=len(d))
        print(json.dumps(result,indent=2),flush=True)
        print(d.nlargest(20,"abs_delta_ha").to_string(index=False),flush=True)
        (DEST/"mekong_maize_audit.json").write_text(json.dumps(result,indent=2))
if __name__=="__main__":main()
