# Build and test report — MicroMet-3DW Extension

Package basis: `climate_twin_v20260806_1629`.

## Preservation test

The rebuilt FMU was evaluated with the same input as the original packaged FMU. All 63 legacy output variables were compared and the maximum absolute difference was exactly `0.0`. Existing value references 0–162 were preserved.

## 3DW single-point test

`estimate_climate.py` was evaluated at 2026-08-07T10:30:00, 80 m AGL. All principal 3DW wind, gradient, temporal-derivative, material-derivative and continuity outputs were finite; `wind_3dw_valid=1`. The continuity residual in the smoke test was approximately `2.3229e-06 1/s`.

## Sparse-level test

A synthetic input carrying 10, 80 and 180 m AGL wind levels was used only for testing. The FMU selected sparse-level mode (`wind_3dw_profile_mode=1`) and produced valid outputs. With the unmodified packaged Open-Meteo CSV, only 10 m wind exists, so the documented compatibility fallback is selected (`wind_3dw_profile_mode=0`).

## 3D report test

A synthetic DEM covering the packaged GeoJSON region was used only to validate report geometry. With `grid-n=5` and levels 10, 80 and 180 m AGL, the report contained 25 horizontal positions and 75 wind vectors. This verifies that the report is not restricted to a single point.

## Forecast-range test

The packaged `climate_dataset/openmeteo_24h.csv` covers 2026-08-06T12:00:00 through 2026-08-07T11:00:00. Therefore the example request for 2026-08-07T12:30:00 is outside the packaged forecast and is rejected with `FORECAST_TIME_OUT_OF_RANGE` rather than silently extrapolated. The report test used 2026-08-07T10:30:00.

## FMI packaging checks

The model description contains unique value references and its ModelStructure output indices resolve to output variables. The FMU includes the native Linux binary, the original MicroMet formalism, the revised 1628 formalism, and the MicroMet-3DW Extension formalism as resources. The FMI 2.0 Co-Simulation lifecycle/GUID state-machine test passed.
