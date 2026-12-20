# Test Report

Test basis: the user-supplied `internet_datasets.tar.gz`, `region_v1.geojson`, and `phoenix_drone_v3.yaml`.

Executed UTC scenario: `2025-05-20T12:00:00Z`.

Validated outputs:
- HOME: 40.01000000, -105.30000000
- HOME Copernicus DEM elevation: 1798.3728 m MSL
- DESTINATION: 40.02500000, -105.28000000
- Destination Copernicus DEM elevation: 1635.9108 m MSL
- Initial ERA5 interpolated wind: 2.46 m/s from 264 deg
- Initial ERA5 interpolated temperature: 4.0857 C
- Initial ERA5 interpolated relative humidity: 75.7551 %
- `forward_flight_air_start_only` rewritten to `false`
- `initial_agl_m` rewritten to `0.0`
- `home_alt_msl_m_default` rewritten from the DEM sample
- Python modules compile successfully
- Offline prepare test passes

Not claimed/tested in this environment:
- A full ArduPilot+JSBSim flight, because the user's local ArduPilot tree and `phoenix_v3` JSBSim aircraft files are not attached here.
- Dynamic physical terrain injection into stock `SIM_JSBSim.cpp`; v1 deliberately leaves this out and documents the boundary.
- ERA5 temperature/humidity injection into embedded JSBSim; stock ArduPilot connector does not forward these properties.
