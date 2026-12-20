# BUILD TEST REPORT — climate_twin_v20260806_1424

## The change has been made.

In the `scripts/generate_plotly_3d_report.py` report, a new control was added called `Show DEM terrain`.

- Default mode: The DEM level is displayed.
- By disabling the option: trace related to `DEM terrain` is hidden.
- Climate levels and assessment points are still displayed.
- When changing the climate parameter or forecast time, the selected status is maintained.

## Exam

The following command was executed:

```bash
python3 scripts/generate_plotly_3d_report.py \
  --input climate_dataset/micromet_grid_24h.csv \
  --dem-dir tests/fixtures/outputs/region_v1_map \
  --output-dir reports/parameters_3d \
  --elevation-ground-level 100
```

The result:

- The HTML report was successfully generated.
- There is `Show DEM terrain` control in HTML.
- The ground level trace has the `visible` feature dependent on the checkbox.
- The checkbox change event with `Plotly.restyle(..., [0])` will only enable or disable ground level trace.
- HTML style structure, data side file and Plotly local library are preserved.
