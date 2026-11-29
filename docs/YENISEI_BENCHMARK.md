# Yenisei benchmark — protocol, not results

1. Obtain a versioned Yenisei basin polygon (HydroBASINS upstream union or independent watershed polygon). Verify outlet, area and geometry. Do not use a bounding box as a watershed substitute.
2. Discover historical monthly near-surface temperature:
   `python python/cmip_catalog.py --project CMIP7 --variable tas --experiment historical --output results/cmip7_tas_catalog.json`
3. Select one model/member/grid/version with complete 1981–2010 coverage, if available. Save the dataset identifiers and file checksums. Download native-grid NetCDF files, including CF coordinate bounds.
4. Run historical-only extraction via the generic entry point:
   `python python/riverbasin.py historical.nc --variable tas --shapefile yenisei.shp --weighting fractional --start-year 1981 --end-year 2010 --output results/yenisei_cmip7.nc`
5. Repeat using center weighting and compare monthly means, area closure, missing-area fractions, and seasonal climatology. Repeat for CMIP5/6. Do not assert equivalence to the legacy MATLAB outputs until tested.
6. Record calendar, grid, native units, basin polygon provenance, model/member/version and software commit. Reject incomplete selected periods and investigate low spatial coverage.

Current limitations: rectilinear CF-bounded grids only; no verified CMIP7 run yet. Catalog queries and real data require network access. The protocol does not assert availability of any particular model or period.
