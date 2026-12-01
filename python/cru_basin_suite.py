"""CRU TS v4.09, native-grid fractional aggregation, 1981–2005."""
import argparse,gzip,hashlib,json,shutil,tempfile
from pathlib import Path
import geopandas as gpd
import numpy as np
import pandas as pd
import requests
import xarray as xr
from basin_weights import weights_from_dataset
from riverbasin import normalize
from audit_basin_geometries import IDS

BASE='https://crudata.uea.ac.uk/cru/data/hrg/cru_ts_4.09/cruts.2503051245.v4.09'
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--variable',choices=['tmp','pre'],required=True)
    p.add_argument('--harmonized',action='store_true')
    args=p.parse_args()
    v=args.variable
    start,end=(1980,2004) if args.harmonized else (1981,2005)
    out=Path('results/harmonized/cru' if args.harmonized else 'results/cru')/v
    out.mkdir(parents=True,exist_ok=True)
    audit=Path('results/basin_geometry')
    records=json.loads((audit/'audit.json').read_text())['basins']
    assert set(records)==set(IDS)
    weights={}
    rows={k:[] for k in IDS}
    manifest=[]
    with tempfile.TemporaryDirectory() as tmp:
        for period in (['1971.1980'] if args.harmonized else [])+['1981.1990','1991.2000','2001.2010']:
            name=f'cru_ts4.09.{period}.{v}.dat.nc.gz'
            url=f'{BASE}/{v}/{name}'
            gz=Path(tmp)/name
            nc=gz.with_suffix('')
            with requests.get(url,stream=True,timeout=(30,180)) as r:
                r.raise_for_status()
                with gz.open('wb') as f:
                    for chunk in r.iter_content(1024*1024): f.write(chunk)
            with gzip.open(gz,'rb') as f,nc.open('wb') as dest: shutil.copyfileobj(f,dest)
            with xr.open_dataset(nc) as ds:
                units=ds[v].attrs.get('units','')
                allowed={'tmp':{'degrees Celsius','degree Celsius','degC','degrees_Celsius','C','degree_Celsius'},'pre':{'mm/month','mm','mm month-1','millimeters/month'}}[v]
                if units not in allowed: raise ValueError(f'Unexpected units: {units}')
                manifest.append(dict(url=url,sha256=sha(gz),netcdf_sha256=sha(nc),units=units,attributes=dict(ds.attrs)))
                (out/'manifest.json').write_text(json.dumps(manifest,indent=2,default=str))
                a=normalize(ds[v])
                for axis in ['lat','lon']:
                    coord=ds[axis]
                    if not coord.attrs.get('bounds'):
                        np.testing.assert_allclose(np.diff(coord.values),0.5,atol=1e-6)
                        bn=axis+'_inferred_bounds'
                        ds[bn]=((axis,'bnds'),np.column_stack([coord.values-.25,coord.values+.25]))
                        ds[axis].attrs['bounds']=bn
                a=a.sel(time=(a.time.dt.year>=start)&(a.time.dt.year<=end))
                for k,rec in records.items():
                    assert rec['status']=='passed_initial_qc'
                    path=audit/(k+'.geojson')
                    assert sha(path)==rec['polygon_sha256']
                    geom=gpd.read_file(path).geometry.iloc[0]
                    w=weights_from_dataset(ds,v,a,geom)
                    if k in weights: xr.testing.assert_allclose(w,weights[k])
                    if k not in weights: weights[k]=w
                    g=a.sel(lat=w.lat,lon=w.lon).load()
                    area=w.cell_area*w.basin_fraction
                    closure=float(area.sum())/(rec['area_km2']*1e6)
                    if not .98<=closure<=1.02: raise ValueError((k,closure))
                    coverage=area.where(g.notnull()).sum(('lat','lon'))/area.sum()
                    mean=g.weighted(area).mean(('lat','lon'))
                    if v=='pre' and float(g.min())< -1e-8: raise ValueError('Negative precipitation')
                    for i in range(len(g.time)):
                        c=float(coverage[i]); m=float(mean[i])
                        rows[k].append(dict(year=int(g.time.dt.year[i]),month=int(g.time.dt.month[i]),days=int(g.time.dt.days_in_month[i]),mean=m if c>=.95 else None,coverage=c,area_closure=closure,volume_m3=m*float(area.sum())/1000 if v=='pre' and c>=1-1e-10 else None))
            gz.unlink();nc.unlink()
    summary={}
    for k,items in rows.items():
        d=pd.DataFrame(items)
        np.testing.assert_array_equal(d.year*12+d.month,np.arange(start*12+1,end*12+13))
        d.to_csv(out/(k+'.csv'),index=False)
        valid=bool(d['mean'].notna().all())
        annual=d.groupby('year')['mean'].sum(min_count=12) if v=='pre' else (d['mean']*d.days).groupby(d.year).sum(min_count=12)/d.groupby('year').days.sum()
        summary[k]=dict(status='passed' if valid else 'coverage_below_threshold',minimum_coverage=float(d.coverage.min()),mean_annual=float(annual.mean()) if valid else None,annual_sd=float(annual.std()) if valid else None,monthly_climatology=d.groupby('month')['mean'].mean().tolist() if valid else None)
    (out/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
    print(json.dumps(summary,indent=2),flush=True)
    if any(x['status']!='passed' for x in summary.values()): raise SystemExit('Incomplete observational coverage; inspect output')
if __name__=='__main__': main()
