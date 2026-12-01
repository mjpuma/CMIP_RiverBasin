"""Validate and consolidate successful CMIP6 artifacts."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from audit_basin_geometries import IDS
from compare_cru_cmip5 import annual
models=['CanESM2','CCSM4','GFDL-ESM2M','MIROC5','MPI-ESM-LR','HadGEM2-ES','CanESM5','CESM2','GFDL-ESM4','MIROC6','MPI-ESM1-2-LR','UKESM1-0-LL']
expected=pd.MultiIndex.from_product([range(1980,2005),range(1,13)])
rows=[]; monthly=[]
for model in models:
    project='CMIP5' if model in models[:6] else 'CMIP6'
    for v,o,u in [('tas','tmp','c'),('pr','pre','mm')]:
        root=Path('results/harmonized')/project/model/v
        assert not json.loads((root/'failures.json').read_text())
        for k in IDS:
            m=pd.read_csv(root/k/'monthly.csv')
            obs=pd.read_csv(f'results/harmonized/cru/{o}/{k}.csv')
            s=json.loads((root/k/'summary.json').read_text())
            assert s['project']==project and s['start_year']==1980 and s['end_year']==2004 and s['model']==model and s['basin']==k and s['variable']==v and s['months']==300 and .98<=s['area_closure']<=1.02
            assert 'days' in m
            for d in (m,obs):
                assert pd.MultiIndex.from_frame(d[['year','month']]).equals(expected)
                assert d.days.between(28,31).all()
            assert m.valid_area_fraction.min()>=.95 and obs.coverage.min()>=.95
            assert np.isfinite(m[['fractional_'+u,'center_'+u]]).all().all() and np.isfinite(obs['mean']).all()
            if v=='pr': assert (m[['fractional_'+u,'center_'+u]]>=-1e-8).all().all()
            for method in ['fractional','center']:
                col=method+'_'+u
                a=annual(m,v,col); b=annual(obs,v,'mean')
                mc=m.groupby('month')[col].mean(); oc=obs.groupby('month')['mean'].mean()
                rows.append(dict(project=project,model=model,basin=k,variable=v,method=method,model_annual=a.mean(),obs_annual=b.mean(),bias=a.mean()-b.mean(),monthly_rmse=np.sqrt(((mc-oc)**2).mean()),model_sd=a.std(),obs_sd=b.std()))
            monthly.append(m.assign(project=project,model=model,basin=k,variable=v,unit='degC' if v=='tas' else 'mm/month',observed=obs['mean'],observed_days=obs.days,observed_coverage=obs.coverage))
out=Path('results/harmonized/consolidated');out.mkdir(parents=True,exist_ok=True)
assert len(rows)==624 and sum(map(len,monthly))==93600
pd.DataFrame(rows).to_csv(out/'metrics.csv',index=False)
pd.concat(monthly,ignore_index=True).to_csv(out/'monthly.csv',index=False)
print('Validated 312 model-basin-variable series, 93600 months, 624 method-specific metric rows')
