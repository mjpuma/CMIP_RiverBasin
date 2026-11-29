"""Discover monthly CMIP datasets and optionally retrieve a single selected dataset."""
import argparse
import json
from pathlib import Path

def query_facets(project, variable, experiment, source=None, member=None, grid=None, branding=None):
    query=dict(project=project,variable_id=variable,experiment_id=experiment)
    if project=='CMIP7':
        query.update(frequency='mon',region='glb')
        if variable=='tas' and branding is None:
            branding='tavg-h2m-hxy-u'
        if branding:
            query['variable_branding_suffix']=branding
        if member:
            query['variant_label']=member
    else:
        query['table_id']='Amon'
        if member:
            query['member_id']=member
    if source:
        query['source_id']=source
    if grid:
        query['grid_label']=grid
    return query

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project',choices=['CMIP6','CMIP7'],required=True)
    p.add_argument('--variable',required=True)
    p.add_argument('--experiment',required=True)
    p.add_argument('--source')
    p.add_argument('--member')
    p.add_argument('--grid')
    p.add_argument('--branding')
    p.add_argument('--output',required=True)
    p.add_argument('--download',action='store_true',help='Retrieve files for exactly one dataset; may be large')
    a=p.parse_args()
    from intake_esgf import ESGFCatalog
    cat=ESGFCatalog()
    query=query_facets(a.project,a.variable,a.experiment,a.source,a.member,a.grid,a.branding)
    from intake_esgf.exceptions import NoSearchResults
    try:
        cat.search(**query)
    except NoSearchResults:
        out=Path(a.output)
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_text(json.dumps({'query':query,'records':[],'status':'no_search_results'},indent=2))
        raise SystemExit('No matching records; see saved query report.')
    df=cat.df
    if df is None or df.empty:
        raise SystemExit('No matching records; verify archive coverage and query facets.')
    out=Path(a.output)
    out.parent.mkdir(parents=True,exist_ok=True)
    report={'query':query,'records':json.loads(df.to_json(orient='records'))}
    out.write_text(json.dumps(report,indent=2))
    print(f'{len(df)} catalog records written to {out}')
    if a.download:
        if not (a.source and a.member and a.grid):
            p.error('Download requires explicit --source, --member and --grid')
        if len(df)!=1:
            raise SystemExit('Download refused: select exactly one catalog record')
        paths=cat.to_path_dict(prefer_streaming=False,minimal_keys=False)
        if not paths or len(paths)!=1:
            raise SystemExit('Expected exactly one retrieved dataset')
        report['paths']={k:[str(p) for p in v] for k,v in paths.items()}
        out.write_text(json.dumps(report,indent=2))
if __name__=='__main__':
    main()
