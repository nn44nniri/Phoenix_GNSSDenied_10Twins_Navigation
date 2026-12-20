# Build and functional test report — v20260803_1108

- Native C++17 library compiled successfully with CMake.
- `fmu/MicroMetTwin.fmu` rebuilt with the `linux64/MicroMet.so` binary.
- `run_fmu_dataset.py` created 28 horizontal cells at 5 km resolution and 3 altitude levels: 84 three-dimensional grid cells.
- The FMU was called through FMI for 24 hourly time steps and produced 2,016 records.
- `estimate_climate.py` returned one JSON dictionary containing request metadata and all FMU outputs for a requested UAV time, position, and altitude.
- The Plotly generator created 54 dedicated animated three-dimensional HTML parameter pages plus an index and manifest.
- Plot axes are longitude, latitude, and elevation; marker colour is the selected climate/formalism parameter; the slider selects the hourly forecast time.

## Important scope note

The five Open-Meteo locations are source nodes for Barnes weighting. They are not the output grid. The output grid is generated independently at the selected resolution and may contain any number of cells supported by host memory and processing time.
