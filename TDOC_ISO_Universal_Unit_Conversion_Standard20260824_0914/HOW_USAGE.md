# HOW_USAGE — TDOC ISO Universal Unit Conversion Standard Python Library

**Package baseline:** `TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0913`  
**Python package:** `tdoc_unit_converter`  
**Implemented package version:** `2.2.0`  
**Python requirement:** `>=3.9`  
**Optional geodesy dependency:** `pyproj>=3.4`  
**Primary CLI:** `tdoc-convert`

This file documents the callable interfaces that actually exist in the package, including unit conversion, aviation semantic adapters, input/output formats, accepted units, CLI switches, metadata, uncertainty propagation, and error behavior.

## 1. Installation and import

```bash
python -m pip install .
```
Install the optional projected-CRS/UTM/datum backend only when those transformations are required:
```bash
python -m pip install '.[geodesy]'
```
Run directly from the unpacked source tree without installing:
```bash
PYTHONPATH=src python examples/basic_usage.py
PYTHONPATH=src python examples/advance_usage.py
```
Core imports:
```python
from tdoc_unit_converter import UnitConverter, convert, ConversionResult, UnitDef
from tdoc_unit_converter.adapters import *
from tdoc_unit_converter.errors import ConversionError
```
`from tdoc_unit_converter import *` exports only `UnitConverter`, `convert`, `ConversionResult`, and `UnitDef`; aviation functions should be imported explicitly from `tdoc_unit_converter.adapters` for stable application code.

## 2. Package modules

| Module | Purpose | Typical import |
|---|---|---|
| `tdoc_unit_converter.converter` | Strict quantity-aware unit conversion and canonicalization. | `from tdoc_unit_converter import UnitConverter, convert` |
| `tdoc_unit_converter.registry` | Unit definitions, aliases, canonical units, dimensions, and resolver. | `from tdoc_unit_converter.registry import U, ALIASES, resolve` |
| `tdoc_unit_converter.models` | `UnitDef` and `ConversionResult` data models. | `from tdoc_unit_converter import UnitDef, ConversionResult` |
| `tdoc_unit_converter.adapters` | Aviation semantic/frame/geodesy/time/attitude/air-data adapters. | `from tdoc_unit_converter.adapters import ...` |
| `tdoc_unit_converter.errors` | Typed conversion exceptions with machine-readable `.code`. | `from tdoc_unit_converter.errors import ...` |
| `tdoc_unit_converter.cli` | Command-line scalar unit conversion entry point. | `tdoc-convert ...` |

## 3. Common input and output conventions

| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `value` | number, `list[number]`, or `tuple[number]` | The physical value to transform. | Pass a scalar or a same-unit vector to `UnitConverter`; the CLI accepts only one float. |
| `from_unit` | registered symbol or alias string | The unit attached to the input value. | It selects the source unit definition and source quantity kind. |
| `to_unit` | registered symbol or alias string | The requested output unit. | It must have the same quantity kind and dimension as the source unit. |
| `quantity_kind` | registered quantity string or `None` | The optional semantic physical-quantity constraint. | Use it to reject same-dimension but semantically different quantities. |
| `uncertainty` | non-negative number/list/tuple or `None` | The standard uncertainty expressed in the source unit. | It is scaled to the destination unit for multiplicative/affine unit conversions. |
| `metadata` | `dict` or `None` | Caller-supplied context carried with the conversion result. | Use it for provenance, frame, timestamp, sensor, or contract information. |
| 3-D vector | `(x, y, z)` numeric tuple/list | A three-component physical vector in the declared frame. | Use the component ordering required by the specific frame API. |
| 3x3 covariance | nested 3x3 numeric sequence | A covariance matrix for a three-component vector. | Transform it with `T P T^T` when a frame changes. |
| quaternion | 4-number sequence | A unit quaternion whose convention is specified separately. | Always provide order/algebra/direction/frame metadata when using convention conversion. |
| timestamp | timezone-aware `datetime` or ISO-8601 string with `Z`/offset | An absolute common-time instant. | Use it with UTC/GPS/TAI and elapsed-time APIs. |

Angles passed to aviation APIs are **radians** unless a parameter name explicitly ends in `_deg`; pressures are **Pa** unless a name explicitly states otherwise; positions/heights are **metres** unless stated otherwise; speeds are **m/s** unless the caller first converts them with the unit converter.

## 4. Core unit-conversion API

#### `convert(value, from_unit, to_unit, **kwargs)`
Convenience function that converts a compatible physical quantity and returns only the converted numeric value.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `value` | number/list/tuple | The numeric source value. | Supply a scalar or same-unit sequence. |
| `from_unit` | string | The registered source unit or alias. | Selects the source scale/offset/quantity. |
| `to_unit` | string | The registered destination unit or alias. | Selects the destination scale/offset/quantity. |
| `quantity_kind` | optional string | The required physical quantity kind. | Use it to force semantic validation. |
| `uncertainty` | optional number/list/tuple | The source standard uncertainty. | Accepted but not returned by this convenience wrapper; use `UnitConverter.convert` to retrieve it. |
| `metadata` | optional dict | Metadata passed to the underlying conversion. | Use `UnitConverter.convert` when the returned metadata is needed. |
**Output:** Converted scalar/list/tuple only (`ConversionResult.value`).
```python
convert(36, "km/h", "m/s")  # 10.0
```

#### `UnitConverter.convert(value, from_unit, to_unit, *, quantity_kind=None, uncertainty=None, metadata=None)`
Performs strict quantity- and dimension-aware conversion and returns the full audit object.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `value` | number/list/tuple | The source measurement. | Convert one value or a same-unit sequence. |
| `from_unit` | string | The source registry symbol/alias. | Defines source quantity, dimension, scale and offset. |
| `to_unit` | string | The destination registry symbol/alias. | Defines requested output representation. |
| `quantity_kind` | string or `None` | Optional required quantity classification. | Rejects accidental cross-quantity conversions. |
| `uncertainty` | number/list/tuple or `None` | Standard uncertainty in source units. | Returns uncertainty scaled by `abs(src.scale/dst.scale)`. |
| `metadata` | dict or `None` | Caller metadata. | Copied unchanged into the result. |
**Output:** `ConversionResult(value, unit, quantity_kind, canonical_unit, source_unit, conversion_class, uncertainty, metadata, audit)`.
**Notes / REJECT conditions:** Unknown units, quantity mismatches, or dimension mismatches raise typed exceptions; semantic frame/datum/time changes belong to adapters, not this method.
```python
c = UnitConverter()
r = c.convert(20.0, "degC", "K", uncertainty=0.2, metadata={"source":"sensor-A"})
print(r.value, r.unit, r.uncertainty, r.audit)
```

#### `UnitConverter.canonicalize(value, unit, *, quantity_kind=None, uncertainty=None, metadata=None)`
Converts a value to the canonical unit registered for its quantity.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `value` | number/list/tuple | The source value. | Normalize incoming data before placing it in a canonical state. |
| `unit` | string | The source unit or alias. | Determines the canonical destination automatically. |
| `quantity_kind` | optional string | Optional required physical quantity. | Adds semantic validation. |
| `uncertainty` | optional number/list/tuple | Source standard uncertainty. | Propagates uncertainty to the canonical unit. |
| `metadata` | optional dict | Caller metadata. | Preserves context in the result. |
**Output:** `ConversionResult` in the registry canonical unit.
```python
UnitConverter().canonicalize(120, "knot")
```

#### `UnitConverter.list_units(quantity_kind=None)`
Lists registered canonical symbols, optionally filtered by quantity kind.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `quantity_kind` | string or `None` | The optional registry quantity name. | Use `None` for every unit or a name such as `pressure` for one category. |
**Output:** Sorted `list[str]` of unit symbols.
```python
UnitConverter().list_units("pressure")
```

### 4.1 `ConversionResult` fields

| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `value` | scalar/list/tuple | The converted numeric value. | Use as the physical result. |
| `unit` | string | The destination unit symbol. | Attach it to the converted value. |
| `quantity_kind` | string | The validated physical quantity category. | Use it for schema/contract checks. |
| `canonical_unit` | string | The canonical unit of the source quantity. | Use it to normalize downstream storage. |
| `source_unit` | string | The resolved registered source symbol. | Use it in audit/provenance. |
| `conversion_class` | `multiplicative` or `affine` | The mathematical class of the unit conversion. | Use it to interpret scaling and offsets. |
| `uncertainty` | number/list/tuple or `None` | The propagated standard uncertainty. | Use it in downstream uncertainty-aware fusion. |
| `metadata` | dict | The caller metadata copied to the result. | Carry contextual semantics without changing them. |
| `audit` | dict | A minimal record with source, destination, and quantity kind. | Persist it when traceability is required. |

## 5. Command-line interface

```text
tdoc-convert VALUE FROM_UNIT TO_UNIT [--quantity QUANTITY]
```
Installed console-script entry point: `tdoc-convert = tdoc_unit_converter.cli:main`.

| Argument / switch | Required | Format | Definition and use |
|---|---:|---|---|
| `VALUE` | yes | floating-point number | Input scalar value; the CLI does not accept vectors or JSON arrays. |
| `FROM_UNIT` | yes | unit string | Source unit symbol/alias; quote it when the shell may interpret characters such as `*` or spaces. |
| `TO_UNIT` | yes | unit string | Destination unit symbol/alias with the same quantity/dimension. |
| `--quantity QUANTITY` | no | registry quantity string | Enforces an explicit physical quantity kind such as `pressure`, `speed`, or `energy`. |
| `-h`, `--help` | no | flag | Prints the CLI usage text and exits. |

Examples:
```bash
tdoc-convert 36 'km/h' 'm/s'
tdoc-convert 20 degC K
tdoc-convert 1013.25 hPa Pa --quantity pressure
tdoc-convert 200 Wh J --quantity energy
```
The CLI output is JSON with the same fields as `ConversionResult`:
```json
{
  "value": 10.0,
  "unit": "m/s",
  "quantity_kind": "speed",
  "canonical_unit": "m/s",
  "source_unit": "km/h",
  "conversion_class": "multiplicative",
  "uncertainty": null,
  "metadata": {},
  "audit": {"from": "km/h", "to": "m/s", "quantity_kind": "speed"}
}
```

## 6. Complete unit registry

### `absorbed_dose` — canonical `Gy`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `Gy` | — | `Dose` | `1` | `0` | multiplicative |
| `rad_dose` | `rad-dose` | `Dose` | `0.01` | `0` | multiplicative |

### `acceleration` — canonical `m/s2`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `Gal` | — | `L/T2` | `0.01` | `0` | multiplicative |
| `ft/s2` | `ft/s²` | `L/T2` | `0.3048` | `0` | multiplicative |
| `g0` | `g-load`, `standard_gravity` | `L/T2` | `9.806649999999999` | `0` | multiplicative |
| `m/s2` | `m/s²` | `L/T2` | `1` | `0` | multiplicative |

### `activity` — canonical `Bq`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `Bq` | — | `Act` | `1` | `0` | multiplicative |
| `Ci` | — | `Act` | `37000000000` | `0` | multiplicative |

### `angle` — canonical `rad`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `arcmin` | — | `A` | `0.0002908882086657216` | `0` | multiplicative |
| `arcsec` | — | `A` | `4.84813681109536e-06` | `0` | multiplicative |
| `deg` | `degree`, `°` | `A` | `0.0174532925199433` | `0` | multiplicative |
| `rad` | `radian` | `A` | `1` | `0` | multiplicative |
| `rev` | `revolution` | `A` | `6.283185307179586` | `0` | multiplicative |

### `angular_speed` — canonical `rad/s`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `deg/s` | — | `A/T` | `0.0174532925199433` | `0` | multiplicative |
| `rad/s` | — | `A/T` | `1` | `0` | multiplicative |

