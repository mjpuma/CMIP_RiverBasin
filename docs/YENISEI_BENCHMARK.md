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

## CMIP5 baseline

Run `python python/yenisei_benchmark.py --project CMIP5`. The historical interval is 1981–2005 (300 months). Prefer CanESM2 r1i1p1, selecting from actual catalog records for CanESM2; no substitution of a different model. CMIP5 uses model, ensemble, experiment, variable, cmor_table, and time_frequency rather than CMIP7 facets. The legacy MATLAB script calls coswt and uses a WRI watershed polygon; the modern benchmark uses the GRDC polygon and cosine-latitude center weighting as a methodological analogue, not verified MATLAB parity. Exact reproduction requires the original WRI geometry, original input files, coswt implementation and reference MATLAB output. The same geometry and fractional weighting QC are used for both generations. No CMIP5 result is asserted until the workflow completes.
