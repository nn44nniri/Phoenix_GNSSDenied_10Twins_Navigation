# Build and regression test report — v20260803_1948

## Reported defect

The documented workflow downloads the forecast to `climate_dataset/openmeteo_24h.csv`, but `generate_plotly_3d_report.py` previously defaulted to `climate_dataset/example_offline_input_spatial.csv`. If that packaged example was absent, the report failed even though the real downloaded forecast existed.

## Corrections

1. `--forecast-input` is now optional rather than being hard-wired to the packaged example.
2. `run_fmu_dataset.py` writes a provenance sidecar named `<dataset>.meta.json` containing the exact forecast input, FMU, region, grid resolution, vertical reference, levels, time-step count, and record count.
3. `generate_plotly_3d_report.py` resolves the forcing source in this order:
   - explicit `--forecast-input`;
   - dataset provenance sidecar;
   - `climate_dataset/openmeteo_24h.csv` or the same filename beside the dataset;
   - packaged example as a final demonstration fallback.
4. Error messages now list the resolution actions and searched locations.
5. `README.md` and `README_FA.md` document automatic resolution and the optional explicit override.

## Tests executed

- Native C++17 FMU rebuilt with `scripts/build_fmu.sh`: passed.
- Grid dataset generated from a file named `climate_dataset/openmeteo_24h.csv`: passed.
- Provenance sidecar generated and pointed to that exact file: passed.
- Plotly report executed without `--forecast-input`: passed.
- Report selected the forcing through dataset provenance: passed.
- Direct FMU evaluation at 200 m AGL: passed.

The temporary forecast and generated regression datasets were removed from the distributable package; the test result JSON files remain under `tests/`.
