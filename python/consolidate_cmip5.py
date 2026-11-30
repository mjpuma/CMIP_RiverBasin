"""Validate and consolidate successful pilot CMIP5 artifacts."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
from audit_basin_geometries import IDS
from compare_cru_cmip5 import annual
models=['CanESM2','CCSM4','GFDL-ESM2M','MIROC5','MPI-ESM-LR']
expected=pd.MultiIndex.from_product([range(1981,2006),range(1,13)])
rows=[]; monthly=[]
for model in models:
    for v,o,u in [('tas','tmp','c'),('pr','pre','mm')]:
        root=Path('results/cmip5_suite')/v if model=='CanESM2' else Path('results/cmip5_ensemble')/model/v
        assert not json.loads((root/'failures.json').read_text())
        for k in IDS:
            m=pd.read_csv(root/k/'monthly.csv')
            obs=pd.read_csv(f'results/cru/{o}/{k}.csv')
            s=json.loads((root/k/'summary.json').read_text())
            assert s['model']==model and s['months']==300 and .98<=s['area_closure']<=1.02
            if 'days' not in m:
                assert model=='CanESM2'
                m['days']=m.month.map(dict(enumerate([31,28,31,30,31,30,31,31,30,31,30,31],1)))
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
                rows.append(dict(model=model,basin=k,variable=v,method=method,model_annual=a.mean(),obs_annual=b.mean(),bias=a.mean()-b.mean(),monthly_rmse=np.sqrt(((mc-oc)**2).mean()),model_sd=a.std(),obs_sd=b.std()))
            monthly.append(m.assign(model=model,basin=k,variable=v,observed=obs['mean']))
out=Path('results/consolidated');out.mkdir(parents=True,exist_ok=True)
assert len(rows)==260 and sum(map(len,monthly))==39000
pd.DataFrame(rows).to_csv(out/'metrics.csv',index=False)
pd.concat(monthly,ignore_index=True).to_csv(out/'monthly.csv',index=False)
print('Validated 130 model-basin-variable series, 39000 months, 260 method-specific metric rows')
