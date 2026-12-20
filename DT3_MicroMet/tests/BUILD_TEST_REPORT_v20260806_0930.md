# Build and validation report — v20260806_0930

## Target

Add Plotly 3D report that displays the DEM surface as a 3D substrate and places the climatic field at AGL or MSL altitude on it.

## Changes

- The previous two-dimensional generator, `scripts/generate_plotly_2d_report.py`, was retained.
- The new `scripts/generate_plotly_3d_report.py` script was created.
- Support for the `terrain_obstacles.tif` was added with ground elevation on the prime runway.
- Default path of DEM: `outputs/region_v1_map`.
- Explicit `--elevation-ground-level` and `--elevation-sea-level` options were retained.
- In AGL mode, the climate level is plotted in `DEM + AGL` and follows the DEM ups and downs.
- Climatic surface color displays the value of the MicroMet parameter.
- Parameter selection and time slider were provided in an interactive standalone HTML.
- In case of Forecast CSV and FMU, the calculation at the requested height is done directly with FMI.
- `numpy` and `rasterio` have been added to the requirements.

## Exam

- An eight-band GeoTIFF test was built on `tests/fixtures/outputs/region_v1_map/terrain_obstacles.tif`; the first runway is ground elevation.
- Reports for 100 m AGL and temperature, humidity and wind speed parameters were generated.
- Output file: `reports/parameters_3d/micromet_3d_dem_agl_100m.html`.
- The output manifest file was generated.
- Both 2D and 3D scripts were validated with `py_compile`.

## Source limit

The binary archives named in the File Library were not available as extractable files in the executable environment; only the checksum and their independent documents/outputs could be retrieved. This version was built on the basis of the last complete package accessible in the executable environment (`climate_twin_v20260803_1948`), and the DEM interface was implemented precisely for the expected structure of `outputs/region_v1_map/terrain_obstacles.tif`. For the final test with the actual DEM, the map archive must be extracted next to the package or given its path with `--dem-dir`.