### `area` — canonical `m2`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `acre` | — | `L2` | `4046.8564224` | `0` | multiplicative |
| `cm2` | `cm²` | `L2` | `0.0001` | `0` | multiplicative |
| `ft2` | `ft²` | `L2` | `0.09290304000000001` | `0` | multiplicative |
| `ha` | `hectare` | `L2` | `10000` | `0` | multiplicative |
| `in2` | `in²` | `L2` | `0.00064516` | `0` | multiplicative |
| `km2` | `km²` | `L2` | `1000000` | `0` | multiplicative |
| `m2` | `m²` | `L2` | `1` | `0` | multiplicative |

### `capacitance` — canonical `F`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `F` | — | `Capa` | `1` | `0` | multiplicative |
| `GF` | — | `Capa` | `1000000000` | `0` | multiplicative |
| `MF` | — | `Capa` | `1000000` | `0` | multiplicative |
| `kF` | — | `Capa` | `1000` | `0` | multiplicative |
| `mF` | — | `Capa` | `0.001` | `0` | multiplicative |
| `nF` | — | `Capa` | `1e-09` | `0` | multiplicative |
| `uF` | `µF` | `Capa` | `1e-06` | `0` | multiplicative |

### `charge` — canonical `C`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `C` | — | `I*T` | `1` | `0` | multiplicative |

### `conductance` — canonical `S`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `S` | — | `G` | `1` | `0` | multiplicative |

### `current` — canonical `A`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `A` | — | `I` | `1` | `0` | multiplicative |
| `GA` | — | `I` | `1000000000` | `0` | multiplicative |
| `MA` | — | `I` | `1000000` | `0` | multiplicative |
| `kA` | — | `I` | `1000` | `0` | multiplicative |
| `mA` | — | `I` | `0.001` | `0` | multiplicative |
| `nA` | — | `I` | `1e-09` | `0` | multiplicative |
| `uA` | `µA` | `I` | `1e-06` | `0` | multiplicative |

### `density` — canonical `kg/m3`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `g/L` | — | `M/L3` | `1` | `0` | multiplicative |
| `g/cm3` | `g/cm³` | `M/L3` | `1000` | `0` | multiplicative |
| `kg/L` | — | `M/L3` | `1000` | `0` | multiplicative |
| `kg/m3` | `kg/m³` | `M/L3` | `1` | `0` | multiplicative |
| `lb/ft3` | `lb/ft³` | `M/L3` | `16.01846337396014` | `0` | multiplicative |

### `dimensionless` — canonical `1`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `%` | `pct`, `percent` | `1` | `0.01` | `0` | multiplicative |
| `1` | `fraction`, `ratio` | `1` | `1` | `0` | multiplicative |
| `ppb` | — | `1` | `1e-09` | `0` | multiplicative |
| `ppm` | — | `1` | `1e-06` | `0` | multiplicative |

### `duration` — canonical `s`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `day` | `d` | `T` | `86400` | `0` | multiplicative |
| `h` | `hour`, `hr` | `T` | `3600` | `0` | multiplicative |
| `min` | `minute` | `T` | `60` | `0` | multiplicative |
| `ms` | — | `T` | `0.001` | `0` | multiplicative |
| `ns` | — | `T` | `1e-09` | `0` | multiplicative |
| `s` | `sec`, `second` | `T` | `1` | `0` | multiplicative |
| `us` | `µs`, `μs` | `T` | `1e-06` | `0` | multiplicative |

### `dynamic_viscosity` — canonical `Pa*s`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `P` | `poise` | `M/L/T` | `0.1` | `0` | multiplicative |
| `Pa*s` | `Pa·s` | `M/L/T` | `1` | `0` | multiplicative |
| `cP` | `centipoise` | `M/L/T` | `0.001` | `0` | multiplicative |

### `energy` — canonical `J`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `J` | `joule` | `M*L2/T2` | `1` | `0` | multiplicative |
| `MJ` | — | `M*L2/T2` | `1000000` | `0` | multiplicative |
| `Wh` | — | `M*L2/T2` | `3600` | `0` | multiplicative |
| `cal` | — | `M*L2/T2` | `4.184` | `0` | multiplicative |
| `eV` | — | `M*L2/T2` | `1.602176634e-19` | `0` | multiplicative |
| `ft*lbf` | `ft·lbf` | `M*L2/T2` | `1.3558179483314` | `0` | multiplicative |
| `kJ` | — | `M*L2/T2` | `1000` | `0` | multiplicative |
| `kWh` | — | `M*L2/T2` | `3600000` | `0` | multiplicative |
| `kcal` | — | `M*L2/T2` | `4184` | `0` | multiplicative |

### `equivalent_dose` — canonical `Sv`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `Sv` | — | `EqDose` | `1` | `0` | multiplicative |
| `rem` | — | `EqDose` | `0.01` | `0` | multiplicative |

### `exposure` — canonical `C/kg`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `C/kg` | — | `Exposure` | `1` | `0` | multiplicative |
| `R` | `roentgen` | `Exposure` | `0.000258` | `0` | multiplicative |

### `force` — canonical `N`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `N` | `newton` | `M*L/T2` | `1` | `0` | multiplicative |
| `dyn` | `dyne` | `M*L/T2` | `1e-05` | `0` | multiplicative |
| `kgf` | — | `M*L/T2` | `9.806649999999999` | `0` | multiplicative |
| `lbf` | — | `M*L/T2` | `4.4482216152605` | `0` | multiplicative |

### `frequency` — canonical `Hz`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `GHz` | — | `1/T` | `1000000000` | `0` | multiplicative |
| `Hz` | — | `1/T` | `1` | `0` | multiplicative |
| `MHz` | — | `1/T` | `1000000` | `0` | multiplicative |
| `kHz` | — | `1/T` | `1000` | `0` | multiplicative |
| `rpm` | — | `1/T` | `0.01666666666666667` | `0` | multiplicative |

### `illuminance` — canonical `lx`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `foot-candle` | `fc` | `Ill` | `10.7639104167097` | `0` | multiplicative |
| `lx` | — | `Ill` | `1` | `0` | multiplicative |

### `inductance` — canonical `H`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `GH` | — | `Ind` | `1000000000` | `0` | multiplicative |
| `H` | — | `Ind` | `1` | `0` | multiplicative |
| `MH` | — | `Ind` | `1000000` | `0` | multiplicative |
| `kH` | — | `Ind` | `1000` | `0` | multiplicative |
| `mH` | — | `Ind` | `0.001` | `0` | multiplicative |
| `nH` | — | `Ind` | `1e-09` | `0` | multiplicative |
| `uH` | `µH` | `Ind` | `1e-06` | `0` | multiplicative |

### `information` — canonical `byte`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `EiB` | — | `Info` | `1.152921504606847e+18` | `0` | multiplicative |
| `GB` | — | `Info` | `1000000000` | `0` | multiplicative |
| `Gbit` | — | `Info` | `125000000` | `0` | multiplicative |
| `GiB` | — | `Info` | `1073741824` | `0` | multiplicative |
| `KiB` | — | `Info` | `1024` | `0` | multiplicative |
| `MB` | — | `Info` | `1000000` | `0` | multiplicative |
| `Mbit` | — | `Info` | `125000` | `0` | multiplicative |
| `MiB` | — | `Info` | `1048576` | `0` | multiplicative |
| `PiB` | — | `Info` | `1125899906842624` | `0` | multiplicative |
| `TiB` | — | `Info` | `1099511627776` | `0` | multiplicative |
| `bit` | — | `Info` | `0.125` | `0` | multiplicative |
| `byte` | `B` | `Info` | `1` | `0` | multiplicative |
| `kB` | — | `Info` | `1000` | `0` | multiplicative |
| `kbit` | — | `Info` | `125` | `0` | multiplicative |

### `kinematic_viscosity` — canonical `m2/s`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `St` | `stokes` | `L2/T` | `0.0001` | `0` | multiplicative |
| `cSt` | `centistokes` | `L2/T` | `1e-06` | `0` | multiplicative |
| `m2/s` | `m²/s` | `L2/T` | `1` | `0` | multiplicative |

### `length` — canonical `m`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `cm` | — | `L` | `0.01` | `0` | multiplicative |
| `ft` | `feet`, `foot` | `L` | `0.3048` | `0` | multiplicative |
| `in` | `inch`, `inches` | `L` | `0.0254` | `0` | multiplicative |
| `km` | — | `L` | `1000` | `0` | multiplicative |
| `m` | — | `L` | `1` | `0` | multiplicative |
| `mi` | `mile` | `L` | `1609.344` | `0` | multiplicative |
| `mm` | — | `L` | `0.001` | `0` | multiplicative |
| `nm` | — | `L` | `1e-09` | `0` | multiplicative |
| `nmi` | `NM`, `nautical_mile` | `L` | `1852` | `0` | multiplicative |
| `um` | `µm`, `μm` | `L` | `1e-06` | `0` | multiplicative |
| `yd` | `yard` | `L` | `0.9144` | `0` | multiplicative |

### `magnetic_flux_density` — canonical `T`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `T` | `tesla` | `B` | `1` | `0` | multiplicative |
| `gauss` | `G_field` | `B` | `0.0001` | `0` | multiplicative |
| `nT` | — | `B` | `1e-09` | `0` | multiplicative |
| `uT` | `µT`, `μT` | `B` | `1e-06` | `0` | multiplicative |

### `mass` — canonical `kg`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `g` | `gram` | `M` | `0.001` | `0` | multiplicative |
| `kg` | — | `M` | `1` | `0` | multiplicative |
| `lb` | `pound` | `M` | `0.45359237` | `0` | multiplicative |
| `mg` | — | `M` | `1e-06` | `0` | multiplicative |
| `oz` | `ounce` | `M` | `0.028349523125` | `0` | multiplicative |
| `stone` | — | `M` | `6.35029318` | `0` | multiplicative |
| `t` | `tonne` | `M` | `1000` | `0` | multiplicative |
| `ug` | `µg`, `μg` | `M` | `1e-09` | `0` | multiplicative |

### `mass_flow` — canonical `kg/s`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `kg/h` | — | `M/T` | `0.0002777777777777778` | `0` | multiplicative |
| `kg/s` | — | `M/T` | `1` | `0` | multiplicative |
| `lb/h` | `lb/hr` | `M/T` | `0.0001259978805555556` | `0` | multiplicative |

### `power` — canonical `W`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `BTU/h` | — | `M*L2/T3` | `0.29307107` | `0` | multiplicative |
| `MW` | — | `M*L2/T3` | `1000000` | `0` | multiplicative |
| `PS` | — | `M*L2/T3` | `735.49875` | `0` | multiplicative |
| `W` | `watt` | `M*L2/T3` | `1` | `0` | multiplicative |
| `hp` | `horsepower` | `M*L2/T3` | `745.6998715822702` | `0` | multiplicative |
| `kW` | — | `M*L2/T3` | `1000` | `0` | multiplicative |

### `pressure` — canonical `Pa`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `MPa` | — | `M/L/T2` | `1000000` | `0` | multiplicative |
| `Pa` | — | `M/L/T2` | `1` | `0` | multiplicative |
| `atm` | — | `M/L/T2` | `101325` | `0` | multiplicative |
| `bar` | — | `M/L/T2` | `100000` | `0` | multiplicative |
| `hPa` | — | `M/L/T2` | `100` | `0` | multiplicative |
| `inHg` | `inHg_conventional` | `M/L/T2` | `3386.389` | `0` | multiplicative |
| `kPa` | — | `M/L/T2` | `1000` | `0` | multiplicative |
| `mbar` | — | `M/L/T2` | `100` | `0` | multiplicative |
| `psi` | — | `M/L/T2` | `6894.757293168361` | `0` | multiplicative |
| `torr` | — | `M/L/T2` | `133.3223684210526` | `0` | multiplicative |

