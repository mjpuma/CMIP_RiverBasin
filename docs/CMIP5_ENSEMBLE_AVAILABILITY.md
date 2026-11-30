# CMIP5 pilot: model availability and selection

This pilot compares **five validated models in total**: the CanESM2 historical reference
(r2i1p1), plus four additional CMIP5 models on r1i1p1: CCSM4,
GFDL-ESM2M, MIROC5, and MPI-ESM-LR. For each additional model,
both Amon `tas` and `pr` completed the baseline 1981–2005, 13-basin
analysis in [run 46367639312](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46367639312).

## Unavailable within the configured data catalog

In that same run, **HadGEM2-ES r1i1p1** failed for both `tas` and `pr`
before aggregation. The data-discovery call
`intake_esgf.ESGFCatalog.search(project='CMIP5', experiment='historical', time_frequency='mon', cmor_table='Amon', model='HadGEM2-ES', ...)`
raised `intake_esgf.exceptions.NoSearchResults`.

The CMIP5 fetcher deliberately uses the ESGF2-US-1.5 catalog and disables
older/problematic indices. The failure is **not evidence that HadGEM2-ES data
do not exist elsewhere** and is not evidence of a numerical/model failure.
The missing `tas` and `pr` outputs must never be represented as completed
basin simulations.

The executable pilot workflow excludes HadGEM2-ES rather than silently
substituting a model, ensemble member, experiment, or file. Its four
additional models align with the five-model CanESM2-inclusive selection
in `python/consolidate_cmip5.py`.

## Conditions for reinstating HadGEM2-ES

1. Query a second currently operational ESGF index or verified archive, retaining
   the full query and returned dataset record as provenance.
2. Verify `historical`, `Amon`, `r1i1p1`, both variables, units and
   complete monthly 1981–2005 coverage, including actual remote downloads.
3. Run the standard area-closure, coverage, conservation and temporal QC for
   all 13 audited basins before changing the frozen pilot model set.
4. Document the data node, dataset version, file checksums, and any change to
   the prespecified model-selection protocol.

If additional models are introduced later, label that analysis as an expanded
ensemble, not a retroactive replacement of the pilot.
