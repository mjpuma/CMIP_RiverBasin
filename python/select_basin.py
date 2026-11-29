"""Extract a named basin from a supplied versioned watershed vector file."""
import argparse
import json
from pathlib import Path

def select_basin(g, field, name):
    if g.crs is None:
        raise ValueError('Missing watershed CRS')
    if field not in g.columns:
        raise ValueError(f'Field {field} not found; available: {list(g.columns)}')
    match=g[field].astype(str).str.strip().str.casefold()==name.strip().casefold()
    subset=g.loc[match].to_crs(4326)
    if subset.empty:
        raise ValueError('No exact basin-name match')
    if not subset.geometry.is_valid.all():
        raise ValueError('Invalid watershed geometries')
    return subset.dissolve().reset_index(drop=True)

def main():
    import geopandas as gpd
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input')
    p.add_argument('--field',required=True)
    p.add_argument('--name',required=True)
    p.add_argument('--output',required=True)
    p.add_argument('--source-version',required=True)
    a=p.parse_args()
    g=select_basin(gpd.read_file(a.input),a.field,a.name)
    area=float(g.to_crs(6933).geometry.area.iloc[0])/1e6
    out=Path(a.output)
    out.parent.mkdir(parents=True,exist_ok=True)
    g.to_file(out,driver='GeoJSON')
    out.with_suffix('.json').write_text(json.dumps({'source':a.input,'version':a.source_version,'field':a.field,'name':a.name,'area_km2':area,'bounds':g.total_bounds.tolist()},indent=2))
    print(f'Basin area: {area:,.0f} km2; verify independently before use')
if __name__=='__main__':
    main()
