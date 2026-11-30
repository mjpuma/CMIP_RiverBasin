"""Compare independently aggregated monthly series, not paired forecast skill."""
from pathlib import Path
import numpy as np
import pandas as pd
from audit_basin_geometries import IDS
def annual(d,v,col):
    if v=='pr': return d.groupby('year')[col].sum(min_count=12)
    return (d[col]*d.days).groupby(d.year).sum(min_count=12)/d.groupby('year').days.sum()
def main():
    rows=[]; seasons=[]
    for v,o in [('tas','tmp'),('pr','pre')]:
        unit='c' if v=='tas' else 'mm'
        for k in IDS:
            m=pd.read_csv(f'results/cmip5_suite/{v}/{k}/monthly.csv')
            obs=pd.read_csv(f'results/cru/{o}/{k}.csv')
            expected=pd.MultiIndex.from_product([range(1981,2006),range(1,13)])
            for d in (m,obs):
                assert pd.MultiIndex.from_frame(d[['year','month']]).equals(expected)
            assert obs['mean'].notna().all() and obs.coverage.min()>=.95
            # CanESM2 uses a 365-day calendar; compare native annual totals.
            m['days']=m.month.map(dict(enumerate([31,28,31,30,31,30,31,31,30,31,30,31],1)))
            a=annual(m,v,'fractional_'+unit); b=annual(obs,v,'mean')
            mc=m.groupby('month')['fractional_'+unit].mean(); oc=obs.groupby('month')['mean'].mean()
            bias=float(a.mean()-b.mean())
            rows.append(dict(basin=k,variable=v,model_annual=a.mean(),obs_annual=b.mean(),bias=bias,precip_bias_percent=100*bias/b.mean() if v=='pr' and b.mean()>0 else None,monthly_climatology_rmse=np.sqrt(((mc-oc)**2).mean()),model_annual_sd=a.std(),obs_annual_sd=b.std(),obs_min_coverage=obs.coverage.min(),center_minus_fractional=(m['center_'+unit]-m['fractional_'+unit]).mean()))
            for month in range(1,13): seasons.append(dict(basin=k,variable=v,month=month,model=mc[month],observed=oc[month],bias=mc[month]-oc[month]))
    out=Path('results/comparison');out.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(out/'annual_bias.csv',index=False)
    pd.DataFrame(seasons).to_csv(out/'monthly_climatology.csv',index=False)
    print(pd.DataFrame(rows).to_string(index=False))
if __name__=='__main__': main()
