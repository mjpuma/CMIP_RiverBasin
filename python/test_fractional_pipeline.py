import numpy as np
import xarray as xr
from shapely.geometry import box
from riverbasin import normalize
from basin_weights import weights_from_dataset, basin_mean

def test_cf_bounds_alignment():
    ds=xr.Dataset({'tas':(('time','lat','lon'),[[[8.,2.]]]),
                   'lat_bnds':(('lat','bnds'),[[0.,1.]]),
                   'lon_bnds':(('lon','bnds'),[[1.,2.],[0.,1.]])},
                  coords={'time':[0],'lat':[.5],'lon':[1.5,.5]})
    ds.lat.attrs['bounds']='lat_bnds'
    ds.lon.attrs['bounds']='lon_bnds'
    a=normalize(ds.tas)
    w=weights_from_dataset(ds,'tas',a,box(0,0,1.5,1))
    np.testing.assert_allclose(w.basin_fraction,[[1,.5]])
    np.testing.assert_allclose(basin_mean(a,w),[4.])
