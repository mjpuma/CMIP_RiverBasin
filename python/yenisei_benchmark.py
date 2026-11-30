"""First CMIP7 Yenisei benchmark. Downloads official inputs; fail closed on QC."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import geopandas as gpd
import numpy as np
import requests
import xarray as xr
from intake_esgf import ESGFCatalog

OUT=Path('results/yenisei')
PROJECT='CMIP7'
END_YEAR=2010
URL='https://grdc.bafg.de/downloads/GRDC_Major_River_Basins_shp.zip'

def save(name,obj):
    (OUT/name).write_text(json.dumps(obj,indent=2,default=str))

def sha(path):
    with open(path,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def basin():
    archive=OUT/'grdc.zip'
    with requests.get(URL,stream=True,timeout=(30,180)) as r:
        r.raise_for_status()
        with archive.open('wb') as f:
            for chunk in r.iter_content(1024*1024):
                f.write(chunk)
    with zipfile.ZipFile(archive) as z:
        candidates=[n for n in z.namelist() if n.lower().endswith('.shp') and Path(n).stem.lower() in {'mrb_basin','mrb_basins'}]
        save('basin_archive_inventory.json',{'members':z.namelist(),'candidates':candidates})
    if len(candidates)!=1:
        raise ValueError(f'Expected unique MRB basin shapefile; found {candidates}; see basin_archive_inventory.json')
    g=gpd.read_file(f'zip://{archive.resolve()}!{candidates[0]}')
    names={'yenisei','yenisey','enisey','enisei','jenissei','jenissej','yenisey river','yenisei river'}
    matches=[]
    for col in g.columns:
        if col==g.geometry.name:
            continue
        mask=g[col].astype(str).str.strip().str.casefold().isin(names)
        if mask.any():
            matches.append((col,list(g.index[mask])))
    indices=set(i for _,ids in matches for i in ids)
    if len(indices)!=1:
        save('basin_selection_failure.json',{'matches':matches,'columns':list(g.columns),'attributes':g.drop(columns=g.geometry.name).to_dict('records')})
        raise ValueError('Expected a unique exact Yenisei name match')
    row=g.loc[list(indices)].to_crs(4326)
    geom=row.geometry.iloc[0]
    if not geom.is_valid or geom.is_empty:
        raise ValueError('Invalid basin polygon')
    area=float(row.to_crs(6933).area.iloc[0])/1e6
    west,south,east,north=row.total_bounds
    if not (2.2e6<area<2.9e6 and 70<west<100 and 95<east<130 and 40<south<60 and 65<north<80):
        raise ValueError(f'Unexpected Yenisei area or bounds: {area}, {row.total_bounds}')
    path=OUT/'yenisei.geojson'
    row.to_file(path,driver='GeoJSON')
    save('basin_provenance.json',{'citation':'GRDC (2020): GRDC Major River Basins. 2nd revised edition. BfG, Koblenz; incorporates HydroSHEDS (WWF 2013).','url':URL,'archive_sha256':sha(archive),'polygon_sha256':sha(path),'area_km2':area,'bounds':list(row.total_bounds),'attributes':row.drop(columns=row.geometry.name).to_dict('records')})
    archive.unlink()
    return path,area

def climate():
    q=dict(project='CMIP7',experiment_id='historical',variable_id='tas',frequency='mon',region='glb',variable_branding_suffix='tavg-h2m-hxy-u')
    model_field,member_field,preferred_model,preferred_member,grid_fields='source_id','variant_label','CanESM5-1','r1i1p1f1',['grid_label']
    if PROJECT=='CMIP5':
        q=dict(project='CMIP5',experiment='historical',variable='tas',time_frequency='mon',cmor_table='Amon',model='CanESM2')
        model_field,member_field,preferred_model,preferred_member,grid_fields='model','ensemble','CanESM2','r1i1p1',[]
    from intake_esgf import conf
    from intake_esgf.exceptions import NoSearchResults
    save('query.json',q)
    if PROJECT=='CMIP5':
        conf.set(no_indices=True,indices={'ESGF2-US-1.5-Catalog':True,'esgf.ceda.ac.uk':True,'esgf-data.dkrz.de':True,'esgf-node.ipsl.upmc.fr':True})
    try:
        cat=ESGFCatalog().search(file_start='1981-01-01',file_end=f'{END_YEAR}-12-31',**q)
    except NoSearchResults:
        save('catalog.json',{'query':q,'records':[],'status':'no_search_results'})
        raise
    records=json.loads(cat.df.to_json(orient='records'))
    save('catalog.json',{'query':q,'records':records})
    # Select only from records actually returned, never infer a member or grid.
    candidates=cat.df.copy()
    candidates['model_rank']=(candidates[model_field]!=preferred_model).astype(int)
    candidates['member_rank']=(candidates[member_field]!=preferred_member).astype(int)
    candidates=candidates.sort_values(['model_rank','member_rank',model_field,member_field]+grid_fields)
    selected=candidates.iloc[0]
    cat.df=cat.df.loc[[selected.name]].copy()
    if len(cat.df)!=1:
        raise ValueError('Selection is not unique')
    save('selected_dataset.json',json.loads(cat.df.to_json(orient='records'))[0])
    print('Selected:',selected[model_field],selected[member_field],*[selected[g] for g in grid_fields],flush=True)
    paths=cat.to_path_dict(prefer_streaming=False,minimal_keys=False)
    if len(paths)!=1:
        raise ValueError('Expected exactly one dataset')
    files=sorted(Path(p) for p in next(iter(paths.values())))
    if not files or not all(p.is_file() for p in files):
        raise ValueError('Expected local NetCDF files')
    meta=[]
    for p in files:
        with xr.open_dataset(p) as ds:
            if 'tas' not in ds or ds.tas.attrs.get('units')!='K':
                raise ValueError(f'Expected tas in K: {p}')
            meta.append({'file':p.name,'sha256':sha(p),'attrs':dict(ds.attrs),'first':str(ds.time.values[0]),'last':str(ds.time.values[-1]),'dims':dict(ds.sizes)})
    save('climate_provenance.json',meta)
    return files

def main():
    global OUT,PROJECT,END_YEAR
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project',choices=['CMIP5','CMIP7'],default='CMIP7')
    args=parser.parse_args()
    PROJECT=args.project
    END_YEAR=2005 if PROJECT=='CMIP5' else 2010
    OUT=Path('results/yenisei_cmip5' if PROJECT=='CMIP5' else 'results/yenisei')
    OUT.mkdir(parents=True,exist_ok=True)
    polygon,area=basin()
    files=climate()
    for method in ['fractional','center']:
        dest=OUT/f'{method}.nc'
        subprocess.run([sys.executable,'python/riverbasin.py',*map(str,files),'--variable','tas','--shapefile',str(polygon),'--weighting',method,'--start-year','1981','--end-year',str(END_YEAR),'--conversion','kelvin-to-celsius','--output',str(dest)],check=True)
    with xr.open_dataset(OUT/'fractional.nc') as f, xr.open_dataset(OUT/'center.nc') as c:
        expected=np.arange(1981*12+1,END_YEAR*12+13)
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
        summary={'project':PROJECT,'end_year':END_YEAR,'months':len(expected),'area_closure':closure,'minimum_coverage':coverage,'fractional_mean_c':float(a.mean()),'center_mean_c':float(b.mean()),'mean_difference_c':float((a-b).mean()),'rmse_difference_c':float(np.sqrt(((a-b)**2).mean())),'monthly_climatology_c':a.groupby('time.month').mean().values.tolist()}
        save('summary.json',summary)
        print(json.dumps(summary,indent=2),flush=True)
        import pandas as pd
        pd.DataFrame({'year':a.time.dt.year.values,'month':a.time.dt.month.values,'fractional_c':a.values,'center_c':b.values,'valid_area_fraction':f.valid_area_fraction.values}).to_csv(OUT/'monthly.csv',index=False)
if __name__=='__main__':
    main()
