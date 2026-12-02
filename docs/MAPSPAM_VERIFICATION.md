# MapSPAM 2020 v2r2 verification record

**2 December 2026 — methodological decision recorded.** The numerical extraction is validated; descriptive indicators characterize the published MapSPAM allocations. This record separates observed findings from hypotheses.

## Verified numerical evidence

| Test | Evidence | Finding |
|---|---|---|
| Four-crop conservation | [Run 46751697872](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46751697872) | 144/144 passed |
| Full crop inventory conservation | [Run 46786755986](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46786755986) | 1,656/1,656 passed |
| Grid and mask audit | [Run 46812794138](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46812794138) | 46 bands, EPSG:4326, 2160 × 4320; maximum coordinate discrepancy 2.6174e-7 degrees; no positive production with missing harvested area |
| Discrepancy mass | [Run 46814175155](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46814175155) | Production with explicitly zero harvested area accounts for less than 0.016% of basin total production mass in each of 12 basins |
| Original release documentation | [Run 46816765591](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46816765591) | Readme dated 22 April 2026 retrieved; yield kg/ha. Production CSV archive access failed; harvested-area CSV signature verified only |
| Rounding diagnostic | [Run 46863606211](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46863606211) | All affected crop-cell combinations testable and compatible with implied area at most 0.5 ha; zero exceptions |
| Upstream code discovery | [Run 46887002003](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46887002003) | Related mapspamc code located; exact global production implementation not established |

For positive production P (tonnes), positive yield Y (kg/ha) and reported harvested area zero:

$$
H^{implied}=1000P/Y.
$$

All tested cases satisfy the nearest-whole-hectare rounding interval. This supports rounding but does not uniquely identify the generating operation: truncation is also compatible. No areas are reconstructed or substituted. Basin aggregate mass fractions do not guarantee small crop-specific error.

## Upstream source evidence

The inspected [mapspamc combine_results.R](https://github.com/michielvandijk/mapspamc/blob/50fad9414dada455d1097d091b1a2c9dec0056cb/R/combine_results.R) filters harvested area with `filter(ha > cut)`, default cut 0.0001 ha. The [create_all_tif.R](https://github.com/michielvandijk/mapspamc/blob/50fad9414dada455d1097d091b1a2c9dec0056cb/R/create_all_tif.R) generates maps for allocated crop/system combinations. The [create_tif helper in utils.r](https://github.com/michielvandijk/mapspamc/blob/50fad9414dada455d1097d091b1a2c9dec0056cb/R/utils.r) left-joins crop-specific allocations onto the grid, so unmatched rows become NA before rasterization. This is a verified mechanism in the inspected related model, not proof that the global v2r2 release used the identical implementation or cutoff.

The [CGIAR conversion recipe](https://github.com/CGIAR-Climate-Data-Hub/cdh-data-pipeline/blob/main/recipes/mapspam.py) specifies Dataverse DOI 10.7910/DVN/SWPENT version 6.0, 46 crops and original single-band GeoTIFF archives. The [COG writer](https://github.com/CGIAR-Climate-Data-Hub/cdh-data-pipeline/blob/main/src/cdh_data_pipeline/cog.py) copies source band arrays using rasterio read/write and inherits the first source profile (including NoData). It does not explicitly replace missing values with zero. This is evidence from inspected current code, not a byte-for-byte verification of the published conversion run; differing per-band masks or sentinels must still be tested.

## Original verification plan (historical record)

1. Compare actual original release rasters to COG native-resolution values and validity masks by crop, checking dimensions, CRS, grid corners, NoData, archive names and checksums. No interpolation.
2. Establish whether NoData represents no modeled allocation on a documented model domain, and distinguish unavailable inputs/unsolved regions. A sparse modeled allocation is not evidence of true absence on the ground.
3. Reconcile national totals against matched source statistics using the correct commodity grouping, reporting reference period and administrative boundary conventions. FAOSTAT comparison is a consistency test, not independent ground truth if used by SPAM.
4. Retain source values; if sparse allocation is verified, encode derived modeled zeros separately from unknown values, with provenance and explicit domain support. Yield remains undefined for zero harvested area.
5. Recompute diversity with a fixed 46-category universe and document uncertainty and sensitivity. Do not reinstate prior rankings until these gates are met.

Remaining limitations (not blockers to descriptive MapSPAM accounting): original production CSV returned non-ZIP content; original global model post-processing version not identified; national reconciliation not completed. Empirical classification remains pending. No imputation authorized.

## Direct original harvested-area equivalence — completed 2 December 2026

[Run 46888326998](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46888326998) successfully compared every native-resolution cell in all 46 original all-technology harvested-area rasters to the COG bands (46 × 2160 × 4320 = 429,235,200 positions). Zero effective validity-mask mismatches, zero valid-value mismatches, maximum absolute valid-value difference zero; explicit zero counts identical. The original NaN sentinel in some crop layers and numerical sentinel in others produced equivalent effective finite-value support. The largest reported affine corner displacement was approximately 2.618e-7 degrees. The archive manifest and per-crop comparisons are in [artifact 15608087951](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46888326998/artifacts/15608087951).

This establishes harvested-area conversion equivalence, not the meaning of original missing values, and does not establish equivalence for production, yield or irrigation. The exact source release output-generation procedure remains unresolved. No source values changed.

## Adopted estimand and scope — 2 December 2026

**MapSPAM-based estimand (2 December 2026):** Agricultural characterization describes the published spatial allocations of MapSPAM 2020 v2r2, not an independent census of actual cultivation. Sum only valid reported quantities, weighted by basin overlap. An absent crop allocation contributes no reported quantity to the aggregate and to the fixed 46-category composition; this is an accounting convention, not an assertion that NoData is observed zero or that the crop is absent in reality. Preserve original masks and reported-allocation support separately. A basin with no reported positive harvested area has undefined diversity. Yield remains undefined at zero reported harvested area. Numerical verification is complete for the full-inventory conservation checks and original harvested-area conversion; source uncertainty and independent spatial validation remain limitations, not prerequisites for descriptive MapSPAM-based analysis. See [verification record](MAPSPAM_VERIFICATION.md). National reconciliation, exact export-code identification and additional original-variable comparisons remain supplementary checks. This decision supersedes the earlier suspension of descriptive structural indicators; it does not establish real-world absence or authorize empirical typology classification.
