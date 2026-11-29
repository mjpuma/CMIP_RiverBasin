# Generation-independent data foundation

## Development order

CMIP5 is the initial development and validation archive. CMIP6 and CMIP7 are subsequent portability targets. The original MATLAB implementation is historical context, not a requirement to recover identical input data. No further automatic CMIP7 benchmark retries while establishing CMIP5.

## Core data selection

- Climate simulations: original native-grid monthly historical NetCDF from ESGF, retaining dataset identifiers, versions, calendars, coordinate bounds, checksums and model/member identifiers. No bias-corrected or downscaled products in the primary experiment.
- Watersheds: versioned GRDC Major River Basins as the first candidate; HydroBASINS as a more granular alternative requiring upstream catchment aggregation and independent outlet/area verification. Freeze one geometry version for all generations; do not mix polygons in comparisons.
- Observational temperature: CRU TS, land-only monthly temperature; record release, coverage and station support. Precipitation: GPCC monthly gauge-based analysis and GPCP monthly satellite/gauge analysis, accounting for their differing grids, coverage and errors.
- ERA5: supplementary reanalysis, not independent ground truth. Record product and version and account for assimilated observations.
- Common comparison: January 1981–December 2005 (300 months). Retain native calendars and use consistent temporal definitions. Day-weight annual means and integrate precipitation flux using each model's actual month length.
- Native-grid fractional overlap is the primary basin aggregation; cosine-latitude center weighting is a sensitivity test. Reject unsupported grid geometries, incomplete periods and insufficient coverage. Observational comparisons must use consistent land/water support and report missing area.

## Model selection before outcomes

First benchmark candidate: CanESM2. A failed archive retrieval does not imply poor climate performance. If unavailable, record the reason and select another candidate from the verified catalog based on coverage, access, grid compatibility and availability of required variables, before inspecting temperature or precipitation results.

Candidate institutional/model families for subsequent comparisons (not one-to-one genealogy claims):

| Family | CMIP5 | CMIP6 | CMIP7 |
|---|---|---|---|
| CCCma | CanESM2 | CanESM5 | CanESM5-1 / CanESM6-0-MR |
| CNRM | CNRM-CM5 | CNRM-CM6-1 | CNRM-ESM2-1e |
| ACCESS | ACCESS1-3 | ACCESS-ESM1-5 | ACCESS-ESM1-6 |
| Met Office | HadGEM2-ES | UKESM1-0-LL | UKESM1-3-LL / UKCM2-0-LL |
| MIROC | MIROC5 | MIROC6 | To verify |
| MPI | MPI-ESM-LR | MPI-ESM1-2-LR | To verify |

Model names are candidate relationships, not verified availability across variables or evidence of identical architecture. Verify genealogy against model documentation. Report all eligibility failures; do not select based on agreement with observations. Use equal model weights for initial comparisons, separate internal variability from structural differences, and account for family dependence in ensemble inference.

## Gates

1. One CMIP5 temperature dataset with complete 300-month coverage, validated basin geometry, area closure and finite means.
2. CMIP5 precipitation with explicit flux conversion, calendar handling and corresponding numerical tests.
3. Observational benchmark and coverage harmonization.
4. Expand CMIP5 models and basins using the same contract.
5. Port validated acquisition and numerical processing to CMIP6, then CMIP7.

Run status and result artifacts are the evidence of completion; this protocol does not establish data retrieval or validated numerical results.