### `resistance` — canonical `ohm`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `Gohm` | — | `R` | `1000000000` | `0` | multiplicative |
| `Mohm` | — | `R` | `1000000` | `0` | multiplicative |
| `kohm` | — | `R` | `1000` | `0` | multiplicative |
| `mohm` | — | `R` | `0.001` | `0` | multiplicative |
| `nohm` | — | `R` | `1e-09` | `0` | multiplicative |
| `ohm` | — | `R` | `1` | `0` | multiplicative |
| `uohm` | `µohm` | `R` | `1e-06` | `0` | multiplicative |

### `speed` — canonical `m/s`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `ft/min` | `fpm` | `L/T` | `0.00508` | `0` | multiplicative |
| `ft/s` | `fps` | `L/T` | `0.3048` | `0` | multiplicative |
| `km/h` | `kph` | `L/T` | `0.2777777777777778` | `0` | multiplicative |
| `knot` | `kn`, `knots`, `kt` | `L/T` | `0.5144444444444445` | `0` | multiplicative |
| `m/s` | `mps` | `L/T` | `1` | `0` | multiplicative |
| `mph` | — | `L/T` | `0.44704` | `0` | multiplicative |

### `temperature` — canonical `K`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `K` | `kelvin` | `Θ` | `1` | `0` | affine |
| `degC` | `Cel`, `Celsius`, `°C` | `Θ` | `1` | `273.15` | affine |
| `degF` | `Fahrenheit`, `°F` | `Θ` | `0.5555555555555556` | `459.67` | affine |
| `degR` | `Rankine` | `Θ` | `0.5555555555555556` | `0` | affine |

### `temperature_difference` — canonical `delta_K`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `delta_K` | — | `ΔΘ` | `1` | `0` | multiplicative |
| `delta_degC` | — | `ΔΘ` | `1` | `0` | multiplicative |
| `delta_degF` | — | `ΔΘ` | `0.5555555555555556` | `0` | multiplicative |

### `torque` — canonical `N*m`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `N*m` | `Nm`, `N·m` | `M*L2/T2:torque` | `1` | `0` | multiplicative |
| `kgf*m` | `kgf·m` | `M*L2/T2:torque` | `9.806649999999999` | `0` | multiplicative |
| `lbf*ft` | `lbf·ft` | `M*L2/T2:torque` | `1.3558179483314` | `0` | multiplicative |
| `lbf*in` | `lbf·in` | `M*L2/T2:torque` | `0.1129848290276167` | `0` | multiplicative |

### `voltage` — canonical `V`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `GV` | — | `V` | `1000000000` | `0` | multiplicative |
| `MV` | — | `V` | `1000000` | `0` | multiplicative |
| `V` | — | `V` | `1` | `0` | multiplicative |
| `kV` | — | `V` | `1000` | `0` | multiplicative |
| `mV` | — | `V` | `0.001` | `0` | multiplicative |
| `nV` | — | `V` | `1e-09` | `0` | multiplicative |
| `uV` | `µV` | `V` | `1e-06` | `0` | multiplicative |

### `volume` — canonical `m3`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `L` | `liter`, `litre` | `L3` | `0.001` | `0` | multiplicative |
| `US_gal` | `US gal`, `gal`, `usgal` | `L3` | `0.003785411784` | `0` | multiplicative |
| `cm3` | `cm³` | `L3` | `1e-06` | `0` | multiplicative |
| `ft3` | `ft³` | `L3` | `0.028316846592` | `0` | multiplicative |
| `imp_gal` | `imperial_gallon` | `L3` | `0.00454609` | `0` | multiplicative |
| `in3` | `in³` | `L3` | `1.6387064e-05` | `0` | multiplicative |
| `m3` | `m³` | `L3` | `1` | `0` | multiplicative |
| `mL` | — | `L3` | `1e-06` | `0` | multiplicative |

### `volumetric_flow` — canonical `m3/s`
| Symbol | Aliases | Dimension | Scale to canonical | Offset | Class |
|---|---|---|---:|---:|---|
| `L/min` | — | `L3/T` | `1.666666666666667e-05` | `0` | multiplicative |
| `L/s` | — | `L3/T` | `0.001` | `0` | multiplicative |
| `US_gal/min` | `gpm` | `L3/T` | `6.30901964e-05` | `0` | multiplicative |
| `cfm` | `ft3/min`, `ft³/min` | `L3/T` | `0.0004719474432` | `0` | multiplicative |
| `m3/h` | `m³/h` | `L3/T` | `0.0002777777777777778` | `0` | multiplicative |
| `m3/s` | `m³/s` | `L3/T` | `1` | `0` | multiplicative |

Unit strings normalize Unicode superscripts `²/³`, Greek `μ` to `µ`, and the middle-dot `·` to `*` where a registered equivalent exists; SI prefixes are not generated dynamically beyond the explicit registry entries.

## 7. Error classes and machine-readable codes

| Exception | `.code` | Meaning / when raised |
|---|---|---|
| `ConversionError` | `CONVERSION_ERROR` | Base conversion or adapter failure. |
| `UnitUnknownError` | `UNIT_UNKNOWN` | The source or destination unit cannot be resolved. |
| `QuantityMismatchError` | `QUANTITY_MISMATCH` | The source/destination physical quantity kinds are incompatible. |
| `DimensionMismatchError` | `DIMENSION_MISMATCH` | The source and destination dimensions differ. |
| `ReferenceRequiredError` | `REFERENCE_REQUIRED` | A required reference/context such as epoch, terrain elevation, pressure reference, or origin is missing. |
| `FrameMismatchError` | `FRAME_MISMATCH` | A frame or transform direction is unsupported or malformed. |
| `VerticalReferenceError` | `VERTICAL_REFERENCE_MISMATCH` | A vertical-reference contract is incompatible. |
| `OutOfDomainError` | `OUT_OF_DOMAIN` | The numeric value lies outside the implemented physical/model domain. |
| `CRSMismatchError` | `CRS_MISMATCH` | CRS transformation information/backend is missing or invalid. |
| `DatumMismatchError` | `DATUM_MISMATCH` | Datum transformation context is incompatible. |
| `QuaternionConventionError` | `QUATERNION_CONVENTION_MISSING` | Quaternion order/algebra/direction/frame metadata is missing or unsupported. |
| `TimeReferenceError` | `TIME_REFERENCE_MISMATCH` | Time input is not a supported timezone-aware common-time representation. |
| `AirDataCalibrationError` | `AIRDATA_CALIBRATION_MISSING` | IAS/CAS calibration is missing or not invertible. |
| `PressureTypeMismatchError` | `PRESSURE_TYPE_MISMATCH` | Static/total/impact pressure semantics are inconsistent. |
| `GridConvergenceError` | `GRID_CONVERGENCE_MISSING` | True/Grid conversion lacks grid convergence. |
| `LogReferenceError` | `LOG_REFERENCE_MISSING` | A logarithmic pressure transform lacks `p_ref`. |
| `EulerSequenceError` | `EULER_SEQUENCE_MISSING` | Euler sequence is missing, unsupported, or singular for the requested solve. |
| `DataSemanticError` | `DATA_SEMANTIC_MISMATCH` | Data role is invalid or an unapproved semantic relabel was attempted. |
Catch `ConversionError` to handle all package-defined conversion failures and inspect `exc.code` for machine logic.
```python
from tdoc_unit_converter.errors import ConversionError
try:
    convert(1, "m", "s")
except ConversionError as exc:
    print(exc.code, str(exc))
```

## 8. Aviation Adapter Registry

| Adapter | Status in this package | Callable API names |
|---|---|---|
| `AviationUnitAdapter` | `complete` | `convert` |
| `NavigationFrameAdapter` | `complete` | `ned_to_enu`, `enu_to_ned`, `frd_to_flu`, `flu_to_frd`, `ecef_delta_to_enu`, `enu_delta_to_ecef`, `ecef_enu_covariance`, `ecef_to_local_enu`, `local_enu_to_ecef`, `body_to_navigation_vector`, `navigation_to_body_vector`, `body_navigation_covariance` |
| `GeodesyAdapter` | `complete_optional_pyproj` | `wgs84_to_ecef`, `ecef_to_wgs84`, `wgs84_to_utm`, `utm_to_wgs84`, `transform_crs`, `transform_datum` |
| `VerticalReferenceAdapter` | `complete` | `ellipsoidal_to_orthometric`, `orthometric_to_ellipsoidal`, `msl_to_agl`, `agl_to_msl`, `ned_down_to_altitude`, `altitude_to_ned_down` |
| `BaroAltitudeAdapter` | `complete_ISA_lower_layer` | `pressure_reference`, `qnh_to_qfe`, `qfe_to_qnh`, `pressure_altitude_lapse`, `flight_level_from_pressure_altitude`, `density_altitude_isa` |
| `HeadingConventionAdapter` | `complete` | `heading_nav_to_enu`, `heading_enu_to_nav`, `true_to_magnetic`, `magnetic_to_true`, `true_to_grid`, `grid_to_true` |
| `WindConventionAdapter` | `complete` | `wind_from_to_vector`, `wind_components_along_track`, `wind_triangle` |
| `AirDataAdapter` | `complete_subsonic` | `ias_to_cas`, `cas_to_ias`, `cas_to_eas`, `eas_to_cas`, `cas_to_tas`, `tas_to_cas`, `mach_to_tas`, `tas_to_mach`, `impact_pressure`, `total_pressure`, `dynamic_pressure` |
| `AttitudeAdapter` | `complete_tait_bryan` | `convert_quaternion`, `quaternion_covariance`, `quaternion_to_matrix`, `matrix_to_quaternion`, `euler_to_matrix`, `matrix_to_euler`, `euler_to_quaternion`, `quaternion_to_euler`, `euler_rates_to_body_rates`, `body_rates_to_euler_rates`, `euler_body_rate_covariance` |
| `TimeScaleAdapter` | `complete_table_through_2017` | `utc_to_tai_seconds`, `tai_seconds_to_utc`, `utc_to_gps_week_tow`, `gps_week_tow_to_utc`, `common_time_to_elapsed`, `elapsed_to_common_time` |
| `LogQuantityAdapter` | `complete` | `pressure_to_log_ratio`, `log_ratio_to_pressure`, `pressure_log_uncertainty`, `log_pressure_uncertainty` |
| `DataSemanticAdapter` | `complete` | `normalize_data_semantic_role`, `validate_data_semantics`, `adapt_data_semantics` |

## 9. Navigation frames, body frames, vectors, tensors, and covariance

#### `ned_to_enu(v)`
Converts a local vector from NED `[North, East, Down]` to ENU `[East, North, Up]`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `v` | 3-number sequence in source component units | The NED vector `(N,E,D)`. | Use for position delta, velocity, acceleration, or wind when all components share the same unit. |
**Output:** 3-tuple `(E,N,-D)` in the same component unit.
```python
ned_to_enu((100.0, 20.0, 5.0))  # (20.0, 100.0, -5.0)
```

#### `enu_to_ned(v)`
Converts ENU `[East, North, Up]` to NED `[North, East, Down]`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `v` | 3-number sequence | The ENU vector `(E,N,U)`. | Use for the inverse local-frame conversion. |
**Output:** 3-tuple `(N,E,-U)`.
```python
enu_to_ned((20.0,100.0,-5.0))
```

#### `frd_to_flu(v)`
Converts body-frame FRD `[Forward, Right, Down]` to FLU `[Forward, Left, Up]`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `v` | 3-number sequence | The FRD body vector. | Use when bridging aviation and robotics body-frame conventions. |
**Output:** 3-tuple `(F,-R,-D)`.
```python
frd_to_flu((40.0,2.0,1.0))
```

#### `flu_to_frd(v)`
Converts body-frame FLU to FRD.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `v` | 3-number sequence | The FLU body vector. | Use as the inverse of `frd_to_flu`. |
**Output:** 3-tuple `(F,-L,-U)`.
```python
flu_to_frd((40.0,-2.0,-1.0))
```

