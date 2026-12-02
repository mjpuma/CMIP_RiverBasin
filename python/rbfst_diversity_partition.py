"""Partition reported MapSPAM crop diversity; geographic units are not independent food systems."""
import json
import numpy as np
import pandas as pd
from food_production import DEST

def partition(h):
    h=np.asarray(h,dtype=float)
    assert h.ndim==2 and np.isfinite(h).all() and (h>=0).all()
    totals=h.sum(axis=1)
    total=totals.sum()
    if total<=0:
        return dict(alpha=np.nan,beta=np.nan,gamma=np.nan,within_hhi=np.nan,pooled_hhi=np.nan,between_variance=np.nan)
    keep=totals>0
    w=totals[keep]/total
    p=h[keep]/totals[keep,None]
    pooled=w@p
    within=float(w@np.sum(p*p,axis=1))
    gamma_hhi=float(pooled@pooled)
    between=float(np.sum(w[:,None]*(p-pooled)**2))
    assert np.isclose(within-gamma_hhi,between,atol=1e-12)
    alpha=1/within
    gamma=1/gamma_hhi
    beta=gamma/alpha
    assert 1-1e-10<=beta<=min(h.shape[1],int(keep.sum()))+1e-10
    assert np.isclose(alpha*beta,gamma)
    return dict(alpha=alpha,beta=beta,gamma=gamma,within_hhi=within,pooled_hhi=gamma_hhi,between_variance=between)

def selftest():
    for h,expected in [([[1,1],[2,2]],(2,1,2)),([[1,0],[0,1]],(1,2,2)),([[9,0],[0,1]],(1,1/.82,1/.82)),([[0,0],[1,1]],(2,1,2))]:
        d=partition(h)
        assert np.allclose([d[k] for k in ("alpha","beta","gamma")],expected)
    assert np.isnan(partition([[0,0]])["gamma"])

def main():
    selftest()
    x=pd.read_csv(DEST/"intersection_crops.csv")
    d=pd.read_csv(DEST/"basin_crop_indicators.csv")
    geo=pd.read_csv(DEST/"intersections.csv")
    x=x[(x.variable=="harvested_area")&(x.technology=="all")].copy()
    assert not x.duplicated(["basin","intersection_id","crop"]).any()
    assert (x.value>=0).all() and np.isfinite(x.value).all()
    assert x.loc[x.valid_cell_equivalents==0,"value"].eq(0).all()
    assert geo.intersection_id.is_unique
    crops=sorted(d.crop.unique())
    assert len(crops)==46 and d.basin.nunique()==12
    rows=[]; parts=[]; composition=[]
    for basin,g in x.groupby("basin"):
        ids=geo.loc[geo.basin==basin,"intersection_id"].tolist()
        h=g.pivot(index="intersection_id",columns="crop",values="value").reindex(index=ids,columns=crops)
        assert h.notna().all().all(), "Missing records must not be silently filled"
        ref=d[d.basin==basin].set_index("crop").reindex(crops)
        assert np.allclose(h.sum(axis=0),ref.harvested_area_ha.fillna(0),rtol=.001,atol=.01)
        total=float(h.to_numpy().sum())
        all_result=partition(h)
        direct=partition([ref.harvested_area_ha.fillna(0).to_numpy()])
        assert np.isclose(all_result["gamma"],direct["gamma"],rtol=.001,atol=1e-8)
        residual=h.index.str.endswith("__UNASSIGNED")
        assigned=partition(h.loc[~residual])
        residual_area=float(h.loc[residual].to_numpy().sum())
        rows.append(dict(basin=basin,reported_area_ha=total,positive_units=int((h.sum(axis=1)>0).sum()),unassigned_area_fraction=residual_area/total if total>0 else np.nan,**all_result,**{"assigned_"+k:v for k,v in assigned.items()}))
        pooled=h.sum(axis=0)/total if total>0 else h.sum(axis=0)*np.nan
        for ident,values in h.iterrows():
            local=float(values.sum())
            p=values/local if local>0 else values*np.nan
            local_hhi=float((p*p).sum(min_count=1))
            weight=local/total if total>0 else np.nan
            contribution=weight*float(((p-pooled)**2).sum()) if local>0 else 0.0
            parts.append(dict(basin=basin,intersection_id=ident,reported_area_ha=local,area_weight=weight,local_diversity=1/local_hhi if local_hhi>0 else np.nan,between_variance_contribution=contribution,dominant_crop=p.idxmax() if local>0 else None,dominant_share=p.max()))
            for crop in crops:
                composition.append(dict(basin=basin,intersection_id=ident,crop=crop,reported_area_ha=values[crop],local_share=p[crop],basin_share=values[crop]/total if total>0 else np.nan))
        assert np.isclose(sum(z["between_variance_contribution"] for z in parts if z["basin"]==basin),all_result["between_variance"])
    summary=pd.DataFrame(rows)
    assert len(summary)==12
    summary.to_csv(DEST/"rbfst_diversity_partition.csv",index=False)
    detail=pd.DataFrame(parts).merge(geo[["intersection_id","country","admin_code"]],on="intersection_id",validate="one_to_one")
    detail.to_csv(DEST/"rbfst_diversity_jurisdictions.csv",index=False)
    pd.DataFrame(composition).to_csv(DEST/"rbfst_diversity_composition.csv",index=False)
    print(summary.to_string(index=False),flush=True)
    print("Nile jurisdiction decomposition:",flush=True)
    print(detail[detail.basin=="nile"].sort_values("area_weight",ascending=False).to_string(index=False),flush=True)
    (DEST/"rbfst_diversity_manifest.json").write_text(json.dumps(dict(source_run=46786755986,order=2,weight="reported harvested area",universe=46,primary="all intersections including residual",sensitivity="assigned only",interpretation="Area-weighted within concentration and pooled concentration; beta is compositional differentiation, not resilience or independent supply."),indent=2))
if __name__=="__main__":main()
