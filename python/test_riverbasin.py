import numpy as np
import xarray as xr
from riverbasin import normalize, monthly, spatial_mask, summarize

def fixture():
    return xr.DataArray([[[1.,3.],[5.,np.nan]],[[2.,4.],[6.,8.]]],dims=('time','lat','lon'),coords={'time':np.array(['2000-01-01','2000-02-01'],dtype='datetime64[ns]'),'lat':[0.,60.],'lon':[0.,270.]})
def test_coordinates_and_weights():
    a=normalize(fixture())
    assert list(a.lon.values)==[-90,0]
    s=summarize(a,spatial_mask(a))
    np.testing.assert_allclose(s.clim_var_ave.values,[2.6,13/3])
def test_leap_month():
    a=monthly(normalize(fixture()),'daily-to-monthly')
    assert a.isel(time=1,lat=0,lon=0).item()==116
def test_bbox():
    a=normalize(fixture())
    s=summarize(a,spatial_mask(a,[-1,1,-1,1]))
    np.testing.assert_allclose(s.clim_var_ave,[1,2])