#### `ned_enu_covariance(P)`
Transforms a 3x3 covariance between NED and ENU using the symmetric frame matrix.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `P` | 3x3 covariance | The source covariance matrix. | Use whenever a NED/ENU vector covariance must remain consistent with the transformed vector. |
**Output:** 3x3 covariance `T P T^T`.
```python
ned_enu_covariance(((1,0,0),(0,2,0),(0,0,3)))
```

#### `frd_flu_covariance(P)`
Transforms a 3x3 covariance between FRD and FLU.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `P` | 3x3 covariance | The source body-vector covariance. | Use together with FRD/FLU vector conversion. |
**Output:** 3x3 covariance.

#### `ned_enu_tensor(G)`
Transforms a 3x3 second-order tensor such as a wind-gradient tensor between NED and ENU.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `G` | 3x3 tensor | The tensor expressed in the source frame. | Use `T G T^T` for a tensor whose two axes both change frame. |
**Output:** 3x3 tensor.

#### `ecef_delta_to_enu(delta_xyz, origin_lat_rad, origin_lon_rad)`
Rotates an ECEF delta vector into the local ENU tangent frame.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `delta_xyz` | 3-number ECEF delta, metres or another common component unit | The vector difference in ECEF axes. | Rotate a local displacement/vector into ENU. |
| `origin_lat_rad` | radians | The WGS84 geodetic latitude of the tangent origin. | Defines the local tangent orientation. |
| `origin_lon_rad` | radians | The WGS84 longitude of the tangent origin. | Defines the local tangent orientation. |
**Output:** 3-tuple `(E,N,U)` in the same component unit.

#### `enu_delta_to_ecef(delta_enu, origin_lat_rad, origin_lon_rad)`
Rotates a local ENU delta vector into ECEF axes.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `delta_enu` | 3-number local vector | The ENU delta vector. | Use for the inverse tangent-vector transform. |
| `origin_lat_rad` | radians | Origin latitude. | Defines local orientation. |
| `origin_lon_rad` | radians | Origin longitude. | Defines local orientation. |
**Output:** 3-tuple ECEF delta.

#### `ecef_enu_covariance(P, origin_lat_rad, origin_lon_rad, *, direction="ecef_to_enu")`
Transforms a 3x3 covariance between ECEF and local ENU.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `P` | 3x3 covariance | The source covariance. | Propagate location/vector covariance across the tangent-frame rotation. |
| `origin_lat_rad` | radians | Origin latitude. | Defines rotation. |
| `origin_lon_rad` | radians | Origin longitude. | Defines rotation. |
| `direction` | `ecef_to_enu` or `enu_to_ecef` | The requested covariance direction. | Select the direct or transposed rotation. |
**Output:** 3x3 covariance.
**Notes / REJECT conditions:** Any other `direction` raises `FRAME_MISMATCH`.

#### `ecef_to_local_enu(ecef_xyz, *, origin_lat_rad=None, origin_lon_rad=None, origin_h_m=None, origin_ecef=None)`
Converts an absolute ECEF point to local ENU using an explicit WGS84 origin.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `ecef_xyz` | 3-number metres | The absolute ECEF point `(X,Y,Z)`. | Convert a global Cartesian point into local coordinates. |
| `origin_lat_rad` | radians or `None` | Origin latitude. | Required with lon/height unless `origin_ecef` is given. |
| `origin_lon_rad` | radians or `None` | Origin longitude. | Required with lat/height unless derivable from `origin_ecef`. |
| `origin_h_m` | metres or `None` | Origin ellipsoidal height. | Required when origin is supplied geodetically. |
| `origin_ecef` | 3-number metres or `None` | Alternative absolute ECEF origin. | Avoid recomputing the origin point when already known. |
**Output:** 3-tuple local ENU metres.
**Notes / REJECT conditions:** Requires either a complete geodetic origin or `origin_ecef`; when only `origin_ecef` is given, lat/lon are derived.

#### `local_enu_to_ecef(enu_xyz, *, origin_lat_rad=None, origin_lon_rad=None, origin_h_m=None, origin_ecef=None)`
Converts a local ENU point/displacement to an absolute ECEF point.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `enu_xyz` | 3-number metres | The local ENU coordinate. | Convert local position to absolute ECEF. |
| `origin_lat_rad` | radians or `None` | Origin latitude. | Defines the local tangent origin. |
| `origin_lon_rad` | radians or `None` | Origin longitude. | Defines the local tangent origin. |
| `origin_h_m` | metres or `None` | Origin ellipsoidal height. | Completes a geodetic origin. |
| `origin_ecef` | 3-number metres or `None` | Alternative ECEF origin. | Use when the ECEF origin is cached. |
**Output:** 3-tuple absolute ECEF metres.

#### `body_to_navigation_vector(vector_body, *, rotation_matrix=None, quaternion=None, quaternion_order="wxyz", algebra="Hamilton")`
Rotates a vector from body coordinates to navigation coordinates using an explicit attitude.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `vector_body` | 3-number vector | The vector expressed in body axes. | Rotate sensor/velocity/force vectors into navigation axes. |
| `rotation_matrix` | 3x3 matrix or `None` | An active body-to-navigation rotation matrix. | Preferred when already available. |
| `quaternion` | 4-number sequence or `None` | A body-to-navigation quaternion. | Used when no rotation matrix is supplied. |
| `quaternion_order` | `wxyz` or `xyzw` | Quaternion component order. | Controls quaternion parsing. |
| `algebra` | `Hamilton` | Quaternion algebra convention. | Only Hamilton is implemented. |
**Output:** 3-tuple navigation-frame vector.
**Notes / REJECT conditions:** Either `rotation_matrix` or `quaternion` is required.

#### `navigation_to_body_vector(vector_nav, *, rotation_matrix=None, quaternion=None, quaternion_order="wxyz", algebra="Hamilton")`
Rotates a navigation-frame vector back into body coordinates.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `vector_nav` | 3-number vector | The navigation-frame vector. | Convert guidance/navigation vectors to body axes. |
| `rotation_matrix` | 3x3 matrix or `None` | Body-to-nav matrix whose transpose is used. | Provide when available. |
| `quaternion` | 4-number sequence or `None` | Body-to-nav quaternion. | Alternative attitude input. |
| `quaternion_order` | `wxyz` or `xyzw` | Quaternion order. | Parse quaternion correctly. |
| `algebra` | `Hamilton` | Quaternion algebra. | Only Hamilton is supported. |
**Output:** 3-tuple body-frame vector.

#### `body_navigation_covariance(P, *, rotation_matrix=None, quaternion=None, quaternion_order="wxyz", algebra="Hamilton", direction="body_to_nav")`
Transforms a 3x3 vector covariance between body and navigation frames.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `P` | 3x3 covariance | Source covariance. | Keep uncertainty aligned with a rotated vector. |
| `rotation_matrix` | 3x3 or `None` | Body-to-nav rotation. | Used directly when provided. |
| `quaternion` | 4-number or `None` | Body-to-nav quaternion. | Converted to a matrix when needed. |
| `direction` | `body_to_nav` or `nav_to_body` | Covariance transform direction. | Selects rotation or transpose. |
**Output:** 3x3 covariance.
**Notes / REJECT conditions:** Missing attitude raises `REFERENCE_REQUIRED`; invalid direction raises `FRAME_MISMATCH`.


## 10. Geodesy, WGS84, ECEF, UTM, CRS, and datum

#### `wgs84_to_ecef(lat_rad, lon_rad, h_m)`
Converts WGS84 geodetic latitude/longitude/ellipsoidal height to ECEF Cartesian coordinates using pure Python.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `lat_rad` | radians | WGS84 geodetic latitude. | Defines north/south position. |
| `lon_rad` | radians | WGS84 longitude. | Defines east/west position. |
| `h_m` | metres | Ellipsoidal height above WGS84 ellipsoid. | Completes the 3-D geodetic point. |
**Output:** Tuple `(X,Y,Z)` in metres.
```python
wgs84_to_ecef(math.radians(40.015), math.radians(-105.27), 1650.0)
```

#### `ecef_to_wgs84(x_m, y_m, z_m)`
Converts ECEF Cartesian coordinates to WGS84 geodetic coordinates using a dependency-free iterative solution.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `x_m` | metres | ECEF X coordinate. | Input global Cartesian point. |
| `y_m` | metres | ECEF Y coordinate. | Input global Cartesian point. |
| `z_m` | metres | ECEF Z coordinate. | Input global Cartesian point. |
**Output:** Tuple `(lat_rad, lon_rad, h_m)`.
**Notes / REJECT conditions:** The exact ECEF origin `(0,0,0)` is rejected because latitude/longitude are undefined.

#### `utm_epsg_from_wgs84(lat_deg, lon_deg)`
Selects the standard WGS84 UTM EPSG code for a latitude/longitude.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `lat_deg` | degrees, `[-80,84]` | Geodetic latitude. | Chooses northern/southern UTM EPSG family. |
| `lon_deg` | degrees, `[-180,180]` | Geodetic longitude. | Chooses UTM zone 1–60. |
**Output:** Integer EPSG code `326xx` (north) or `327xx` (south).
**Notes / REJECT conditions:** Standard UTM is limited here to latitude -80..84 degrees.

#### `wgs84_to_utm(lat_deg, lon_deg, h_m=None, *, target_epsg=None)`
Transforms WGS84 coordinates to an explicit or automatically selected WGS84 UTM CRS through optional `pyproj`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `lat_deg` | degrees | WGS84 latitude. | Input geodetic point. |
| `lon_deg` | degrees | WGS84 longitude. | Input geodetic point. |
| `h_m` | metres or `None` | Optional ellipsoidal height. | Enables 3-D CRS transform when supplied. |
| `target_epsg` | integer or `None` | Explicit WGS84 UTM EPSG code. | Override automatic zone selection. |
**Output:** `(easting_m, northing_m, epsg)` or `(easting_m, northing_m, h_out, epsg)` when height is supplied.
**Notes / REJECT conditions:** Requires `pyproj`; target EPSG must be 32601..32660 or 32701..32760.

#### `utm_to_wgs84(easting_m, northing_m, *, source_epsg=None, h_m=None)`
Transforms a UTM coordinate back to WGS84.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `easting_m` | metres | UTM easting. | Input projected X. |
| `northing_m` | metres | UTM northing. | Input projected Y. |
| `source_epsg` | integer | Source WGS84 UTM EPSG code. | Required to disambiguate zone and hemisphere. |
| `h_m` | metres or `None` | Optional height. | Requests 3-D output when provided. |
**Output:** `(lat_deg, lon_deg)` or `(lat_deg, lon_deg, h_out)`.
**Notes / REJECT conditions:** Missing `source_epsg` raises `REFERENCE_REQUIRED`; requires optional `pyproj`.

#### `transform_crs(x, y, z=None, *, source_crs=None, target_crs=None)`
Transforms coordinates between arbitrary CRS definitions supported by PROJ/pyproj.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `x` | number | Source X/longitude coordinate in source CRS units. | First coordinate passed to pyproj with `always_xy=True`. |
| `y` | number | Source Y/latitude coordinate in source CRS units. | Second coordinate. |
| `z` | number or `None` | Optional third coordinate. | Use for 3-D transforms. |
| `source_crs` | CRS string/object, preferably `EPSG:...` | Explicit source coordinate reference system. | Defines source datum/projection. |
| `target_crs` | CRS string/object, preferably `EPSG:...` | Explicit destination CRS. | Defines output datum/projection. |
**Output:** 2-tuple or 3-tuple from `pyproj.Transformer.transform`.
**Notes / REJECT conditions:** Both CRS values are mandatory; absence of `pyproj` raises `CRS_MISMATCH`.

