# Research roadmap

## Phase 1 — foundation
- Preserve original MATLAB and initial Python workflow.
- Discover ESGF datasets without hard-coded model lists; retain complete catalog metadata.
- Support externally supplied HydroBASINS polygons (record level, ID and version).
- Provide fractional overlap weights on rectilinear grids using explicit cell bounds and geodesic area estimates.
- Test synthetic cases and establish one CMIP5/6/7 historical benchmark where available.

## Phase 2 — verified ingestion
- Test live catalog queries and downloads for each generation; CMIP5 may require a separate legacy discovery backend.
- Record dataset IDs, versions, checksums, calendar, grid and experiment/member metadata.
- Support native curvilinear grids using cell vertices and model-provided areacella.
- Validate against MATLAB Yenisei results, separately reporting coordinate/weighting corrections.
- Add observational benchmarks from CRU, CMAP, GPCP and modern products.

## Phase 3 — science
- Basin precipitation, temperature, runoff, evaporation, snow and soil moisture; distinguish flux, state and accumulation.
- Compare historical climatology, seasonal cycles, trends, extremes and model spread.
- Compare future changes at matched global warming levels; document reference period, smoothing and threshold-crossing rules.
- Treat models as primary ensemble units and account for related model families.
- Extend to agricultural basins and food-water risk.

## Validation gates
1. Synthetic calendar, missing-data, coordinate and spatial weighting tests pass.
2. Real dataset metadata and units verified for each supported generation.
3. Area closure and independent basin-average checks pass.
4. Published reproducible benchmark with pinned data versions.
No claim of production readiness or numerical equivalence before these gates.
