# Build/Test Report v20260807_1052

This maintenance update fixes DEM/Region coverage handling in `scripts/generate_plotly_3dw_report.py` without changing the MicroMet or MicroMet-3DW mathematical formalism, FMU binary, FMI variables, or legacy outputs.

Validation performed:

- Reproduced the failure geometry using the packaged expanded Region GeoJSON and a synthetic DEM deliberately smaller than that Region.
- The report grid is now generated on the safe WGS84 intersection of Region and DEM coverage, with an interior raster margin sufficient for the 3x3 DEM slope stencil.
- Coordinates outside the raster are no longer clamped to raster edges.
- Individual NoData/invalid DEM samples are skipped rather than terminating the complete report.
- `grid-n=5` with AGL levels 10, 80, and 180 m produced 25 valid horizontal samples and 75 3D wind vectors in the reproduced test.
- Report manifest now records Region bounds, safe DEM bounds, sampled intersection bounds, requested grid size, and skipped DEM-point count.
- Python syntax compilation passed.

Forecast-time range validation remains unchanged: a requested time must be contained in the supplied offline forecast file.
