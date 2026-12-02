# River Basin Food-System Typology: Pilot Results and Scientific Assessment

**Exploratory results report · 2 December 2026 · 12 research basins · 2020 structural snapshot**

**Status.** MapSPAM 46-crop extraction, geographic and crop conservation audits, GHS-POP population, diversity decomposition, productive-capacity analysis and the atlas have completed automated checks. These establish internal accounting, not independent data-product validation. [Atlas run](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46935462345) · [Full atlas artifact](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46935462345/artifacts/15635253414).

## Executive assessment

The 12 pilot basins differ across **absolute agricultural scale**, **reported agricultural area/output relative to modeled resident population**, and **crop composition and its spatial differentiation**. These indicators should not be merged into one resilience, food-security or self-sufficiency ranking.

- **Ganges–Brahmaputra–Meghna** has the largest modeled resident population (**780.5 million**) and reported harvested area (**95.7 million ha**) among the pilot basins, but only **1,226 reported harvested m² per resident**.
- **Murray–Darling** has the largest harvested area per resident (**50,729 m²**), reflecting both substantial farming and its small basin resident denominator (**2.23 million**); it does not establish food abundance or self-sufficiency.
- **Nile** has an exceptional pooled effective crop diversity (**gamma 12.81**), driven in part by **between-jurisdiction compositional differentiation (beta 2.24)** rather than universally high within-jurisdiction diversity (**alpha 5.72**).
- **Mississippi and La Plata** have comparatively high harvested area per resident (**8,847** and **6,917 m²**, respectively), but lower gamma diversities (**3.31** and **3.65**). Productive scale and crop diversity measure distinct properties.
- **Colorado** has the lowest reported harvested area per resident in this sample (**363 m²**). It is not a valid measure of food import dependence without flow and utilization data.

## Methods and interpretation

MapSPAM 2020 v2r2 provides 46 published crop categories **including nonfood categories**, reported harvested areas and production; the source describes modeled spatial allocations, not independently observed local farm totals. GHS-POP R2023A (2020) provides modeled residents per geographic 30-arcsecond cell. The pilot uses 12 audited GRDC-based basin geometries and their jurisdiction intersections. Numerically conserved fractions include an unassigned boundary residual. Alpha is order-two Hill diversity within jurisdictions weighted by reported harvested area; gamma is the pooled basin-wide order-two diversity; beta = gamma/alpha. Beta approximately 1 for single-jurisdiction cases is **partly a partition-construction property**, not evidence of no subbasin specialization.

All 12 population and support closures passed; MapSPAM crop and diversity reconciliation also passed. These are numerical consistency checks, not uncertainty bounds. Harvested area sums cropped hectares (possibly more than physical land under multiple cropping). Summed crop production mass aggregates unlike commodities, including nonfood categories, and **cannot** be equated with available dietary calories, consumption or nutritional capacity.

## Comparative results

| Basin | Population (million) | Harvested area (million ha) | Harvested m²/resident | Reported production kg/resident | Alpha | Beta | Gamma |
|---|---:|---:|---:|---:|---:|---:|---:|
| Murray–Darling | 2.23 | 11.29 | 50,729 | 11,568 | 3.35 | 1.00 | 3.35 |
| Mississippi | 82.92 | 73.36 | 8,847 | 5,852 | 3.20 | 1.03 | 3.31 |
| La Plata | 116.74 | 80.75 | 6,917 | 7,963 | 3.47 | 1.05 | 3.65 |
| Amazon | 34.17 | 18.88 | 5,526 | 2,745 | 2.97 | 1.19 | 3.52 |
| Danube | 77.91 | 22.29 | 2,861 | 1,728 | 4.82 | 1.12 | 5.39 |
| Mekong | 62.16 | 17.50 | 2,816 | 2,071 | 2.66 | 1.10 | 2.92 |
| Zambezi | 50.62 | 9.34 | 1,845 | 732 | 4.43 | 1.09 | 4.85 |
| Nile | 294.83 | 50.44 | 1,711 | 604 | 5.72 | 2.24 | 12.81 |
| Yellow River | 133.91 | 17.64 | 1,317 | 1,292 | 6.04 | 1.00 | 6.04 |
| Ganges–Brahmaputra–Meghna | 780.53 | 95.68 | 1,226 | 791 | 5.18 | 1.27 | 6.55 |
| Indus | 237.26 | 25.70 | 1,083 | 699 | 4.47 | 1.04 | 4.64 |
| Colorado | 13.35 | 0.48 | 363 | 399 | 5.67 | 1.17 | 6.61 |