#### `transform_datum(x, y, z=None, *, source_crs=None, target_crs=None)`
Performs an explicit datum/CRS transformation through pyproj/PROJ.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `x`,`y`,`z` | source CRS coordinates | The coordinate to transform. | Use for datum shifts with explicit CRS definitions. |
| `source_crs` | CRS identifier | Source datum/CRS. | Required context. |
| `target_crs` | CRS identifier | Target datum/CRS. | Required context. |
**Output:** Transformed coordinate tuple.
**Notes / REJECT conditions:** This is an alias-level semantic API over `transform_crs`; no datum is inferred automatically.


## 11. Vertical-reference and altitude adapters

#### `msl_to_agl(h_msl, terrain_msl)`
Converts altitude above mean sea level to altitude above local ground.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `h_msl` | metres | Object altitude relative to MSL. | Source vertical coordinate. |
| `terrain_msl` | metres | Ground elevation relative to the same MSL datum. | Required local terrain reference. |
**Output:** AGL height in metres.
```python
msl_to_agl(1500, 1200)  # 300
```

#### `agl_to_msl(h_agl, terrain_msl)`
Converts AGL height to MSL altitude.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `h_agl` | metres | Height above local ground. | Source local vertical value. |
| `terrain_msl` | metres | Ground MSL elevation. | Adds the common vertical reference. |
**Output:** MSL altitude in metres.

#### `ned_down_to_altitude(down, origin_altitude)`
Converts NED Down displacement to altitude relative to the origin altitude.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `down` | metres | Positive-down NED position component. | Subtract from origin altitude. |
| `origin_altitude` | metres | Altitude of NED origin in the chosen vertical datum. | Anchors the local NED coordinate. |
**Output:** Altitude in the same datum/metre unit.

#### `altitude_to_ned_down(altitude, origin_altitude)`
Converts altitude to NED Down displacement from an origin.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `altitude` | metres | Point altitude. | Source vertical value. |
| `origin_altitude` | metres | Origin altitude in the same datum. | Defines zero Down. |
**Output:** NED Down in metres.

#### `ellipsoidal_to_orthometric(h, geoid_undulation)`
Converts ellipsoidal height `h` to orthometric height `H=h-N`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `h` | metres | Ellipsoidal height. | Source GNSS/geodetic height. |
| `geoid_undulation` | metres | Geoid undulation `N` in the same datum/model. | Provides the geoid reference. |
**Output:** Orthometric height in metres.

#### `orthometric_to_ellipsoidal(H, geoid_undulation)`
Converts orthometric height to ellipsoidal height `h=H+N`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `H` | metres | Orthometric height. | Source MSL-like geoid height. |
| `geoid_undulation` | metres | Geoid undulation. | Restores ellipsoidal reference. |
**Output:** Ellipsoidal height in metres.


## 12. Barometric altitude, QNH/QFE/QNE, and ISA

#### `pressure_altitude_lapse(p_pa, p0=101325.0, T0=288.15, L=0.0065, Rd=287.05287, g0=9.80665)`
Computes pressure altitude in the constant-lapse lower ISA layer.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `p_pa` | Pa | Static pressure. | Input pressure used to infer pressure altitude. |
| `p0` | Pa | Layer base pressure. | Defaults to standard sea-level pressure. |
| `T0` | K | Layer base temperature. | ISA model parameter. |
| `L` | K/m | Positive temperature lapse-rate magnitude. | ISA lower-layer parameter. |
| `Rd` | J/(kg·K) | Specific gas constant for dry air. | Atmospheric model parameter. |
| `g0` | m/s² | Standard gravity. | Atmospheric model parameter. |
**Output:** Pressure altitude in metres.
**Notes / REJECT conditions:** Pressure must be positive and within the implementation plausibility bound.

#### `isa_pressure_at_altitude(h_m, *, p0=101325.0, T0=288.15, L=0.0065, Rd=287.05287, g0=9.80665)`
Computes ISA pressure at altitude in the constant-lapse layer.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `h_m` | metres | Altitude above the layer base. | Input altitude. |
| `p0` | Pa | Base pressure. | Sets pressure reference. |
| `T0` | K | Base temperature. | Sets temperature reference. |
| `L` | K/m | Lapse-rate magnitude. | Defines the model layer. |
| `Rd` | J/(kg·K) | Dry-air gas constant. | Model parameter. |
| `g0` | m/s² | Standard gravity. | Model parameter. |
**Output:** Pressure in Pa.
**Notes / REJECT conditions:** Altitudes at or above `T0/L` are rejected; this is not a full piecewise standard atmosphere.

#### `qnh_to_qfe(qnh_pa, *, elevation_m=None, atmospheric_model="ISA")`
Converts QNH pressure setting to QFE at a declared elevation under the implemented ISA model.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `qnh_pa` | Pa | QNH pressure setting. | Sea-level-like reference input. |
| `elevation_m` | metres | Aerodrome/reference elevation. | Mandatory reference for QNH→QFE. |
| `atmospheric_model` | `ISA` | Declared atmospheric model. | Only `ISA` is implemented. |
**Output:** QFE pressure in Pa.
**Notes / REJECT conditions:** Missing elevation or another model name raises `REFERENCE_REQUIRED`.

#### `qfe_to_qnh(qfe_pa, *, elevation_m=None, atmospheric_model="ISA")`
Converts QFE to QNH under the declared lower-layer ISA model.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `qfe_pa` | Pa | QFE setting. | Source field/reference pressure. |
| `elevation_m` | metres | Reference elevation. | Required to restore QNH. |
| `atmospheric_model` | `ISA` | Atmospheric model selector. | Must be `ISA`. |
**Output:** QNH in Pa.

#### `pressure_reference(value_pa, *, source=None, target=None, elevation_m=None, atmospheric_model="ISA")`
Converts explicitly declared altimeter settings among QNH, QFE, and QNE.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `value_pa` | Pa | Source pressure setting. | Input pressure value. |
| `source` | `QNH`,`QFE`,`QNE` | Source pressure-reference semantics. | Must be explicit. |
| `target` | `QNH`,`QFE`,`QNE` | Target pressure-reference semantics. | Must be explicit. |
| `elevation_m` | metres or `None` | Reference elevation. | Required for cross-reference conversions. |
| `atmospheric_model` | `ISA` | Atmospheric model. | Used for QNH/QFE relation. |
**Output:** Pressure setting in Pa.
**Notes / REJECT conditions:** QNE is fixed to 101325 Pa in this contract; conversions do not infer missing reference context.

#### `flight_level_from_pressure_altitude(h_m)`
Converts pressure altitude in metres to nominal flight level `FL = feet/100`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `h_m` | metres | Pressure altitude. | Convert to feet then divide by 100. |
**Output:** Dimensionless numeric flight-level value.
```python
flight_level_from_pressure_altitude(3048)  # about 100
```

#### `density_altitude_isa(rho_actual, *, rho0=1.225, T0=288.15, L=0.0065, Rd=287.05287, g0=9.80665)`
Inverts the lower-layer ISA density profile to estimate density altitude.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `rho_actual` | kg/m3 | Actual air density. | Input density to match against ISA. |
| `rho0` | kg/m3 | ISA sea-level density. | Reference density. |
| `T0` | K | Base temperature. | ISA model parameter. |
| `L` | K/m | Lapse rate. | ISA model parameter. |
| `Rd` | J/(kg·K) | Dry-air gas constant. | ISA model parameter. |
| `g0` | m/s² | Standard gravity. | ISA model parameter. |
**Output:** Density altitude in metres.
**Notes / REJECT conditions:** Density must be positive.


## 13. Heading, magnetic/grid conventions, and wind

#### `heading_nav_to_enu(angle_rad)`
Converts navigation heading clockwise from North to mathematical ENU angle counter-clockwise from East.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `angle_rad` | radians | Navigation heading. | Change angle convention without changing direction. |
**Output:** Wrapped angle in `[0,2π)` radians.

#### `heading_enu_to_nav(angle_rad)`
Converts mathematical ENU angle to clockwise-from-North navigation heading.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `angle_rad` | radians | ENU mathematical angle. | Restore aviation navigation convention. |
**Output:** Wrapped navigation heading in radians.

#### `true_to_magnetic(true_rad, variation_rad)`
Converts True heading to Magnetic using `mag=true-variation`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `true_rad` | radians | True heading. | Source direction. |
| `variation_rad` | radians | Magnetic variation/declination using the package sign convention. | Apply local magnetic correction. |
**Output:** Wrapped Magnetic heading in radians.

#### `magnetic_to_true(mag_rad, variation_rad)`
Converts Magnetic heading to True using `true=mag+variation`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `mag_rad` | radians | Magnetic heading. | Source direction. |
| `variation_rad` | radians | Magnetic variation. | Restore True heading. |
**Output:** Wrapped True heading in radians.

#### `true_to_grid(true_rad, *, grid_convergence_rad=None)`
Converts True heading to Grid heading using explicit grid convergence.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `true_rad` | radians | True heading. | Source direction. |
| `grid_convergence_rad` | radians | Grid convergence at the location. | Mandatory correction from true north to grid north. |
**Output:** Wrapped Grid heading in radians.
**Notes / REJECT conditions:** Missing convergence raises `GRID_CONVERGENCE_MISSING`.

#### `grid_to_true(grid_rad, *, grid_convergence_rad=None)`
Converts Grid heading back to True heading.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `grid_rad` | radians | Grid heading. | Source direction. |
| `grid_convergence_rad` | radians | Grid convergence. | Mandatory inverse correction. |
**Output:** Wrapped True heading in radians.

#### `wind_from_to_vector(speed, met_from_rad, vertical=0.0)`
Converts meteorological wind FROM direction to a wind TO vector in ENU components.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `speed` | m/s or any consistent speed unit | Horizontal wind magnitude. | Scale horizontal components. |
| `met_from_rad` | radians clockwise from North | Meteorological direction the wind comes from. | Converts FROM convention to vector TO convention. |
| `vertical` | same speed unit | ENU Up component. | Add optional vertical wind. |
**Output:** Tuple `(East, North, Up)` in the input speed unit.

#### `wind_components_along_track(wind_to_enu, track_rad)`
Projects a wind TO vector into tailwind, headwind, and crosswind relative to a track.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `wind_to_enu` | at least `(E,N)` speed components | Wind vector pointing TO in ENU. | Input vector for track projection. |
| `track_rad` | radians clockwise from North | Ground-track direction. | Defines forward and right axes. |
**Output:** Dict `{"tailwind":..., "headwind":..., "crosswind":...}`; positive crosswind is to the right.

#### `wind_triangle(air_velocity, wind_to)`
Adds air-relative velocity and wind TO velocity componentwise to obtain ground velocity.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `air_velocity` | numeric vector | Vehicle velocity relative to air. | One side of the wind triangle. |
| `wind_to` | same-length vector | Wind velocity pointing TO. | Adds atmospheric motion. |
**Output:** Tuple ground velocity with the same number of components.
**Notes / REJECT conditions:** Both vectors must have compatible component order/frame and units; the function does not validate semantics.


## 14. Air-data adapter: IAS, CAS, EAS, TAS, Mach, and pressure types

#### `ias_to_cas(ias, *, calibration=None)`
Applies explicit instrument/position calibration to IAS to obtain CAS.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `ias` | m/s or any internally consistent speed unit | Indicated airspeed. | Source indicated measurement. |
| `calibration` | callable or `{"scale":a,"offset":b}` | IAS→CAS calibration law. | Correct instrument/position error. |
**Output:** CAS in the same unit basis as the calibration.
**Notes / REJECT conditions:** Calibration is mandatory; a mapping computes `CAS=scale*IAS+offset`.

#### `cas_to_ias(cas, *, calibration=None)`
Inverts an affine IAS/CAS calibration.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `cas` | speed | Calibrated airspeed. | Source corrected speed. |
| `calibration` | affine dict | Calibration with non-zero scale. | Invert `scale*IAS+offset`. |
**Output:** IAS.
**Notes / REJECT conditions:** Callable calibration cannot be inverted automatically; only affine mappings are accepted.

