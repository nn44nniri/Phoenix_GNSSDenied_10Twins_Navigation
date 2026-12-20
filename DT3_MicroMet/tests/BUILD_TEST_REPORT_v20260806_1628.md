# BUILD TEST REPORT — climate_twin_v20260806_1628

## Build
- C++17 native library: passed
- FMI 2.0 Co-Simulation FMU packaging: passed
- Output FMU: `fmu/MicroMetTwin.fmu`

## Functional tests
- `estimate_climate.py` with the packaged offline forecast: passed.
- Structured FMU output generated at 10 m AGL: passed.
- Cached 5-point × 8-time evaluation: passed.
- Shortwave-reference input test using a CSV containing `shortwave_radiation_Wm2`: passed.
- FMI inputs `shortwave_reference_wm2` and `shortwave_reference_blend` are present and writable.

## Main changes
- Updated residual calibration values for temperature, humidity, wind speed, and circular wind direction.
- Open-Meteo downloader now includes shortwave radiation.
- `climate_io.py` supports temporal interpolation and Barnes weighting of shortwave forcing.
- FMU blends the calculated MicroMet shortwave field with optional forecast forcing.

## Interpretation
The changes target the biases reported by `micromet_evaluation_summary_v1.json`. The cached smoke evaluation is not identical to that 9-point online evaluation, so it is used only for regression and execution validation, not as proof of universal accuracy.
