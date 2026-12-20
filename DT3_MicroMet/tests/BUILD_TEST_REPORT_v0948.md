# Build and validation report — v20260803_0948

- Native core: C++17 shared library compiled by CMake.
- FMI mode: FMI 2.0 Co-Simulation.
- FMU binary: `binaries/linux64/MicroMet.so` (ELF x86-64).
- Formula coverage: numbered equations (1)–(33) represented in the native core and exposed through FMI variables.
- Spatial source support: up to five forecast points per time step, matching the center and four sample vertices.
- Coordinate/time call: Python supplies target latitude, longitude, elevation, local hour and day-of-year.
- Dataset validation: 120 output records generated from 5 locations × 24 hours.
- Numeric smoke test: all principal outputs were finite.
- Plotly report: `reports/micromet_climate_3d.html` generated successfully.

The included example forecast is synthetic and is marked as such; the Open-Meteo downloader is used to obtain live forecast data before offline execution.
