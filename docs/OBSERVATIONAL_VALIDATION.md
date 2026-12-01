# Observational and cross-generation validation

## Reference period and datasets

Use 1981–2005 for CMIP5 and CMIP6 historical comparisons, initially for Yenisei. Primary observational reference: CRU TS monthly tmp (degrees Celsius) and pre (mm/month), on its native 0.5-degree land grid. Pin an exact release, source URL, checksum and calendar before execution. CRU TS is an interpolated station product, not ground truth; sparse high-latitude stations and snowfall measurement biases matter. Add GPCC precipitation and an independent temperature product for sensitivity. No observational files have yet been acquired.

## Spatial support

Use the same GRDC polygon, native grid fractional intersections and explicit cell bounds. For regular observational grids lacking CF bounds, construct midpoint edges only after checking regular spacing and coordinate convention; record this transformation. Report full basin closure and monthly valid area coverage separately. Require at least 95% valid coverage for means and complete coverage for unadjusted volume; otherwise report missing volume. Assess sensitivity to common land support. Do not interpolate model fields merely to calculate basin means.

## Temporal comparison

Compare 12 monthly climatologies, annual day-weighted temperature means and annual precipitation totals. Report climatological bias, seasonal RMSE, interannual standard deviation and annual bias. Historical free-running model weather is not synchronized with observations; do not interpret monthly paired anomalies as forecast skill. Native-calendar precipitation totals retain model calendar; report a common-calendar rate sensitivity for cross-generation comparisons.

## Multi-basin expansion

Prespecified research suite (12 basins), selected purposively for agricultural and food-security relevance and hydroclimatic diversity across six continents:

| Continent | Basin | Scientific rationale |
|---|---|---|
| North America | Mississippi | Global grain and oilseed breadbasket |
| North America | Colorado (southwestern US and Mexico) | Snowmelt, irrigation and water scarcity |
| South America | Paraná–La Plata | Grain and oilseed production |
| South America | Amazon | Humid equatorial climate, agricultural frontier and fisheries |
| Europe | Danube | European grain production and continental climate gradients |
| Africa | Nile | Irrigation-dependent food security |
| Africa | Zambezi | Rainfed agriculture, drought and ENSO |
| Asia | Mekong | Monsoon rice and fisheries |
| Asia | Yellow River (Huang He) | Irrigation and water scarcity |
| Asia | Ganges–Brahmaputra | Rice, wheat, monsoon and population exposure |
| Asia | Indus | Irrigation, heat and mountain hydrology |
| Australia | Murray–Darling | Drought, irrigation and ENSO |

The Yenisei is a thirteenth computational basin, retained separately as the legacy MATLAB/Python regression benchmark; it is provisionally outside the primary agricultural research sample. Freeze the research suite before inspecting comparative results. Any later inclusion or exclusion must be justified independently of results. The suite is not statistically representative of global basins.

Verify unique GRDC identifiers, outlet definitions, polygon areas, bounds and coverage before processing. In particular, verify whether Paraná–La Plata and Ganges–Brahmaputra require unions of nonoverlapping component polygons; do not silently substitute narrower basins. Reuse each downloaded model dataset across basins. Quantify agricultural relevance using cropland, irrigated area, crop production and population exposure before publication.

## CMIP6

Use CanESM5 historical Amon tas and pr, same member and grid for both variables where available. Select from actual catalog metadata and record version/checksum. Compare 1981–2005 to CanESM2 and observations; differences between individual realizations are not generation-wide improvement. Expand to multiple models and members before making ensemble claims.

## Acceptance gates

1. Verified input provenance, units and monthly completeness.
2. Geometry and area closure checks; valid coverage.
3. Synthetic analytical tests and real-data regression checks.
4. Observational diagnostics with uncertainty and calendar sensitivity.
5. Multi-basin and CMIP6 execution with archived outputs.

Status: CMIP5 Yenisei tas/pr numerical benchmarks passed. Observational acquisition, multi-basin execution and CMIP6 execution pending.

## Harmonized historical baseline (1 December 2026)

The primary common period is now **1980–2004**, replacing 1981–2005 for the comparative analysis only. HadGEM2-ES historical daily records end in November 2005; both variables passed the 1981–2004 reconstruction, and the 1980 source files are available. All 22 monthly coverage checks for the other eleven models passed. No scenario splicing, infilling or family exclusion is used. The earlier benchmarks and archives remain unchanged.

The [harmonized workflow](https://github.com/mjpuma/CMIP_RiverBasin/actions/workflows/harmonized-baseline.yml) runs 24 model-variable jobs and two CRU TS v4.09 jobs, including the 1971–1980 observational file. It requires 300 consecutive months per series, preserves native calendars, and consolidates only after every extraction succeeds. Target: 312 model-basin-variable series, 93,600 monthly records and 624 method-specific diagnostic rows, including the separate Yenisei benchmark. CESM1-CAM5 remains a supplementary candidate outside this primary archive. Outputs reside in results/harmonized; successful full-period execution is pending. Independent basin boundary verification and durable publication archiving remain open.
