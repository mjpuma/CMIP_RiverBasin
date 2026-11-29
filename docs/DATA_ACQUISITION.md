# Data acquisition checkpoint — 2026-11-29

Public archive status: [Climate Resource CMIP7 availability](https://www.climate-resource.com/tools/esm-model/cmip7-availability) reports historical output for 10 models as of this date. This does not confirm the exact monthly tas product or full 1981–2010 coverage for any individual model.

The [official CMIP7 user guidance](https://wcrp-cmip.github.io/cmip7-guidance/latest/CMIP7/Guidance_for_users/) identifies the monthly global near-surface air temperature product as atmos.tas_tavg-h2m-hxy-u.mon.GLB. The catalog script now uses the corresponding variable_id, variable_branding_suffix, frequency and region facets. CMIP6 uses Amon. intake-esgf v2026.9.4 or later is required.

Discovery:
```sh
python python/cmip_catalog.py --project CMIP7 --variable tas --experiment historical --output results/cmip7_tas_catalog.json
```
Select an actual source, variant and grid from the report before adding --download. Review archive size first. Do not substitute invented model identifiers or use unverified periods. The downloader can retrieve an entire historical dataset, not just the benchmark years.

For the Yenisei boundary use [GRDC Major River Basins](https://grdc.bafg.de/products/basin_layers/major_rivers/index.html), a HydroSHEDS-derived named basin product, or a separately verified [HydroBASINS](https://www.hydrosheds.org/products/hydrobasins) upstream union. Download the vector archive subject to provider terms. Inspect field names and actual basin spelling; extract with:
```sh
python python/select_basin.py /path/to/basins.shp --field FIELD --name NAME --source-version VERSION --output results/yenisei.geojson
```
The uppercase placeholders must be replaced with actual metadata. Verify area and outlet independently. No geometry or model data have yet been acquired, and no real CMIP7 basin calculation is reported.

The synthetic test suite for commit 2a42d426689e6d606a71bf3643a429134d4 passed ([run](https://github.com/mjpuma/CMIP_RiverBasin/actions/runs/46310661340)).

Catalog correction: use lowercase `region=glb` in the catalog query, distinct from uppercase GLB in the human-facing product label. Live validation pending.
