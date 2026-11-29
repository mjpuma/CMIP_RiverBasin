import numpy as np
import xarray as xr
from shapely.geometry import box
from basin_weights import fractional_weights, basin_mean

def test_fractional_overlap():
    w=fractional_weights([[0,1]],[[0,1],[1,2]],box(0,0,1.5,1),[.5],[.5,1.5])
    np.testing.assert_allclose(w.basin_fraction,[[1,.5]],rtol=1e-8)
    a=xr.DataArray([[2.,8.]],dims=('lat','lon'),coords=w.coords)
    np.testing.assert_allclose(basin_mean(a,w),4.)
    np.testing.assert_allclose(basin_mean(a.where(a<8),w),2.)
