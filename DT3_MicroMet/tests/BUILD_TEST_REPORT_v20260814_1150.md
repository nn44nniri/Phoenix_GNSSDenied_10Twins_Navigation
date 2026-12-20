# Build/Test Report — air density extension

- Base package: `climate_twin_v20260812_1129`
- Added FMI output: `air_density`, valueReference `246`, unit `kg/m3`.
- Formula: moist-air density from final operational pressure, temperature and relative humidity.
- Original MicroMet equations (1–33): unchanged.
- Operational extension documented as equation (43) in `micromet_formalism_v2.md`.
- Legacy FMI valueReferences: unchanged.
- Regression: every previously declared numeric output is identical for the same scenario; only the new output differs from the undeclared legacy VR246 default.
- Independent rho recomputation: exact agreement within floating-point representation.
- TDDT Layer-2 state: `air_density` included; epistemic uncertainty explicitly marked unquantified until TEP is rebuilt/field-validated for rho.
- Scenario timestamp updated from stale 2026-08-12 to 2026-08-14 because the packaged forecast validity window is 2026-08-14..15.

- Legacy-output regression compared: 93; nonzero differences: 0; max absolute difference: 0.0.
