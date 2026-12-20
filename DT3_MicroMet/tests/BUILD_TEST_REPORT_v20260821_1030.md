# Build/Test Report — climate_twin_v20260821_1030

## Scope
Extended TDDT Layer-2 TEP uncertainty to 3DW wind state and air density without changing the MicroMet/3DW numerical model.

## Quantified covariance order
["temperature_local", "relative_humidity_local", "wind_speed_terrain", "wind_direction_terrain_deg", "surface_pressure_pa", "shortwave_radiation", "wind_u_3dw", "wind_v_3dw", "diagnostic_vertical_wind", "wind_speed_3d", "air_density"]

## Evidence and validation
- Epistemic cells: 18
- Minimum build evidence per cell: 24
- Held-out validation: PASS
- E_TEP mean profile distance: 0.257028290945
- Out-of-TEP rate in held-out set: 0
- Air-density Jacobian/ensemble relative difference mean: 0.648406%
- Air-density Jacobian/ensemble relative difference max: 1.629859%

## Tests
- finite std: PASS
- variance >= 0: PASS
- covariance order: PASS
- covariance PSD: PASS (minimum numerical eigenvalue approximately -1.32e-18)
- novelty inflation for extended UOUT: PASS
- wind_3dw_valid gate: PASS
- posterior field-residual 11x11 covariance update: PASS
- FMU regression against v20260814_1150: 94 outputs compared, max absolute difference 0.0

## Scientific boundary
3DW remains diagnostic; this TEP is a simulation prior and does not claim CFD, turbulence/gust prediction, or field-validated operational reliability. Missing evidence is never replaced by zero/arbitrary uncertainty.
