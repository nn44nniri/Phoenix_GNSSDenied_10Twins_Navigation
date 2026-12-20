# TDOC ISO Universal Unit Conversion Standard v2 — Python Library

Python independent library for converting units defined in `TDOC_ISO_Universal_Unit_Conversion_Standard_v2.md` by maintaining document architecture separation between **UnitConverter** and **Semantic Adapters**.

## Installation

```bash
python -m pip install .
```

To develop/test:

```bash
python -m pip install pytest
pytest -q
```

## The original API

```python
from tdoc_unit_converter import convert, UnitConverter
convert(36, "km/h", "m/s")          # 10.0
convert(20, "degC", "K")            # 293.15
convert(900, "hPa", "Pa")           # 90000
convert(200, "Wh", "J")             # 720000
```

`UnitConverter.convert(...)` returns an `ConversionResult` containing value/unit/quantity_kind/canonical_unit/conversion_class/uncertainty/audit.

## Aeronautics and semantic transformations

```python
from tdoc_unit_converter.adapters import ned_to_enu, msl_to_agl, mach_to_tas
ned_to_enu((N,E,D))                   # (E,N,-D)
msl_to_agl(1500, terrain_msl=900)     # 600 m
mach_to_tas(0.3, temperature_k=288.15)
```

Previous adapters have been retained and Aviation Registry v2 is now supplemented with the callable API: NED↔ENU and FRD↔FLU, WGS84/ECEF/UTM and CRS/datum, vertical references, QNH/QFE/QNE, True/Magnetic/Grid, wind FROM/TO and head/cross/tail, IAS/CAS/EAS/TAS/Mach and pressure semantics, quaternion conventions/covariance, UTC/GPS/TAI/mission/FMI time and log-pressure.

`pyproj` is only used for CRS/UTM/datum as **lazy optional dependency** to keep the base runtime for the light edge:

```bash
python -m pip install '.[geodesy]'
```

## Semantic Safety Rules

- Incompatible dimensions/quantity-kind are rejected; for example `m→s` and `N*m torque→J energy`.
- The `Mach→m/s` is rejected without the speed of sound or temperature necessary.
- The `MSL↔AGL` requires the height of the terrain at the same vertical datum.
- The frame conversion is not hidden in UnitConverter.
- Absolute temperature and temperature difference are two different quantity-kind.

## CLI

```bash
tdoc-convert 36 'km/h' 'm/s'
tdoc-convert 20 degC K
```

## Structure of structure

- `src/tdoc_unit_converter/registry.py`: Registry of Units
- `converter.py`: Convert strict and uncertain scaling
- `adapters.py`: Semantic/Aviation Conversions
- `errors.py`: Standard Errors
- `tests/`: Tests
- `doc/`: Base Document


## Advanced Example

```bash
PYTHONPATH=src python examples/advance_usage.py
```

This example covers UTM, quaternion, UTC/GPS/TAI, QNH/QFE/QNE, IAS/CAS/EAS/TAS, pressure semantics, True/Grid, wind components, and log-pressure.


## 2.2 adapter completion
The remaining TDOC v2 registry gaps are implemented with explicit `DataSemanticAdapter`, Euler/rate attitude APIs, and bidirectional geodesy/local-frame/body-navigation APIs. Core transforms remain pure Python; `pyproj` is still optional/lazy only for general projected CRS/datum work.

## Stage-7 optional strict boundary for TDDT Layer-3 through Layer-7

See `README_STAGE7_REPAIR_AND_SITE_VALIDATION_FA.md`. Use `tdoc_unit_converter.boundary.convert_boundary_envelope` only when the producer supplies explicit source/role/semantic/unit/frame/epoch/covariance/transaction/snapshot declarations. This is a **diagnostic conversion contract**, not Native Pilot certification or actuator binding. Existing converter/adapters remain compatible.
