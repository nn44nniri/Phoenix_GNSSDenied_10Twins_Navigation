# Build and regression test report — v20260803_1803

## Structured vertical-domain validation

The three user-facing Python workflows now reject physically invalid MSL requests with the same machine-readable error code instead of emitting a Python traceback or calling the FMU below terrain:

`CLIMATE_ALTITUDE_BELOW_GROUND`

The returned dictionary has the stable shape:

```json
{
  "ok": false,
  "error": {
    "code": "CLIMATE_ALTITUDE_BELOW_GROUND",
    "message": "...",
    "details": {}
  }
}
```

## Updated scripts

- `scripts/generate_plotly_3d_report.py`: detects an MSL plane below terrain for the entire region, writes `error_msl_<height>m.json`, prints the dictionary, and exits with status 2 without a traceback.
- `python/estimate_climate.py`: computes local ground first and returns the structured error before invoking the FMU when `MSL < ground`.
- `python/run_fmu_dataset.py`: stops before dataset generation when an entire requested MSL layer is below terrain across all grid cells.
- `python/climate_errors.py`: central definition of error codes and dictionary format.

## Regression results

- Report at `100 m MSL`: rejected with code `CLIMATE_ALTITUDE_BELOW_GROUND`; terrain range 104.753–145.885 m MSL; 28 cells and 672 time-cell rows affected.
- Instant estimate at center and `100 m MSL`: rejected with the same code; estimated local ground 120.050 m MSL and computed AGL −20.050 m.
- Dataset generation at `100 m MSL`: rejected with the same code before FMU execution.
- Report at `100 m AGL`: generated successfully.
- Instant estimate at `100 m AGL`: FMU executed successfully and returned the climate dictionary.
- Python syntax compilation: passed.