### Nile differentiation

The Nile's beta of **2.24** exceeds the next largest pilot value (Ganges–Brahmaputra–Meghna **1.27**). Harvested-area contributions are Sudan **37.2%**, Ethiopia **16.5%**, Uganda **14.9%**, and Egypt **9.0%**. Their dominant reported categories differ: Sudan (sorghum), Ethiopia (other cereals), Uganda (plantain), and Egypt (wheat). Pooling heterogeneous portfolios increases gamma. These results do not establish whether the system is operationally resilient, given unknown trade integration, substitutions and shock correlation.

### Exploratory associations (n = 12)

Spearman rank coefficients from the atlas: harvested area/resident versus aggregate production mass/resident **rho +0.91**; harvested area/resident versus gamma **rho −0.71**; aggregate production mass/resident versus gamma **rho −0.78**; resident population versus harvested area **rho +0.78**. The harvested-area/gamma association remains negative when excluding Murray–Darling (**approximately −0.67**) or the Nile (**approximately −0.73**). These are descriptive correlations for a selected sample, not causal or globally generalizable estimates.

## Review of the seven-figure atlas

1. **Basin-scale indicators:** informative, but Murray–Darling dominates per-resident linear axes. Supply log-scale or inset versions for comparison.
2. **Alpha/beta/gamma bars:** scientifically useful first figure; display numbers of jurisdictional partitions and emphasize beta's dependence on partition granularity.
3. **Diversity–capacity scatter:** useful exploratory hypothesis generator; labels overlap at low x-values. Use label repulsion or faceting.
4. **Nile contributions:** supports the transboundary-composition finding; add a jurisdiction-by-crop heatmap and expand abbreviated crop codes.
5. **Three watershed maps:** actual audited basin polygons are used, which is preferable to points. The plate carrée blank-background rendering, small labels and non-equal-area appearance need cartographic improvement. The capacity color scale is compressed by Murray–Darling.

## Scientific limits

The pilot does not determine regional food demand, dietary calories, production devoted to food, feed or seed, agricultural trade, local consumption, stocks, poverty, access, or resilience. For eventual national self-sufficiency and import-dependence analysis, the correct link is basin–country crop production → country-wide production and utilization accounts → national imports, exports, stocks, feed/seed/processing and food demand; basin output alone cannot define national self-sufficiency. Population is modeled, not independently validated against basin censuses. Geographic cell-overlap fractions approximate rather than exactly represent geodesic area fractions. A 2020 agricultural snapshot should not be treated as the food-system structure of the 1980–2004 CMIP climatology.

**Decision:** the base model is sufficiently complete for a documented pilot and repository separation. The national jurisdiction is the intentional analytical partition: policy authority, trade restrictions, import dependence and food-system governance largely operate at country level. Do **not** replace the country-based analysis with hydrographic subbasin partitions merely to harmonize beta. Instead, report jurisdiction counts, size weighting, and assigned-versus-unassigned sensitivity; beta comparisons should be interpreted as differentiation between jurisdictions, not an intrinsic partition-invariant basin property.

## Priorities before separation

1. Improve atlas maps and contrast among low-capacity basins; add clearer Nile crop-composition graphics.
2. Freeze CSVs, figures, geometry IDs, source versions and passing workflow IDs. Keep the basin–country partition intact, audit national attribution and country-code crosswalks, and retain both assigned-only and full-coverage sensitivities.
3. Create a separate RBFST repository and export a stable, versioned basin-ID/geometry/indicator interface for subsequent coupling to CMIP climate analysis.

