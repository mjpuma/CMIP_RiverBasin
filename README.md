# CMIP River Basin
Generation-independent river-basin climate analysis for CMIP5, CMIP6 and CMIP7.

**Research software in development.** CMIP7 compatibility is a design goal, not yet established by validation against released model files.

## Layout
- Original root-level MATLAB scripts: legacy CMIP5 workflow.
- `python/`: initial NetCDF extraction, basin averages, period comparisons, plotting and tests.
- `python/cmip_catalog.py`: ESGF catalog discovery via intake-esgf for CMIP6/7 where supported.
- `python/basin_weights.py`: fractional polygon overlap and cell-area-weighted reduction on rectilinear grids.
- `docs/ROADMAP.md`: cross-generation research and validation plan.

Install: `pip install -r python/requirements.txt`.
Run: `python -m pytest python`.
See [Python documentation](python/README.md) for extraction examples.

## Scientific principles
Preserve native calendars and grids; record experiment, model, member and version; distinguish precipitation flux from accumulation; compare scenario families cautiously and prefer matched global warming levels where appropriate. Do not treat ensemble members as independent models. Basin boundaries, grid weighting, observational benchmarks and provenance must be explicit.
