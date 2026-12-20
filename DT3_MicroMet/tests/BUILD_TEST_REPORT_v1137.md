# Fixed-elevation 2D report test

- Input dataset: `climate_dataset/micromet_grid_24h.csv`
- Selected elevation: `100 m`
- Output: `reports/parameters_3d/micromet_2d_elevation_100m.html`
- Region polygon: `config/region.json` (all four vertices)
- Visualization: longitude on x, latitude on y, parameter value by colour
- Controls: climate-parameter selector and hourly forecast-time slider
- Spatial fill: inverse-distance interpolation clipped to the complete region polygon
- Original FMU grid-cell centres: displayed as an overlay
- Result: PASS
