"""Progressively narrow historical temperature queries, preserving results."""
import json
from pathlib import Path

def main():
    from intake_esgf import ESGFCatalog
    from intake_esgf.exceptions import NoSearchResults
    base=dict(project='CMIP7',experiment_id='historical',variable_id='tas')
    queries=[base,dict(base,frequency='mon'),dict(base,frequency='mon',region='glb'),dict(base,frequency='mon',region='glb',variable_branding_suffix='tavg-h2m-hxy-u')]
    report=[]
    out=Path('results/cmip7_diagnostics.json')
    out.parent.mkdir(parents=True,exist_ok=True)
    for q in queries:
        try:
            cat=ESGFCatalog().search(**q)
            df=cat.df
            entry={'query':q,'count':len(df),'records':json.loads(df.to_json(orient='records'))}
            for field in ('source_id','frequency','region','variable_branding_suffix','variant_label','grid_label'):
                if field in df.columns:
                    entry[field]=sorted(set(df[field].dropna().astype(str)))
        except NoSearchResults:
            entry={'query':q,'count':0,'status':'no_search_results'}
        except Exception as exc:
            entry={'query':q,'status':'error','error':str(exc)}
        report.append(entry)
        out.write_text(json.dumps(report,indent=2))
        print({k:v for k,v in entry.items() if k!='records'},flush=True)
    if not report[-1].get('count'):
        raise SystemExit('Exact monthly temperature query did not return records')
if __name__=='__main__':
    main()
