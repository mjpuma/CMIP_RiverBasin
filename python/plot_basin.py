"""Plot a monthly grid or time mean from extraction output."""
import argparse
import xarray as xr
import matplotlib.pyplot as plt

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input')
    p.add_argument('--output',required=True)
    p.add_argument('--time-index',type=int)
    a=p.parse_args()
    with xr.open_dataset(a.input) as ds:
        grid=ds.clim_grid
        grid=grid.mean('time') if a.time_index is None else grid.isel(time=a.time_index)
        grid.plot(x='lon',y='lat')
        plt.savefig(a.output,bbox_inches='tight')
        plt.close()
if __name__=='__main__':
    main()
