"""Period climatologies, differences and observational comparison."""
import argparse
import xarray as xr
def climatology(grid,start,end,months):
    selected=grid.where((grid.time.dt.year>=start)&(grid.time.dt.year<=end)&grid.time.dt.month.isin(months),drop=True)
    if not selected.sizes['time']:
        raise ValueError('Empty period')
    return selected.mean('time',skipna=True)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input')
    p.add_argument('--period1',nargs=2,type=int,required=True)
    p.add_argument('--period2',nargs=2,type=int,required=True)
    p.add_argument('--months',nargs='+',type=int,default=list(range(1,13)))
    p.add_argument('--output',required=True)
    a=p.parse_args()
    with xr.open_dataset(a.input) as ds:
        first=climatology(ds.clim_grid,*a.period1,a.months)
        second=climatology(ds.clim_grid,*a.period2,a.months)
        xr.Dataset({'period1':first,'period2':second,'difference':second-first}).to_netcdf(a.output)
if __name__=='__main__':
    main()