## Reproducibility

- [MapSPAM full 46-crop run](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46786755986)
- [Diversity partition](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46891356294)
- [Population integration](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46934153172)
- [Productive capacity](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46935244352)
- [Atlas and figures](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46935462345)
- See [FOOD_SYSTEM_TYPOLOGY.md](FOOD_SYSTEM_TYPOLOGY.md) and [MAPSPAM_VERIFICATION.md](MAPSPAM_VERIFICATION.md) for methodology and independent numerical checks.

## Next stage: basin–country accounting (framework name provisional)

National political jurisdictions are **deliberate** analytical units, not an arbitrary spatial partition to be replaced by subbasins. The next-stage bridge is implemented by [country_accounting_bridge.py](../python/country_accounting_bridge.py), which exports basin–country crop contributions, shares of basin residents, a country-boundary code audit and an explicitly **unvalidated** template for later national production and trade joins. Its source geometry key is Natural Earth's `ADM0_A3`; `ISO_A3` is only a candidate crosswalk. Missing, disputed and residual geometries require explicit resolution before FAOSTAT joins.

The country bridge expresses fractions of *basin* production attributable to each jurisdiction. It does **not** estimate shares of the jurisdiction's *total national production*, self-sufficiency or import dependence: national denominators and commodity definitions are not yet linked. The 12 selected basins do not constitute a nonoverlapping global or national basin inventory. Avoid aggregating their intersection totals to claim complete national agricultural coverage.

The current title, *River Basin Food-System Typology (RBFST)*, is a **working label**, not an endorsed project or repository name. A later naming decision should preserve the coupled watershed–national-jurisdiction focus.

## Existing national data infrastructure to reuse

The next national-accounts stage should **reuse existing source pipelines**, not independently rebuild FAOSTAT ingestion:

