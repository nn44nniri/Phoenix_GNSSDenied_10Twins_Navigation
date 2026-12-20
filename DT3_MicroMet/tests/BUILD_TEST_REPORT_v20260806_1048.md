# Build and test report — climate_twin_v20260806_1048

## Target
Complete replacement of `config/region.json` proprietary file with the `region/region_v1.geojson` standard range based on WGS 84 and compatible prediction download, grid build and 2D reporting with GeoJSON.

## Changes
- Scope reference file: `region/region_v1.geojson`.
- Remove `config/region.json` from package.
- Added `python/region_geojson.py` to validate and read `FeatureCollection`, `Feature`, `Polygon` and `MultiPolygon`.
- Coordinate interpretation with GeoJSON standard arrangement i.e. `[longitude, latitude]`.
- Selection of boundary complication based on `id=region-boundary` or `feature_role=region_boundary`.
- Update `scripts/download_openmeteo.py` to sample the center and boundary points of the same GeoJSON.
- `python/run_fmu_dataset.py` update to build cells only within GeoJSON polygon.
- Update `scripts/generate_plotly_2d_report.py` to use the GeoJSON border.
- Register the path, bbox, template, and SHA-256 range file in metadata/provenance.
- Rewrite related sections in `README.md` and `README_FA.md`.

## Quizzes

### 1. Validation of downloads without network
The `download_openmeteo.py --dry-run` command was successfully executed.

The result:
- bbox: `[-105.30999670363443, 40.00218350325587, -105.26999890035525, 40.03281405830647]`
- Number of Open-Meteo source points: 5 dots, including center and four border points
- Open: 24 Next Hour

### 2. Build grid from GeoJSON
With 1000 meter resolution and 100 height AGL meter:
- Horizontal cell: 16
- Time Step: 24
- FMU Output Record: 384

### 3. Two-dimensional report
The 2D report was created with the `region/region_v1.geojson` boundary:
- 28 Horizontal Cell
- 24 Time Step
- 672 Valid Record
- 4 Border vertex

## Result
The main package workflow is no longer dependent on `config/region.json` and the GeoJSON WGS 84 range is the single reference data download, network build and slice climate reporting.
