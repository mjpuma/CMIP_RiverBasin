# River Basin Food-System Typology (RBFST)
Research protocol v0.2 — proposed, 2026-12-01. No empirical classifications yet.

## Objective
Characterize hydrological units by their food-system functions independently of climate hazards. CMIP5/6 and prospective CMIP7 are the first application, not inputs to type assignment. Distinguish physical production, realized flows and institutional access.

## Accounting
For basin b, commodity c, year t, in primary commodity equivalents:
P + I_dom + I_int + S_open = U_food + U_feed + U_seed + U_other + L + E_dom + E_int + S_close.
Processing transformations must be reconciled without double-counting. Domestic and international flows are defined for each basin-country intersection first, then aggregated across basin boundaries; cross-border flows internal to the basin cancel in basin accounts. Unobserved terms remain unknown, not zero. A production surplus is not proof of exports.

## Functional dimensions
- External provisioning: (E_dom + E_int)/P; report domestic and international components separately. Gross flows can exceed local production through re-exports; use origin-traced exports/P where available.
- External dependence: origin-traced external supply / total utilization; gross imports/use only a proxy, potentially above one with transit or stock accumulation.
- Domestic provisioning: basin-origin food supplied outside the basin within the same country / basin production; national production share is a separate proxy for national importance.
- Local provisioning: basin-origin food consumed within basin / basin food consumption.
- Strategic buffering: accessible stock / relevant daily utilization (days); separate physical storage from institutional release access, policy and logistics. National stocks-to-use is context only, not basin stocks.
- Livelihood provisioning: agricultural employment share, agricultural income share and own-production consumption share; report independently.
Structural modifiers: irrigated production share, crop concentration (HHI), production growth and cropland expansion, population, production scale, transport access. Do not mix with functional scores without explicit weighting.

## First feasible layer
Use crop production quantity, harvested area and irrigation technology from MapSPAM 2020 v2r2, population from a pinned 2020 gridded population release, national food balances and cereal stocks. Calculate crop-specific production per resident and share of national production; estimate potential calorie production using documented primary crop conversion factors, not edible food availability. A staple-only pilot (wheat, maize, rice, soybean) is explicitly not the entire food system. Keep feed, industrial uses, livestock and fisheries separate; Mekong fisheries are a known omission.
For extensive raster totals allocate by fractional cell overlap under a uniform within-cell allocation assumption. Use geodesic/equal-area geometry; retain basin-country intersections and test closure. Do not reuse climate intensive-variable averaging for extensive totals.

## Evidence and classification
Reference period circa 2020, contemporary structural snapshot; not a reconstruction of food systems in 1980–2004. Historical CMIP evaluation is a separate exercise, future exposure conditional on contemporary structure. Later reconstruct historical typologies if data support them.
Evidence tiers: A directly observed compatible spatial flows or inventory; B spatially modeled production/population or documented allocation; C national institutional context; U unknown. Record source version, year, units, spatial support, uncertainty, and allocation method. A missing flow or reserve estimate is never imputed by national averages without explicit scenario labeling.
Initial output is a continuous multidimensional profile; derive archetypes only after testing identifiability, robustness to thresholds and scaling, and expanding beyond the purposive 12-basin sample. Do not cluster 12 cases and claim universal types. Preserve mixed and unknown classifications. Independent literature and empirical validation before naming archetypes.

## Data sources
- MapSPAM 2020 v2r2: https://cgiar-climate-data-hub.github.io/catalog/spam2020/ (production, area, yield, technology; modeled spatial allocations).
- CROPGRIDS: https://doi.org/10.1038/s41597-024-03247-7 (independent product comparison, not independent ground truth).
- FAOSTAT: https://www.fao.org/faostat/ (national production, trade, food balances; stock variation is not stock level).
- FAO GIEWS CCBS: https://www.fao.org/giews/data-tools/en (national cereal closing stocks and utilization since 1980).
Population, trade origin/destination, subnational reserve and livelihood sources remain to be selected.
## Validation and application
Prespecify indicator definitions before inspecting CMIP results. Assess geometry sensitivity, source disagreement, missingness and classification stability. Use crop-location-weighted seasonal climate hazards alongside whole-basin climate diagnostics. Climate hazard alone is not food loss or food insecurity. Compare matched modeling families descriptively, accounting for model dependence; CMIP7 availability is not a publication gate. Yenisei remains technical benchmark, excluded from typology inference.


