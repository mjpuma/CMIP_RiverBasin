# Focused ERL manuscript plan — 30 November 2026

Working title: Changing climate model fidelity across river basins critical to global food security.

Target: one single-author Environmental Research Letters manuscript; historical evaluation only. Food security motivates geographical selection, not a modeled outcome.

## Questions
1. How do historical temperature and precipitation errors change across CMIP generations?
2. Are changes consistent across export-oriented breadbaskets and basins vulnerable to local food insecurity? Categories overlap; comparisons are descriptive.
3. Does native fractional overlap versus legacy center/cosine weighting change inferred improvements or model rankings?

## Scope
- 1981–2005; monthly tas and pr; six CMIP5 model families (CanESM2, CCSM4, GFDL-ESM2M, HadGEM2-ES, MIROC5, MPI-ESM-LR), matched successors where available; one documented member per model.
- Existing 12 research basins: Mississippi, Colorado, La Plata, Amazon, Danube, Nile, Zambezi, Mekong, Yellow, Ganges–Brahmaputra–Meghna, Indus, Murray–Darling. Add candidate Juba–Shabelle, Niger and Dnieper, subject to geometry and literature verification. Yenisei remains a separate regression benchmark. Existing sample is a pilot, not a representative global sample; freeze final inventory before cross-generation results. Document food-security relevance with literature, including Puma et al. (2015) and Dalin et al. (2017), without claiming measured famine risk.
- CRU TS v4.09 primary; GPCC precipitation sensitivity. Annual day-weighted temperature, annual precipitation, monthly climatology RMSE, interannual annual SD. Native calendars; also compare common-calendar precipitation rates to isolate calendar effects. Report coverage and observational disagreement.
- Compare paired model-family changes in absolute errors, report model counts, median and spread; avoid treating basins or related models as independent replicates. Distinguish signed bias from error magnitude. Legacy center versus fractional comparison combines mask and area-weight differences; do not attribute all differences solely to overlap.
- No future scenarios, crop models, trade models, famine models, new databases, or mandatory crop weighting. CMIP7 optional if insufficient matched coverage; CMIP5/6 paper can proceed if results justify novelty.

## Execution order
1. Finish and QC current CMIP5 ensemble; preserve derived outputs, provenance, checksums and software versions.
2. Audit three candidate basin geometries and resolve existing Yellow/La Plata/GBM boundary concerns; document literature rationale and freeze sample.
3. Complete CMIP5 for final sample; implement GPCC and calendar sensitivity.
4. Run matched CMIP6; assess CMIP7 availability and include only defensible matched comparisons.
5. Produce four figures: basin map, bias heatmaps, paired generation error changes, aggregation sensitivity. Supplement detailed tables and robustness checks.
6. Targeted literature novelty check and manuscript. No guaranteed publication or schedule.

## Verified baseline
CanESM2 and CRU TS 13-basin runs and comparison succeeded (1981–2005): https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46364440454. Five additional models submitted: https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46367639312. Full ensemble not yet verified at plan creation.
