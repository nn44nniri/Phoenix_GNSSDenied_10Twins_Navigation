# Build/Test Report — MicroMetTwin FMI Units + Semantic Schema

Base package: `climate_twin_v20260807_1201`

## Changes

- Added explicit FMI units to every Real variable in `modelDescription.xml`.
- Added FMI `UnitDefinitions` including dimensionless `1`, angles, SI/meteorological units, pressure, radiation and precipitation units.
- Preserved all existing valueReferences and numeric model behavior.
- Added `docs/fmi_semantic_schema.json` and embedded the same schema in FMU resources.
- Added optional `estimate_climate.py --with-metadata` runtime semantic records with: value, unit, frame, timestamp, source, quality, uncertainty, validity.

## Validation

- Real variables in FMU: 218.
- Real variables with explicit unit: 218/218.
- Semantic schema entries: 218.
- Missing unit references: 0.
- Numeric regression against original 1201 FMU: 93 output values compared, max absolute difference = 0.0.
- Runtime semantic smoke test: successful; physical units and validity flags populated.
- `formula_valid=1` and `wind_3dw_valid=1` in the native smoke case.

FMPy was not installed in the packaging environment, so validation used XML structural checks plus direct FMI 2.0 native instantiation/step/get through the package's ctypes client.
