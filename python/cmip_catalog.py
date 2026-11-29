"""Discover CMIP datasets through intake-esgf; save metadata, not bulk data."""
import argparse
from pathlib import Path

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project',choices=['CMIP6','CMIP7'],required=True)
    p.add_argument('--variable',required=True)
    p.add_argument('--experiment',required=True)
    p.add_argument('--source')
    p.add_argument('--output',required=True)
    a=p.parse_args()
    from intake_esgf import ESGFCatalog
    cat=ESGFCatalog()
    query={'project':a.project,'variable_id':a.variable,'experiment_id':a.experiment}
    if a.source:
        query['source_id']=a.source
    cat.search(**query)
    df=cat.df
    if df is None or df.empty:
        raise SystemExit('No matching records; verify archive coverage and query facets.')
    out=Path(a.output)
    out.parent.mkdir(parents=True,exist_ok=True)
    df.to_json(out,orient='records',indent=2)
    print(f'{len(df)} catalog records written to {out}')
if __name__=='__main__':
    main()
