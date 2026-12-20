# Build and vertical-reference test report

## Changes

- Removed the ambiguous `--elevation` command-line option.
- Added mutually exclusive `--elevation-sea-level` (MSL) and `--elevation-ground-level` (AGL) to the report and instant-estimation scripts.
- Replaced dataset generation `--elevation-levels` with explicit `--elevation-sea-level-levels` and `--elevation-ground-level-levels`.
- Added `ground_elevation_m`, `altitude_msl_m`, `altitude_agl_m`, and `vertical_reference` columns to grid and climate datasets.
- The FMU always receives absolute MSL altitude; AGL requests are converted by `MSL = ground + AGL`.
- When no DEM is supplied, ground elevation is a Barnes-weighted proxy derived from source-point elevations. This is clearly identified in outputs and should be replaced by DEM elevation for operational use.

## Validation

- Python syntax compilation: passed.
- AGL grid generation: 28 horizontal cells × 3 AGL levels × 24 hours = 2016 FMU records.
- Instant estimate at 100 m AGL: passed; both MSL and AGL values printed.
- Instant estimate at 100 m MSL: passed; both MSL and AGL values printed.
- Plotly 2D report at 100 m AGL: passed; 28 cells, 24 time steps, full polygon boundary.
- Legacy `--elevation` option is absent from executable scripts.
