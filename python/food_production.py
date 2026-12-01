"""MapSPAM 2020 v2r2 production and harvested-area pilot."""
import json
from pathlib import Path
import geopandas as gpd
import pandas as pd
import numpy as np
import rasterio
from exactextract import exact_extract
from audit_basin_geometries import IDS, OUT
BASE="https://digital-atlas.s3.amazonaws.com/cdh/data/mapspam2020-v2r2/cog/"
DEST=Path("results/food_typology")
CROPS={"wheat":"whea","maize":"maiz","rice":"rice","soybean":"soyb"}
def main():
    DEST.mkdir(parents=True,exist_ok=True)
    basins=gpd.GeoDataFrame(pd.concat([gpd.read_file(OUT/(k+".geojson")) for k in IDS if k!="yenisei"],ignore_index=True),crs=4326)
    rows=[]
    manifest=[]
    for variable,technology in [("production","all"),("harvested_area","all"),("production","irrigated")]:
        url=BASE+f"spam2020-{variable}-{technology}.tif"
        with rasterio.open(url) as src:
            print(url,src.descriptions,src.tags(),flush=True)
            assert src.crs.to_epsg()==4326
            manifest.append(dict(url=url,descriptions=src.descriptions,shape=src.shape,transform=list(src.transform),nodata=src.nodata))
            for crop,code in CROPS.items():
                matches=[i+1 for i,d in enumerate(src.descriptions) if d and (code in d.lower() or crop in d.lower())]
                if len(matches)!=1: raise ValueError(f"Unresolved band {crop}: {src.descriptions}")
                # Read bounded windows per basin, using the original grid; coverage-weighted sum.
                from exactextract.raster import NumPyRasterSource
                from rasterio.windows import from_bounds
                for _,b in basins.iterrows():
                    w=from_bounds(*b.geometry.bounds,transform=src.transform).round_offsets().round_lengths()
                    # Expand by two cells to guarantee edge inclusion.
                    w=rasterio.windows.Window(w.col_off-2,w.row_off-2,w.width+4,w.height+4).intersection(rasterio.windows.Window(0,0,src.width,src.height))
                    a=src.read(matches[0],window=w,masked=True).astype("float64")
                    a=np.asarray(a.filled(np.nan),dtype=np.float64)
                    a[(~np.isfinite(a)) | (a < -1e30)]=np.nan
                    assert np.all(a[np.isfinite(a)]>=0)
                    assert np.all(a[np.isfinite(a)]>=0)
                    bounds=rasterio.windows.bounds(w,src.transform)
                    rs=NumPyRasterSource(a,*bounds,srs_wkt=src.crs.to_wkt(),nodata=np.nan)
                    g=gpd.GeoDataFrame({"basin":[b.basin]},geometry=[b.geometry],crs=4326)
                    z=exact_extract(rs,g,["sum","count"],output="pandas")
                    rows.append(dict(basin=b.basin,crop=crop,variable=variable,technology=technology,value=float(z["sum"].iloc[0]),valid_cell_equivalents=float(z["count"].iloc[0])))
    d=pd.DataFrame(rows)
    assert len(d)==144 and np.isfinite(d.value).all() and (d.value>=0).all()
    d.to_csv(DEST/"production.csv",index=False)
    (DEST/"manifest.json").write_text(json.dumps(manifest,indent=2))
    print(d.to_string(index=False))
if __name__=="__main__": main()
