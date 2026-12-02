"""National MapSPAM production totals on the basin overlay boundary convention."""
import hashlib
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import requests
from exactextract import exact_extract
from exactextract.raster import NumPyRasterSource
from shapely import make_valid
from shapely.ops import unary_union
from basin_country_overlay import URL, poly
from food_production import BASE

OUT = Path("results/national_mapspam")
CROPS = {"wheat": "whea", "maize": "maiz", "rice": "rice"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    response = requests.get(URL, timeout=120)
    response.raise_for_status()
    p = OUT / "countries.geojson"
    p.write_bytes(response.content)
    g = gpd.read_file(p).to_crs(4326).sort_values("ADM0_A3").reset_index(drop=True)
    g.geometry = g.geometry.map(lambda x: poly(make_valid(x)))
    if not g.ADM0_A3.is_unique:
        raise ValueError("Duplicate national geometry keys")
    # Match the basin overlay's lexicographic precedence for overlapping claims.
    sindex = g.sindex
    original = list(g.geometry)
    resolved = []
    for i, geom in enumerate(original):
        earlier = [original[j] for j in sindex.query(geom, predicate="intersects") if j < i]
        if earlier:
            geom = poly(make_valid(geom.difference(unary_union(earlier))))
        resolved.append(geom)
    g.geometry = resolved
    g = g.loc[~g.geometry.is_empty].copy()
    if not g.is_valid.all():
        raise ValueError("Invalid national partition")
    union = unary_union(list(g.geometry))
    source = BASE + "spam2020-production-all.tif"
    rows, audits = [], []
    with rasterio.open(source) as src:
        if src.crs.to_epsg() != 4326:
            raise ValueError("Unexpected raster CRS")
        manifest = dict(boundary_url=URL, boundary_sha256=hashlib.sha256(response.content).hexdigest(),
                        raster_url=source, raster_shape=src.shape, transform=list(src.transform),
                        nodata=src.nodata, raster_tags=src.tags(), boundary_precedence="ADM0_A3 ascending",
                        estimand="sum of valid modeled allocations weighted by geographic cell overlap")
        for crop, code in CROPS.items():
            band = list(src.descriptions).index(code) + 1
            a = np.asarray(src.read(band, masked=True).astype("float64").filled(np.nan))
            a[(~np.isfinite(a)) | (a < -1e30)] = np.nan
            if np.any(a[np.isfinite(a)] < 0):
                raise ValueError("Negative production")
            rs = NumPyRasterSource(a, *src.bounds, srs_wkt=src.crs.to_wkt(), nodata=np.nan)
            z = exact_extract(rs, g, ["sum", "count"], include_cols=["ADM0_A3", "ISO_A3", "ADMIN"], output="pandas")
            z = z.rename(columns={"ADM0_A3":"admin_code","ISO_A3":"iso3","ADMIN":"country",
                                  "sum":"national_mapspam_t","count":"valid_cell_equivalents"})
            z["crop"] = crop
            # No reported quantity contributes zero to accounting, not observed absence.
            z["national_mapspam_t"] = z.national_mapspam_t.fillna(0)
            rows.append(z)
            u = gpd.GeoDataFrame(geometry=[union], crs=4326)
            union_t = float(exact_extract(rs, u, ["sum"], output="pandas")["sum"].iloc[0])
            total = float(np.nansum(a))
            assigned = float(z.national_mapspam_t.sum())
            if not np.isclose(assigned, union_t, rtol=1e-6, atol=.1):
                raise ValueError(f"National partition production closure failed: {crop}")
            if assigned > total + max(.1, total*1e-6):
                raise ValueError(f"Assigned production exceeds global total: {crop}")
            audits.append(dict(crop=crop,global_t=total,assigned_t=assigned,union_t=union_t,
                               residual_t=total-assigned,closure_difference_t=assigned-union_t))
            print(audits[-1], flush=True)
    d = pd.concat(rows, ignore_index=True)
    if d.duplicated(["admin_code","crop"]).any():
        raise ValueError("Duplicate country-crop total")
    d.to_csv(OUT/"national_mapspam_production.csv",index=False)
    pd.DataFrame(audits).to_csv(OUT/"national_closure.csv",index=False)
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2))
    p.unlink()


if __name__ == "__main__":
    main()
