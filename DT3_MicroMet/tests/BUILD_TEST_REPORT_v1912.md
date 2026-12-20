# Build and Regression Test Report — v20260803_1912

## The correction has been made.

The Altitude Constant Report no longer interpolates or extrapolates climatic values from the vertical layers contained in `micromet_grid_24h.csv`. This file only supplies the horizontal grid and the ground elevation. For each cell and each clock, the requested height is converted to MSL and `MicroMetTwin.fmu` is invoked directly through the FMI 2.0 interface.

## The Main Examination

The following command was executed:

```bash
python3 scripts/generate_plotly_3d_report.py \
  --input climate_dataset/micromet_grid_24h.csv \
  --output-dir reports/parameters_3d \
  --elevation-ground-level 200
```

The result:

- 28 horizontal cell;
- 24 time step;
- 672 calls the FMU;
- 672 valid row;
- zero cells below the surface of the earth;
- 61 output parameter and intermediate displayable;
- Sampling mode: `direct_fmu_evaluation`;
- Output report: `reports/parameters_3d/micromet_2d_agl_200m.html`.

## Result

The 200 meter AGL request is no longer dependent on the existence of 100 and 500 meter layers in CSV, and the incorrect message below ground level is not displayed. The control below ground level is maintained only for the MSL request really below the local ground height.