#### `impact_pressure(total_pressure_pa, static_pressure_pa)`
Computes impact pressure `qc = total - static`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `total_pressure_pa` | Pa | Pitot total/stagnation pressure. | Source pressure. |
| `static_pressure_pa` | Pa | Static ambient pressure. | Reference pressure. |
**Output:** Impact pressure in Pa.
**Notes / REJECT conditions:** Total pressure must be at least static pressure and static pressure must be positive.

#### `total_pressure(static_pressure_pa, impact_pressure_pa)`
Computes total pressure as static plus impact pressure.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `static_pressure_pa` | Pa | Static pressure. | Base pressure. |
| `impact_pressure_pa` | Pa | Impact pressure. | Adds ram-pressure contribution. |
**Output:** Total pressure in Pa.

#### `dynamic_pressure(rho, tas)`
Computes incompressible dynamic pressure `q=0.5*rho*TAS^2`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `rho` | kg/m3 | Air density. | Sets fluid mass density. |
| `tas` | m/s | True airspeed. | Sets relative airspeed. |
**Output:** Dynamic pressure in Pa when SI inputs are used.

#### `mach_to_tas(mach, *, speed_of_sound=None, temperature_k=None, gamma=1.4, gas_constant=287.05287)`
Converts Mach to TAS using an explicit sound speed or ideal-gas sound speed from temperature.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `mach` | dimensionless | Mach number. | Scales local speed of sound. |
| `speed_of_sound` | m/s or `None` | Explicit local speed of sound. | Preferred when known. |
| `temperature_k` | K or `None` | Static air temperature. | Used to compute sound speed if none is supplied. |
| `gamma` | dimensionless | Specific-heat ratio. | Defaults to dry-air-like 1.4. |
| `gas_constant` | J/(kg·K) | Specific gas constant. | Defaults to 287.05287. |
**Output:** TAS in m/s when SI context is used.
**Notes / REJECT conditions:** Either sound speed or temperature is required.

#### `tas_to_mach(tas, **kw)`
Converts TAS to Mach using the same sound-speed context as `mach_to_tas`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `tas` | m/s | True airspeed. | Input speed. |
| `kw` | same keyword context as `mach_to_tas` | Sound-speed or temperature parameters. | Defines local speed of sound. |
**Output:** Dimensionless Mach number.

#### `tas_to_eas(tas, rho, rho0=1.225)`
Converts TAS to EAS by density ratio.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `tas` | m/s | True airspeed. | Source speed. |
| `rho` | kg/m3 | Actual air density. | Corrects for ambient density. |
| `rho0` | kg/m3 | Reference sea-level density. | Defines EAS reference. |
**Output:** EAS in m/s.

#### `eas_to_tas(eas, rho, rho0=1.225)`
Converts EAS to TAS by inverse density ratio.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `eas` | m/s | Equivalent airspeed. | Source speed. |
| `rho` | kg/m3 | Actual density. | Restores TAS. |
| `rho0` | kg/m3 | Reference density. | Defines EAS basis. |
**Output:** TAS in m/s.

#### `mach_from_impact_pressure(impact_pressure_pa, static_pressure_pa, gamma=1.4)`
Computes subsonic Mach from pitot impact and static pressures.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `impact_pressure_pa` | Pa | Impact pressure. | Pitot compressibility input. |
| `static_pressure_pa` | Pa | Static pressure. | Ambient pressure reference. |
| `gamma` | dimensionless | Specific-heat ratio. | Compressible-flow parameter. |
**Output:** Mach number.
**Notes / REJECT conditions:** Impact pressure must be non-negative and static pressure positive.

#### `impact_pressure_from_mach(mach, static_pressure_pa, gamma=1.4)`
Computes subsonic pitot impact pressure from Mach and static pressure.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `mach` | dimensionless, `0<=M<1` | Mach number. | Defines compressibility. |
| `static_pressure_pa` | Pa | Static pressure. | Sets pressure scale. |
| `gamma` | dimensionless | Specific-heat ratio. | Flow parameter. |
**Output:** Impact pressure in Pa.
**Notes / REJECT conditions:** Implemented relation is subsonic only.

#### `cas_from_impact_pressure(impact_pressure_pa, *, p0=101325.0, a0=340.294, gamma=1.4)`
Computes CAS from impact pressure using standard reference pressure and sound speed.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `impact_pressure_pa` | Pa | Impact pressure. | Input pitot quantity. |
| `p0` | Pa | Standard reference pressure. | CAS reference. |
| `a0` | m/s | Standard reference speed of sound. | CAS speed scale. |
| `gamma` | dimensionless | Specific-heat ratio. | Compressibility parameter. |
**Output:** CAS in m/s.

#### `impact_pressure_from_cas(cas, *, p0=101325.0, a0=340.294, gamma=1.4)`
Computes standard-reference impact pressure from subsonic CAS.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `cas` | m/s, `0<=CAS<a0` | Calibrated airspeed. | Input standard-reference airspeed. |
| `p0` | Pa | Reference pressure. | CAS standard reference. |
| `a0` | m/s | Reference sound speed. | CAS scale. |
| `gamma` | dimensionless | Specific-heat ratio. | Compressibility parameter. |
**Output:** Impact pressure in Pa.
**Notes / REJECT conditions:** Subsonic relation only.

#### `cas_to_eas(cas, *, static_pressure_pa=None, gamma=1.4, p0=101325.0, a0=340.294, rho0=1.225)`
Converts CAS to EAS through impact pressure, Mach, and dynamic pressure.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `cas` | m/s | Calibrated airspeed. | Source air-data speed. |
| `static_pressure_pa` | Pa | Ambient static pressure. | Mandatory operating pressure. |
| `gamma` | dimensionless | Specific-heat ratio. | Flow parameter. |
| `p0` | Pa | CAS reference pressure. | Standard calibration parameter. |
| `a0` | m/s | CAS reference sound speed. | Standard calibration parameter. |
| `rho0` | kg/m3 | EAS reference density. | Defines EAS. |
**Output:** EAS in m/s.

#### `eas_to_cas(eas, *, static_pressure_pa=None, gamma=1.4, p0=101325.0, a0=340.294, rho0=1.225)`
Converts EAS back to CAS.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `eas` | m/s | Equivalent airspeed. | Source speed. |
| `static_pressure_pa` | Pa | Ambient static pressure. | Mandatory context. |
| `gamma`,`p0`,`a0`,`rho0` | standard model parameters | Compressible-flow/reference constants. | Override only with a consistent air-data contract. |
**Output:** CAS in m/s.

#### `cas_to_tas(cas, *, static_pressure_pa=None, temperature_k=None, density=None, gamma=1.4, gas_constant=287.05287)`
Converts CAS to TAS through EAS and actual density.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `cas` | m/s | Calibrated airspeed. | Source speed. |
| `static_pressure_pa` | Pa | Static pressure. | Required by CAS→EAS. |
| `temperature_k` | K or `None` | Static temperature. | Used with pressure to compute density if density is absent. |
| `density` | kg/m3 or `None` | Actual air density. | Can replace temperature-based density computation. |
| `gamma` | dimensionless | Specific-heat ratio. | Flow parameter. |
| `gas_constant` | J/(kg·K) | Dry-air gas constant. | Density calculation parameter. |
**Output:** TAS in m/s.
**Notes / REJECT conditions:** Static pressure is always required by the current CAS→EAS path; additionally supply density or temperature.

#### `tas_to_cas(tas, *, static_pressure_pa=None, temperature_k=None, density=None, gamma=1.4, gas_constant=287.05287)`
Converts TAS to CAS through actual density and EAS.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `tas` | m/s | True airspeed. | Source speed. |
| `static_pressure_pa` | Pa | Static pressure. | Required for EAS→CAS. |
| `temperature_k` | K or `None` | Static temperature. | Computes density with static pressure when density is absent. |
| `density` | kg/m3 or `None` | Actual density. | Alternative to pressure+temperature density calculation. |
| `gamma` | dimensionless | Specific-heat ratio. | Flow parameter. |
| `gas_constant` | J/(kg·K) | Specific gas constant. | Density parameter. |
**Output:** CAS in m/s.


## 15. Attitude, quaternion, Euler conventions, and angular rates

#### `quaternion_to_matrix(q, *, order="wxyz", algebra="Hamilton")`
Normalizes a quaternion and converts it to a 3x3 active rotation matrix.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `q` | 4 numbers | Quaternion components. | Represent attitude. |
| `order` | `wxyz` or `xyzw` | Component order. | Parse quaternion correctly. |
| `algebra` | `Hamilton` | Quaternion multiplication convention. | Only Hamilton is implemented. |
**Output:** 3x3 rotation matrix.
**Notes / REJECT conditions:** Zero quaternion is invalid.

#### `matrix_to_quaternion(R, *, order="wxyz", algebra="Hamilton")`
Converts a 3x3 rotation matrix to a normalized deterministic-hemisphere quaternion.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `R` | 3x3 rotation matrix | Attitude rotation matrix. | Convert matrix representation to quaternion. |
| `order` | `wxyz` or `xyzw` | Requested component order. | Format output. |
| `algebra` | `Hamilton` | Quaternion algebra. | Only Hamilton is supported. |
**Output:** 4-tuple quaternion.

#### `convert_quaternion(q, *, source_metadata=None, target_metadata=None)`
Converts quaternion convention/frame by matrix composition rather than component swapping.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `q` | 4-number quaternion | Source attitude quaternion. | Input attitude. |
| `source_metadata` | dict | Complete source quaternion/frame convention. | Required to interpret the source. |
| `target_metadata` | dict | Requested target convention; omitted fields inherit source values. | Defines output convention. |
**Output:** Quaternion in target order/convention.
**Notes / REJECT conditions:** Source metadata must contain `quaternion_order`, `quaternion_algebra`, `rotation_direction`, `active_or_passive`, `body_frame`, and `navigation_frame`; supported frame changes are FRD↔FLU and NED↔ENU.

Required quaternion metadata variables:
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `quaternion_order` | `wxyz` or `xyzw` | The component serialization order. | Prevents ambiguous quaternion parsing. |
| `quaternion_algebra` | `Hamilton` | The quaternion algebra convention. | Only Hamilton is accepted. |
| `rotation_direction` | `body_to_nav` or `nav_to_body` | The mapping represented by the attitude. | Controls matrix transposition. |
| `active_or_passive` | `active` or `passive` | Whether the quaternion actively rotates vectors or passively changes coordinates. | Controls interpretation before/after frame composition. |
| `body_frame` | `FRD` or `FLU` | The body-axis convention. | Enables explicit body-frame conversion. |
| `navigation_frame` | `NED` or `ENU` | The navigation-axis convention. | Enables explicit navigation-frame conversion. |
#### `quaternion_covariance(P, q, *, source_metadata=None, target_metadata=None, eps=1e-7)`
Propagates a 4x4 quaternion covariance through `convert_quaternion` using a numeric Jacobian.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `P` | 4x4 covariance | Source quaternion covariance. | Propagate attitude uncertainty. |
| `q` | 4-number quaternion | Linearization point. | Defines local Jacobian. |
| `source_metadata`,`target_metadata` | dicts | Quaternion convention metadata. | Define the transformation. |
| `eps` | small positive number | Finite-difference step. | Controls numeric Jacobian approximation. |
**Output:** 4x4 covariance.

#### `euler_to_matrix(angles_rad, *, sequence="ZYX")`
Converts intrinsic active Tait–Bryan Euler angles to a rotation matrix.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `angles_rad` | 3 radians in sequence order | Euler angles ordered by the sequence; for ZYX use `(yaw,pitch,roll)`. | Define orientation. |
| `sequence` | one of `XYZ`,`XZY`,`YXZ`,`YZX`,`ZXY`,`ZYX` | Intrinsic Tait–Bryan axis sequence. | Select Euler convention. |
**Output:** 3x3 rotation matrix.
**Notes / REJECT conditions:** Repeated-axis sequences such as ZXZ are not implemented.

