# <p align="center"><img src="assets/cmip_river_basin_logo.png" alt="CMIP River Basin logo: watershed, river network and climate model globe" width="720"></p>

**Related research:** The [River Basin Food-System Typology (RBFST)](docs/FOOD_SYSTEM_TYPOLOGY.md) is a distinct but interoperable food-system analysis, currently colocated pending repository separation. Its initial 12-basin results, statistics, atlas review, limitations and migration priorities are documented in the [RBFST pilot results report](docs/RBFST_PILOT_RESULTS_REPORT.md). Empirical food-system classification remains pending.

# CMIP River Basin

**A generation-independent framework for river-basin climate analysis across CMIP5, CMIP6 and CMIP7**

This research software extends the original MATLAB CMIP5 river-basin analysis, including the Yenisei application, into a modular Python workflow for extracting, aggregating and comparing climate simulations over hydrologically meaningful regions.

**Status (1 December 2026):** Historical temperature and precipitation extraction has succeeded across CMIP5, CMIP6 and CMIP7. The harmonized 1980–2004 baseline passed for six CMIP5 and six CMIP6 models; CMIP7 matched-family pilots passed for CanESM6-0-MR and UKESM1-3-LL. CMIP7 coverage is preliminary, not a balanced six-family ensemble. MapSPAM 46-crop overlay and GHS-POP population accounting have now passed numerical conservation checks, and the RBFST pilot atlas has run successfully; see the separate [results report](docs/RBFST_PILOT_RESULTS_REPORT.md).

**Current manuscript priority:** [Focused ERL research plan](docs/ERL_RESEARCH_PLAN.md). Historical food-security-relevant basin evaluation; future projections and food-system modeling are outside the manuscript scope. This plan supersedes broader research objectives below, which describe potential software extensions.

## Current historical ensemble and reproducibility

The earlier benchmark baseline is January 1981–December 2005; the primary comparative baseline is now January 1980–December 2004. The prespecified basin sample comprises Mississippi, Colorado (southwestern North America), Paraná–La Plata, Amazon, Danube, Nile, Zambezi, Mekong, Yellow River, Ganges–Brahmaputra–Meghna, Indus and Murray–Darling; Yenisei is a separate legacy benchmark. GRDC geometry checks passed for all 13, but independent outlet and boundary verification remains provisional. See [basin inventory](docs/BASIN_INVENTORY.md).

| Family | CMIP5 model | CMIP6 model | CMIP7 pilot |
|---|---|---|---|
| Canadian | CanESM2 (passed) | CanESM5 (passed) | CanESM6-0-MR (passed) |
| NCAR | CCSM4 (passed) | CESM2 (passed) | Not yet evaluated |
| GFDL | GFDL-ESM2M (passed) | GFDL-ESM4 (passed, gr1) | Not yet evaluated |
| MIROC | MIROC5 (passed) | MIROC6 (passed) | Not yet evaluated |
| Max Planck | MPI-ESM-LR (passed) | MPI-ESM1-2-LR (passed) | Not yet evaluated |
| Hadley | HadGEM2-ES (passed) | UKESM1-0-LL (passed) | UKESM1-3-LL (passed) |

The core CMIP5 and CMIP6 ensembles are fixed at six modeling families each, with CCSM4 and CESM2 representing NCAR. Model-family relationships are not exact one-to-one model equivalences.

CMIP5 uses r1i1p1 except CanESM2 (r2i1p1); CMIP6 uses r1i1p1f1 except UKESM1-0-LL (r1i1p1f2). CMIP6 atmospheric grids use gn except GFDL-ESM4 (provider-regridded gr1). No additional spatial interpolation is performed by the basin extractor. The finalized ensemble comprises 12 models, 312 basin-variable series and 93,600 monthly records including Yenisei.

