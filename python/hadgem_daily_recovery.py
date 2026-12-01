"""Recover HadGEM2-ES historical daily fields on its native 360-day calendar."""
import sys,json
from pathlib import Path
import numpy as np
import xarray as xr
import cftime
from intake_esgf import ESGFCatalog,conf
import yenisei_benchmark as b
import cmip5_basin_suite as suite

def recover():
    v=b.VARIABLE
    conf.set(no_indices=True,indices={'ESGF2-US-1.5-Catalog':True,'esgf.ceda.ac.uk':False,'esgf-data.dkrz.de':False,'esgf-node.ipsl.upmc.fr':False})
    q=dict(project='CMIP5',model='HadGEM2-ES',experiment='historical',variable=v,time_frequency='day')
    cat=ESGFCatalog().search(file_start='1981-01-01',file_end='2005-11-30',**q)
    cat.df=cat.df.loc[cat.df.ensemble=='r1i1p1'].copy()
    assert len(cat.df)==1,cat.df
    b.save('selected_dataset.json',json.loads(cat.df.to_json(orient='records'))[0])
    paths=cat.to_path_dict(prefer_streaming=False,minimal_keys=False)
    assert len(paths)==1
    files=sorted(Path(p) for p in next(iter(paths.values())))
    assert files
    # CMIP5 historical HadGEM2-ES ends November 2005; explicitly probe December.
    try:
        extra=ESGFCatalog().search(file_start='2005-12-01',file_end='2005-12-30',**q)
        extra.df=extra.df.loc[extra.df.ensemble=='r1i1p1'].copy()
        if len(extra.df)==1:
            for pp in extra.to_path_dict(prefer_streaming=False,minimal_keys=False).values():
                files=sorted(set(files)|set(map(Path,pp)))
    except Exception as e:
        print('December historical discovery:',repr(e),flush=True)
    # Probe scenario continuation only; do not splice it into historical data silently.
    try:
        scenario=ESGFCatalog().search(project='CMIP5',model='HadGEM2-ES',experiment='rcp45',variable=v,time_frequency='day',file_start='2005-12-01',file_end='2005-12-30')
        scenario.df=scenario.df.loc[scenario.df.ensemble=='r1i1p1'].copy()
        b.save('december_scenario_catalog.json',json.loads(scenario.df.to_json(orient='records')))
        print('December scenario candidates:',scenario.df.to_string(index=False),flush=True)
    except Exception as e:
        print('December scenario discovery:',repr(e),flush=True)
    parts=[]; provenance=[]; static=None
    for p in files:
        with xr.open_dataset(p) as ds:
            assert ds.time.encoding['calendar']=='360_day'
            assert ds[v].attrs['units']=={'tas':'K','pr':'kg m-2 s-1'}[v]
            assert ds[v].attrs['cell_methods']=='time: mean'
            bounds=[ds[a].attrs['bounds'] for a in ['lat','lon']]
            grid=ds[bounds].load()
            grid.attrs={}  # file-specific tracking metadata is not grid geometry
            if static is None: static=grid
            else: xr.testing.assert_identical(static,grid)
            t=ds.time
            d=ds[v].where((t.dt.year>=1981)&(t.dt.year<=2005),drop=True).load()
            parts.append(d)
            provenance.append(dict(file=p.name,sha256=b.sha(p),first=str(t.values[0]),last=str(t.values[-1])))
    a=xr.concat(parts,dim='time',join='exact').sortby('time')
    expected=[(y,m,d) for y in range(1981,2006) for m in range(1,13) for d in range(1,31)]
    actual=list(zip(a.time.dt.year.values,a.time.dt.month.values,a.time.dt.day.values))
    b.save('daily_provenance.json',dict(files=provenance,expected_days=len(expected),actual_days=len(actual),calendar='360_day',aggregation='daily means to monthly mean; flux retained'))
    assert actual==expected, f'Incomplete or duplicate daily record: {len(actual)} days, {actual[0]} to {actual[-1]}'
    assert np.isfinite(a.values).all()
    if v=='pr': assert float(a.min())>=-1e-8
    monthly=a.resample(time='MS').mean(skipna=False,keep_attrs=True)
    assert monthly.sizes['time']==300
    monthly=monthly.assign_coords(time=[cftime.Datetime360Day(y,m,16) for y in range(1981,2006) for m in range(1,13)])
    ds=monthly.to_dataset(name=v)
    for name in static.data_vars: ds[name]=static[name]
    for axis in ['lat','lon']: ds[axis].attrs.update(static[axis].attrs)
    ds.time.encoding['calendar']='360_day'
    dest=b.OUT/'reconstructed_monthly.nc'
    ds.to_netcdf(dest)
    return [dest]

if __name__=='__main__':
    b.climate=recover
    sys.argv.extend(['--model','HadGEM2-ES','--member','r1i1p1','--project','CMIP5'])
    suite.main()