#### `matrix_to_euler(R, *, sequence="ZYX")`
Converts a rotation matrix to intrinsic Tait–Bryan angles in the selected sequence.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `R` | 3x3 rotation matrix | Source orientation. | Recover Euler representation. |
| `sequence` | supported six Tait–Bryan sequences | Requested angle convention. | Orders output angles. |
**Output:** 3-tuple radians in sequence order.

#### `euler_to_quaternion(angles_rad, *, sequence="ZYX", order="wxyz", algebra="Hamilton")`
Converts Euler/Tait–Bryan angles to quaternion through a rotation matrix.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `angles_rad` | 3 radians | Euler angles in sequence order. | Source attitude. |
| `sequence` | supported Tait–Bryan sequence | Euler convention. | Defines rotation order. |
| `order` | `wxyz` or `xyzw` | Quaternion output order. | Formats output. |
| `algebra` | `Hamilton` | Quaternion algebra. | Only supported algebra. |
**Output:** 4-tuple quaternion.

#### `quaternion_to_euler(q, *, sequence="ZYX", order="wxyz", algebra="Hamilton")`
Converts quaternion attitude to Euler/Tait–Bryan angles.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `q` | 4-number quaternion | Source attitude. | Input quaternion. |
| `sequence` | supported Tait–Bryan sequence | Requested Euler convention. | Defines output angle order. |
| `order` | `wxyz` or `xyzw` | Input quaternion order. | Parses quaternion. |
| `algebra` | `Hamilton` | Quaternion algebra. | Only Hamilton is supported. |
**Output:** 3-tuple radians in sequence order.

#### `euler_rates_to_body_rates(euler_rates_rad_s, angles_rad, *, sequence="ZYX")`
Maps Euler angle rates to body angular rates `(p,q,r)` using a kinematic Jacobian.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `euler_rates_rad_s` | 3 values rad/s in sequence order | Rates of the Euler angles. | Convert parameter rates to physical body rates. |
| `angles_rad` | 3 radians in sequence order | Current Euler orientation. | Defines the kinematic Jacobian. |
| `sequence` | supported Tait–Bryan sequence | Euler convention. | Selects the rate mapping. |
**Output:** 3-tuple body rates `(p,q,r)` in rad/s.

#### `body_rates_to_euler_rates(body_rates_rad_s, angles_rad, *, sequence="ZYX")`
Solves the inverse kinematic mapping from body rates to Euler angle rates.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `body_rates_rad_s` | 3 values rad/s | Body angular velocity `(p,q,r)`. | Source gyroscope-like rates. |
| `angles_rad` | 3 radians | Current Euler angles. | Defines inverse Jacobian. |
| `sequence` | supported Tait–Bryan sequence | Euler convention. | Defines output rate order. |
**Output:** 3-tuple Euler rates in rad/s.
**Notes / REJECT conditions:** Near singular configurations may raise `EulerSequenceError` because the Jacobian is ill-conditioned/singular.

#### `euler_body_rate_covariance(P, angles_rad, *, sequence="ZYX", direction="euler_to_body")`
Propagates a 3x3 angular-rate covariance through the Euler/body-rate Jacobian.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `P` | 3x3 covariance | Source rate covariance. | Propagate angular-rate uncertainty. |
| `angles_rad` | 3 radians | Current Euler orientation. | Defines Jacobian. |
| `sequence` | supported sequence | Euler convention. | Defines Jacobian. |
| `direction` | `euler_to_body` or `body_to_euler` | Covariance direction. | Select forward or inverse Jacobian. |
**Output:** 3x3 covariance.


## 16. Time scales: UTC, TAI, GPS, mission elapsed, and FMI time

Built-in leap-second table version: `IERS-compatible-through-2017-01-01`; the table supports UTC from 1972-01-01 and contains step values through 2017-01-01.

#### `tai_minus_utc(utc_value)`
Returns the built-in TAI−UTC offset applicable at a UTC instant.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `utc_value` | timezone-aware datetime or ISO-8601 string with offset/Z | UTC/common-time input. | Lookup leap-second offset. |
**Output:** Integer-like seconds offset.
**Notes / REJECT conditions:** Dates before 1972-01-01 are outside the built-in table domain.

#### `utc_to_tai_seconds(utc_value)`
Converts UTC to TAI-like continuous seconds relative to Unix epoch plus TAI−UTC.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `utc_value` | timezone-aware datetime or ISO-8601 string | UTC instant. | Create scalar TAI seconds. |
**Output:** Floating-point seconds.

#### `tai_seconds_to_utc(tai_seconds)`
Converts package TAI seconds back to timezone-aware UTC.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `tai_seconds` | seconds | TAI-like scalar relative to package Unix epoch convention. | Recover UTC instant. |
**Output:** UTC `datetime` with timezone.

#### `utc_to_gps_seconds(utc_value)`
Converts UTC to continuous GPS seconds since 1980-01-06.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `utc_value` | timezone-aware datetime/string | UTC instant. | Compute GPS elapsed seconds including GPS−UTC offset. |
**Output:** Floating-point GPS seconds.
**Notes / REJECT conditions:** UTC before GPS epoch is rejected.

#### `utc_to_gps_week_tow(utc_value)`
Converts UTC to GPS week number and time-of-week.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `utc_value` | timezone-aware datetime/string | UTC instant. | Create standard GPS week/TOW representation. |
**Output:** Tuple `(week:int, tow_s:float)` where `0<=tow_s<604800`.

#### `gps_week_tow_to_utc(week, tow_s)`
Converts GPS week/time-of-week back to UTC.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `week` | non-negative integer | GPS week number. | Sets whole weeks since GPS epoch. |
| `tow_s` | seconds in `[0,604800)` | Time of week. | Sets offset inside the GPS week. |
**Output:** Timezone-aware UTC `datetime`.

#### `common_time_to_elapsed(common_time, *, epoch=None)`
Converts a common-time instant to mission/FMI elapsed seconds from an explicit epoch.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `common_time` | timezone-aware datetime/string | Current absolute time. | Source timestamp. |
| `epoch` | timezone-aware datetime/string | Mission/FMI zero-time epoch. | Mandatory time reference. |
**Output:** Elapsed seconds as float.
**Notes / REJECT conditions:** No epoch is inferred.

#### `elapsed_to_common_time(elapsed_s, *, epoch=None)`
Converts mission/FMI elapsed seconds back to common time.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `elapsed_s` | seconds | Elapsed time from epoch. | Source simulation/mission time. |
| `epoch` | timezone-aware datetime/string | Mission/FMI epoch. | Anchors absolute time. |
**Output:** Timezone-aware UTC `datetime`.


## 17. Log-pressure adapter

#### `pressure_to_log_ratio(p, *, p_ref=None)`
Computes the dimensionless logarithmic pressure ratio `ln(p/p_ref)`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `p` | positive pressure, same unit as p_ref | Physical pressure. | Numerator of normalized logarithm. |
| `p_ref` | positive pressure | Reference pressure in the same unit. | Makes the logarithm dimensionless. |
**Output:** Dimensionless float with conceptual unit `1`.
**Notes / REJECT conditions:** Missing `p_ref` raises `LOG_REFERENCE_MISSING`; non-positive pressure is rejected.

#### `log_ratio_to_pressure(log_ratio, *, p_ref=None)`
Inverts a logarithmic pressure ratio to physical pressure.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `log_ratio` | dimensionless | Value `ln(p/p_ref)`. | Source log quantity. |
| `p_ref` | positive pressure | Reference pressure. | Restores the physical pressure scale. |
**Output:** Pressure in the same unit as `p_ref`.

#### `pressure_log_uncertainty(p, u_p)`
Propagates pressure standard uncertainty to log-ratio uncertainty using `u_log=|u_p/p|`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `p` | positive pressure | Pressure linearization value. | Sensitivity denominator. |
| `u_p` | non-negative pressure uncertainty | Standard uncertainty of pressure. | Propagate to dimensionless log space. |
**Output:** Dimensionless standard uncertainty.

#### `log_pressure_uncertainty(log_ratio, u_log, *, p_ref=None)`
Propagates log-ratio uncertainty back to pressure using first-order sensitivity.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `log_ratio` | dimensionless | Log pressure ratio. | Defines reconstructed pressure. |
| `u_log` | non-negative dimensionless uncertainty | Standard uncertainty in log space. | Scale by reconstructed pressure. |
| `p_ref` | positive pressure | Reference pressure. | Required to reconstruct pressure. |
**Output:** Pressure standard uncertainty in the unit of `p_ref`.


## 18. DataSemanticAdapter

Canonical semantic roles are `current_state`, `prior`, `reference`, and `truth`; accepted text is normalized to lowercase with spaces/hyphens converted to underscores where supported.

#### `normalize_data_semantic_role(role)`
Normalizes and validates a data semantic role.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `role` | string | Semantic role label. | Canonicalize role naming before validation. |
**Output:** One of `current_state`, `prior`, `reference`, `truth`.
**Notes / REJECT conditions:** Missing or unknown role raises `DATA_SEMANTIC_MISMATCH`.

#### `validate_data_semantics(*, source_role=None, target_role=None, allow_relabel=False, provenance=None)`
Validates whether a value may retain or explicitly change semantic role.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `source_role` | role string | Existing semantic role. | Defines source meaning. |
| `target_role` | role string or `None` | Requested semantic role. | Defaults to source role. |
| `allow_relabel` | bool | Explicit authorization for cross-role relabel. | Must be true to change roles. |
| `provenance` | non-empty value/string or `None` | Reason/evidence for semantic relabel. | Mandatory when source and target differ. |
**Output:** Audit dict with `source_role`, `target_role`, `relabelled`, and `provenance`.
**Notes / REJECT conditions:** The function never changes the numeric value; cross-role relabel without explicit authorization and provenance is rejected.

#### `adapt_data_semantics(value, *, source_role=None, target_role=None, allow_relabel=False, provenance=None, metadata=None)`
Attaches validated semantic-role metadata without modifying the payload value.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `value` | any Python value | Payload to label. | Preserve data while controlling semantics. |
| `source_role` | role string | Current role. | Required semantic input. |
| `target_role` | role string or `None` | Desired role. | Defaults to source role. |
| `allow_relabel` | bool | Explicit cross-role permission. | Required for semantic change. |
| `provenance` | value/string or `None` | Reason/evidence for relabel. | Required when relabeling. |
| `metadata` | dict or `None` | Existing metadata. | Merged with semantic audit fields. |
**Output:** Dict `{"value": value, "semantics": target_role, "metadata": {...}}`.
```python
adapt_data_semantics({"x":1.0}, source_role="current_state")
adapt_data_semantics(42, source_role="truth", target_role="reference", allow_relabel=True, provenance="validation reference")
```


## 19. Additional aviation utility APIs

#### `air_angles_frd(u, v, w)`
Computes airspeed magnitude, angle of attack, and sideslip from an FRD air-relative velocity vector.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `u` | m/s | Forward air-relative velocity. | Longitudinal component. |
| `v` | m/s | Rightward air-relative velocity. | Sideslip component. |
| `w` | m/s | Downward air-relative velocity. | Vertical component. |
**Output:** Dict `{"airspeed":Va,"alpha":rad,"beta":rad}`.
**Notes / REJECT conditions:** Zero airspeed is rejected.

#### `flight_path_angle_enu(ve, vn, vu)`
Computes flight-path angle from ENU velocity components.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `ve` | m/s | East velocity. | Horizontal component. |
| `vn` | m/s | North velocity. | Horizontal component. |
| `vu` | m/s | Up velocity. | Defines climb/descent sign. |
**Output:** Angle in radians `atan2(vu,horizontal_speed)`.