CRU TS v4.09 tmp/pre supplies the 0.5-degree land observational reference. Native-calendar annual temperature means are day-weighted; precipitation totals sum monthly depths. Diagnostics include annual climatological bias, monthly climatology RMSE and annual interannual standard deviation. These are climatological evaluations, not paired forecast skill. Native-calendar precipitation comparisons may require calendar sensitivity analysis. See [observational validation](docs/OBSERVATIONAL_VALIDATION.md).

### Verified executions and open gates

- [CMIP5 five-model ensemble](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46499058948), plus CanESM2 reference suite.
- [CMIP6 CanESM5 pilot](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46449286115), [initial expansion](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46500683252) and [GFDL/Hadley recovery](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46518637694).
- [CRU TS extraction](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46363435648).
- [CMIP6 consolidation](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46573920086): 156 series, 46,800 months and 312 method-specific metric rows.
- [HadGEM2-ES daily recovery](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46584744927): successful historical-only monthly reconstruction on the native 360-day calendar for 1980–2004; no scenario splice.
- [Harmonized baseline](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46584778977): successful.
- [CMIP7 matched-family pilot](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46589261095): both model jobs successful.
- Permanent derived-output archiving, independent geometry verification and cross-generation scientific analysis remain open.

GitHub Actions downloads raw data temporarily and retains compact derived artifacts and provenance; workflow artifacts may expire and are not a permanent archive. Published results require pinned source versions, checksums, software environment and durable derived outputs.


## Harmonized historical baseline (1 December 2026)

The primary common period is now **1980–2004**, replacing 1981–2005 for the comparative analysis only. HadGEM2-ES historical daily records end in November 2005; both variables passed the 1980–2004 reconstruction. All 22 monthly coverage checks for the other eleven models passed. No scenario splicing, infilling or family exclusion is used. The earlier benchmarks and archives remain unchanged.

