# Build/Test Report v20260807_1200

- Base package: climate_twin_v20260807_1154
- Change scope: terrain-coverage diagnostics in estimate_climate.py / terrain_truth.py only.
- No change to MicroMetTwin.fmu or MicroMet/3DW formalism.
- Out-of-coverage requests now return structured JSON instead of a Python traceback.
- Diagnostic includes requested coordinate, terrain bounds in WGS84, and nearest point strictly inside the raster.
- No implicit coordinate clamping or terrain extrapolation is performed.
- Reproduced with request lon=-105.295615, lat=40.06294 against a terrain raster ending near lat=40.033: exit code 2 and structured terrain_point_outside_coverage response.
- Bundled region_v1.geojson north bound is 40.03281405830647, so lat=40.06294 is also outside the bundled Region.