#### `flight_path_angle_ned(vn, ve, vd)`
Computes flight-path angle from NED velocity components with positive climb angle.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `vn` | m/s | North velocity. | Horizontal component. |
| `ve` | m/s | East velocity. | Horizontal component. |
| `vd` | m/s | Down velocity. | Negated to obtain positive-up climb sign. |
**Output:** Flight-path angle in radians.

#### `slope_ratio_to_angle(s)`
Converts slope ratio rise/run to angle.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `s` | dimensionless ratio | Slope ratio. | Convert geometric slope to radians. |
**Output:** Angle in radians `atan(s)`.

#### `slope_percent_to_angle(pct)`
Converts slope percent to angle.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `pct` | percent number | Slope expressed as 100*rise/run. | Convert percent grade to radians. |
**Output:** Angle in radians.

#### `fuel_volume_to_mass(volume_m3, density_kg_m3)`
Converts fuel volume to mass using explicit fuel density.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `volume_m3` | m3 | Fuel volume. | Input stored/consumed volume. |
| `density_kg_m3` | kg/m3 | Fuel density at the relevant condition. | Provides the physical basis for volume-to-mass conversion. |
**Output:** Fuel mass in kg.

#### `vector_norm(v)`
Computes Euclidean norm of a numeric vector.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `v` | numeric sequence | Vector components. | Obtain scalar magnitude. |
**Output:** Non-negative float.
**Notes / REJECT conditions:** This helper performs no frame or unit validation.


## 20. Generic first-order uncertainty helpers

#### `propagate_uncertainty_numeric(func, x, u_x, *, eps=None)`
Numerically propagates scalar uncertainty using a central-difference derivative.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `func` | callable scalar→scalar | Transformation function. | Defines nonlinear mapping. |
| `x` | number | Linearization point. | Point where derivative is estimated. |
| `u_x` | non-negative number | Input standard uncertainty. | Scale by local sensitivity. |
| `eps` | number or `None` | Finite-difference half-step. | Override automatic step when numerical conditioning requires it. |
**Output:** Approximate output standard uncertainty.
**Notes / REJECT conditions:** Negative uncertainty raises `UNCERTAINTY_INVALID`.

#### `propagate_covariance_numeric(func, x, P, *, eps=1e-6)`
Numerically propagates small-vector covariance with a finite-difference Jacobian.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `func` | callable tuple→tuple | Vector transformation. | Defines nonlinear mapping. |
| `x` | numeric tuple | Linearization vector. | Sets Jacobian point. |
| `P` | NxN covariance | Input covariance matching `len(x)`. | Propagate uncertainty. |
| `eps` | positive number | Per-coordinate finite-difference step. | Controls Jacobian approximation. |
**Output:** MxM covariance for an M-component output.
**Notes / REJECT conditions:** Input covariance shape must match the input vector and output size must remain constant.


## 21. Low-level matrix utilities

These functions are callable public names in `adapters.py`, but application code should normally prefer the higher-level adapter APIs above.

#### `matvec(M, v)`
Multiplies a matrix by a vector.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `M` | numeric matrix | Transformation matrix. | Low-level linear algebra. |
| `v` | numeric vector | Input vector. | Low-level linear algebra. |
**Output:** Tuple result.

#### `transpose(M)`
Returns matrix transpose.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `M` | numeric matrix | Input matrix. | Low-level covariance/frame operations. |
**Output:** Tuple-of-tuples/tuple rows.

#### `matmul(A, B)`
Multiplies two matrices.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `A`,`B` | compatible numeric matrices | Input matrices. | Low-level composition. |
**Output:** Tuple-of-tuples matrix.

#### `transform_covariance(P, T)`
Computes `T P T^T`.
| Variable | Accepted format / unit | Definition | Use |
|---|---|---|---|
| `P` | covariance matrix | Source covariance. | Propagate through a linear transform. |
| `T` | transform matrix | Linear transform. | Defines covariance mapping. |
**Output:** Transformed covariance matrix.


## 22. End-to-end usage examples

### 22.1 Scalar and vector unit conversion
```python
from tdoc_unit_converter import UnitConverter, convert

print(convert(36, "km/h", "m/s"))
print(convert(20, "degC", "K"))
print(convert(900, "hPa", "Pa"))
print(convert(200, "Wh", "J"))

c = UnitConverter()
r = c.convert((36,72,108), "km/h", "m/s", uncertainty=(0.36,0.36,0.36))
print(r.value, r.uncertainty, r.audit)
```
### 22.2 Aviation units before semantic transforms
```python
from tdoc_unit_converter import convert
alt_m = convert(10000, "ft", "m")
va_ms = convert(120, "knot", "m/s")
p_pa = convert(29.92, "inHg", "Pa")
climb_ms = convert(500, "ft/min", "m/s")
```
### 22.3 NED/ENU and MSL/AGL
```python
from tdoc_unit_converter.adapters import ned_to_enu, msl_to_agl
v_enu = ned_to_enu((100.0, 20.0, 5.0))
h_agl = msl_to_agl(1500.0, terrain_msl=1200.0)
```
### 22.4 WGS84/ECEF/local ENU
```python
import math
from tdoc_unit_converter.adapters import *
lat = math.radians(40.015); lon = math.radians(-105.27); h = 1650.0
xyz = wgs84_to_ecef(lat, lon, h)
lat2, lon2, h2 = ecef_to_wgs84(*xyz)
enu = (100.0, 20.0, 5.0)
xyz2 = local_enu_to_ecef(enu, origin_lat_rad=lat, origin_lon_rad=lon, origin_h_m=h)
enu2 = ecef_to_local_enu(xyz2, origin_lat_rad=lat, origin_lon_rad=lon, origin_h_m=h)
```
### 22.5 UTM with optional pyproj
```python
from tdoc_unit_converter.adapters import wgs84_to_utm, utm_to_wgs84
e, n, epsg = wgs84_to_utm(40.015, -105.27)
lat, lon = utm_to_wgs84(e, n, source_epsg=epsg)
```
### 22.6 Quaternion frame/convention conversion
```python
from tdoc_unit_converter.adapters import convert_quaternion
src = {"quaternion_order":"wxyz","quaternion_algebra":"Hamilton","rotation_direction":"body_to_nav","active_or_passive":"active","body_frame":"FRD","navigation_frame":"NED"}
dst = {"quaternion_order":"xyzw","quaternion_algebra":"Hamilton","rotation_direction":"body_to_nav","active_or_passive":"active","body_frame":"FLU","navigation_frame":"ENU"}
q_out = convert_quaternion((1,0,0,0), source_metadata=src, target_metadata=dst)
```
### 22.7 Euler/body angular rates
```python
import math
from tdoc_unit_converter.adapters import euler_rates_to_body_rates, body_rates_to_euler_rates
angles = (math.radians(30), math.radians(5), math.radians(-2))  # ZYX: yaw,pitch,roll
euler_rates = (math.radians(1), math.radians(.5), math.radians(-.2))
pqr = euler_rates_to_body_rates(euler_rates, angles, sequence="ZYX")
euler_rates2 = body_rates_to_euler_rates(pqr, angles, sequence="ZYX")
```
### 22.8 UTC/GPS/TAI and FMI/mission elapsed
```python
from datetime import datetime, timezone
from tdoc_unit_converter.adapters import *
t = datetime(2026,8,21,13,10,tzinfo=timezone.utc)
week, tow = utc_to_gps_week_tow(t)
t_back = gps_week_tow_to_utc(week, tow)
tai = utc_to_tai_seconds(t)
epoch = datetime(2026,8,21,13,0,tzinfo=timezone.utc)
fmi_time = common_time_to_elapsed(t, epoch=epoch)
common_time = elapsed_to_common_time(fmi_time, epoch=epoch)
```
### 22.9 QNH/QFE/QNE and air-data chain
```python
from tdoc_unit_converter.adapters import *
qnh = 101325.0
elevation = 1600.0
qfe = qnh_to_qfe(qnh, elevation_m=elevation)
qne = pressure_reference(qnh, source="QNH", target="QNE", elevation_m=elevation)
cal = {"scale":1.01, "offset":-0.4}
ias = 50.0; ps = 90000.0; T = 280.0
cas = ias_to_cas(ias, calibration=cal)
eas = cas_to_eas(cas, static_pressure_pa=ps)
tas = cas_to_tas(cas, static_pressure_pa=ps, temperature_k=T)
```
### 22.10 Log pressure and semantic roles
```python
from tdoc_unit_converter.adapters import *
log_p = pressure_to_log_ratio(90000, p_ref=101325)
p = log_ratio_to_pressure(log_p, p_ref=101325)
state = adapt_data_semantics({"x":1.0}, source_role="current_state")
reference = adapt_data_semantics(42, source_role="truth", target_role="reference", allow_relabel=True, provenance="explicit validation reference")
```

## 23. Important REJECT / context rules

- `m -> s` is rejected because quantity and dimension are incompatible.
- `N*m` torque -> `J` energy is rejected even though the dimensions are physically similar because the registered quantity kinds are deliberately distinct.
- Absolute temperature and temperature difference are distinct quantity kinds; use `degC/K/degF` for absolute temperature and `delta_degC/delta_K/delta_degF` for differences.
- Frame changes such as NED↔ENU and body↔navigation are not performed by `UnitConverter`; call the corresponding adapter explicitly.
- WGS84/UTM/general CRS transformations require explicit CRS semantics and `pyproj` for projected/datum work; WGS84↔ECEF and ECEF↔local ENU are pure Python.
- MSL↔AGL requires a terrain MSL reference in the same vertical datum; the function cannot infer DEM datum compatibility.
- QNH/QFE/QNE conversion requires explicit source/target semantics and elevation context when crossing references.
- Mach is dimensionless and is not a unit synonym for speed; Mach↔TAS requires speed-of-sound or temperature context.
- IAS↔CAS requires an explicit instrument/position calibration; no generic calibration is assumed.
- CAS/EAS/TAS functions implement the package subsonic ideal-gas air-data profile; use a different validated model for transonic/supersonic regimes.
- Quaternion conversion requires convention metadata and performs matrix/frame composition; never swap quaternion components to emulate NED↔ENU or FRD↔FLU.
- UTC strings must contain `Z` or an explicit UTC offset; naive datetimes are rejected.
- Built-in leap-second data is versioned through 2017-01-01, so future deployments should manage table currency as part of configuration governance.
- `p ↔ ln(p/p_ref)` requires positive `p_ref`; the logarithmic result has unit `1`, not `Pa`.
- Semantic roles `current_state`, `prior`, `reference`, and `truth` are not interchangeable; cross-role relabel requires explicit permission and provenance.

## 24. Edge-device deployment guidance

- The core unit converter, WGS84↔ECEF, local-frame transforms, time-scale logic, attitude transforms, air-data equations, and semantic adapters use the Python standard library only.
- Install `pyproj` only on nodes that need UTM/general CRS/datum transformations; omitting it keeps the base runtime lighter.
- Cache immutable origins, rotation matrices, EPSG identifiers, atmospheric reference values, and calibration dictionaries instead of reconstructing them on every high-rate sample.
- Use explicit unit/frame/reference metadata at system boundaries and keep internal high-rate state in canonical units/frames to reduce repeated conversions.
- Numeric covariance helpers use finite differences and are more expensive than fixed linear transforms; precompute constant Jacobians where the application contract permits it.

## 25. Source examples included in the package

Run the basic example:
```bash
PYTHONPATH=src python examples/basic_usage.py
```
Run the comprehensive aviation example:
```bash
PYTHONPATH=src python examples/advance_usage.py
```
Run tests when `pytest` is available:
```bash
PYTHONPATH=src pytest -q
```

## 26. Private implementation names

Names beginning with `_` such as `_pyproj_transformer`, `_as_utc_datetime`, `_ecef_to_enu_rotation`, `_q_wxyz`, `_frame_matrix`, `_euler_rate_jacobian`, and `_solve3` are implementation details and are intentionally not documented as stable caller APIs.