- [AgRichterScale FAOSTAT snapshot audit](https://github.com/mjpuma/AgRichterScale/blob/main/docs/FAOSTAT_SNAPSHOT_FINDINGS.md): documented FAOSTAT Production Crops and Livestock normalized bulk snapshot with wheat (15), rice (27), maize (56), and cereals-primary (1717), harvested area (5312), production (5510), and yield (5412), through 2024. The 545 MB normalized CSV was found in a *local sibling FoodShockCascadeModel cache*, not committed to AgRichterScale. Avoid suggesting it is available for direct GitHub Actions download. Commodity 1717 overlaps the individual cereals and must not be summed with them.
- [AgRichter territorial continuity audit](https://github.com/mjpuma/AgRichterScale/blob/main/docs/FAOSTAT_BOUNDARY_AUDIT.md): review of code changes and country splits (including Sudan/South Sudan 2012), to inform crosswalk reconciliation and historical extensions.
- [SHEAF FAOSTAT trade adapter](https://github.com/mjpuma/sheaf-model/blob/main/inputs/pipelines/data_faostat.py) and [network provenance](https://github.com/mjpuma/sheaf-model/blob/main/data/faostat_network/PROVENANCE.txt): processed export-to-importer matrices and conversion table. The bundled wheat, maize and rice reference networks average **2019–2021**, while the structural MapSPAM and population snapshots are 2020.
- [SHEAF USDA PSD inputs](https://github.com/mjpuma/sheaf-model/tree/main/data/usda_psd): production, utilization and stock components for wheat, maize and rice. SHEAF deliberately does **not** use residual FAOSTAT food-balance quantities as measured inventory stocks.

**Integration rules:** map Natural Earth de facto `ADM0_A3` geometry keys to independently verified FAOSTAT numerical area codes and ISO3, record unmatched/disputed territories explicitly, and distinguish the FAOSTAT QCL production snapshot from the FAOSTAT bilateral-trade matrices and USDA PSD stock accounting. Prefer 2020 or 2019–2021 comparison windows, with year labels visible. Do not divide basin crop production by a national production total until crop definitions (e.g. paddy versus milled rice), source year and units reconcile. Trade networks represent country-to-country flows, **not observed basin-to-basin or basin-to-market transport**. Country-level import dependence and national supply composition need additional denominator and utilization validation.

The [basin–country bridge workflow](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46938867254) passed. Its exported numerical shares are within-basin contributions; national production shares and self-sufficiency remain deliberately undefined pending source integration.

## Implementation update: baseline grain trade context

A [new adapter](../python/national_trade_context.py) joins the verified 2020 basin–country production data for wheat, maize and rice to the existing **SHEAF 2019–2021 averaged bilateral reference networks**. It uses the SHEAF country conversion table, retains unmapped exporter/importer labels in an audit, excludes same-country entries in cross-border summaries, and exports the cleaned mapped exporter-to-importer networks and nation-specific trade-network context.

**Measurement guardrails.** SHEAF's source network E0 is explicitly described as **unit-agnostic until rescaled to a production or trade total**. Its inbound-to-(inbound+outbound) network-weight ratio, where available, is a *descriptive directional weight ratio*, not a measured national import-dependency ratio. All national supply and basin-share-of-national-production fields remain undefined, pending a matched FAOSTAT QCL national denominator. 2019–2021 averaged network context is close to but not identical to the MapSPAM 2020 snapshot. No route allocation from particular basins to importers is attempted.

The high-priority next input is a reproducibly accessible, audited 2020 QCL national **production** export from the existing AgRichter/FoodShockCascadeModel pipeline. After that, country by crop, calculate basin-share-of-national-production for individually validated commodity and territorial matches, with uncertainty and unmatched rows retained. National self-sufficiency requires consumption/utilization and stock data and should be a separate stage.

## Country-code compatibility decision (2 December 2026)

**Do not modify AgriMate–SHEAF's established mapping.** It is a fixed model interface. The watershed–national analysis exports the source identifiers independently (Natural Earth de facto ADM0_A3, candidate ISO3, FAOSTAT area code, historical/source identity) and uses explicit, versioned, *source-specific adapters* for SHEAF, AgRichter and FoodShockCascadeModel.

Three existing sources have different strengths: [SHEAF's fixed conversion table](https://github.com/mjpuma/sheaf-model/blob/main/data/faostat_network/country_conversion_table.csv) maps legacy FAOSTAT, ISO3 and USDA labels; [FoodShockCascadeModel's exchange lookup](https://github.com/mjpuma/FoodShockCascadeModel/blob/master/outputs/export_for_partners/country_lookup_ISO3_FAO.csv) records explicit FAOSTAT/M49/ISO3/PSD crosswalks and national successor notes; [AgRichter's mapping tests](https://github.com/mjpuma/AgRichterScale/blob/main/tests/unit/test_country_codes.py) guard the nontrivial ISO3-to-FIPS differences used in SPAM data. AgRichter also audits historical FAOSTAT area splits.

**Identical numbers are not equivalent identifiers across systems.** The trade importer column `276` means *Sudan* in the post-2012 FAOSTAT crosswalk used by FoodShockCascadeModel (`SDN`, FAOSTAT 276), while the M49 country code 276 means *Germany* (`DEU`), whose FAOSTAT code is 79. The older SHEAF conversion table lists Sudan with FAOSTAT 206 (the former territory) while recognizing South Sudan separately. For 2019–2021 trade, the explicit supplemental FoodShock FAOSTAT code lookup can resolve the previously unmatched 276 without changing the SHEAF conversion file. The new [trade-adapter implementation](../python/national_trade_context.py) records supplemental importer mappings and disagreements in `crosswalk_compatibility_audit.json`; it **never** silently overwrites an existing SHEAF mapping.

For future coupling, prefer an exchange schema carrying `iso3`, `faostat_area_code`, `m49_code`, `natural_earth_adm0_a3`, `valid_years`, `source_id_system`, and `match_status`; identify disputed, historical and split jurisdictions before aggregation. Do not collapse sovereign entities or trade nodes on the basis of a name string.

## Follow-on: national grain production denominator benchmark (provisional)

The previously unlinked network jurisdiction was identified from the **actual trade-context artifact** as the **Zambezi–Angola** intersection (`zambezi__AGO`), with mapped ISO3 `AGO` but no import or export network weights. It is **not** an invalid country code or evidence of zero trade. The source keeps this jurisdiction as an explicit absent-network case. Other unmatched rows include genuinely unassigned residuals, disputed boundary polygons and source-country naming issues; they are not interchangeable with the single otherwise eligible Angola case. A crosswalk disagreement (SHEAF `TMP` vs FoodShock `TLS` for Timor-Leste) is audited without modifying either source.

A new [national production benchmark adapter](../python/national_production_benchmark.py) imports SHEAF's existing **USDA PSD per-country 2020 marketing-year** series and its fixed country conversion table. For **wheat and maize only**, it computes an explicitly provisional comparison of 2020 MapSPAM basin–country production mass to USDA national reported production; it flags absent and ambiguous country matches, absent denominators, and ratios exceeding one, rather than forcing conservation across different sources. Wheat/maize values are not automatically validated FAOSTAT production ratios. The USDA crop series uses marketing years, which differ from MapSPAM's calendar-year structural snapshot. It separately exports PSD production, imports, exports, consumption and ending stocks, with all PSD `1000 MT` quantities converted to metric tonnes.

**Rice is deliberately not divided by the USDA national production figure:** MapSPAM primary rice production is paddy rice, whereas SHEAF's USDA PSD series is milled rice. Such a ratio would be invalid without an explicitly sourced milling recovery conversion. FAOSTAT QCL national production and true food-use / import-dependence denominators remain a distinct further step; the existing FAOSTAT bulk production source described in AgRichter's provenance is a locally held cache, not yet available to this hosted workflow.

This benchmark is not a change to AgRichter, SHEAF or FoodShockCascadeModel and does not allocate observed national trade to particular basins.

### Completed USDA national production benchmark: validation and findings

[Successful run #46967249825](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46967249825) produced an [auditable seven-file artifact](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46967249825/artifacts/15652242230) with **282 basin–country–crop rows** (94 jurisdiction intersections × wheat, maize and rice). The successful mapping stage produced **123** wheat/maize rows with source denominators; **111** had provisional source-compatible comparisons, **7** exceeded the national USDA production benchmark, and **5** had a recorded zero USDA production denominator. Other rows were unassigned, unmatched to PSD, or rice (paddy/milled distinction).

| Basin | Country | Crop | MapSPAM basin part / USDA national production |
|---|---|---|---:|
| Danube | Serbia | Wheat | 1.002 |
| Ganges–Brahmaputra | Bhutan | Wheat | 1.420 |
| La Plata | Paraguay | Wheat | 1.284 |
| Ganges–Brahmaputra | Bhutan | Maize | 1.153 |
| La Plata | Paraguay | Maize | 1.499 |
| Mekong | Laos | Maize | 1.378 |
| Nile | Egypt | Maize | 1.038 |

**These seven are source-compatibility or attribution diagnostics, not validated evidence of exceeding national production.** Consider differing source methodologies, marketing versus calendar years, the definition of primary agricultural commodities, boundary attribution, and revisions before using the ratios analytically. Never cap a ratio to one to conceal this mismatch; retain the exact value with a review flag.

The single trade-network coverage gap, Zambezi–Angola, remains explicitly missing in the SHEAF 2019–2021 network, rather than being assigned zero trade. AgriMate–SHEAF, AgRichter and FoodShockCascadeModel source mappings have not been edited.

**Scientific interpretation:** This is an operational national-denominator pilot using SHEAF's existing USDA PSD data, **not the requested final FAOSTAT QCL national-production comparison**. The latter remains the appropriate reference for direct assessment of MapSPAM-derived primary crop production (especially paddy rice) and should be sourced by a hashed, machine-readable 2020 national FAOSTAT extract from the pre-existing FoodShockCascadeModel/AgRichter bulk cache. Actual self-sufficiency cannot be inferred without validated utilization and trade flow balances.
