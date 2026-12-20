# BUILD TEST REPORT — climate_twin_v20260806_1344

## The purpose of this modification.
The `micromet_3d_dem_agl_100m.html` 3D report in the previous version would have been very large and would have seemed practically empty or unshowable in the browser. The main reason was that entire color grids were stored inline within HTML for all time and all parameters.

## The correction has been made.
- The `scripts/generate_plotly_3d_report.py` script was rewritten.
- HTML is now light and only holds the logic of the user interface.
- Large numeric data are stored in `*_data.js` side file.
- Instead of pre-calculating all-time/parameters, the climatic field is calculated in the browser and in real time with the IDW method on the DEM network.
- The original output file name has been retained so that backward compatibility is not lost.

## The test has been executed.
The following command was executed:

```bash
python3 scripts/generate_plotly_3d_report.py \
  --input climate_dataset/micromet_grid_24h.csv \
  --dem-dir tests/fixtures/outputs/region_v1_map \
  --output-dir reports/parameters_3d \
  --elevation-ground-level 100
```

## Result
- HTML file was generated: `reports/parameters_3d/micromet_3d_dem_agl_100m.html`
- The side data file was generated: `reports/parameters_3d/micromet_3d_dem_agl_100m_data.js`
- The manifest file was generated: `reports/parameters_3d/micromet_3d_dem_agl_100m_manifest.json`

## Size of files
- HTML: About 7 KB
- Side data: About 916 KB
- Total: Less than 1 MB

## Test Data
- Height Reference: AGL
- Requested Height: 100 Meter
- Number of time steps: 24
- Number of display parameters: 61
- Dimensions of the sampled DEM: 80×80
- Evaluation mode: `direct_fmu_evaluation`

## The final result
The 3D report will now be built as a lightweight HTML with ancillary data file instead of a very bulky HTML and should be opened properly in the browser.
