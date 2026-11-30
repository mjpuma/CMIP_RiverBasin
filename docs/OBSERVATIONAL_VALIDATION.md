# Observational and cross-generation validation

## Reference period and datasets

Use 1981–2005 for CMIP5 and CMIP6 historical comparisons, initially for Yenisei. Primary observational reference: CRU TS monthly tmp (degrees Celsius) and pre (mm/month), on its native 0.5-degree land grid. Pin an exact release, source URL, checksum and calendar before execution. CRU TS is an interpolated station product, not ground truth; sparse high-latitude stations and snowfall measurement biases matter. Add GPCC precipitation and an independent temperature product for sensitivity. No observational files have yet been acquired.

## Spatial support

Use the same GRDC polygon, native grid fractional intersections and explicit cell bounds. For regular observational grids lacking CF bounds, construct midpoint edges only after checking regular spacing and coordinate convention; record this transformation. Report full basin closure and monthly valid area coverage separately. Require at least 95% valid coverage for means and complete coverage for unadjusted volume; otherwise report missing volume. Assess sensitivity to common land support. Do not interpolate model fields merely to calculate basin means.

## Temporal comparison

Compare 12 monthly climatologies, annual day-weighted temperature means and annual precipitation totals. Report climatological bias, seasonal RMSE, interannual standard deviation and annual bias. Historical free-running model weather is not synchronized with observations; do not interpret monthly paired anomalies as forecast skill. Native-calendar precipitation totals retain model calendar; report a common-calendar rate sensitivity for cross-generation comparisons.

## Multi-basin expansion

Prespecify initial contrasting basins: Yenisei (cold continental), Amazon (humid tropical), Nile (arid/heterogeneous), Rhine (smaller temperate), Mississippi (large temperate agricultural basin with strong hydroclimatic gradients), Colorado River of the southwestern United States and Mexico (semiarid, snowmelt-dependent basin; distinguish from the Texas Colorado River), Mekong (monsoonal, transboundary basin supporting rice production and fisheries), Yellow River (Huang He, northern China; water scarcity, monsoon variability and irrigation demand), Murray–Darling (southeastern Australia; drought, irrigation, water allocation and ENSO sensitivity), and Zambezi (southern Africa; seasonal rainfall, drought, rainfed agriculture, hydropower and transboundary water management). Verify unique GRDC identifiers, polygon area, bounds and coverage before processing. These are methodological test cases, not a representative global sample. Reuse each downloaded model dataset across basins.

## CMIP6

Use CanESM5 historical Amon tas and pr, same member and grid for both variables where available. Select from actual catalog metadata and record version/checksum. Compare 1981–2005 to CanESM2 and observations; differences between individual realizations are not generation-wide improvement. Expand to multiple models and members before making ensemble claims.

## Acceptance gates

1. Verified input provenance, units and monthly completeness.
2. Geometry and area closure checks; valid coverage.
3. Synthetic analytical tests and real-data regression checks.
4. Observational diagnostics with uncertainty and calendar sensitivity.
5. Multi-basin and CMIP6 execution with archived outputs.

Status: CMIP5 Yenisei tas/pr numerical benchmarks passed. Observational acquisition, multi-basin execution and CMIP6 execution pending.