## v0.2 refinement (takes precedence over earlier functional grouping)
Separate A: provisioning function (local, domestic external, international external, external dependence), B: buffering (inventory, network, biophysical, institutional/economic), C: structural modifiers (specialization, irrigation, livelihood dependence, expansion). Preserve separate inbound and outbound gross origin-traced flows by commodity. Do not infer gross flows from net balance.
Define potential self-provisioning ratio Q=P/D, where D is matched primary commodity demand including specified uses. Q>1 indicates potential surplus, not observed exports. Undefined for D=0. Report uncertainty intervals; classify potential surplus or deficit only if the interval excludes 1, otherwise indeterminate. Realized roles require evidence of flows. Separate basin-country intersections from whole basins.
Inventory buffering: accessible stocks / daily utilization, days. Network buffering: feasible replacement supply after specified disruption / lost supply, bounded 0–1; constrain supplier capacity, logistics, competing demand and policy. Biophysical redundancy: (feasible additional annual production)/annual demand, with yield-gap closure, sustainable water and land constraints and explicit mobilization horizon; avoid double counting expansion and intensification. Exclude conversion of protected/high conservation-value ecosystems under sustainability scenario. Institutional/economic access is a separate modifier, not an additive calorie stock. Distinguish buffering available to basin from buffering supplied to other regions. No sum of these metrics without a dynamic allocation model.
Topology extension: directed commodity-specific flow matrix F_ij from origin to destination, with external nodes for non-basin territory, and stocks linked to actual release jurisdictions. Observed flows and optimized feasible flows are distinct layers. National imports/exports are constraints, not observations of basin flows. Counterfactual network replacement is a scenario, not measured resilience.
Pilot 12 basins, Yenisei engineering control only; global nonoverlapping basin population for subsequent validation, with scale sensitivity and coastal/non-basin residual accounting. No empirical labels assigned yet.

## Literature and novelty audit (preliminary, not systematic)
- Fader et al. 2016, https://doi.org/10.1088/1748-9326/11/5/055008 : national standby biophysical redundancy from land, water and yield gaps; extend to basins.
- Seekell et al. 2017, https://pmc.ncbi.nlm.nih.gov/articles/PMC7430509/ : national resilience, biophysical capacity and diversity.
- Kinnunen et al. 2020, https://doi.org/10.1038/s43016-020-0060-7 : optimized foodsheds, not observed flows; adapt allocation to fixed hydrological units.
- Kummu et al. 2020, https://doi.org/10.1016/j.gfs.2020.100360 : national diversity and trade dependence.
- Fridman et al. 2021, https://doi.org/10.1016/j.gloenvcha.2021.102276 : functional agricultural regions and interregional sustainability, closest typology comparator.
- Marshall et al. 2021, https://doi.org/10.3389/fsufs.2021.746512 : national structural transition typology.
- Munia et al. 2018, https://doi.org/10.5194/hess-22-2795-2018 : transboundary subbasin dependency regimes, water rather than food.
- Porkka et al. 2016, https://doi.org/10.1088/1748-9326/11/1/015001 : food production units and water-constrained potential self-sufficiency; directly relevant spatial precedent.
Searches on 2026-12-01: river basin food system typology food self sufficiency trade reserves biophysical redundancy Kummu Fader functional regions foodsheds; river basins food production consumption self sufficiency classification typology basin scale food trade virtual water global river basins. No exact integrated framework identified in returned results; no priority claim warranted. Next review citation chains, food production unit boundaries, subnational trade and reserves studies.


## v0.3 — Multiple national food-system contexts within a basin (2026-12-01)

This refinement supersedes any earlier requirement to locate reserves or reconstruct observed basin-level trade before classification. The primary accounting unit is the basin-country intersection; a transboundary basin is embedded in multiple national food systems, not one. Retain commodity-specific national gross imports, exports, utilization, closing stocks and policy context as attributes of each intersection. National stock-to-use days = 365 * closing stocks / annual utilization, with undefined ratios for zero utilization and missing values retained. This is inventory adequacy, not accessible emergency reserves. Do not spatially allocate stocks, assume cross-border access, or count the same national stocks repeatedly when aggregating basins.

Observed basin flows remain valid optional evidence; absence of data does not mean zero flow. Potential production-demand surplus is not observed export volume. National trade orientation is commodity-specific; retain gross imports and exports separately, including simultaneous imports and exports. National context is not proof of the corresponding basin portion's trade role.

For each basin-country-crop intersection report production, population, estimated utilization by use category, potential balance, national trade indicators and inventory adequacy. Include outside-basin residual territory when allocating national utilization; require national closure. Human food allocation may use population, feed requires livestock proxies, seed harvested area, industry processing capacity; missing proxies imply unresolved demand components, not zero. Align commodity equivalents and reference years. Keep gridded production and national balance discrepancies explicit.

For transboundary basins report country-specific profiles, population and production shares, and weighted distributions of national indicators (not pooled accessible stocks). Population weights describe resident exposure; crop-production weights describe production exposure. Report missing-data weight and coverage. Candidate institutional heterogeneity indicators include effective number of jurisdictions (1/sum(w^2)), weighted dispersion of commodity-specific national stock-to-use and trade dependence, and opposing potential provisioning balances. Do not equate jurisdiction count or dispersion with border friction. No empirical thresholds or causal effects assumed. A national stock ratio weighted by population is contextual exposure, not a basin stock-to-use ratio.

Next implementation: versioned country boundary overlay with explicit disputed-territory convention and country-code crosswalk, intersection geometry and area closure, population and crop totals, then national commodity balance joins. Preserve national profiles even when basin summaries are computed. Warehouse geolocation and observed subnational trade are optional extensions, not publication gates.
