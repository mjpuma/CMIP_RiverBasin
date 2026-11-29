"""Fractional basin overlap for rectilinear cells with explicit bounds.

Requires geographic polygons in EPSG:4326, without antimeridian crossings.
Areas are estimated in a global equal-area projection (EPSG:6933).
Polar cells outside its area of use are rejected.
"""
import numpy as np
import xarray as xr

def fractional_weights(lat_bounds, lon_bounds, geometry, lat, lon):
    from shapely.geometry import box
    from shapely.ops import transform
    from pyproj import Transformer
    lat_bounds=np.asarray(lat_bounds,float)
    lon_bounds=np.asarray(lon_bounds,float)
    if lat_bounds.shape != (len(lat),2) or lon_bounds.shape != (len(lon),2):
        raise ValueError('Expected (coordinate, 2) bounds')
    if not np.isfinite(lat_bounds).all() or not np.isfinite(lon_bounds).all():
        raise ValueError('Nonfinite bounds')
    if np.max(np.abs(lat_bounds))>86 or np.max(np.abs(lon_bounds))>180:
        raise ValueError('Bounds outside supported domain; normalize/split first')
    if geometry.is_empty or not geometry.is_valid:
        raise ValueError('Expected nonempty valid polygon')
    if geometry.bounds[2]-geometry.bounds[0]>180:
        raise ValueError('Split antimeridian or very wide polygons first')
    project=Transformer.from_crs(4326,6933,always_xy=True).transform
    area=np.zeros((len(lat),len(lon)))
    fraction=np.zeros_like(area)
    for i,(s,n) in enumerate(np.sort(lat_bounds,axis=1)):
        for j,(w,e) in enumerate(np.sort(lon_bounds,axis=1)):
            if n<=s or e<=w or e-w>180:
                raise ValueError('Invalid or wrapped cell bounds')
            cell=box(w,s,e,n)
            total=transform(project,cell).area
            overlap=geometry.intersection(cell)
            covered=transform(project,overlap).area if not overlap.is_empty else 0.
            area[i,j]=total
            fraction[i,j]=np.clip(covered/total,0,1)
    coords={'lat':lat,'lon':lon}
    ds=xr.Dataset({'cell_area':(('lat','lon'),area),'basin_fraction':(('lat','lon'),fraction)},coords=coords)
    ds['cell_area'].attrs['units']='m2'
    return ds

def basin_mean(data, weights):
    data,area,fraction=xr.align(data,weights.cell_area,weights.basin_fraction,join='exact')
    w=area*fraction
    if not bool((w>0).any()):
        raise ValueError('No basin overlap')
    return data.weighted(w).mean(('lat','lon'),skipna=True)
