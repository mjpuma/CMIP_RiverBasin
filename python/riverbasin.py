"""Coordinate-aware monthly climate extraction on rectilinear grids."""
import argparse
from contextlib import ExitStack
import numpy as np
import xarray as xr

def normalize(a):
    aliases = {k:v for k,v in {'latitude':'lat','longitude':'lon'}.items() if k in a.dims and v not in a.dims}
    a = a.rename(aliases)
    for k in ('time','lat','lon'):
        if k not in a.dims or a[k].ndim != 1:
            raise ValueError(f'Expected one-dimensional {k} coordinate')
    extra = [k for k in a.dims if k not in ('time','lat','lon')]
    for k in extra:
        if a.sizes[k] != 1:
            raise ValueError(f'Select {k} before extraction')
        a = a.isel({k:0}, drop=True)
    a = a.assign_coords(lon=(a.lon + 180) % 360 - 180).sortby('lon').sortby('lat')
    if not a.get_index('lon').is_unique or not a.get_index('lat').is_unique:
        raise ValueError('Duplicate spatial coordinates')
    return a.transpose('time','lat','lon')

def monthly(a, conversion):
    a = a.sortby('time')
    keys = np.asarray(a.time.dt.year)*12 + np.asarray(a.time.dt.month)
    if len(keys)==0 or np.any(np.diff(keys)!=1):
        raise ValueError('Monthly records must be contiguous and unique')
    attrs = dict(a.attrs)
    if conversion == 'daily-to-monthly':
        a = a * a.time.dt.days_in_month
        attrs['units'] = 'mm/month'
    elif conversion == 'flux-to-monthly':
        a = a * a.time.dt.days_in_month * 86400
        attrs['units'] = 'mm/month'
    elif conversion == 'kelvin-to-celsius':
        a = a - 273.15
        attrs['units'] = 'degC'
    return a.assign_attrs(attrs)

def spatial_mask(a, bbox=None, shapefile=None, feature_index=None):
    mask = xr.ones_like(a.isel(time=0,drop=True),dtype=bool)
    if bbox is not None:
        west,east,south,north = bbox
        if south > north or not (-180 <= west <= 180 and -180 <= east <= 180):
            raise ValueError('Invalid bounding box')
        lonmask = ((a.lon>=west)&(a.lon<=east)) if west<=east else ((a.lon>=west)|(a.lon<=east))
        mask = mask & lonmask & (a.lat>=south) & (a.lat<=north)
    if shapefile:
        import geopandas as gpd
        import shapely
        g = gpd.read_file(shapefile)
        if g.crs is None:
            raise ValueError('Shapefile must have a defined CRS')
        g = g.to_crs(4326)
        geom = g.geometry.iloc[feature_index] if feature_index is not None else g.geometry.union_all()
        x,y = np.meshgrid(a.lon.values,a.lat.values)
        mask = mask & xr.DataArray(shapely.intersects_xy(geom,x,y),dims=('lat','lon'),coords={'lat':a.lat,'lon':a.lon})
    if not bool(mask.any()):
        raise ValueError('No grid centers in selected region')
    return mask

def summarize(a, mask):
    grid = a.where(mask)
    weights = np.cos(np.deg2rad(a.lat)).clip(min=0)
    mean = grid.weighted(weights).mean(('lat','lon'),skipna=True)
    return xr.Dataset({'clim_grid':grid,'clim_var_ave':mean,'basin_mask':mask.astype('int8')})

def main(default_var=None, default_conversion='none', require_region=False, historical_future=False):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('inputs',nargs='+',help='NetCDF files or OPeNDAP URLs in one model/ensemble')
    p.add_argument('--variable',default=default_var,required=default_var is None)
    p.add_argument('--output',required=True)
    p.add_argument('--bbox',nargs=4,type=float,metavar=('WEST','EAST','SOUTH','NORTH'))
    p.add_argument('--shapefile')
    p.add_argument('--weighting',choices=['center','fractional'],default='center')
    p.add_argument('--feature-index',type=int,help='Zero-based polygon row; default union')
    p.add_argument('--start-year',type=int)
    p.add_argument('--end-year',type=int)
    p.add_argument('--conversion',choices=['none','daily-to-monthly','flux-to-monthly','kelvin-to-celsius'],default=default_conversion)
    args=p.parse_args()
    if require_region and not (args.bbox or args.shapefile):
        p.error('Supply --bbox or --shapefile')
    if historical_future and len(args.inputs)<2:
        p.error('Supply historical and future input files')
    if args.feature_index is not None and not args.shapefile:
        p.error('--feature-index requires --shapefile')
    if args.weighting == 'fractional' and not args.shapefile:
        p.error('Fractional weighting requires --shapefile')
    if args.weighting == 'fractional' and args.bbox:
        p.error('Fractional weighting currently accepts a polygon only')
    with ExitStack() as stack:
        sources=[stack.enter_context(xr.open_dataset(f,decode_times=True)) for f in args.inputs]
        arrays=[normalize(source[args.variable]) for source in sources]
        a=xr.concat(arrays,dim='time',join='exact') if len(arrays)>1 else arrays[0]
        a=monthly(a,args.conversion)
        if args.start_year is not None:
            a=a.where(a.time.dt.year>=args.start_year,drop=True)
        if args.end_year is not None:
            a=a.where(a.time.dt.year<=args.end_year,drop=True)
        if not a.sizes['time']:
            raise ValueError('No selected time records')
        if args.weighting == 'fractional':
            from basin_weights import weights_from_dataset, basin_mean
            import geopandas as gpd
            features=gpd.read_file(args.shapefile)
            if features.crs is None:
                raise ValueError('Polygon CRS required')
            features=features.to_crs(4326)
            geom=features.geometry.iloc[args.feature_index] if args.feature_index is not None else features.geometry.union_all()
            weights=weights_from_dataset(sources[0],args.variable,a,geom)
            for source in sources[1:]:
                other=weights_from_dataset(source,args.variable,a,geom)
                xr.testing.assert_allclose(weights,other)
            a=a.sel(lat=weights.lat,lon=weights.lon)
            grid=a.where(weights.basin_fraction>0)
            w=weights.cell_area*weights.basin_fraction
            coverage=w.where(grid.notnull()).sum(('lat','lon'))/w.sum()
            ds=weights.assign(clim_grid=grid,clim_var_ave=basin_mean(grid,weights),valid_area_fraction=coverage,basin_mask=(weights.basin_fraction>0).astype('int8'))
        else:
            ds=summarize(a,spatial_mask(a,args.bbox,args.shapefile,args.feature_index))
        ds.attrs['weighting']=args.weighting
        ds.attrs['source_files']='; '.join(args.inputs)
        ds.attrs['source_variable']=args.variable
        from pathlib import Path
        Path(args.output).parent.mkdir(parents=True,exist_ok=True)
        ds.to_netcdf(args.output)

if __name__ == '__main__':
    main()
