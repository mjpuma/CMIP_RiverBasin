# Python port (initial implementation)

Install with `pip install -r python/requirements.txt` from repository root.
Run `python python/cmap_basin.py --help` (analogous entry points for CRU, GPCP and CMIP5).

Example: `python python/cmip5_HistFuture_Yenisei.py historical.nc future.nc --variable tas --shapefile yenisei.shp --output results/yenisei.nc`.
Supply files for a single model and ensemble, repeat for other models. Input must have CF-decodable monthly time and rectilinear latitude/longitude coordinates. Check variable names and units; CMAP/GPCP default to mm/day to mm/month, CRU and CMIP5 retain native units unless explicitly converted. Longitude is normalized by coordinate, not by array position. Polygon membership uses grid centers and cosine-latitude weights, excluding missing values. Polygons crossing the antimeridian may need preprocessing. Output is NetCDF, not legacy MATLAB MAT files.

`python python/cmip5_basin.py results/yenisei.nc --period1 1971 2000 --period2 2071 2100 --output results/change.nc` computes period mean maps and absolute changes; `python python/plot_basin.py results/yenisei.nc --output results/map.png` plots the time mean.

Tests: `python -m pytest python`. Synthetic tests are provided but have not been executed in the authoring environment.

## Scope and limitations
This is an initial port of extraction, basin means, period changes and plotting, not exact feature parity. Legacy automated IRI catalog discovery, gridded GRDC basin IDs, model/elevation correlations, ensemble aggregation, observational comparison plots, detailed map overlays, and MATLAB output compatibility remain to be implemented. Seasonal aggregation is a monthly mean, not a seasonal precipitation sum. Original MATLAB scripts remain available. Full validation requires original datasets and MATLAB dependencies (including coswt and Mapping Toolbox).
