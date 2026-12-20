# Report Build and Test Version v20260806_1145

## Added capability
The `scripts/evaluate_micromet.py` script was added to evaluate FMU output via `estimate()` function in `python/estimate_climate.py`.

## Evaluation method
- Select the internal points of the `region_v1.geojson` range;
- selecting the time steps from the offline prediction file;
- Direct calculation of MicroMetTwin.fmu output at any point and time;
- Get the Open-Meteo online reference at the same coordinates;
- Calculate MAE, RMSE, Bias and Pearson r;
- calculation of circular error for wind direction;
- Generate CSV, JSON and interactive HTML reports.

## Offline Exam
To avoid depending on the Internet, `tests/evaluation_reference_cache.json` was used:

```bash
python3 scripts/evaluate_micromet.py \
  --input climate_dataset/openmeteo_24h.csv \
  --region region/region_v1.geojson \
  --fmu fmu/MicroMetTwin.fmu \
  --elevation-ground-level 10 \
  --points 5 \
  --time-step 6 \
  --reference-cache tests/evaluation_reference_cache.json \
  --output-dir evaluation
```

Result: 5 point, 4 time and 7 parameter were successfully evaluated and all three outputs were generated.

## Interpretive limitation
This report measures MicroMet’s compatibility with online prediction reference and does not replace validation with independent observation.
