"""Run the audited 13-basin CMIP5 reference ensemble, downloading each variable once."""
import argparse,json,sys,subprocess
from pathlib import Path
import numpy as np
import xarray as xr
import yenisei_benchmark as benchmark
from audit_basin_geometries import SPECS

def main():
    global OUT,PROJECT,START_YEAR,END_YEAR,VARIABLE,MODEL,MEMBER
    p=argparse.ArgumentParser()
    p.add_argument('--variable',choices=['tas','pr'],required=True)
    p.add_argument('--model',default='CanESM2')
    p.add_argument('--member',default='r2i1p1')
    p.add_argument('--project',choices=['CMIP5','CMIP6','CMIP7'],default='CMIP5')
    p.add_argument('--end-year',type=int,default=2005,choices=[2004,2005])
    p.add_argument('--start-year',type=int,default=1981,choices=[1980,1981])
    args=p.parse_args()
    VARIABLE,MODEL,MEMBER=args.variable,args.model,args.member
    PROJECT=args.project
    START_YEAR=args.start_year
    END_YEAR=args.end_year
    root=Path('results/cmip5_suite')/VARIABLE if MODEL=='CanESM2' else Path('results/cmip5_ensemble')/MODEL/VARIABLE
    if PROJECT=='CMIP6': root=Path('results/cmip6_ensemble')/MODEL/VARIABLE
    if START_YEAR==1980: root=Path('results/harmonized')/PROJECT/MODEL/VARIABLE
    benchmark.START_YEAR=START_YEAR
    root.mkdir(parents=True,exist_ok=True)
    benchmark.MODEL=MODEL
    benchmark.MEMBER=MEMBER
    benchmark.OUT=root
    benchmark.PROJECT=PROJECT
    benchmark.VARIABLE=VARIABLE
    benchmark.END_YEAR=END_YEAR
    audit=Path('results/basin_geometry')
    report=json.loads((audit/'audit.json').read_text())
    if set(report['basins'])!=set(SPECS) or any(v['status']!='passed_initial_qc' for v in report['basins'].values()):
        raise ValueError('Complete geometry audit required')
    files=benchmark.climate()
    failures={}
    for key,record in report['basins'].items():
        OUT=root/key
        OUT.mkdir(exist_ok=True)
        polygon=audit/(key+'.geojson')
        try:
            if benchmark.sha(polygon)!=record['polygon_sha256']:
                raise ValueError('Geometry checksum mismatch')
            run_basin(key,polygon,record['area_km2'],files)
        except Exception as e:
            failures[key]=repr(e)
            print(key,repr(e),flush=True)
    (root/'failures.json').write_text(json.dumps(failures,indent=2))
    if failures: raise SystemExit(failures)

def save(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,default=str))

def run_basin(key,polygon,area,files):
    for method in ['fractional','center']:
        dest=OUT/f'{method}.nc'
        subprocess.run([sys.executable,'python/riverbasin.py',*map(str,files),'--variable',VARIABLE,'--shapefile',str(polygon),'--weighting',method,'--start-year',str(START_YEAR),'--end-year',str(END_YEAR),'--conversion',('kelvin-to-celsius' if VARIABLE=='tas' else 'flux-to-monthly'),'--output',str(dest)],check=True)
    with xr.open_dataset(OUT/'fractional.nc') as f, xr.open_dataset(OUT/'center.nc') as c:
        expected=np.arange(START_YEAR*12+1,END_YEAR*12+13)
        for ds in (f,c):
            np.testing.assert_array_equal(ds.time.dt.year.values*12+ds.time.dt.month.values,expected)
        closure=float((f.cell_area*f.basin_fraction).sum())/(area*1e6)
        if not .98<=closure<=1.02:
            raise ValueError(f'Area closure failed: {closure}')
        coverage=float(f.valid_area_fraction.min())
        if not coverage>=.95:
            raise ValueError(f'Coverage failed: {coverage}')
        a,b=xr.align(f.clim_var_ave,c.clim_var_ave,join='exact')
        if not np.isfinite(a.values).all() or not np.isfinite(b.values).all():
            raise ValueError('Missing basin means')
        summary={'project':PROJECT,'start_year':START_YEAR,'end_year':END_YEAR,'months':len(expected),'area_closure':closure,'minimum_coverage':coverage,'fractional_mean_c':float(a.mean()),'center_mean_c':float(b.mean()),'mean_difference_c':float((a-b).mean()),'rmse_difference_c':float(np.sqrt(((a-b)**2).mean())),'monthly_climatology_c':a.groupby('time.month').mean().values.tolist()}
        if VARIABLE=='pr':
            if coverage < 1-1e-10:
                raise ValueError('Complete basin coverage required for precipitation volume')
            if float(f.clim_grid.min()) < -1e-8:
                raise ValueError('Negative precipitation')
            volume=(f.clim_grid*f.cell_area*f.basin_fraction).sum(('lat','lon'),skipna=True)/1000
            np.testing.assert_allclose(volume.values,a.values*float((f.cell_area*f.basin_fraction).sum())/1000,rtol=1e-6)
            summary={k[:-2]+'_mm' if k.endswith('_c') else k:v for k,v in summary.items()}
            summary.update(variable='pr',mean_annual_total_mm=float(a.groupby('time.year').sum().mean()),mean_annual_volume_m3=float(volume.groupby('time.year').sum().mean()),monthly_volume_climatology_m3=volume.groupby('time.month').mean().values.tolist())
            volume.rename('precipitation_volume_m3').assign_attrs(units='m3').to_netcdf(OUT/'volume.nc')
        if PROJECT=='CMIP5' and key=='yenisei' and MODEL=='CanESM2' and MEMBER=='r2i1p1' and START_YEAR==1981 and END_YEAR==2005:
            reference=json.loads(Path(f'benchmarks/yenisei_cmip5_{VARIABLE}.json').read_text())['summary']
            for metric,value in reference.items():
                if isinstance(value,str):
                    assert summary[metric]==value
                else:
                    np.testing.assert_allclose(summary[metric],value,rtol=1e-6,atol=1e-6,err_msg=metric)
        summary.update(basin=key,variable=VARIABLE,area_km2=area,model=MODEL,member=MEMBER)
        save('summary.json',summary)
        print(json.dumps(summary,indent=2),flush=True)
        import pandas as pd
        pd.DataFrame({'year':a.time.dt.year.values,'month':a.time.dt.month.values,'days':a.time.dt.days_in_month.values,('fractional_c' if VARIABLE=='tas' else 'fractional_mm'):a.values,('center_c' if VARIABLE=='tas' else 'center_mm'):b.values,'valid_area_fraction':f.valid_area_fraction.values}).to_csv(OUT/'monthly.csv',index=False)
if __name__=='__main__': main()