The [harmonized workflow](https://github.com/mjpuma/CMIP_RiverBasin/actions/workflows/harmonized-baseline.yml) runs 24 model-variable jobs and two CRU TS v4.09 jobs, including the 1971–1980 observational file. It requires 300 consecutive months per series, preserves native calendars, and consolidates only after every extraction succeeds. Target: 312 model-basin-variable series, 93,600 monthly records and 624 method-specific diagnostic rows, including the separate Yenisei benchmark. Outputs reside in results/harmonized; full-period workflow execution succeeded. Independent basin boundary verification and durable publication archiving remain open.

## Agricultural characterization status

**MapSPAM-based estimand (2 December 2026):** Agricultural characterization describes the published spatial allocations of MapSPAM 2020 v2r2, not an independent census of actual cultivation. Sum only valid reported quantities, weighted by basin overlap. An absent crop allocation contributes no reported quantity to the aggregate and to the fixed 46-category composition; this is an accounting convention, not an assertion that NoData is observed zero or that the crop is absent in reality. Preserve original masks and reported-allocation support separately. A basin with no reported positive harvested area has undefined diversity. Yield remains undefined at zero reported harvested area. Numerical verification is complete for the full-inventory conservation checks and original harvested-area conversion; source uncertainty and independent spatial validation remain limitations, not prerequisites for descriptive MapSPAM-based analysis. See [verification record](docs/MAPSPAM_VERIFICATION.md).

MapSPAM 2020 v2r2 supplies all 46 crop categories (including nonfood crops), production, harvested area and irrigated production for the 12 research basins. All 1,656 basin–country conservation checks passed; the original harvested-area raster comparison returned zero mismatches across 429,235,200 positions. Positive production with reported zero harvested area is entirely compatible with whole-hectare rounding. Report yield as production divided by harvested area (t/ha) and irrigation dependence as irrigated production divided by total production. No empirical typology classification is claimed yet.

## 1. Scientific objectives

- Estimate monthly basin-scale climate statistics using native model grids.
- Quantify sensitivity to grid resolution, basin boundaries, spatial weighting and missing data.
- Evaluate historical model performance against observations.
- Compare projected hydroclimatic changes, uncertainty and robustness across CMIP generations.
- Extend the framework to agricultural water availability and food-system climate risks.

Historical basin extraction, CRU TS comparison and CMIP6 consolidation are implemented and tested. Final cross-generation inference and future projection analysis remain research objectives.

## 2. Data sources and selection

| Source | Role | Current support |
|---|---|---|
| CMIP5 | Legacy climate simulations | ESGF historical monthly extraction and manual NetCDF; daily recovery experimental |
| CMIP6 | Historical and scenario simulations | Catalog and manual NetCDF interfaces |
| CMIP7 | Next-generation climate simulations | Successful historical matched-family pilot |
| CRU TS | Land temperature and precipitation | MATLAB and Python extraction |
| CMAP / GPCP | Gridded precipitation | MATLAB and Python extraction |
| GRDC / HydroBASINS | Watershed polygons | User-supplied vector data |

External data are not bundled. Retain generation, institution, model, experiment, ensemble member, grid, variable definition, frequency, dataset version, source URL and checksums. Each extraction must represent one model, member, variable and spatial grid. Do not concatenate different models as consecutive time steps.

CMIP6 discovery currently uses the Amon atmospheric table, variable_id, experiment_id and optional source_id, member_id and grid_label. CMIP7 uses frequency=mon, region=glb, variable_id, experiment_id, source_id, variant_label and grid_label; the default temperature branding is tavg-h2m-hxy-u. Other variables may require a different branding suffix. Non-atmospheric CMIP6 tables and CMIP5 discovery are not yet supported by the catalog CLI. Catalog discovery does not establish complete temporal coverage. Download requires a single matching catalog record and explicit source/member/grid; it can retrieve the entire historical dataset. Check archive size first.

## 3. Data harmonization

### 3.1 Spatial coordinates

xarray decodes CF NetCDF metadata and fill values. Inputs require one-dimensional latitude, longitude and time coordinates. Singleton extra dimensions are removed; other dimensions must be selected externally. Coordinates are sorted together with data, and longitude is normalized:

$$\lambda' = ((\lambda+180)\bmod 360)-180.$$

The result uses (time, lat, lon) dimensions. Duplicate spatial coordinates are rejected. Files are concatenated along time with exact non-time index alignment; fractional mode additionally checks agreement of computed weights. No spatial interpolation is performed.

### 3.2 Time and calendars

Native CF calendars are retained, including non-Gregorian calendars supported by cftime. Following chronological sorting, consecutive records must differ by one in the monthly index

$$k(t)=12Y(t)+M(t).$$

Missing or duplicate months raise an error. Inclusive start/end year filters are available. Requested endpoint completeness is not automatically enforced: verify first month, last month and total count independently. Historical and scenario segments must have consistent calendar, grid and variable definitions; metadata compatibility beyond the implemented checks is the analyst's responsibility.

### 3.3 Units

| Conversion | Assumed input | Output |
|---|---|---|
| none | Native units | Unchanged |
| daily-to-monthly | mm/day | Rate multiplied by days in native month |
| flux-to-monthly | kg m⁻² s⁻¹ water flux | Flux multiplied by 86,400 and days in native month; mm/month |
| kelvin-to-celsius | K | K minus 273.15 |

The water conversion assumes 1 kg m⁻² corresponds to 1 mm liquid water. Unit assumptions are not automatically checked. CMAP/GPCP default to daily-to-monthly; CRU and CMIP retain native units by default. Check input metadata and avoid double conversion. Fluxes, state variables and accumulations must be interpreted separately.

## 4. Spatial methodology

### 4.1 Watershed geometry

Vector features must have a defined CRS and are transformed to EPSG:4326. All features are unioned by default; --feature-index selects a zero-based row. The named basin selection tool dissolves features matching a case-insensitive attribute value. For reproducibility retain polygon source, version, basin ID, outlet, checksum and independent reference area. HydroBASINS upstream traversal is not implemented; users must construct a full upstream union externally if needed. Bounding boxes may be used for center-based regional analysis, but are not watershed substitutes.

### 4.2 Center-based method

Let $X_i(t)$ denote the value of grid cell $i$ at time $t$, $\phi_i$ its latitude, $m_i$ the binary center-in-basin mask, and $q_i(t)$ an indicator of nonmissing data. The legacy-style estimate is

$$\overline{X}_{B,c}(t)=\frac{\sum_i m_i q_i(t)\cos(\phi_i)X_i(t)}{\sum_i m_i q_i(t)\cos(\phi_i)}.$$

The cosine approximates relative area on a regular angular grid; it is not exact on irregular grids. Polygon boundary intersections are included. The center method is the current default for backward compatibility.

### 4.3 Fractional-area method

Let $C_i$ be a cell polygon, $B$ the basin polygon and $A(\cdot)$ area. Calculate

$$A_i=A(C_i),\qquad f_{i,B}=\frac{A(C_i\cap B)}{A(C_i)},\qquad w_i=A_i f_{i,B}.$$

The basin-weighted estimate is

$$\overline{X}_{B,f}(t)=\frac{\sum_i q_i(t)w_i X_i(t)}{\sum_i q_i(t)w_i}.$$

Cells are constructed from explicit CF latitude and longitude bounds; bounds are not inferred. Coordinate bounds are reordered consistently with normalized centers and longitude endpoints are unwrapped relative to their respective centers. The analysis is cropped to cells intersecting the basin bounding extent. Cell and intersection areas are estimated by projecting geographic geometries to EPSG:6933 (global equal-area). This is a projected-area estimate, not an exact geodesic integration or model-provided areacella. Fractions are clipped to [0,1]. Nonfinite or invalid bounds, empty or invalid polygons and zero overlap are rejected. Selected cells beyond 86° latitude, wrapped longitude cells, antimeridian-crossing and very wide polygons are unsupported by the current implementation. Curvilinear and unstructured grids are not supported.

The benefit is reduced sensitivity to binary boundary inclusion on coarse grids; fractional weighting does not recover subgrid physical variability, resolve model biases or guarantee an accurate watershed water balance.

### 4.4 Missing-data coverage and quality control

The fractional workflow reports valid-area coverage:

$$c_B(t)=\frac{\sum_i q_i(t)w_i}{\sum_i w_i}.$$

Missing data are excluded from the numerator and denominator of the mean, not treated as zeros. If no valid weight remains, the estimate is missing. Coverage is relative to represented basin overlap, not necessarily the complete reference watershed. Independently compare summed overlap area to the basin polygon area:

$$R_A=\frac{\sum_i w_i}{A(B)}.$$

Area closure near unity is expected for complete nonoverlapping grid coverage; deviations require investigation. The generic extraction CLI reports coverage; the audited basin suite enforces area closure between 0.98 and 1.02 and minimum valid-area coverage of 95%. Precipitation volume requires complete coverage and a conservation check.

## 5. Temporal diagnostics and projected change

The existing period comparison script selects inclusive year ranges and selected calendar months, then takes an unweighted mean of available monthly values at each grid cell:

$$\mu_{i,P}=\frac{1}{N_{i,P}}\sum_{t\in P,\ q_i(t)=1}X_i(t),\qquad \Delta X_i=\mu_{i,P_2}-\mu_{i,P_1}.$$

Outputs contain period1, period2 and difference maps. It does not presently implement day-weighted annual means, seasonal precipitation totals, DJF season-year assignment, trends, extremes, significance tests or ensemble statistics. In particular, averaging monthly precipitation totals is not equivalent to a seasonal total.

### Planned diagnostics

For state variables, aggregate monthly means with native-calendar day weights; for accumulated precipitation sum the monthly totals over complete periods. For monthly mean fluxes, integrate over the appropriate elapsed seconds. Define cross-year seasons explicitly and reject incomplete periods. For basin-scale period changes use the same spatial mask and temporal completeness policy in each period. Absolute changes are the primary metric; percentage changes require a meaningful nonzero reference and explicit denominator thresholds. Daily extremes require daily data and are not inferable from monthly averages.

## 6. Cross-generation research design

The comparison unit is a model, not an individual realization. Aggregate members within models before assigning equal model weight, or report an explicitly justified alternative. Shared model genealogy can reduce effective ensemble independence; document model families and perform sensitivity analysis.

Use common historical reference periods where archive coverage permits and harmonize variable semantics. Compare model output and observations on compatible spatial and temporal supports, report observational disagreement, and distinguish model evaluation from future projection uncertainty.

Scenario names alone do not establish equivalent forcings across CMIP generations. Use matched global warming levels where feasible. For each model/member, define a global mean surface-air-temperature anomaly relative to a common reference period, a smoothing window, threshold-crossing convention and corresponding basin evaluation window. Report the sample of eligible models, treatment of noncrossing runs and sensitivity to reference-period definitions. Warming-level analysis is not implemented yet.

Report ensemble median/mean, quantiles, model counts and sign agreement, distinguishing internal variability, between-model spread and scenario uncertainty. Avoid claiming that narrower spread necessarily implies higher accuracy.

## 7. Installation and reproducible usage

From repository root:

    python -m venv .venv
    source .venv/bin/activate
    pip install -r python/requirements.txt
    python -m pytest python

The dependencies are currently minimum-version or unpinned requirements, not a fully locked environment. Record Python and installed package versions for published results.

### Discover CMIP7 historical temperature

    python python/cmip_catalog.py --project CMIP7 --variable tas --experiment historical --output results/cmip7_tas_catalog.json

Inspect returned metadata before selecting a model/member/grid. The initial live query returned no results; absence of a match is not proof that the archive has no relevant data.

### Select a watershed from a locally acquired vector layer

    python python/select_basin.py basins.shp --field FIELD --name NAME --source-version VERSION --output results/yenisei.geojson

Replace uppercase placeholders with the actual source field, feature name and release version. Check outlet and area before use.

### Extract a historical basin time series

    python python/riverbasin.py historical.nc --variable tas --shapefile results/yenisei.geojson --weighting fractional --start-year 1981 --end-year 2010 --output results/yenisei.nc

Use multiple input files for a single simulation as needed. This command is illustrative, not a claim that those files are present. Repeat with --weighting center to assess method sensitivity. Explicit bounds are required for fractional mode.

### Compare periods and plot

    python python/cmip5_basin.py results/historical_future.nc --period1 1981 2010 --period2 2071 2100 --output results/change.nc
    python python/plot_basin.py results/yenisei.nc --output results/map.png

The period comparison requires an extraction spanning both requested periods. Output parent directories for plotting and period comparison should already exist. The historical-future wrappers require at least two input files; generic extraction supports historical-only inputs.

## 8. Output schema

| NetCDF field | Dimensions | Description |
|---|---|---|
| clim_grid | time, lat, lon | Masked native-grid values |
| clim_var_ave | time | Spatially weighted mean |
| basin_mask | lat, lon | Binary inclusion or positive fractional overlap |
| cell_area | lat, lon | Projected area in m²; fractional mode |
| basin_fraction | lat, lon | Fraction of each cell in basin; fractional mode |
| valid_area_fraction | time | Valid represented overlap fraction; fractional mode |

Global attributes record weighting method, source variable and source file names. Additional experiment metadata, polygon provenance, package versions and checksums must be retained separately. Fractional mode crops to basin extent; center mode retains the full grid. Output is NetCDF rather than legacy MATLAB MAT format.

## 9. Validation strategy and status

| Validation gate | Status |
|---|---|
| Synthetic coordinate alignment, leap-month conversion, missing-value means, fractional overlap and catalog facet tests | Passed in GitHub Actions |
| Live CMIP7 catalog discovery | First query unsuccessful (NoSearchResults) |
| Verified watershed polygon and independent area closure | CMIP5 Yenisei: closure 1.0000000000088471 |
| Real model dataset ingestion and calendar/unit verification | Five CMIP5 and six CMIP6 models passed both variables |
| MATLAB–Python numerical comparison | Pending |
| Cross-generation analysis and observational benchmarking | CRU extraction and six-model CMIP6 consolidation passed; final comparison pending |

The verified Yenisei CMIP5 benchmark uses CanESM2 r2i1p1 historical tas and pr, 1981–2005 (300 records per variable), and both center-based and fractional methods. Check source metadata, units, area closure, valid coverage, monthly means, seasonal climatology and independent numerical reproduction. Compare differences attributable to corrected coordinate alignment or weighting separately from implementation errors.

Legacy MATLAB code requires external datasets, Mapping Toolbox and dependencies including coswt. It has received static bug fixes but has not been fully runtime-validated. The Python port does not yet reproduce all legacy elevation analyses, correlation statistics, ensemble plots, map overlays or observational comparisons.

CI: [Python test results](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46311031500); [initial live catalog run](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46311031477). The latter installed its dependency successfully but failed during catalog search.

## 10. Repository organization and further documentation

- Root MATLAB scripts: historical CMIP5 and observational workflow.
- python/riverbasin.py: generic extraction CLI and center/fractional workflow.
- python/basin_weights.py: CF cell bounds and fractional-area weighting.
- python/cmip_catalog.py: CMIP6/7 discovery and controlled retrieval.
- python/select_basin.py: named polygon extraction.
- python/cmip5_basin.py and plot_basin.py: period means and visualization.
- python/test_*.py: synthetic tests.
- .github/workflows/: automated tests and live discovery.
- [Yenisei benchmark protocol](docs/YENISEI_BENCHMARK.md)
- [Data acquisition](docs/DATA_ACQUISITION.md)
- [Development roadmap](docs/ROADMAP.md)
- [Python documentation](python/README.md)

## 11. External resources

- [WCRP CMIP](https://wcrp-cmip.org/)
- [CMIP7 guidance](https://wcrp-cmip.github.io/cmip7-guidance/latest/CMIP7/Guidance_for_users/)
- [intake-esgf](https://github.com/esgf2-us/intake-esgf)
- [CF conventions](https://cfconventions.org/)
- [GRDC Major River Basins](https://grdc.bafg.de/products/basin_layers/major_rivers/index.html)
- [HydroBASINS](https://www.hydrosheds.org/products/hydrobasins)

Cite the original model and observation datasets, watershed products and the specific software commit used in any publication. This is research software in development, not a validated operational hydrological forecast product.

### CMIP5 live regression and precipitation benchmark

Reference: [verified temperature summary](benchmarks/yenisei_cmip5_tas.json), transcribed from benchmark #3 logs. The temperature run now checks this reference at relative and absolute tolerance 1e-6. The CMIP5 benchmark uses the US ESGF catalog only and requires CanESM2 r2i1p1; missing reference data fail rather than silently switching members.

    python python/yenisei_benchmark.py --project CMIP5 --variable tas
    python python/yenisei_benchmark.py --project CMIP5 --variable pr

Precipitation uses native-calendar monthly flux integration (kg m-2 s-1 to mm/month). Fractional overlap area times depth in meters gives monthly basin precipitation volume in m3; complete coverage is required. Annual totals sum all twelve months. This is precipitation input volume, not discharge or runoff. Precipitation outputs are stored separately in results/yenisei_cmip5_pr. Regression checks, optimized retrieval and precipitation calculations have passed live execution.
