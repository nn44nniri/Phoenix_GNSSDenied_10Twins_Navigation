# HOW_USAGE — twins_layer2_v20260820_1232

This document is the complete usage reference for the code and active interfaces shipped in `twins_layer2_v20260820_1232`. It is generated from the actual Python API, FMI model descriptions, formula catalogs, signal schemas, Phoenix v3 configuration, and Layer-2/TEP resources in this package.

> **Scope:** The two FMUs are independent FMI 2.0 Co-Simulation components; no fast/slow scheduler, cross-twin coupling, STD, topology manager, network weight, or Center of Consistency is executed inside either FMU.

## 1. Package layout

```text
fmus/MESA_NAV.fmu
fmus/WingMPET.fmu
config/phoenix_drone_v3.yaml
python/twins_fmi/
python/build_tddt_layer2_tep.py
python/run_fast_slow_external.py
test-senarios/
resources/*_formula_catalog.json
resources/*_signal_schema.json
resources/tddt_layer2/<Twin>/
scripts/build_all.sh
scripts/package_fmus.py
tests/
```

## 2. Requirements and basic invocation

- Python 3 is required for the helper library, tests, scenario runners, TEP builder, and packaging scripts; the native FMU binaries themselves do not require Python at runtime.
- A C/C++ toolchain and CMake are required only when rebuilding the native FMU binaries.
- Run Python examples from the package root with `PYTHONPATH=python` when importing `twins_fmi` from an external script.

```bash
tar -xzf twins_layer2_v20260820_1232.tar.gz
cd twins_layer2_v20260820_1232
./scripts/build_all.sh
PYTHONPATH=python python3 test-senarios/mesa_nav_all_formulas_scenario.py
PYTHONPATH=python python3 test-senarios/wingmpet_all_formulas_scenario.py
```

## 3. Python library API

Recommended import:
```python
from twins_fmi import NativeFMU, FormulaFMU, DroneConfig, DomainTwin, TwinsLayer2, TEPVersionManager, SignalEnvelope
```

### 3.1 `native_fmu.py`

#### `FMIError`
Exception raised when FMI loading, status checking, or execution fails.
#### `VariableInfo`
Metadata record describing one FMI scalar variable.
#### `SignalEnvelope`
Eight-field signal envelope carrying value, unit, frame, timestamp, source, quality, uncertainty, and validity.

| Method | Parameters / accepted format | Return / purpose |
|---|---|---|
| `to_dict()` | Python positional/keyword values matching the signature. | `dict[str, Any]` — Serializes the SignalEnvelope or TwinPacket object into a plain JSON-compatible dictionary. |

#### `NativeFMU`
Low-level FMI 2.0 Co-Simulation runtime wrapper that owns one independent FMU instance.
- Constructor: `NativeFMU(path: str | Path, *, instance_name: str | None=None, start_time: float=0.0, stop_time: float | None=None, visible: bool=False, logging_on: bool=False, auto_initialize: bool=True)`.

| Method | Parameters / accepted format | Return / purpose |
|---|---|---|
| `initialize(*, start_time: float=0.0, stop_time: float \| None=None)` | Python positional/keyword values matching the signature. | `None` — Initializes the FMI instance and enters normal Co-Simulation mode at the requested start/stop time. |
| `set_values(values: Mapping[str, Any])` | Python positional/keyword values matching the signature. | `None` — Writes a mapping of FMI variable names to scalar values using the correct FMI scalar setter. |
| `get_values(names: Iterable[str])` | Python positional/keyword values matching the signature. | `dict[str, Any]` — Reads the requested FMI variable names and returns a name-to-value dictionary. |
| `signal_metadata(name: str)` | Python positional/keyword values matching the signature. | `dict[str, Any]` — Returns unit, frame, timestamp/source/quality/uncertainty/validity metadata for one signal. |
| `set_enveloped(values: Mapping[str, SignalEnvelope \| Mapping[str, Any] \| Any])` | Python positional/keyword values matching the signature. | `None` — Writes envelope values through FMI while retaining/validating the supplied side-band metadata. |
| `get_enveloped(names: Iterable[str])` | Python positional/keyword values matching the signature. | `dict[str, SignalEnvelope]` — Reads FMI values and returns them wrapped as SignalEnvelope objects with schema metadata. |
| `set(**values: Any)` | Python positional/keyword values matching the signature. | `None` — Convenience keyword wrapper around set_values for direct FMI variable names. |
| `get(*names: str)` | Python positional/keyword values matching the signature. | `dict[str, Any]` — Convenience positional-name wrapper around get_values for raw FMI variable names. |
| `step(dt: float, *, no_set_fmu_state_prior: bool=False)` | Python positional/keyword values matching the signature. | `float` — Executes one FMI 2.0 Co-Simulation doStep and returns the updated FMU time. |
| `reset(*, start_time: float=0.0, stop_time: float \| None=None, reinitialize: bool=True)` | Python positional/keyword values matching the signature. | `None` — Resets this FMU instance and optionally reinitializes it without affecting another twin instance. |
| `terminate()` | Python positional/keyword values matching the signature. | `None` — Calls FMI termination for the current component when it is initialized. |
| `list_variables(*, causality: str \| None=None, scalar_type: str \| None=None)` | Python positional/keyword values matching the signature. | `list[VariableInfo]` — Lists parsed FMI scalar-variable metadata, optionally filtered by causality or scalar type. |
| `close(*, suppress_errors: bool=False)` | Python positional/keyword values matching the signature. | `None` — Terminates/frees the FMI component and removes its temporary extraction directory. |


### 3.2 `formula_fmi.py`

#### `FormulaFMU`
Formula-aware wrapper that maps semantic operation/formula names to the FMI input/output aliases.
- Constructor: `FormulaFMU(path: str | Path, *, config: DroneConfig | str | Path | None=None, **kwargs: Any)`.

| Method | Parameters / accepted format | Return / purpose |
|---|---|---|
| `list_formulas()` | Python positional/keyword values matching the signature. | `list[str]` — Returns every active formula identifier published by the FMU formula catalog. |
| `list_operations()` | Python positional/keyword values matching the signature. | `list[int]` — Returns sorted active semantic operation codes from the formula catalog. |
| `operation_signature(operation_code: int)` | Python positional/keyword values matching the signature. | `Mapping[str, Any]` — Returns the operation name, input semantic names, output semantic names, and catalog metadata. |
| `configuration_inputs(operation_code: int)` | Python positional/keyword values matching the signature. | `dict[str, float]` — Returns the subset of an operation inputs that resolve exactly from DroneConfig. |
| `evaluate_operation(operation_code: int, *, communication_step: float=0.001, use_config: bool=True, require_all_inputs: bool=False, reset_before: bool=False, inputs: Mapping[str, Any] \| None=None, **named_inputs: Any)` | Python positional/keyword values matching the signature. | `dict[str, float]` — Sets semantic inputs, performs one FMI step, and returns all semantic outputs as a dictionary. |
| `evaluate_operation_enveloped(operation_code: int, *, communication_step: float=0.001, use_config: bool=True, require_all_inputs: bool=False, reset_before: bool=False, inputs: Mapping[str, Any] \| None=None, **named_inputs: Any)` | Python positional/keyword values matching the signature. | `dict[str, Any]` — Evaluates an operation and returns output values with their signal-envelope metadata. |
| `formula_signal_schema(formula_id: str)` | Python positional/keyword values matching the signature. | `dict[str, Any]` — Returns the input/output signal schema for one formula identifier. |
| `evaluate_formula(formula_id: str, *, communication_step: float=0.001, use_config: bool=True, require_all_inputs: bool=False, reset_before: bool=False, **inputs: Any)` | Python positional/keyword values matching the signature. | `float` — Evaluates the operation that owns a formula identifier and returns only that formula output. |


### 3.3 `drone_config.py`

#### `DroneConfig`
Phoenix v3 YAML configuration loader with exact semantic alias resolution and derived values.
- Constructor: `DroneConfig(path: str | Path=DEFAULT_CONFIG)`.

| Method | Parameters / accepted format | Return / purpose |
|---|---|---|
| `get(path: str, default: Any=None)` | Python positional/keyword values matching the signature. | `Any` — Returns a configuration value by dotted path or a default when the path is absent. |
| `require(path: str)` | Python positional/keyword values matching the signature. | `Any` — Returns a required configuration value and raises when it is absent. |
| `resolve(fmi_name: str, default: Any=None)` | Python positional/keyword values matching the signature. | `Any` — Maps an exact FMI semantic name/approved alias to a configuration or derived value. |
| `overlay(names: Iterable[str], fallback: Callable[[str, int], Any] \| None=None, *, strict: bool=False)` | Python positional/keyword values matching the signature. | `dict[str, float]` — Builds an input dictionary for a list of semantic names using config values and an optional fallback. |
| `direct_parameter_paths(model: str)` | Python positional/keyword values matching the signature. | `list[str]` — Returns the configuration paths classified as direct parameters for the requested model. |


### 3.4 `domain_twin.py`

#### `TwinPacket`
Serializable Layer-2 packet returned by DomainTwin.

| Method | Parameters / accepted format | Return / purpose |
|---|---|---|
| `to_dict()` | Python positional/keyword values matching the signature. | `dict[str, Any]` — Serializes the SignalEnvelope or TwinPacket object into a plain JSON-compatible dictionary. |

#### `TwinEpistemicProfile`
Reader/lookup helper for one twin’s TEP and validity resources.
- Constructor: `TwinEpistemicProfile(root: Path)`.

| Method | Parameters / accepted format | Return / purpose |
|---|---|---|
| `version()` | Python positional/keyword values matching the signature. | `implementation-defined Python object` — Returns the active TEP version label loaded for this twin. |
| `maturity()` | Python positional/keyword values matching the signature. | `implementation-defined Python object` — Returns the TEP evidence maturity label such as TEP_sim, TEP_hybrid, or TEP_operational. |
| `lookup(operation_code: int, operating: Mapping[str, Any] \| None=None)` | Python positional/keyword values matching the signature. | `implementation-defined Python object` — Finds the nearest TEP epistemic operating cell for an operation and current semantic inputs. |
| `validity(values: Mapping[str, Any])` | Python positional/keyword values matching the signature. | `implementation-defined Python object` — Evaluates runtime values against the twin validity envelope and returns score/reasons. |

#### `DomainTwin`
Layer-2 wrapper that returns state plus uncertainty, quality, validity, reliability, context, time, and provenance.
- Constructor: `DomainTwin(fmu_path: str | Path, *, config: str | Path | DroneConfig | None=None, instance_name: str | None=None, tep_root: str | Path | None=None, evidence_log: str | Path | None=None, **fmu_options: Any)`.

| Method | Parameters / accepted format | Return / purpose |
|---|---|---|
| `close()` | Python positional/keyword values matching the signature. | `implementation-defined Python object` — Terminates/frees the FMI component and removes its temporary extraction directory. |
| `reset()` | Python positional/keyword values matching the signature. | `implementation-defined Python object` — Resets this FMU instance and optionally reinitializes it without affecting another twin instance. |
| `evaluate_packet(operation_code: int, *, context: Mapping[str, Any] \| None=None, context_id: str \| None=None, stage_id: str \| None=None, source: str='runtime_fmi', communication_step: float=0.001, use_config: bool=True, require_all_inputs: bool=False, reset_before: bool=False, inputs: Mapping[str, Any] \| None=None, freshness_age_s: float=0.0, prior_profile: Mapping[str, Any] \| None=None, **named_inputs: Any)` | Python positional/keyword values matching the signature. | `TwinPacket` — Evaluates one operation and wraps outputs as the complete Layer-2 X/U/Q/V/R/context/time/provenance packet. |
| `feedback_contract()` | Python positional/keyword values matching the signature. | `implementation-defined Python object` — Returns the declared Layer-7 feedback/update policy for this domain twin. |


### 3.5 `library.py`

#### `TwinsLayer2`
Convenience owner for independent MESA-NAV and WingMPET instances without hidden coupling or scheduling.
- Constructor: `TwinsLayer2(mesa_fmu: str | Path, wingmpet_fmu: str | Path, *, config: str | Path | DroneConfig | None=None, tddt_packets: bool=False, **fmu_options: Any)`.

| Method | Parameters / accepted format | Return / purpose |
|---|---|---|
| `tddt(mesa_fmu, wingmpet_fmu, *, config=None, **opts)` | Python positional/keyword values matching the signature. | `implementation-defined Python object` — Constructs a TwinsLayer2 owner whose mesa and wingmpet members emit DomainTwin packets. |
| `close()` | Python positional/keyword values matching the signature. | `None` — Terminates/frees the FMI component and removes its temporary extraction directory. |


### 3.6 `tep_versioning.py`

#### `TEPVersionManager`
Versioned external TEP store supporting field-evidence posterior creation and rollback.
- Constructor: `TEPVersionManager(store: str | Path, twin_id: str)`.

| Method | Parameters / accepted format | Return / purpose |
|---|---|---|
| `bootstrap(source_tddt_root: str \| Path)` | Python positional/keyword values matching the signature. | `implementation-defined Python object` — Copies/initializes a versioned external TEP store from an embedded/source Layer-2 resource root. |
| `active_root()` | Python positional/keyword values matching the signature. | `implementation-defined Python object` — Returns the currently active TEP version directory. |
| `create_posterior(field_evidence: Iterable[Mapping[str, Any]], *, source: str, provenance: Mapping[str, Any] \| None=None)` | Python positional/keyword values matching the signature. | `implementation-defined Python object` — Creates a new versioned TEP posterior from accepted field evidence and records provenance. |
| `rollback(version_name: str)` | Python positional/keyword values matching the signature. | `implementation-defined Python object` — Makes a named earlier TEP version active again without deleting newer versions. |


### 3.7 `scenario_defaults.py`

- `scenario_value(model: str, name: str, index: int=1)` — Scenario Value is the semantic function named by the formalism; use it only for the operation that declares this variable.

### 3.8 Backward-compatible top-level modules

- `python/native_fmu.py` re-exports `FMIError`, `NativeFMU`, `SignalEnvelope`, and `VariableInfo` from `twins_fmi.native_fmu`.
- `python/formula_fmi.py` re-exports `FormulaFMU` from `twins_fmi.formula_fmi`.
- `python/drone_config.py` preserves the standalone `DroneConfig` API and Phoenix v3 exact alias mapping for older imports.
- New integrations should prefer `from twins_fmi import ...`; the compatibility modules are retained to avoid breaking existing scripts.

### 3.9 SignalEnvelope fields

| Field | Format | Definition and use |
|---|---|---|
| `value` | FMI-compatible scalar | The numeric/string payload transported through FMI; use the physical value represented by the signal. |
| `unit` | string such as `m/s`, `Pa`, `rad`, or `1` | The physical unit of `value`; use the exact unit declared by the operation alias. |
| `frame` | string such as `NED`, `ENU`, `BODY`, `FRD`, or `SCALAR` | The coordinate/reference frame of `value`; transform it before combining signals expressed in another frame. |
| `timestamp` | number in seconds | The FMU/event time associated with the value; use it for temporal alignment. |
| `source` | string | The producer or provenance label for the signal; use it to distinguish sensor, model, dataset, or FMU output. |
| `quality` | number/object/null | The signal-quality annotation; use `null` when quality is not quantified rather than inventing certainty. |
| `uncertainty` | number/object/null | The uncertainty annotation associated with the value; use `null` when unquantified. |
| `validity` | string/object | The validity state or rule result; use it to decide whether the signal may be consumed downstream. |

## 4. NativeFMU direct FMI usage

```python
from twins_fmi import NativeFMU
with NativeFMU("fmus/MESA_NAV.fmu", instance_name="mesa_1") as fmu:
    fmu.set(dt=0.01, imu_ax=0.0, imu_ay=0.0, imu_az=9.80665)
    fmu.step(0.01)
    values = fmu.get("output_001", "output_002")
```

`set_values()`/`get_values()` accept dictionaries/lists of FMI variable names; `set_enveloped()`/`get_enveloped()` add the eight-field signal metadata without changing the underlying FMI scalar transport.

## 5. FormulaFMU semantic operation usage

```python
from twins_fmi import FormulaFMU, DroneConfig
cfg = DroneConfig("config/phoenix_drone_v3.yaml")
with FormulaFMU("fmus/WingMPET.fmu", config=cfg) as wing:
    print(wing.list_operations())
    print(wing.operation_signature(5))
    result = wing.evaluate_operation(5, altitude=1000.0, external_temperature=288.15, external_pressure=90000.0, external_density=1.1, relative_humidity=0.45, airspeed=13.0)
```

- `use_config=True` fills unresolved operation inputs from `phoenix_drone_v3.yaml` when an exact mapping exists.
- `require_all_inputs=True` rejects an operation when an input remains unresolved instead of silently using a fallback/default path.
- `reset_before=True` resets and reinitializes only that FMU instance before evaluation.
- `communication_step` is the FMI `doStep` interval in seconds and is independent of any external fast/slow scheduler.

## 6. DomainTwin Layer-2 packet usage

```python
from twins_fmi import DomainTwin
with DomainTwin("fmus/MESA_NAV.fmu", config="config/phoenix_drone_v3.yaml") as mesa:
    packet = mesa.evaluate_packet(7, context_id="CRP_001", stage_id="cruise", inputs={"air_density":1.1,"pitot_pressure":92.95,"predicted_airspeed":13.0,"airspeed_variance":1.0})
    print(packet.to_dict())
```

### 6.1 Layer-2 packet fields

| Field | Format | Definition and use |
|---|---|---|
| `twin_id` | string | Identifies the independent domain twin that produced the packet; use it for downstream routing. |
| `state` | dictionary | Contains the semantic FMI outputs for the evaluated operation; use it as the domain result. |
| `uncertainty` | dictionary | Contains TEP/runtime uncertainty, variance, source, cell, and novelty adjustments; use it to quantify epistemic spread. |
| `quality` | dictionary | Contains score, flag, and reasons; use it to rank the numerical/evidence quality of the result. |
| `validity` | dictionary | Contains validity score and reasons; use it to detect envelope or TEP-support violations. |
| `reliability` | dictionary | Contains prior/posterior reliability and evidence maturity; do not interpret simulation prior as field reliability. |
| `context` | dictionary | Carries operation, freshness, novelty, and TEP distance; use it for context-aware Layer-3 consumption. |
| `timestamp` | number, seconds | FMU time of this packet; use it for synchronization. |
| `provenance` | dictionary | Identifies FMU hash, model/TEP versions, source, and Layer-2 boundary; use it for traceability and governance. |
| `operation_code` | integer | Identifies the executed semantic operation; use it to interpret the state payload. |
| `context_id` | string/null | Identifies an external context such as a CRP cell; use it to condition downstream selection. |
| `stage_id` | string/null | Identifies the mission/flight stage; use it for stage-specific logic. |
| `tep_cell_id` | string/null | Identifies the closest epistemic operating cell; use it to trace U/Q/V/R to TEP evidence. |

## 7. Managing both twins without coupling

```python
from twins_fmi import TwinsLayer2
with TwinsLayer2.tddt("fmus/MESA_NAV.fmu", "fmus/WingMPET.fmu", config="config/phoenix_drone_v3.yaml") as twins:
    mesa_packet = twins.mesa.evaluate_packet(7, inputs={"air_density":1.1,"pitot_pressure":92.95,"predicted_airspeed":13.0,"airspeed_variance":1.0})
    wing_packet = twins.wingmpet.evaluate_packet(5, inputs={"altitude":1000.0,"external_temperature":288.15,"external_pressure":90000.0,"external_density":1.1,"relative_humidity":0.45,"airspeed":13.0})
```

The two objects retain independent FMI component handles, internal time, state, reset/terminate lifecycle, TEP lookup, and Layer-2 packet generation.

## 8. Command-line scripts and switches

### 8.1 `test-senarios/mesa_nav_all_formulas_scenario.py`
Executes every active MESA-NAV operation and writes the complete dictionary/Layer-2 packet result.
- --fmu PATH: path to `MESA_NAV.fmu`; default `fmus/MESA_NAV.fmu`.
- --config PATH: path to Phoenix YAML; default `config/phoenix_drone_v3.yaml`.
- --output PATH: JSON output path; default `test-senarios/MESA_NAV_all_formulas_scenario_output.json`.

### 8.2 `test-senarios/wingmpet_all_formulas_scenario.py`
Executes every active WingMPET operation and writes the complete dictionary/Layer-2 packet result.
- --fmu PATH: path to `WingMPET.fmu`; default `fmus/WingMPET.fmu`.
- --config PATH: path to Phoenix YAML; default `config/phoenix_drone_v3.yaml`.
- --output PATH: JSON output path; default `test-senarios/WingMPET_all_formulas_scenario_output.json`.

### 8.3 `python/test_all_mesa_nav_formulas.py`
Regression runner for all active MESA-NAV formulas.
- --config PATH: Phoenix YAML path; default package `config/phoenix_drone_v3.yaml`.

### 8.4 `python/test_all_wingmpet_formulas.py`
Regression runner for all active WingMPET formulas.
- --config PATH: Phoenix YAML path; default package `config/phoenix_drone_v3.yaml`.

### 8.5 `python/audit_fmi_signal_schema.py`
Audits FMI signal units/schema coverage.
- --root PATH: package root; default inferred from script location.
- --output PATH: optional JSON/report output path.

### 8.6 `python/audit_config_coverage.py`
Audits whether configuration values resolve into declared twin inputs.
- No CLI switches are declared in this version; run from the package root.

### 8.7 `python/build_tddt_layer2_tep.py`
Offline builder for the simulation-prior TEP of both twins.
- No CLI switches are declared in this version; constants/paths come from the package and Phoenix v3 configuration.

### 8.8 `python/run_fast_slow_external.py`
Example external multi-rate orchestration; scheduling remains outside the FMUs.
- No CLI switches are declared in this version.

### 8.9 `scripts/package_fmus.py`
Packages native binaries, modelDescription, catalogs, schemas, config, and Layer-2 resources into FMUs.
- No CLI switches are declared in this version.

### 8.10 `scripts/build_all.sh`
Builds both native libraries with CMake and packages both FMUs.
- No switches are required; execute as `./scripts/build_all.sh`.

## 9. Scenario dictionary input/output format

Both scenario runners expose a top-level `SCENARIO` dictionary and return/write a JSON-compatible result dictionary.

### 9.1 Scenario input fields

| Variable | Format | Definition and use |
|---|---|---|
| `name` | string | Scenario name; use it as a human-readable identifier. |
| `context_id` | string | Context identifier such as a CRP label; use it for Layer-2 context tracking. |
| `stage_id` | string | Flight/mission stage identifier; use it to annotate all operation packets. |
| `source` | string | Scenario script/source identifier; use it in provenance. |
| `communication_step` | number in seconds | FMI communication step; use a positive value appropriate to the test harness. |
| `common_inputs` | dictionary | Semantic values shared across operations when the operation declares the same input name; use exact semantic names. |
| `operation_inputs` | dictionary keyed by integer operation code | Per-operation overrides; use this to replace common/default values for a specific formula operation. |

### 9.2 Scenario output fields

- `scenario` (dictionary) — Echoes the effective scenario configuration; use it to reproduce the run.
- `twin` (string) — Identifies MESA_NAV or WingMPET; use it to route the result.
- `fmu` (path string) — Absolute/selected FMU path; use it for provenance.
- `config` (path string) — Absolute/selected YAML path; use it for provenance.
- `operations` (dictionary keyed by operation code) — Contains each operation’s effective inputs, raw outputs, Layer-2 packet, and finite-output status.
- `summary` (dictionary) — Aggregates operation count, output count, finite status, quality flags, novelty codes, and degraded-validity codes.

## 10. MESA_NAV active FMI operations

Formalism: `MESA_NAV_Multifield_Excited_Self_Anchoring_Navigation__FA_v20260820_1141.md`; active operation codes: `[1, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 21, 22, 23, 24, 25, 26, 27]`; removed/reserved codes are not part of the active formula API.

### MESA_NAV operation 01 — `formalism_interface_identity`
Reports formalism revision plus active operation count and highest reserved ABI operation code.

**Inputs:** none.

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `formalism_version` | floating-point number | `1` | `SCALAR` | Formalism Version is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |
| `active_operation_count` | floating-point number | `1` | `SCALAR` | Active Operation Count is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |
| `max_operation_code` | floating-point number | `1` | `SCALAR` | Max Operation Code is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |

Formula IDs: `mesa_nav_op01_formalism_version`, `mesa_nav_op01_active_operation_count`, `mesa_nav_op01_max_operation_code`.

### MESA_NAV operation 03 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `event_timestamp` | floating-point number | `s` | `SCALAR` | Event Timestamp is the event or FMU time reference; use it to align this value in time. |
| `event_age` | floating-point number | `s` | `SCALAR` | Event Age is a time quantity; use it for synchronization, filtering, or mission timing. |
| `late_max` | floating-point number | `s` | `SCALAR` | Late Max is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `future_tolerance` | floating-point number | `s` | `SCALAR` | Future Tolerance is the semantic input named by the formalism; use it only for the operation that declares this variable. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `synchronized_timestamp` | floating-point number | `s` | `SCALAR` | Synchronized Timestamp is the event or FMU time reference; use it to align this value in time. |
| `age_accepted` | floating-point number | `1` | `SCALAR` | Age Accepted is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `future_accepted` | floating-point number | `1` | `SCALAR` | Future Accepted is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

Formula IDs: `mesa_nav_op03_synchronized_timestamp`, `mesa_nav_op03_age_accepted`, `mesa_nav_op03_future_accepted`.

### MESA_NAV operation 04 — ``
No additional catalog description is provided.

**Inputs:** none.

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `error_state_or_variance_01` | floating-point number | `1` | `SCALAR` | Error State Or Variance 01 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_02` | floating-point number | `1` | `SCALAR` | Error State Or Variance 02 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_03` | floating-point number | `1` | `SCALAR` | Error State Or Variance 03 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_04` | floating-point number | `1` | `SCALAR` | Error State Or Variance 04 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_05` | floating-point number | `1` | `SCALAR` | Error State Or Variance 05 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_06` | floating-point number | `1` | `SCALAR` | Error State Or Variance 06 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_07` | floating-point number | `1` | `SCALAR` | Error State Or Variance 07 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_08` | floating-point number | `1` | `SCALAR` | Error State Or Variance 08 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_09` | floating-point number | `1` | `SCALAR` | Error State Or Variance 09 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_10` | floating-point number | `1` | `SCALAR` | Error State Or Variance 10 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_11` | floating-point number | `1` | `SCALAR` | Error State Or Variance 11 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_12` | floating-point number | `1` | `SCALAR` | Error State Or Variance 12 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_13` | floating-point number | `1` | `SCALAR` | Error State Or Variance 13 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_14` | floating-point number | `1` | `SCALAR` | Error State Or Variance 14 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_15` | floating-point number | `1` | `SCALAR` | Error State Or Variance 15 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_16` | floating-point number | `1` | `SCALAR` | Error State Or Variance 16 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_17` | floating-point number | `1` | `SCALAR` | Error State Or Variance 17 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_18` | floating-point number | `1` | `SCALAR` | Error State Or Variance 18 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_19` | floating-point number | `1` | `SCALAR` | Error State Or Variance 19 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_20` | floating-point number | `1` | `SCALAR` | Error State Or Variance 20 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_21` | floating-point number | `1` | `SCALAR` | Error State Or Variance 21 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_22` | floating-point number | `1` | `SCALAR` | Error State Or Variance 22 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_23` | floating-point number | `1` | `SCALAR` | Error State Or Variance 23 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_24` | floating-point number | `1` | `SCALAR` | Error State Or Variance 24 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_25` | floating-point number | `1` | `SCALAR` | Error State Or Variance 25 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_26` | floating-point number | `1` | `SCALAR` | Error State Or Variance 26 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_27` | floating-point number | `1` | `SCALAR` | Error State Or Variance 27 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_28` | floating-point number | `1` | `SCALAR` | Error State Or Variance 28 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `error_state_or_variance_29` | floating-point number | `1` | `SCALAR` | Error State Or Variance 29 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |

Formula IDs: `mesa_nav_op04_error_state_or_variance_01`, `mesa_nav_op04_error_state_or_variance_02`, `mesa_nav_op04_error_state_or_variance_03`, `mesa_nav_op04_error_state_or_variance_04`, `mesa_nav_op04_error_state_or_variance_05`, `mesa_nav_op04_error_state_or_variance_06`, `mesa_nav_op04_error_state_or_variance_07`, `mesa_nav_op04_error_state_or_variance_08`, `mesa_nav_op04_error_state_or_variance_09`, `mesa_nav_op04_error_state_or_variance_10`, `mesa_nav_op04_error_state_or_variance_11`, `mesa_nav_op04_error_state_or_variance_12`, `mesa_nav_op04_error_state_or_variance_13`, `mesa_nav_op04_error_state_or_variance_14`, `mesa_nav_op04_error_state_or_variance_15`, `mesa_nav_op04_error_state_or_variance_16`, `mesa_nav_op04_error_state_or_variance_17`, `mesa_nav_op04_error_state_or_variance_18`, `mesa_nav_op04_error_state_or_variance_19`, `mesa_nav_op04_error_state_or_variance_20`, `mesa_nav_op04_error_state_or_variance_21`, `mesa_nav_op04_error_state_or_variance_22`, `mesa_nav_op04_error_state_or_variance_23`, `mesa_nav_op04_error_state_or_variance_24`, `mesa_nav_op04_error_state_or_variance_25`, `mesa_nav_op04_error_state_or_variance_26`, `mesa_nav_op04_error_state_or_variance_27`, `mesa_nav_op04_error_state_or_variance_28`, `mesa_nav_op04_error_state_or_variance_29`.

### MESA_NAV operation 05 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `dt` | floating-point number | `s` | `SCALAR` | Time increment used for one propagation or evaluation step; supply it as a positive duration. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `position_n` | floating-point number | `m` | `NED` | Position N is a position/state-coordinate quantity; use it in the frame stated for this operation. |
| `position_e` | floating-point number | `m` | `NED` | Position E is a position/state-coordinate quantity; use it in the frame stated for this operation. |
| `position_d` | floating-point number | `m` | `NED` | Position D is a position/state-coordinate quantity; use it in the frame stated for this operation. |
| `velocity_n` | floating-point number | `m/s` | `NED` | Velocity N is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `velocity_e` | floating-point number | `m/s` | `NED` | Velocity E is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `velocity_d` | floating-point number | `m/s` | `NED` | Velocity D is a velocity component or magnitude; use it in the stated body/local/world frame. |

Formula IDs: `mesa_nav_op05_position_n`, `mesa_nav_op05_position_e`, `mesa_nav_op05_position_d`, `mesa_nav_op05_velocity_n`, `mesa_nav_op05_velocity_e`, `mesa_nav_op05_velocity_d`.

### MESA_NAV operation 06 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `process_noise_diag_01` | floating-point number | `1` | `SCALAR` | Process Noise Diag 01 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_02` | floating-point number | `1` | `SCALAR` | Process Noise Diag 02 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_03` | floating-point number | `1` | `SCALAR` | Process Noise Diag 03 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_04` | floating-point number | `1` | `SCALAR` | Process Noise Diag 04 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_05` | floating-point number | `1` | `SCALAR` | Process Noise Diag 05 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_06` | floating-point number | `1` | `SCALAR` | Process Noise Diag 06 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_07` | floating-point number | `1` | `SCALAR` | Process Noise Diag 07 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_08` | floating-point number | `1` | `SCALAR` | Process Noise Diag 08 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_09` | floating-point number | `1` | `SCALAR` | Process Noise Diag 09 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_10` | floating-point number | `1` | `SCALAR` | Process Noise Diag 10 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_11` | floating-point number | `1` | `SCALAR` | Process Noise Diag 11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_12` | floating-point number | `1` | `SCALAR` | Process Noise Diag 12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_13` | floating-point number | `1` | `SCALAR` | Process Noise Diag 13 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_14` | floating-point number | `1` | `SCALAR` | Process Noise Diag 14 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_15` | floating-point number | `1` | `SCALAR` | Process Noise Diag 15 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_16` | floating-point number | `1` | `SCALAR` | Process Noise Diag 16 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_17` | floating-point number | `1` | `SCALAR` | Process Noise Diag 17 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_18` | floating-point number | `1` | `SCALAR` | Process Noise Diag 18 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_19` | floating-point number | `1` | `SCALAR` | Process Noise Diag 19 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_20` | floating-point number | `1` | `SCALAR` | Process Noise Diag 20 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_21` | floating-point number | `1` | `SCALAR` | Process Noise Diag 21 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_22` | floating-point number | `1` | `SCALAR` | Process Noise Diag 22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_23` | floating-point number | `1` | `SCALAR` | Process Noise Diag 23 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_24` | floating-point number | `1` | `SCALAR` | Process Noise Diag 24 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_25` | floating-point number | `1` | `SCALAR` | Process Noise Diag 25 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_26` | floating-point number | `1` | `SCALAR` | Process Noise Diag 26 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_27` | floating-point number | `1` | `SCALAR` | Process Noise Diag 27 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_28` | floating-point number | `1` | `SCALAR` | Process Noise Diag 28 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `process_noise_diag_29` | floating-point number | `1` | `SCALAR` | Process Noise Diag 29 is the semantic input named by the formalism; use it only for the operation that declares this variable. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `covariance_propagation_ok` | floating-point number | `1` | `SCALAR` | Covariance Propagation Ok is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

Formula IDs: `mesa_nav_op06_covariance_propagation_ok`.

### MESA_NAV operation 07 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `air_density` | floating-point number | `kg/m3` | `SCALAR` | Air Density is air density; use it in aerodynamic and atmosphere equations. |
| `pitot_pressure` | floating-point number | `Pa` | `SCALAR` | Pitot Pressure represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |
| `predicted_airspeed` | floating-point number | `m/s` | `SCALAR` | Predicted Airspeed is an air-relative speed quantity; use it for aerodynamic and navigation calculations. |
| `airspeed_variance` | floating-point number | `m/s` | `SCALAR` | Airspeed Variance represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `airspeed_from_pitot` | floating-point number | `m/s` | `SCALAR` | Airspeed From Pitot is an air-relative speed quantity; use it for aerodynamic and navigation calculations. |
| `pitot_residual` | floating-point number | `Pa` | `SCALAR` | Pitot Residual is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `pitot_nis` | floating-point number | `1` | `SCALAR` | Pitot Nis is a normalized innovation-squared statistic; use it for measurement consistency gating. |

Formula IDs: `mesa_nav_op07_airspeed_from_pitot`, `mesa_nav_op07_pitot_residual`, `mesa_nav_op07_pitot_nis`.

### MESA_NAV operation 09 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `mag_bx` | floating-point number | `T` | `BODY` | Mag Bx is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `mag_by` | floating-point number | `T` | `BODY` | Mag By is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `mag_bz` | floating-point number | `T` | `BODY` | Mag Bz is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `map_mag_n` | floating-point number | `T` | `NED` | Map Mag N is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `map_mag_e` | floating-point number | `T` | `NED` | Map Mag E is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `map_mag_d` | floating-point number | `T` | `NED` | Map Mag D is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `mag_variance` | floating-point number | `T` | `SCALAR` | Mag Variance represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `nis_gate` | floating-point number | `1` | `SCALAR` | Nis Gate is a normalized innovation-squared statistic; use it for measurement consistency gating. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `mag_norm_residual` | floating-point number | `T` | `SCALAR` | Mag Norm Residual is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `mag_nis` | floating-point number | `1` | `SCALAR` | Mag Nis is a normalized innovation-squared statistic; use it for measurement consistency gating. |
| `mag_anchor_valid` | floating-point number | `1` | `SCALAR` | Mag Anchor Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

Formula IDs: `mesa_nav_op09_mag_norm_residual`, `mesa_nav_op09_mag_nis`, `mesa_nav_op09_mag_anchor_valid`.

### MESA_NAV operation 10 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `absolute_pressure` | floating-point number | `Pa` | `SCALAR` | Absolute Pressure represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |
| `log_pressure_prior` | floating-point number | `Pa` | `SCALAR` | Log Pressure Prior represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |
| `log_scale_height` | floating-point number | `m` | `SCALAR` | Log Scale Height is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `pressure_grad_n` | floating-point number | `Pa/m` | `SCALAR` | Pressure Grad N represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |
| `pressure_grad_e` | floating-point number | `Pa/m` | `SCALAR` | Pressure Grad E represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |
| `pressure_variance` | floating-point number | `Pa` | `SCALAR` | Pressure Variance represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `nis_gate` | floating-point number | `1` | `SCALAR` | Nis Gate is a normalized innovation-squared statistic; use it for measurement consistency gating. |
| `pressure_time_scale` | floating-point number | `Pa` | `SCALAR` | Pressure Time Scale represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `pressure_residual` | floating-point number | `Pa` | `SCALAR` | Pressure Residual is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `pressure_nis` | floating-point number | `1` | `SCALAR` | Pressure Nis is a normalized innovation-squared statistic; use it for measurement consistency gating. |
| `pressure_robust_weight` | floating-point number | `1` | `SCALAR` | Pressure Robust Weight represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |
| `pressure_anchor_valid` | floating-point number | `1` | `SCALAR` | Pressure Anchor Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

Formula IDs: `mesa_nav_op10_pressure_residual`, `mesa_nav_op10_pressure_nis`, `mesa_nav_op10_pressure_robust_weight`, `mesa_nav_op10_pressure_anchor_valid`.

### MESA_NAV operation 11 — `terrain_flow_anchor_scalar_update`
Robust scalar ESKF update for the validated terrain-flow/wind-map anchor defined in MESA-NAV v20260820_1141.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `terrain_flow_anchor_residual` | floating-point number | `1` | `MAP` | Terrain Flow Anchor Residual is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `jacobian_n` | floating-point number | `1` | `NED` | Jacobian N is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `jacobian_e` | floating-point number | `1` | `NED` | Jacobian E is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `measurement_variance` | floating-point number | `1` | `SCALAR` | Measurement Variance represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `nis_gate` | floating-point number | `1` | `SCALAR` | Nis Gate is a normalized innovation-squared statistic; use it for measurement consistency gating. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `terrain_flow_update_residual` | floating-point number | `1` | `MAP` | Terrain Flow Update Residual is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `terrain_flow_update_nis` | floating-point number | `1` | `MAP` | Terrain Flow Update Nis is a normalized innovation-squared statistic; use it for measurement consistency gating. |
| `terrain_flow_update_weight` | floating-point number | `1` | `MAP` | Terrain Flow Update Weight is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `terrain_flow_update_valid` | floating-point number | `1` | `SCALAR` | Terrain Flow Update Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

Formula IDs: `mesa_nav_op11_flow_update_residual`, `mesa_nav_op11_flow_update_nis`, `mesa_nav_op11_flow_update_weight`, `mesa_nav_op11_flow_update_valid`.

### MESA_NAV operation 12 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `mag_anchor_residual` | floating-point number | `T` | `SCALAR` | Mag Anchor Residual is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `jacobian_n` | floating-point number | `1` | `NED` | Jacobian N is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `jacobian_e` | floating-point number | `1` | `NED` | Jacobian E is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `measurement_variance` | floating-point number | `1` | `SCALAR` | Measurement Variance represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `nis_gate` | floating-point number | `1` | `SCALAR` | Nis Gate is a normalized innovation-squared statistic; use it for measurement consistency gating. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `mag_update_residual` | floating-point number | `T` | `SCALAR` | Mag Update Residual is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `mag_update_nis` | floating-point number | `1` | `SCALAR` | Mag Update Nis is a normalized innovation-squared statistic; use it for measurement consistency gating. |
| `mag_update_weight` | floating-point number | `1` | `SCALAR` | Mag Update Weight is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `mag_update_valid` | floating-point number | `1` | `SCALAR` | Mag Update Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

Formula IDs: `mesa_nav_op12_mag_update_residual`, `mesa_nav_op12_mag_update_nis`, `mesa_nav_op12_mag_update_weight`, `mesa_nav_op12_mag_update_valid`.

### MESA_NAV operation 13 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `pressure_anchor_residual` | floating-point number | `Pa` | `SCALAR` | Pressure Anchor Residual is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `jacobian_n` | floating-point number | `1` | `NED` | Jacobian N is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `jacobian_e` | floating-point number | `1` | `NED` | Jacobian E is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `measurement_variance` | floating-point number | `1` | `SCALAR` | Measurement Variance represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `nis_gate` | floating-point number | `1` | `SCALAR` | Nis Gate is a normalized innovation-squared statistic; use it for measurement consistency gating. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `pressure_update_residual` | floating-point number | `Pa` | `SCALAR` | Pressure Update Residual is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `pressure_update_nis` | floating-point number | `1` | `SCALAR` | Pressure Update Nis is a normalized innovation-squared statistic; use it for measurement consistency gating. |
| `pressure_update_weight` | floating-point number | `1` | `SCALAR` | Pressure Update Weight represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |
| `pressure_update_valid` | floating-point number | `1` | `SCALAR` | Pressure Update Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

Formula IDs: `mesa_nav_op13_pressure_update_residual`, `mesa_nav_op13_pressure_update_nis`, `mesa_nav_op13_pressure_update_weight`, `mesa_nav_op13_pressure_update_valid`.

### MESA_NAV operation 14 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `residual` | floating-point number | `1` | `SCALAR` | Residual is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `innovation_variance` | floating-point number | `1` | `SCALAR` | Innovation Variance represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `nis_gate` | floating-point number | `1` | `SCALAR` | Nis Gate is a normalized innovation-squared statistic; use it for measurement consistency gating. |
| `student_nu` | floating-point number | `1` | `SCALAR` | Student Nu is the semantic input named by the formalism; use it only for the operation that declares this variable. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `nis` | floating-point number | `1` | `SCALAR` | Nis is a normalized innovation-squared statistic; use it for measurement consistency gating. |
| `robust_weight` | floating-point number | `1` | `SCALAR` | Robust Weight is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |

Formula IDs: `mesa_nav_op14_nis`, `mesa_nav_op14_robust_weight`.

### MESA_NAV operation 15 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `min_information_eigenvalue` | floating-point number | `1` | `SCALAR` | Min Information Eigenvalue is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `min_condition_score` | floating-point number | `1` | `SCALAR` | Min Condition Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `information_lambda_min` | floating-point number | `1` | `SCALAR` | Information Lambda Min is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `information_lambda_max` | floating-point number | `1` | `SCALAR` | Information Lambda Max is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `conditional_observability_score` | floating-point number | `1` | `SCALAR` | Conditional Observability Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `information_determinant` | floating-point number | `1` | `SCALAR` | Information Determinant is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `observable_2d` | floating-point number | `1` | `SCALAR` | Observable 2D is the semantic output named by the formalism; use it only for the operation that declares this variable. |

Formula IDs: `mesa_nav_op15_information_lambda_min`, `mesa_nav_op15_information_lambda_max`, `mesa_nav_op15_conditional_observability_score`, `mesa_nav_op15_information_determinant`, `mesa_nav_op15_observable_2d`.

### MESA_NAV operation 16 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `parameter_index` | floating-point number | `1` | `SCALAR` | Parameter Index is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |
| `basis_value` | floating-point number | `1` | `SCALAR` | Basis Value is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `measurement` | floating-point number | `1` | `SCALAR` | Measurement is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `forgetting_factor` | floating-point number | `1` | `SCALAR` | Forgetting Factor is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `rls_parameter` | floating-point number | `1` | `SCALAR` | Rls Parameter is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `rls_variance` | floating-point number | `1` | `SCALAR` | Rls Variance represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `rls_residual` | floating-point number | `1` | `SCALAR` | Rls Residual is the difference between an observation and its prediction; use it for correction and consistency checks. |

Formula IDs: `mesa_nav_op16_rls_parameter`, `mesa_nav_op16_rls_variance`, `mesa_nav_op16_rls_residual`.

### MESA_NAV operation 17 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `background_time_constant` | floating-point number | `s` | `SCALAR` | Background Time Constant is a time quantity; use it for synchronization, filtering, or mission timing. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `background_filter_gain` | floating-point number | `1` | `SCALAR` | Background Filter Gain is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |

Formula IDs: `mesa_nav_op17_background_filter_gain`.

### MESA_NAV operation 18 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `descriptor_01` | floating-point number | `1` | `SCALAR` | Descriptor 01 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_02` | floating-point number | `1` | `SCALAR` | Descriptor 02 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_03` | floating-point number | `1` | `SCALAR` | Descriptor 03 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_04` | floating-point number | `1` | `SCALAR` | Descriptor 04 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_05` | floating-point number | `1` | `SCALAR` | Descriptor 05 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_06` | floating-point number | `1` | `SCALAR` | Descriptor 06 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_07` | floating-point number | `1` | `SCALAR` | Descriptor 07 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_08` | floating-point number | `1` | `SCALAR` | Descriptor 08 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_09` | floating-point number | `1` | `SCALAR` | Descriptor 09 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_10` | floating-point number | `1` | `SCALAR` | Descriptor 10 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_11` | floating-point number | `1` | `SCALAR` | Descriptor 11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_12` | floating-point number | `1` | `SCALAR` | Descriptor 12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_13` | floating-point number | `1` | `SCALAR` | Descriptor 13 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_14` | floating-point number | `1` | `SCALAR` | Descriptor 14 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_15` | floating-point number | `1` | `SCALAR` | Descriptor 15 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_16` | floating-point number | `1` | `SCALAR` | Descriptor 16 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `descriptor_scale` | floating-point number | `1` | `SCALAR` | Descriptor Scale is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `acceptance_threshold` | floating-point number | `m/s2` | `SCALAR` | Acceptance Threshold is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `store_descriptor` | floating-point number | `1` | `SCALAR` | Store Descriptor is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `relative_displacement_n` | floating-point number | `m` | `NED` | Relative Displacement N is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `relative_displacement_e` | floating-point number | `m` | `NED` | Relative Displacement E is the semantic input named by the formalism; use it only for the operation that declares this variable. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `revisit_score` | floating-point number | `1` | `SCALAR` | Revisit Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `revisit_accepted` | floating-point number | `1` | `SCALAR` | Revisit Accepted is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `pseudo_displacement_n` | floating-point number | `m` | `NED` | Pseudo Displacement N is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `pseudo_displacement_e` | floating-point number | `m` | `NED` | Pseudo Displacement E is the semantic output named by the formalism; use it only for the operation that declares this variable. |

Formula IDs: `mesa_nav_op18_revisit_score`, `mesa_nav_op18_revisit_accepted`, `mesa_nav_op18_pseudo_displacement_n`, `mesa_nav_op18_pseudo_displacement_e`.

### MESA_NAV operation 19 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `info_11` | floating-point number | `1` | `SCALAR` | Info 11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `info_12` | floating-point number | `1` | `SCALAR` | Info 12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `info_22` | floating-point number | `1` | `SCALAR` | Info 22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_count` | floating-point number | `1` | `SCALAR` | Candidate Count is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |
| `candidate_01_info11` | floating-point number | `1` | `SCALAR` | Candidate 01 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_01_info12` | floating-point number | `1` | `SCALAR` | Candidate 01 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_01_info22` | floating-point number | `1` | `SCALAR` | Candidate 01 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_02_info11` | floating-point number | `1` | `SCALAR` | Candidate 02 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_02_info12` | floating-point number | `1` | `SCALAR` | Candidate 02 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_02_info22` | floating-point number | `1` | `SCALAR` | Candidate 02 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_03_info11` | floating-point number | `1` | `SCALAR` | Candidate 03 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_03_info12` | floating-point number | `1` | `SCALAR` | Candidate 03 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_03_info22` | floating-point number | `1` | `SCALAR` | Candidate 03 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_04_info11` | floating-point number | `1` | `SCALAR` | Candidate 04 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_04_info12` | floating-point number | `1` | `SCALAR` | Candidate 04 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_04_info22` | floating-point number | `1` | `SCALAR` | Candidate 04 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_05_info11` | floating-point number | `1` | `SCALAR` | Candidate 05 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_05_info12` | floating-point number | `1` | `SCALAR` | Candidate 05 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_05_info22` | floating-point number | `1` | `SCALAR` | Candidate 05 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_06_info11` | floating-point number | `1` | `SCALAR` | Candidate 06 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_06_info12` | floating-point number | `1` | `SCALAR` | Candidate 06 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_06_info22` | floating-point number | `1` | `SCALAR` | Candidate 06 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_07_info11` | floating-point number | `1` | `SCALAR` | Candidate 07 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_07_info12` | floating-point number | `1` | `SCALAR` | Candidate 07 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_07_info22` | floating-point number | `1` | `SCALAR` | Candidate 07 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_08_info11` | floating-point number | `1` | `SCALAR` | Candidate 08 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_08_info12` | floating-point number | `1` | `SCALAR` | Candidate 08 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_08_info22` | floating-point number | `1` | `SCALAR` | Candidate 08 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_09_info11` | floating-point number | `1` | `SCALAR` | Candidate 09 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_09_info12` | floating-point number | `1` | `SCALAR` | Candidate 09 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_09_info22` | floating-point number | `1` | `SCALAR` | Candidate 09 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_10_info11` | floating-point number | `1` | `SCALAR` | Candidate 10 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_10_info12` | floating-point number | `1` | `SCALAR` | Candidate 10 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_10_info22` | floating-point number | `1` | `SCALAR` | Candidate 10 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_11_info11` | floating-point number | `1` | `SCALAR` | Candidate 11 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_11_info12` | floating-point number | `1` | `SCALAR` | Candidate 11 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_11_info22` | floating-point number | `1` | `SCALAR` | Candidate 11 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_12_info11` | floating-point number | `1` | `SCALAR` | Candidate 12 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_12_info12` | floating-point number | `1` | `SCALAR` | Candidate 12 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_12_info22` | floating-point number | `1` | `SCALAR` | Candidate 12 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_13_info11` | floating-point number | `1` | `SCALAR` | Candidate 13 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_13_info12` | floating-point number | `1` | `SCALAR` | Candidate 13 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_13_info22` | floating-point number | `1` | `SCALAR` | Candidate 13 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_14_info11` | floating-point number | `1` | `SCALAR` | Candidate 14 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_14_info12` | floating-point number | `1` | `SCALAR` | Candidate 14 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_14_info22` | floating-point number | `1` | `SCALAR` | Candidate 14 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_15_info11` | floating-point number | `1` | `SCALAR` | Candidate 15 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_15_info12` | floating-point number | `1` | `SCALAR` | Candidate 15 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_15_info22` | floating-point number | `1` | `SCALAR` | Candidate 15 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_16_info11` | floating-point number | `1` | `SCALAR` | Candidate 16 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_16_info12` | floating-point number | `1` | `SCALAR` | Candidate 16 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_16_info22` | floating-point number | `1` | `SCALAR` | Candidate 16 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_17_info11` | floating-point number | `1` | `SCALAR` | Candidate 17 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_17_info12` | floating-point number | `1` | `SCALAR` | Candidate 17 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_17_info22` | floating-point number | `1` | `SCALAR` | Candidate 17 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_18_info11` | floating-point number | `1` | `SCALAR` | Candidate 18 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_18_info12` | floating-point number | `1` | `SCALAR` | Candidate 18 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_18_info22` | floating-point number | `1` | `SCALAR` | Candidate 18 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_19_info11` | floating-point number | `1` | `SCALAR` | Candidate 19 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_19_info12` | floating-point number | `1` | `SCALAR` | Candidate 19 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_19_info22` | floating-point number | `1` | `SCALAR` | Candidate 19 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_20_info11` | floating-point number | `1` | `SCALAR` | Candidate 20 Info11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_20_info12` | floating-point number | `1` | `SCALAR` | Candidate 20 Info12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `candidate_20_info22` | floating-point number | `1` | `SCALAR` | Candidate 20 Info22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `best_candidate_index` | floating-point number | `1` | `SCALAR` | Best Candidate Index is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |
| `best_lambda_min` | floating-point number | `1` | `SCALAR` | Best Lambda Min is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |

Formula IDs: `mesa_nav_op19_best_candidate_index`, `mesa_nav_op19_best_lambda_min`.

### MESA_NAV operation 21 — ``
No additional catalog description is provided.

**Inputs:** none.

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `covariance_diagonal_01` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 01 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_02` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 02 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_03` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 03 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_04` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 04 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_05` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 05 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_06` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 06 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_07` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 07 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_08` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 08 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_09` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 09 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_10` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 10 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_11` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 11 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_12` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 12 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_13` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 13 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_14` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 14 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_15` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 15 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_16` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 16 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_17` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 17 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_18` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 18 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_19` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 19 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_20` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 20 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_21` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 21 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_22` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 22 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_23` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 23 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_24` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 24 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_25` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 25 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_26` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 26 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_27` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 27 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_28` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 28 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `covariance_diagonal_29` | floating-point number | `1` | `SCALAR` | Covariance Diagonal 29 represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |

Formula IDs: `mesa_nav_op21_covariance_diagonal_01`, `mesa_nav_op21_covariance_diagonal_02`, `mesa_nav_op21_covariance_diagonal_03`, `mesa_nav_op21_covariance_diagonal_04`, `mesa_nav_op21_covariance_diagonal_05`, `mesa_nav_op21_covariance_diagonal_06`, `mesa_nav_op21_covariance_diagonal_07`, `mesa_nav_op21_covariance_diagonal_08`, `mesa_nav_op21_covariance_diagonal_09`, `mesa_nav_op21_covariance_diagonal_10`, `mesa_nav_op21_covariance_diagonal_11`, `mesa_nav_op21_covariance_diagonal_12`, `mesa_nav_op21_covariance_diagonal_13`, `mesa_nav_op21_covariance_diagonal_14`, `mesa_nav_op21_covariance_diagonal_15`, `mesa_nav_op21_covariance_diagonal_16`, `mesa_nav_op21_covariance_diagonal_17`, `mesa_nav_op21_covariance_diagonal_18`, `mesa_nav_op21_covariance_diagonal_19`, `mesa_nav_op21_covariance_diagonal_20`, `mesa_nav_op21_covariance_diagonal_21`, `mesa_nav_op21_covariance_diagonal_22`, `mesa_nav_op21_covariance_diagonal_23`, `mesa_nav_op21_covariance_diagonal_24`, `mesa_nav_op21_covariance_diagonal_25`, `mesa_nav_op21_covariance_diagonal_26`, `mesa_nav_op21_covariance_diagonal_27`, `mesa_nav_op21_covariance_diagonal_28`, `mesa_nav_op21_covariance_diagonal_29`.

### MESA_NAV operation 22 — ``
No additional catalog description is provided.

**Inputs:** none.

### MESA_NAV operation 23 — `ultrasonic_wind_update`
Age-aware physical ULTRASONIC_WIND NED update; no JSBSim truth or MAVLink WIND synthesis.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `wind_obs_n` | floating-point number | `m/s` | `NED` | Wind Obs N represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_obs_e` | floating-point number | `m/s` | `NED` | Wind Obs E represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_obs_d` | floating-point number | `m/s` | `NED` | Wind Obs D represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `sample_age_s` | floating-point number | `1` | `SCALAR` | Sample Age S is a time quantity; use it for synchronization, filtering, or mission timing. |
| `max_age_s` | floating-point number | `1` | `SCALAR` | Max Age S is a time quantity; use it for synchronization, filtering, or mission timing. |
| `variance_n` | floating-point number | `1` | `SCALAR` | Variance N represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `variance_e` | floating-point number | `1` | `SCALAR` | Variance E represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `variance_d` | floating-point number | `1` | `SCALAR` | Variance D represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `process_variance_n` | floating-point number | `1` | `SCALAR` | Process Variance N represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `process_variance_e` | floating-point number | `1` | `SCALAR` | Process Variance E represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `process_variance_d` | floating-point number | `1` | `SCALAR` | Process Variance D represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `prior_wind_n` | floating-point number | `m/s` | `NED` | Prior Wind N represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `prior_wind_e` | floating-point number | `m/s` | `NED` | Prior Wind E represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `prior_wind_d` | floating-point number | `m/s` | `NED` | Prior Wind D represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `bias_n` | floating-point number | `1` | `NED` | Bias N is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `bias_e` | floating-point number | `1` | `NED` | Bias E is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `bias_d` | floating-point number | `1` | `NED` | Bias D is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `prior_variance_n` | floating-point number | `1` | `SCALAR` | Prior Variance N represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `prior_variance_e` | floating-point number | `1` | `SCALAR` | Prior Variance E represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `prior_variance_d` | floating-point number | `1` | `SCALAR` | Prior Variance D represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `nis_gate` | floating-point number | `1` | `SCALAR` | Nis Gate is a normalized innovation-squared statistic; use it for measurement consistency gating. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `updated_wind_n` | floating-point number | `m/s` | `NED` | Updated Wind N represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `updated_wind_e` | floating-point number | `m/s` | `NED` | Updated Wind E represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `updated_wind_d` | floating-point number | `m/s` | `NED` | Updated Wind D represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `residual_n` | floating-point number | `1` | `NED` | Residual N is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `residual_e` | floating-point number | `1` | `NED` | Residual E is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `residual_d` | floating-point number | `1` | `NED` | Residual D is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `effective_variance_n` | floating-point number | `1` | `SCALAR` | Effective Variance N represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `effective_variance_e` | floating-point number | `1` | `SCALAR` | Effective Variance E represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `effective_variance_d` | floating-point number | `1` | `SCALAR` | Effective Variance D represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `nis` | floating-point number | `1` | `SCALAR` | Nis is a normalized innovation-squared statistic; use it for measurement consistency gating. |
| `update_valid` | floating-point number | `1` | `SCALAR` | Update Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

### MESA_NAV operation 24 — `vtol_mode_constraints`
Mode-aware MESA mechanical constraints for Phoenix hover-transition-wing-borne flight.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `airspeed` | floating-point number | `m/s` | `SCALAR` | Airspeed is an air-relative speed quantity; use it for aerodynamic and navigation calculations. |
| `groundspeed` | floating-point number | `m/s` | `SCALAR` | Groundspeed is speed relative to the ground; use it for path-time and kinematic calculations. |
| `bank_angle` | floating-point number | `rad` | `SCALAR` | Bank Angle is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `sideslip` | floating-point number | `1` | `SCALAR` | Sideslip is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `load_factor` | floating-point number | `1` | `SCALAR` | Load Factor is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `p_rate` | floating-point number | `1` | `SCALAR` | P Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `q_rate` | floating-point number | `1` | `SCALAR` | Q Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `r_rate` | floating-point number | `1` | `SCALAR` | R Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `stall_speed` | floating-point number | `1` | `SCALAR` | Stall Speed is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `command_min_speed` | floating-point number | `1` | `SCALAR` | Command Min Speed is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `max_airspeed` | floating-point number | `m/s` | `SCALAR` | Max Airspeed is an air-relative speed quantity; use it for aerodynamic and navigation calculations. |
| `max_load_factor` | floating-point number | `1` | `SCALAR` | Max Load Factor is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `max_sideslip` | floating-point number | `1` | `SCALAR` | Max Sideslip is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `min_lambda` | floating-point number | `1` | `SCALAR` | Min Lambda is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `lambda_w` | floating-point number | `W` | `SCALAR` | Lambda W is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `stall_residual` | floating-point number | `1` | `SCALAR` | Stall Residual is the difference between an observation and its prediction; use it for correction and consistency checks. |
| `sideslip_factor_enabled` | floating-point number | `1` | `SCALAR` | Sideslip Factor Enabled is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `coordinated_turn_factor_enabled` | floating-point number | `1` | `SCALAR` | Coordinated Turn Factor Enabled is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `max_airspeed_valid` | floating-point number | `1` | `SCALAR` | Max Airspeed Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `load_factor_valid` | floating-point number | `1` | `SCALAR` | Load Factor Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `body_rate_valid` | floating-point number | `1` | `SCALAR` | Body Rate Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `mechanical_constraints_valid` | floating-point number | `1` | `SCALAR` | Mechanical Constraints Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

### MESA_NAV operation 25 — `phoenix_actuator_interference_basis`
Seven-term algebraic interference regressor built only from the two Phoenix motors and two elevons.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `left_motor_norm` | floating-point number | `1` | `SCALAR` | Left Motor Norm is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `right_motor_norm` | floating-point number | `1` | `SCALAR` | Right Motor Norm is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `left_elevon_rad` | floating-point number | `1` | `SCALAR` | Left Elevon Rad is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `right_elevon_rad` | floating-point number | `1` | `SCALAR` | Right Elevon Rad is the semantic input named by the formalism; use it only for the operation that declares this variable. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `u_sum` | floating-point number | `V` | `SCALAR` | U Sum is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `u_delta` | floating-point number | `V` | `SCALAR` | U Delta is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `delta_sum` | floating-point number | `1` | `SCALAR` | Delta Sum is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `delta_delta` | floating-point number | `1` | `SCALAR` | Delta Delta is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `basis_1` | floating-point number | `1` | `SCALAR` | Basis 1 is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `basis_2` | floating-point number | `1` | `SCALAR` | Basis 2 is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `basis_3` | floating-point number | `1` | `SCALAR` | Basis 3 is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `basis_4` | floating-point number | `1` | `SCALAR` | Basis 4 is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `basis_5` | floating-point number | `1` | `SCALAR` | Basis 5 is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `basis_6` | floating-point number | `1` | `SCALAR` | Basis 6 is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `basis_7` | floating-point number | `1` | `SCALAR` | Basis 7 is the semantic output named by the formalism; use it only for the operation that declares this variable. |

### MESA_NAV operation 26 — `layer2_epistemic_compose`
O(1) Layer-2 U/Q/V/R composition from TEP prior plus estimator runtime checks.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `uncertainty_scalar` | floating-point number | `1` | `SCALAR` | Uncertainty Scalar represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `quality_prior` | floating-point number | `1` | `SCALAR` | Quality Prior is a normalized quality indicator; use it to rank numerical or epistemic quality. |
| `validity_prior` | floating-point number | `1` | `SCALAR` | Validity Prior is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `reliability_prior` | floating-point number | `1` | `SCALAR` | Reliability Prior is a normalized reliability quantity; use it only with its evidence maturity and provenance. |
| `freshness_score` | floating-point number | `1` | `SCALAR` | Freshness Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `completeness_score` | floating-point number | `1` | `SCALAR` | Completeness Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `innovation_score` | floating-point number | `1` | `SCALAR` | Innovation Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `numerical_score` | floating-point number | `1` | `SCALAR` | Numerical Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `anchor_score` | floating-point number | `1` | `SCALAR` | Anchor Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `novelty_score` | floating-point number | `1` | `SCALAR` | Novelty Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `evidence_count` | floating-point number | `1` | `SCALAR` | Evidence Count is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `uncertainty_adjusted` | floating-point number | `1` | `SCALAR` | Uncertainty Adjusted represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `quality_score` | floating-point number | `1` | `SCALAR` | Quality Score is a normalized quality indicator; use it to rank numerical or epistemic quality. |
| `validity_score` | floating-point number | `1` | `SCALAR` | Validity Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `reliability_score` | floating-point number | `1` | `SCALAR` | Reliability Score is a normalized reliability quantity; use it only with its evidence maturity and provenance. |
| `quality_flag_code` | floating-point number | `1` | `SCALAR` | Quality Flag Code is a normalized quality indicator; use it to rank numerical or epistemic quality. |
| `novelty_degraded` | floating-point number | `1` | `SCALAR` | Novelty Degraded is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `evidence_count_echo` | floating-point number | `1` | `SCALAR` | Evidence Count Echo is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |

### MESA_NAV operation 27 — `mesa_phoenix_formalism_complete`
Implementation-completeness flags for MESA Phoenix-FA v20260820_1141.

**Inputs:** none.

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `formalism_complete_flag` | floating-point number | `1` | `SCALAR` | Formalism Complete Flag is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `error_state_dimension` | floating-point number | `1` | `SCALAR` | Error State Dimension is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `physical_ultrasonic_semantics_flag` | floating-point number | `1` | `SCALAR` | Physical Ultrasonic Semantics Flag is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `mode_aware_constraints_flag` | floating-point number | `1` | `SCALAR` | Mode Aware Constraints Flag is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `layer2_contract_flag` | floating-point number | `1` | `SCALAR` | Layer2 Contract Flag is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `edge_profile_flag` | floating-point number | `1` | `SCALAR` | Edge Profile Flag is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

## 11. WingMPET active FMI operations

Formalism: `WingMPET_Unified_fixed_wing_mechanical_path_time_energy_formalism_FA_v20260820_1141.md`; active operation codes: `[1, 2, 4, 5, 6, 7, 9, 13, 14, 15, 16, 17, 20, 27, 28, 29, 30, 31, 32, 33, 34]`; removed/reserved codes are not part of the active formula API.

### WingMPET operation 01 — `formalism_interface_identity`
Reports formalism revision plus active operation count and highest reserved ABI operation code.

**Inputs:** none.

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `formalism_version` | floating-point number | `1` | `SCALAR` | Formalism Version is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |
| `active_operation_count` | floating-point number | `1` | `SCALAR` | Active Operation Count is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |
| `max_operation_code` | floating-point number | `1` | `SCALAR` | Max Operation Code is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |

Formula IDs: `wingmpet_op01_formalism_version`, `wingmpet_op01_active_operation_count`, `wingmpet_op01_max_operation_code`.

### WingMPET operation 02 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `msl_altitude` | floating-point number | `m` | `SCALAR` | Msl Altitude is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `agl_altitude_input` | floating-point number | `m` | `SCALAR` | Agl Altitude Input is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `terrain_height` | floating-point number | `m` | `MAP` | Terrain Height is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `terrain_height_echo` | floating-point number | `m` | `MAP` | Terrain Height Echo is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `computed_agl` | floating-point number | `m` | `SCALAR` | Computed Agl is the semantic output named by the formalism; use it only for the operation that declares this variable. |

Formula IDs: `wingmpet_op02_terrain_height_echo`, `wingmpet_op02_computed_agl`.

### WingMPET operation 04 — ``
Wing-borne reduction only; caller must enforce the mode gate from operation 30.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `state_x` | floating-point number | `m` | `ENU` | State X is a position/state-coordinate quantity; use it in the frame stated for this operation. |
| `state_y` | floating-point number | `m` | `ENU` | State Y is a position/state-coordinate quantity; use it in the frame stated for this operation. |
| `state_h` | floating-point number | `m` | `ENU` | State H is a position/state-coordinate quantity; use it in the frame stated for this operation. |
| `air_velocity_x` | floating-point number | `m/s` | `ENU` | Air Velocity X is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `air_velocity_y` | floating-point number | `m/s` | `ENU` | Air Velocity Y is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `air_velocity_h` | floating-point number | `m/s` | `ENU` | Air Velocity H is a velocity component or magnitude; use it in the stated body/local/world frame. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `airspeed_norm` | floating-point number | `m/s` | `SCALAR` | Airspeed Norm is an air-relative speed quantity; use it for aerodynamic and navigation calculations. |
| `flightpath_angle` | floating-point number | `rad` | `SCALAR` | Flightpath Angle is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `air_heading` | floating-point number | `rad` | `SCALAR` | Air Heading is an angular quantity; use it with the angle unit and frame stated for this operation. |

Formula IDs: `wingmpet_op04_airspeed_norm`, `wingmpet_op04_flightpath_angle`, `wingmpet_op04_air_heading`.

### WingMPET operation 05 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `altitude` | floating-point number | `m` | `SCALAR` | Altitude is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `external_temperature` | floating-point number | `K` | `SCALAR` | External Temperature represents temperature information; use it for atmosphere, propulsion, or validity calculations as applicable. |
| `external_pressure` | floating-point number | `Pa` | `SCALAR` | External Pressure represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |
| `external_density` | floating-point number | `kg/m3` | `SCALAR` | External Density is air density; use it in aerodynamic and atmosphere equations. |
| `relative_humidity` | floating-point number | `1` | `SCALAR` | Relative Humidity is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `airspeed` | floating-point number | `m/s` | `SCALAR` | Airspeed is an air-relative speed quantity; use it for aerodynamic and navigation calculations. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `air_temperature` | floating-point number | `K` | `SCALAR` | Air Temperature represents temperature information; use it for atmosphere, propulsion, or validity calculations as applicable. |
| `air_pressure` | floating-point number | `Pa` | `SCALAR` | Air Pressure represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |
| `air_density` | floating-point number | `kg/m3` | `SCALAR` | Air Density is air density; use it in aerodynamic and atmosphere equations. |
| `virtual_temperature` | floating-point number | `K` | `SCALAR` | Virtual Temperature represents temperature information; use it for atmosphere, propulsion, or validity calculations as applicable. |
| `dynamic_pressure` | floating-point number | `Pa` | `SCALAR` | Dynamic Pressure represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |

Formula IDs: `wingmpet_op05_air_temperature`, `wingmpet_op05_air_pressure`, `wingmpet_op05_air_density`, `wingmpet_op05_virtual_temperature`, `wingmpet_op05_dynamic_pressure`.

### WingMPET operation 06 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `wind_x` | floating-point number | `m/s` | `ENU` | Wind X represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_y` | floating-point number | `m/s` | `ENU` | Wind Y represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_h` | floating-point number | `m/s` | `ENU` | Wind H represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `ground_velocity_x` | floating-point number | `m/s` | `ENU` | Ground Velocity X is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `ground_velocity_y` | floating-point number | `m/s` | `ENU` | Ground Velocity Y is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `ground_velocity_h` | floating-point number | `m/s` | `ENU` | Ground Velocity H is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `wind_time_derivative_x` | floating-point number | `m/s` | `ENU` | Wind Time Derivative X represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_time_derivative_y` | floating-point number | `m/s` | `ENU` | Wind Time Derivative Y represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_time_derivative_h` | floating-point number | `m/s` | `ENU` | Wind Time Derivative H represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_11` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian 11 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_12` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian 12 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_13` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian 13 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_21` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian 21 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_22` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian 22 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_23` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian 23 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_31` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian 31 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_32` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian 32 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_33` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian 33 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `wind_x_echo` | floating-point number | `m/s` | `SCALAR` | Wind X Echo represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_y_echo` | floating-point number | `m/s` | `SCALAR` | Wind Y Echo represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_h_echo` | floating-point number | `m/s` | `SCALAR` | Wind H Echo represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_norm` | floating-point number | `m/s` | `SCALAR` | Wind Norm represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_direction` | floating-point number | `m/s` | `SCALAR` | Wind Direction represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_out_11` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian Out 11 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_out_12` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian Out 12 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_out_13` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian Out 13 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_out_21` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian Out 21 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_out_22` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian Out 22 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_out_23` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian Out 23 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_out_31` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian Out 31 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_out_32` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian Out 32 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_jacobian_out_33` | floating-point number | `m/s` | `SCALAR` | Wind Jacobian Out 33 represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_partial_t_x` | floating-point number | `m/s` | `ENU` | Wind Partial T X represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_partial_t_y` | floating-point number | `m/s` | `ENU` | Wind Partial T Y represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_partial_t_h` | floating-point number | `m/s` | `ENU` | Wind Partial T H represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_material_x` | floating-point number | `m/s` | `ENU` | Wind Material X represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_material_y` | floating-point number | `m/s` | `ENU` | Wind Material Y represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_material_h` | floating-point number | `m/s` | `ENU` | Wind Material H represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |

Formula IDs: `wingmpet_op06_wind_x_echo`, `wingmpet_op06_wind_y_echo`, `wingmpet_op06_wind_h_echo`, `wingmpet_op06_wind_norm`, `wingmpet_op06_wind_direction`, `wingmpet_op06_wind_jacobian_out_11`, `wingmpet_op06_wind_jacobian_out_12`, `wingmpet_op06_wind_jacobian_out_13`, `wingmpet_op06_wind_jacobian_out_21`, `wingmpet_op06_wind_jacobian_out_22`, `wingmpet_op06_wind_jacobian_out_23`, `wingmpet_op06_wind_jacobian_out_31`, `wingmpet_op06_wind_jacobian_out_32`, `wingmpet_op06_wind_jacobian_out_33`, `wingmpet_op06_wind_partial_t_x`, `wingmpet_op06_wind_partial_t_y`, `wingmpet_op06_wind_partial_t_h`, `wingmpet_op06_wind_material_x`, `wingmpet_op06_wind_material_y`, `wingmpet_op06_wind_material_h`.

### WingMPET operation 07 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `dt` | floating-point number | `s` | `SCALAR` | Time increment used for one propagation or evaluation step; supply it as a positive duration. |
| `x` | floating-point number | `m` | `ENU` | X is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `y` | floating-point number | `m` | `ENU` | Y is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `h` | floating-point number | `m` | `ENU` | H is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `air_velocity_x` | floating-point number | `m/s` | `ENU` | Air Velocity X is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `air_velocity_y` | floating-point number | `m/s` | `ENU` | Air Velocity Y is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `air_velocity_h` | floating-point number | `m/s` | `ENU` | Air Velocity H is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `wind_x` | floating-point number | `m/s` | `ENU` | Wind X represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_y` | floating-point number | `m/s` | `ENU` | Wind Y represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_h` | floating-point number | `m/s` | `ENU` | Wind H represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `target_x` | floating-point number | `m` | `ENU` | Target X is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `target_y` | floating-point number | `m` | `ENU` | Target Y is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `target_h` | floating-point number | `m` | `ENU` | Target H is the semantic input named by the formalism; use it only for the operation that declares this variable. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `ground_velocity_x` | floating-point number | `m/s` | `ENU` | Ground Velocity X is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `ground_velocity_y` | floating-point number | `m/s` | `ENU` | Ground Velocity Y is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `ground_velocity_h` | floating-point number | `m/s` | `ENU` | Ground Velocity H is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `next_x` | floating-point number | `m` | `ENU` | Next X is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_y` | floating-point number | `m` | `ENU` | Next Y is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_h` | floating-point number | `m` | `ENU` | Next H is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `along_track_speed` | floating-point number | `m/s` | `SCALAR` | Along Track Speed is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `groundspeed` | floating-point number | `m/s` | `SCALAR` | Groundspeed is speed relative to the ground; use it for path-time and kinematic calculations. |
| `ground_heading` | floating-point number | `rad` | `SCALAR` | Ground Heading is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `ground_flightpath` | floating-point number | `rad` | `SCALAR` | Ground Flightpath is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `wind_along_track` | floating-point number | `m/s` | `SCALAR` | Wind Along Track represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_cross_track` | floating-point number | `m/s` | `SCALAR` | Wind Cross Track represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |

Formula IDs: `wingmpet_op07_ground_velocity_x`, `wingmpet_op07_ground_velocity_y`, `wingmpet_op07_ground_velocity_h`, `wingmpet_op07_next_x`, `wingmpet_op07_next_y`, `wingmpet_op07_next_h`, `wingmpet_op07_along_track_speed`, `wingmpet_op07_groundspeed`, `wingmpet_op07_ground_heading`, `wingmpet_op07_ground_flightpath`, `wingmpet_op07_wind_along_track`, `wingmpet_op07_wind_cross_track`.

### WingMPET operation 09 — ``
Wing-borne reduction only; caller must enforce the mode gate from operation 30.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `air_density` | floating-point number | `kg/m3` | `SCALAR` | Air Density is air density; use it in aerodynamic and atmosphere equations. |
| `airspeed` | floating-point number | `m/s` | `SCALAR` | Airspeed is an air-relative speed quantity; use it for aerodynamic and navigation calculations. |
| `mass` | floating-point number | `kg` | `SCALAR` | Mass represents mass or fuel state; use it in dynamics, propulsion, or resource accounting. |
| `wing_area` | floating-point number | `m2` | `SCALAR` | Wing Area is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `cd0` | floating-point number | `1` | `SCALAR` | Cd0 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `induced_drag_factor` | floating-point number | `1` | `SCALAR` | Induced Drag Factor is a drag-related aerodynamic quantity; use it in wing-borne aerodynamic and power calculations. |
| `cl_max` | floating-point number | `1` | `SCALAR` | Cl Max is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `bank_angle` | floating-point number | `rad` | `SCALAR` | Bank Angle is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `flightpath_angle` | floating-point number | `rad` | `SCALAR` | Flightpath Angle is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `lift_command` | floating-point number | `1` | `SCALAR` | Lift Command is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `dynamic_pressure` | floating-point number | `Pa` | `SCALAR` | Dynamic Pressure represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |
| `load_factor` | floating-point number | `1` | `SCALAR` | Load Factor is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `lift` | floating-point number | `N` | `SCALAR` | Lift is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `cl` | floating-point number | `1` | `SCALAR` | Cl is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `cd` | floating-point number | `1` | `SCALAR` | Cd is a drag-related aerodynamic quantity; use it in wing-borne aerodynamic and power calculations. |
| `drag` | floating-point number | `N` | `SCALAR` | Drag is a drag-related aerodynamic quantity; use it in wing-borne aerodynamic and power calculations. |
| `stall_speed` | floating-point number | `1` | `SCALAR` | Stall Speed is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamic_power` | floating-point number | `W` | `SCALAR` | Aerodynamic Power is a power quantity or power limit; use it for propulsion, energy, or feasibility evaluation. |
| `stall_constraint_valid` | floating-point number | `1` | `SCALAR` | Stall Constraint Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

Formula IDs: `wingmpet_op09_dynamic_pressure`, `wingmpet_op09_load_factor`, `wingmpet_op09_lift`, `wingmpet_op09_cl`, `wingmpet_op09_cd`, `wingmpet_op09_drag`, `wingmpet_op09_stall_speed`, `wingmpet_op09_aerodynamic_power`, `wingmpet_op09_stall_constraint_valid`.

### WingMPET operation 13 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `altitude` | floating-point number | `m` | `SCALAR` | Altitude is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `terrain_height` | floating-point number | `m` | `MAP` | Terrain Height is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `clearance` | floating-point number | `1` | `SCALAR` | Clearance is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `elevated_obstacle_distance` | floating-point number | `1` | `SCALAR` | Elevated Obstacle Distance is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `ground_obstacle_distance` | floating-point number | `1` | `SCALAR` | Ground Obstacle Distance is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `base_safe_radius` | floating-point number | `m` | `SCALAR` | Base Safe Radius is a geometric distance quantity; use it for path, target, or safety calculations. |
| `position_sigma` | floating-point number | `1` | `SCALAR` | Position Sigma is a position/state-coordinate quantity; use it in the frame stated for this operation. |
| `wind_sigma` | floating-point number | `m/s` | `SCALAR` | Wind Sigma represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `inflation_factor` | floating-point number | `1` | `SCALAR` | Inflation Factor is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `terrain_margin` | floating-point number | `m` | `MAP` | Terrain Margin is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `elevated_obstacle_margin` | floating-point number | `1` | `SCALAR` | Elevated Obstacle Margin is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `ground_obstacle_margin` | floating-point number | `1` | `SCALAR` | Ground Obstacle Margin is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `obstacle_margin` | floating-point number | `1` | `SCALAR` | Obstacle Margin is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `terrain_valid` | floating-point number | `1` | `SCALAR` | Terrain Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `elevated_obstacle_valid` | floating-point number | `1` | `SCALAR` | Elevated Obstacle Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `ground_obstacle_valid` | floating-point number | `1` | `SCALAR` | Ground Obstacle Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `safety_valid` | floating-point number | `1` | `SCALAR` | Safety Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

Formula IDs: `wingmpet_op13_terrain_margin`, `wingmpet_op13_elevated_obstacle_margin`, `wingmpet_op13_ground_obstacle_margin`, `wingmpet_op13_obstacle_margin`, `wingmpet_op13_terrain_valid`, `wingmpet_op13_elevated_obstacle_valid`, `wingmpet_op13_ground_obstacle_valid`, `wingmpet_op13_safety_valid`.

### WingMPET operation 14 — `path_time_energy_accounting`
Fuel-free Phoenix path/time/electrical-energy accumulation consistent with WingMPET v20260820_1141.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `dt` | floating-point number | `s` | `SCALAR` | Time increment used for one propagation or evaluation step; supply it as a positive duration. |
| `groundspeed` | floating-point number | `m/s` | `SCALAR` | Groundspeed is speed relative to the ground; use it for path-time and kinematic calculations. |
| `power` | floating-point number | `W` | `SCALAR` | Power is a power quantity or power limit; use it for propulsion, energy, or feasibility evaluation. |
| `path_length_prev` | floating-point number | `m` | `SCALAR` | Path Length Prev is a geometric distance quantity; use it for path, target, or safety calculations. |
| `time_prev` | floating-point number | `s` | `SCALAR` | Time Prev is a time quantity; use it for synchronization, filtering, or mission timing. |
| `energy_prev` | floating-point number | `J` | `SCALAR` | Energy Prev is an energy quantity or accumulated energy state; use it for mission resource accounting. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `segment_length` | floating-point number | `1` | `SCALAR` | Segment Length is a geometric distance quantity; use it for path, target, or safety calculations. |
| `segment_time` | floating-point number | `s` | `SCALAR` | Segment Time is a time quantity; use it for synchronization, filtering, or mission timing. |
| `segment_energy` | floating-point number | `J` | `SCALAR` | Segment Energy is an energy quantity or accumulated energy state; use it for mission resource accounting. |
| `path_length_total` | floating-point number | `m` | `SCALAR` | Path Length Total is a geometric distance quantity; use it for path, target, or safety calculations. |
| `time_total` | floating-point number | `1` | `SCALAR` | Time Total is a time quantity; use it for synchronization, filtering, or mission timing. |
| `energy_total` | floating-point number | `J` | `SCALAR` | Energy Total is an energy quantity or accumulated energy state; use it for mission resource accounting. |

Formula IDs: `wingmpet_op14_segment_length`, `wingmpet_op14_segment_time`, `wingmpet_op14_segment_energy`, `wingmpet_op14_path_length_total`, `wingmpet_op14_time_total`, `wingmpet_op14_energy_total`.

### WingMPET operation 15 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `x` | floating-point number | `m` | `ENU` | X is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `y` | floating-point number | `m` | `ENU` | Y is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `h` | floating-point number | `m` | `ENU` | H is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `goal_x` | floating-point number | `1` | `ENU` | Goal X is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `goal_y` | floating-point number | `1` | `ENU` | Goal Y is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `goal_h` | floating-point number | `1` | `ENU` | Goal H is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `initial_goal_distance` | floating-point number | `m` | `SCALAR` | Initial Goal Distance is a geometric distance quantity; use it for path, target, or safety calculations. |
| `goal_tolerance` | floating-point number | `1` | `SCALAR` | Goal Tolerance is the semantic input named by the formalism; use it only for the operation that declares this variable. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `goal_distance` | floating-point number | `m` | `SCALAR` | Goal Distance is a geometric distance quantity; use it for path, target, or safety calculations. |
| `mission_progress` | floating-point number | `1` | `SCALAR` | Mission Progress is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `goal_bearing` | floating-point number | `1` | `SCALAR` | Goal Bearing is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `goal_elevation_angle` | floating-point number | `rad` | `SCALAR` | Goal Elevation Angle is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `goal_reached` | floating-point number | `1` | `SCALAR` | Goal Reached is the semantic output named by the formalism; use it only for the operation that declares this variable. |

Formula IDs: `wingmpet_op15_goal_distance`, `wingmpet_op15_mission_progress`, `wingmpet_op15_goal_bearing`, `wingmpet_op15_goal_elevation_angle`, `wingmpet_op15_goal_reached`.

### WingMPET operation 16 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `path_length` | floating-point number | `m` | `SCALAR` | Path Length is a geometric distance quantity; use it for path, target, or safety calculations. |
| `mission_time` | floating-point number | `s` | `SCALAR` | Mission Time is a time quantity; use it for synchronization, filtering, or mission timing. |
| `energy` | floating-point number | `J` | `SCALAR` | Energy is an energy quantity or accumulated energy state; use it for mission resource accounting. |
| `safety_penalty` | floating-point number | `1` | `SCALAR` | Safety Penalty is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `length_reference` | floating-point number | `1` | `SCALAR` | Length Reference is a geometric distance quantity; use it for path, target, or safety calculations. |
| `time_reference` | floating-point number | `1` | `SCALAR` | Time Reference is a time quantity; use it for synchronization, filtering, or mission timing. |
| `energy_reference` | floating-point number | `J` | `SCALAR` | Energy Reference is an energy quantity or accumulated energy state; use it for mission resource accounting. |
| `safety_reference` | floating-point number | `1` | `SCALAR` | Safety Reference is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `weight_length` | floating-point number | `1` | `SCALAR` | Weight Length is a geometric distance quantity; use it for path, target, or safety calculations. |
| `weight_time` | floating-point number | `1` | `SCALAR` | Weight Time is a time quantity; use it for synchronization, filtering, or mission timing. |
| `weight_energy` | floating-point number | `1` | `SCALAR` | Weight Energy is an energy quantity or accumulated energy state; use it for mission resource accounting. |
| `weight_safety` | floating-point number | `1` | `SCALAR` | Weight Safety is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `normalized_length_cost` | floating-point number | `1` | `SCALAR` | Normalized Length Cost is a geometric distance quantity; use it for path, target, or safety calculations. |
| `normalized_time_cost` | floating-point number | `1` | `SCALAR` | Normalized Time Cost is a time quantity; use it for synchronization, filtering, or mission timing. |
| `normalized_energy_cost` | floating-point number | `J` | `SCALAR` | Normalized Energy Cost is an energy quantity or accumulated energy state; use it for mission resource accounting. |
| `normalized_safety_cost` | floating-point number | `1` | `SCALAR` | Normalized Safety Cost is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `objective` | floating-point number | `1` | `SCALAR` | Objective is the semantic output named by the formalism; use it only for the operation that declares this variable. |

Formula IDs: `wingmpet_op16_normalized_length_cost`, `wingmpet_op16_normalized_time_cost`, `wingmpet_op16_normalized_energy_cost`, `wingmpet_op16_normalized_safety_cost`, `wingmpet_op16_objective`.

### WingMPET operation 17 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `path_length` | floating-point number | `m` | `SCALAR` | Path Length is a geometric distance quantity; use it for path, target, or safety calculations. |
| `minimum_length` | floating-point number | `1` | `SCALAR` | Minimum Length is a geometric distance quantity; use it for path, target, or safety calculations. |
| `epsilon_length` | floating-point number | `rad` | `SCALAR` | Epsilon Length is a geometric distance quantity; use it for path, target, or safety calculations. |
| `mission_time` | floating-point number | `s` | `SCALAR` | Mission Time is a time quantity; use it for synchronization, filtering, or mission timing. |
| `energy` | floating-point number | `J` | `SCALAR` | Energy is an energy quantity or accumulated energy state; use it for mission resource accounting. |
| `weight_time` | floating-point number | `1` | `SCALAR` | Weight Time is a time quantity; use it for synchronization, filtering, or mission timing. |
| `weight_energy` | floating-point number | `1` | `SCALAR` | Weight Energy is an energy quantity or accumulated energy state; use it for mission resource accounting. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `length_excess` | floating-point number | `1` | `SCALAR` | Length Excess is a geometric distance quantity; use it for path, target, or safety calculations. |
| `epsilon_constraint_valid` | floating-point number | `1` | `SCALAR` | Epsilon Constraint Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `secondary_objective` | floating-point number | `1` | `SCALAR` | Secondary Objective is the semantic output named by the formalism; use it only for the operation that declares this variable. |

Formula IDs: `wingmpet_op17_length_excess`, `wingmpet_op17_epsilon_constraint_valid`, `wingmpet_op17_secondary_objective`.

### WingMPET operation 20 — ``
No additional catalog description is provided.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `sample_count` | floating-point number | `1` | `SCALAR` | Sample Count is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |
| `segment_margin_01` | floating-point number | `m` | `SCALAR` | Segment Margin 01 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_02` | floating-point number | `m` | `SCALAR` | Segment Margin 02 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_03` | floating-point number | `m` | `SCALAR` | Segment Margin 03 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_04` | floating-point number | `m` | `SCALAR` | Segment Margin 04 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_05` | floating-point number | `m` | `SCALAR` | Segment Margin 05 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_06` | floating-point number | `m` | `SCALAR` | Segment Margin 06 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_07` | floating-point number | `m` | `SCALAR` | Segment Margin 07 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_08` | floating-point number | `m` | `SCALAR` | Segment Margin 08 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_09` | floating-point number | `m` | `SCALAR` | Segment Margin 09 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_10` | floating-point number | `m` | `SCALAR` | Segment Margin 10 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_11` | floating-point number | `m` | `SCALAR` | Segment Margin 11 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_12` | floating-point number | `m` | `SCALAR` | Segment Margin 12 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_13` | floating-point number | `m` | `SCALAR` | Segment Margin 13 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_14` | floating-point number | `m` | `SCALAR` | Segment Margin 14 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_15` | floating-point number | `m` | `SCALAR` | Segment Margin 15 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_16` | floating-point number | `m` | `SCALAR` | Segment Margin 16 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_17` | floating-point number | `m` | `SCALAR` | Segment Margin 17 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_18` | floating-point number | `m` | `SCALAR` | Segment Margin 18 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_19` | floating-point number | `m` | `SCALAR` | Segment Margin 19 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_20` | floating-point number | `m` | `SCALAR` | Segment Margin 20 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_21` | floating-point number | `m` | `SCALAR` | Segment Margin 21 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_22` | floating-point number | `m` | `SCALAR` | Segment Margin 22 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_23` | floating-point number | `m` | `SCALAR` | Segment Margin 23 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_24` | floating-point number | `m` | `SCALAR` | Segment Margin 24 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_25` | floating-point number | `m` | `SCALAR` | Segment Margin 25 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_26` | floating-point number | `m` | `SCALAR` | Segment Margin 26 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_27` | floating-point number | `m` | `SCALAR` | Segment Margin 27 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_28` | floating-point number | `m` | `SCALAR` | Segment Margin 28 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_29` | floating-point number | `m` | `SCALAR` | Segment Margin 29 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_30` | floating-point number | `m` | `SCALAR` | Segment Margin 30 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_31` | floating-point number | `m` | `SCALAR` | Segment Margin 31 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_32` | floating-point number | `m` | `SCALAR` | Segment Margin 32 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_33` | floating-point number | `m` | `SCALAR` | Segment Margin 33 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_34` | floating-point number | `m` | `SCALAR` | Segment Margin 34 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_35` | floating-point number | `m` | `SCALAR` | Segment Margin 35 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_36` | floating-point number | `m` | `SCALAR` | Segment Margin 36 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_37` | floating-point number | `m` | `SCALAR` | Segment Margin 37 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_38` | floating-point number | `m` | `SCALAR` | Segment Margin 38 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_39` | floating-point number | `m` | `SCALAR` | Segment Margin 39 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `segment_margin_40` | floating-point number | `m` | `SCALAR` | Segment Margin 40 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `unused_41` | floating-point number | `1` | `SCALAR` | Unused 41 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `unused_42` | floating-point number | `1` | `SCALAR` | Unused 42 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `unused_43` | floating-point number | `1` | `SCALAR` | Unused 43 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `unused_44` | floating-point number | `1` | `SCALAR` | Unused 44 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `unused_45` | floating-point number | `1` | `SCALAR` | Unused 45 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `unused_46` | floating-point number | `1` | `SCALAR` | Unused 46 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `unused_47` | floating-point number | `1` | `SCALAR` | Unused 47 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `unused_48` | floating-point number | `1` | `SCALAR` | Unused 48 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `unused_49` | floating-point number | `1` | `SCALAR` | Unused 49 is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `replan_margin_threshold` | floating-point number | `m` | `SCALAR` | Replan Margin Threshold is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `wind_model_error` | floating-point number | `m/s` | `SCALAR` | Wind Model Error represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `state_error` | floating-point number | `1` | `SCALAR` | State Error is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `wind_error_threshold` | floating-point number | `m/s` | `SCALAR` | Wind Error Threshold represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `state_error_threshold` | floating-point number | `1` | `SCALAR` | State Error Threshold is the semantic input named by the formalism; use it only for the operation that declares this variable. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `minimum_segment_margin` | floating-point number | `m` | `SCALAR` | Minimum Segment Margin is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `whole_segment_safe` | floating-point number | `1` | `SCALAR` | Whole Segment Safe is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `replan_trigger` | floating-point number | `1` | `SCALAR` | Replan Trigger is the semantic output named by the formalism; use it only for the operation that declares this variable. |

Formula IDs: `wingmpet_op20_minimum_segment_margin`, `wingmpet_op20_whole_segment_safe`, `wingmpet_op20_replan_trigger`.

### WingMPET operation 27 — `vtol_6dof_step`
Phoenix v3 6-DOF reference step in NED/FRD with two motors, two elevons, mode blending, motor lag, energy surrogate and no thrust-along-airspeed singularity.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `dt` | floating-point number | `s` | `SCALAR` | Time increment used for one propagation or evaluation step; supply it as a positive duration. |
| `pn` | floating-point number | `1` | `SCALAR` | Pn is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `pe` | floating-point number | `1` | `SCALAR` | Pe is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `pd` | floating-point number | `1` | `SCALAR` | Pd is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `vn` | floating-point number | `m/s` | `SCALAR` | Vn is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `ve` | floating-point number | `m/s` | `SCALAR` | Ve is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `vd` | floating-point number | `m/s` | `SCALAR` | Vd is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `qw` | floating-point number | `1` | `SCALAR` | Qw is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `qx` | floating-point number | `1` | `SCALAR` | Qx is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `qy` | floating-point number | `1` | `SCALAR` | Qy is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `qz` | floating-point number | `1` | `SCALAR` | Qz is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `p_rate` | floating-point number | `1` | `SCALAR` | P Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `q_rate` | floating-point number | `1` | `SCALAR` | Q Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `r_rate` | floating-point number | `1` | `SCALAR` | R Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `omega_left` | floating-point number | `1` | `SCALAR` | Omega Left is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `omega_right` | floating-point number | `1` | `SCALAR` | Omega Right is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `soc` | floating-point number | `1` | `SCALAR` | Soc is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `left_motor_cmd` | floating-point number | `1` | `SCALAR` | Left Motor Cmd is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `right_motor_cmd` | floating-point number | `1` | `SCALAR` | Right Motor Cmd is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `left_elevon_rad` | floating-point number | `1` | `SCALAR` | Left Elevon Rad is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `right_elevon_rad` | floating-point number | `1` | `SCALAR` | Right Elevon Rad is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `wind_n` | floating-point number | `m/s` | `SCALAR` | Wind N represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_e` | floating-point number | `m/s` | `SCALAR` | Wind E represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `wind_d` | floating-point number | `m/s` | `SCALAR` | Wind D represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `air_density` | floating-point number | `kg/m3` | `SCALAR` | Air Density is air density; use it in aerodynamic and atmosphere equations. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `next_pn` | floating-point number | `1` | `SCALAR` | Next Pn is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_pe` | floating-point number | `1` | `SCALAR` | Next Pe is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_pd` | floating-point number | `1` | `SCALAR` | Next Pd is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_vn` | floating-point number | `1` | `SCALAR` | Next Vn is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_ve` | floating-point number | `1` | `SCALAR` | Next Ve is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_vd` | floating-point number | `1` | `SCALAR` | Next Vd is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_qw` | floating-point number | `1` | `SCALAR` | Next Qw is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_qx` | floating-point number | `1` | `SCALAR` | Next Qx is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_qy` | floating-point number | `1` | `SCALAR` | Next Qy is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_qz` | floating-point number | `1` | `SCALAR` | Next Qz is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_p_rate` | floating-point number | `1` | `SCALAR` | Next P Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `next_q_rate` | floating-point number | `1` | `SCALAR` | Next Q Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `next_r_rate` | floating-point number | `1` | `SCALAR` | Next R Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `next_omega_left` | floating-point number | `1` | `SCALAR` | Next Omega Left is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_omega_right` | floating-point number | `1` | `SCALAR` | Next Omega Right is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_soc` | floating-point number | `1` | `SCALAR` | Next Soc is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `airspeed` | floating-point number | `m/s` | `SCALAR` | Airspeed is an air-relative speed quantity; use it for aerodynamic and navigation calculations. |
| `alpha` | floating-point number | `1` | `SCALAR` | Alpha is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `sideslip` | floating-point number | `1` | `SCALAR` | Sideslip is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `lambda_w` | floating-point number | `W` | `SCALAR` | Lambda W is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `thrust_left` | floating-point number | `N` | `SCALAR` | Thrust Left is a thrust quantity or limit; use it in propulsion and force balance calculations. |
| `thrust_right` | floating-point number | `N` | `SCALAR` | Thrust Right is a thrust quantity or limit; use it in propulsion and force balance calculations. |
| `total_thrust` | floating-point number | `N` | `SCALAR` | Total Thrust is a thrust quantity or limit; use it in propulsion and force balance calculations. |
| `predicted_power` | floating-point number | `W` | `SCALAR` | Predicted Power is a power quantity or power limit; use it for propulsion, energy, or feasibility evaluation. |
| `energy_increment` | floating-point number | `J` | `SCALAR` | Energy Increment is an energy quantity or accumulated energy state; use it for mission resource accounting. |
| `flight_mode_code` | floating-point number | `1` | `SCALAR` | Flight Mode Code is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |
| `vtol_feasible` | floating-point number | `1` | `SCALAR` | Vtol Feasible is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `quality_score` | floating-point number | `1` | `SCALAR` | Quality Score is a normalized quality indicator; use it to rank numerical or epistemic quality. |
| `dynamic_pressure` | floating-point number | `Pa` | `SCALAR` | Dynamic Pressure represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |
| `cl` | floating-point number | `1` | `SCALAR` | Cl is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `cd` | floating-point number | `1` | `SCALAR` | Cd is a drag-related aerodynamic quantity; use it in wing-borne aerodynamic and power calculations. |
| `lift` | floating-point number | `N` | `SCALAR` | Lift is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `drag` | floating-point number | `N` | `SCALAR` | Drag is a drag-related aerodynamic quantity; use it in wing-borne aerodynamic and power calculations. |

### WingMPET operation 28 — `phoenix_motor_pair`
Exact discrete first-order Phoenix motor response and source-identified thrust/reaction torque law.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `dt` | floating-point number | `s` | `SCALAR` | Time increment used for one propagation or evaluation step; supply it as a positive duration. |
| `omega_left` | floating-point number | `1` | `SCALAR` | Omega Left is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `omega_right` | floating-point number | `1` | `SCALAR` | Omega Right is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `left_motor_cmd` | floating-point number | `1` | `SCALAR` | Left Motor Cmd is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `right_motor_cmd` | floating-point number | `1` | `SCALAR` | Right Motor Cmd is the semantic input named by the formalism; use it only for the operation that declares this variable. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `next_omega_left` | floating-point number | `1` | `SCALAR` | Next Omega Left is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_omega_right` | floating-point number | `1` | `SCALAR` | Next Omega Right is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `thrust_left` | floating-point number | `N` | `SCALAR` | Thrust Left is a thrust quantity or limit; use it in propulsion and force balance calculations. |
| `thrust_right` | floating-point number | `N` | `SCALAR` | Thrust Right is a thrust quantity or limit; use it in propulsion and force balance calculations. |
| `reaction_torque_left` | floating-point number | `N*m` | `SCALAR` | Reaction Torque Left is a torque or moment quantity; use it in rotational dynamics or propulsion reaction calculations. |
| `reaction_torque_right` | floating-point number | `N*m` | `SCALAR` | Reaction Torque Right is a torque or moment quantity; use it in rotational dynamics or propulsion reaction calculations. |
| `total_thrust` | floating-point number | `N` | `SCALAR` | Total Thrust is a thrust quantity or limit; use it in propulsion and force balance calculations. |

### WingMPET operation 29 — `phoenix_propwash`
Source-identified Phoenix propwash/elevon low-speed force and moment terms.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `omega_left` | floating-point number | `1` | `SCALAR` | Omega Left is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `omega_right` | floating-point number | `1` | `SCALAR` | Omega Right is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `left_elevon_rad` | floating-point number | `1` | `SCALAR` | Left Elevon Rad is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `right_elevon_rad` | floating-point number | `1` | `SCALAR` | Right Elevon Rad is the semantic input named by the formalism; use it only for the operation that declares this variable. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `left_propwash_lift` | floating-point number | `1` | `SCALAR` | Left Propwash Lift is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `right_propwash_lift` | floating-point number | `1` | `SCALAR` | Right Propwash Lift is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `left_propwash_drag` | floating-point number | `1` | `SCALAR` | Left Propwash Drag is a drag-related aerodynamic quantity; use it in wing-borne aerodynamic and power calculations. |
| `right_propwash_drag` | floating-point number | `1` | `SCALAR` | Right Propwash Drag is a drag-related aerodynamic quantity; use it in wing-borne aerodynamic and power calculations. |
| `left_propwash_pitch_moment` | floating-point number | `N*m` | `SCALAR` | Left Propwash Pitch Moment is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `right_propwash_pitch_moment` | floating-point number | `N*m` | `SCALAR` | Right Propwash Pitch Moment is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `total_propwash_lift` | floating-point number | `1` | `SCALAR` | Total Propwash Lift is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `total_propwash_drag` | floating-point number | `1` | `SCALAR` | Total Propwash Drag is a drag-related aerodynamic quantity; use it in wing-borne aerodynamic and power calculations. |
| `total_propwash_pitch_moment` | floating-point number | `N*m` | `SCALAR` | Total Propwash Pitch Moment is an angular quantity; use it with the angle unit and frame stated for this operation. |

### WingMPET operation 30 — `vtol_mode_envelope`
Mode-aware Phoenix feasibility envelope; stall/sideslip/bank/flightpath are wing-borne only.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `airspeed` | floating-point number | `m/s` | `SCALAR` | Airspeed is an air-relative speed quantity; use it for aerodynamic and navigation calculations. |
| `sideslip` | floating-point number | `1` | `SCALAR` | Sideslip is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `bank_angle` | floating-point number | `rad` | `SCALAR` | Bank Angle is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `flightpath_angle` | floating-point number | `rad` | `SCALAR` | Flightpath Angle is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `p_rate` | floating-point number | `1` | `SCALAR` | P Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `q_rate` | floating-point number | `1` | `SCALAR` | Q Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `r_rate` | floating-point number | `1` | `SCALAR` | R Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `load_factor` | floating-point number | `1` | `SCALAR` | Load Factor is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `total_thrust` | floating-point number | `N` | `SCALAR` | Total Thrust is a thrust quantity or limit; use it in propulsion and force balance calculations. |
| `mass` | floating-point number | `kg` | `SCALAR` | Mass represents mass or fuel state; use it in dynamics, propulsion, or resource accounting. |
| `left_motor_cmd` | floating-point number | `1` | `SCALAR` | Left Motor Cmd is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `right_motor_cmd` | floating-point number | `1` | `SCALAR` | Right Motor Cmd is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `left_elevon_rad` | floating-point number | `1` | `SCALAR` | Left Elevon Rad is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `right_elevon_rad` | floating-point number | `1` | `SCALAR` | Right Elevon Rad is the semantic input named by the formalism; use it only for the operation that declares this variable. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `lambda_w` | floating-point number | `W` | `SCALAR` | Lambda W is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `flight_mode_code` | floating-point number | `1` | `SCALAR` | Flight Mode Code is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |
| `motor_bounds_valid` | floating-point number | `1` | `SCALAR` | Motor Bounds Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `elevon_bounds_valid` | floating-point number | `1` | `SCALAR` | Elevon Bounds Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `rate_bounds_valid` | floating-point number | `1` | `SCALAR` | Rate Bounds Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `max_airspeed_valid` | floating-point number | `1` | `SCALAR` | Max Airspeed Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `load_factor_valid` | floating-point number | `1` | `SCALAR` | Load Factor Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `wingborne_constraints_valid` | floating-point number | `1` | `SCALAR` | Wingborne Constraints Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `hover_thrust_valid` | floating-point number | `1` | `SCALAR` | Hover Thrust Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `vtol_envelope_valid` | floating-point number | `1` | `SCALAR` | Vtol Envelope Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

### WingMPET operation 31 — `vtol_power_soc`
Lightweight Phoenix mission power and SoC model with optional measured V*I override.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `dt` | floating-point number | `s` | `SCALAR` | Time increment used for one propagation or evaluation step; supply it as a positive duration. |
| `air_density` | floating-point number | `kg/m3` | `SCALAR` | Air Density is air density; use it in aerodynamic and atmosphere equations. |
| `airspeed` | floating-point number | `m/s` | `SCALAR` | Airspeed is an air-relative speed quantity; use it for aerodynamic and navigation calculations. |
| `total_thrust` | floating-point number | `N` | `SCALAR` | Total Thrust is a thrust quantity or limit; use it in propulsion and force balance calculations. |
| `soc` | floating-point number | `1` | `SCALAR` | Soc is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `battery_voltage` | floating-point number | `V` | `SCALAR` | Battery Voltage is an electrical voltage quantity; use it in motor, inverter, or battery calculations. |
| `battery_current` | floating-point number | `A` | `SCALAR` | Battery Current is an electrical current quantity or limit; use it in motor, inverter, or battery calculations. |
| `battery_telemetry_valid` | floating-point number | `1` | `SCALAR` | Battery Telemetry Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `lambda_w` | floating-point number | `W` | `SCALAR` | Lambda W is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `induced_hover_power` | floating-point number | `W` | `SCALAR` | Induced Hover Power is a power quantity or power limit; use it for propulsion, energy, or feasibility evaluation. |
| `predicted_power` | floating-point number | `W` | `SCALAR` | Predicted Power is a power quantity or power limit; use it for propulsion, energy, or feasibility evaluation. |
| `measured_battery_power` | floating-point number | `W` | `SCALAR` | Measured Battery Power is a power quantity or power limit; use it for propulsion, energy, or feasibility evaluation. |
| `selected_power` | floating-point number | `W` | `SCALAR` | Selected Power is a power quantity or power limit; use it for propulsion, energy, or feasibility evaluation. |
| `energy_increment` | floating-point number | `J` | `SCALAR` | Energy Increment is an energy quantity or accumulated energy state; use it for mission resource accounting. |
| `next_soc` | floating-point number | `1` | `SCALAR` | Next Soc is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `continuous_power_valid` | floating-point number | `1` | `SCALAR` | Continuous Power Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `peak_power_valid` | floating-point number | `1` | `SCALAR` | Peak Power Valid is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

### WingMPET operation 32 — `edge_reduced_transition`
Fixed-size longitudinal reduced transition propagation for edge reference generation; not a validation replacement for operation 27.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `dt` | floating-point number | `s` | `SCALAR` | Time increment used for one propagation or evaluation step; supply it as a positive duration. |
| `vx` | floating-point number | `1` | `SCALAR` | Vx is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `vz` | floating-point number | `1` | `SCALAR` | Vz is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `pitch` | floating-point number | `rad` | `SCALAR` | Pitch is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `q_rate` | floating-point number | `1` | `SCALAR` | Q Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `omega_sum` | floating-point number | `1` | `SCALAR` | Omega Sum is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `soc` | floating-point number | `1` | `SCALAR` | Soc is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `motor_collective` | floating-point number | `1` | `SCALAR` | Motor Collective is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `elevon_collective` | floating-point number | `1` | `SCALAR` | Elevon Collective is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `air_density` | floating-point number | `kg/m3` | `SCALAR` | Air Density is air density; use it in aerodynamic and atmosphere equations. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `next_vx` | floating-point number | `1` | `SCALAR` | Next Vx is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_vz` | floating-point number | `1` | `SCALAR` | Next Vz is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_pitch` | floating-point number | `rad` | `SCALAR` | Next Pitch is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `next_q_rate` | floating-point number | `1` | `SCALAR` | Next Q Rate is a rate quantity; use it for dynamic propagation or rate-limit checks. |
| `next_omega_sum` | floating-point number | `1` | `SCALAR` | Next Omega Sum is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `next_soc` | floating-point number | `1` | `SCALAR` | Next Soc is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `lambda_w` | floating-point number | `W` | `SCALAR` | Lambda W is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `predicted_power` | floating-point number | `W` | `SCALAR` | Predicted Power is a power quantity or power limit; use it for propulsion, energy, or feasibility evaluation. |

### WingMPET operation 33 — `layer2_epistemic_compose`
O(1) Layer-2 U/Q/V/R composition from TEP prior plus runtime checks; heavy TEP generation remains offline.

**Inputs**

| Variable | Type / value format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `uncertainty_scalar` | floating-point number | `1` | `SCALAR` | Uncertainty Scalar represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `quality_prior` | floating-point number | `1` | `SCALAR` | Quality Prior is a normalized quality indicator; use it to rank numerical or epistemic quality. |
| `validity_prior` | floating-point number | `1` | `SCALAR` | Validity Prior is the semantic input named by the formalism; use it only for the operation that declares this variable. |
| `reliability_prior` | floating-point number | `1` | `SCALAR` | Reliability Prior is a normalized reliability quantity; use it only with its evidence maturity and provenance. |
| `freshness_score` | floating-point number | `1` | `SCALAR` | Freshness Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `completeness_score` | floating-point number | `1` | `SCALAR` | Completeness Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `physical_score` | floating-point number | `1` | `SCALAR` | Physical Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `numerical_score` | floating-point number | `1` | `SCALAR` | Numerical Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `support_score` | floating-point number | `1` | `SCALAR` | Support Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `novelty_score` | floating-point number | `1` | `SCALAR` | Novelty Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `evidence_count` | floating-point number | `1` | `SCALAR` | Evidence Count is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `uncertainty_adjusted` | floating-point number | `1` | `SCALAR` | Uncertainty Adjusted represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `quality_score` | floating-point number | `1` | `SCALAR` | Quality Score is a normalized quality indicator; use it to rank numerical or epistemic quality. |
| `validity_score` | floating-point number | `1` | `SCALAR` | Validity Score is a normalized or operation-specific score; use it for ranking, gating, or diagnostic reporting. |
| `reliability_score` | floating-point number | `1` | `SCALAR` | Reliability Score is a normalized reliability quantity; use it only with its evidence maturity and provenance. |
| `quality_flag_code` | floating-point number | `1` | `SCALAR` | Quality Flag Code is a normalized quality indicator; use it to rank numerical or epistemic quality. |
| `novelty_degraded` | floating-point number | `1` | `SCALAR` | Novelty Degraded is the semantic output named by the formalism; use it only for the operation that declares this variable. |
| `evidence_count_echo` | floating-point number | `1` | `SCALAR` | Evidence Count Echo is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |

### WingMPET operation 34 — `phoenix_formalism_complete`
Implementation-completeness flags for formalism v20260820_1141.

**Inputs:** none.

**Outputs**

| Variable | Type / output format | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `formalism_complete_flag` | floating-point number | `1` | `SCALAR` | Formalism Complete Flag is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `vtol_full_envelope_flag` | floating-point number | `1` | `SCALAR` | Vtol Full Envelope Flag is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `layer2_contract_flag` | floating-point number | `1` | `SCALAR` | Layer2 Contract Flag is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |
| `edge_profile_flag` | floating-point number | `1` | `SCALAR` | Edge Profile Flag is a dimensionless Boolean-style status (0/1); use 1 for satisfied/accepted and 0 for failed/rejected. |

## 12. Calling a single formula ID

`FormulaFMU.evaluate_formula(formula_id, **inputs)` executes the owning operation and returns the single cataloged formula output while preserving the operation-level FMI implementation.

```python
with FormulaFMU("fmus/MESA_NAV.fmu", config="config/phoenix_drone_v3.yaml") as fmu:
    y = fmu.evaluate_formula("mesa_nav_op07_pitot_nis", air_density=1.1, pitot_pressure=92.95, predicted_airspeed=13.0, airspeed_variance=1.0)
```

## 13. `phoenix_drone_v3.yaml` configuration reference

The YAML file is the active aircraft/system configuration; numeric values marked as engineering estimates or low confidence must not be reinterpreted as measured truth.

| Configuration path | Input format | Unit | Definition and use |
|---|---|---|---|
| `schema_version` | string, e.g. `3.0` | `text/1` | Schema Version is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |
| `config_id` | string, e.g. `phoenix_tailsitter_v3_source_informed_jsbsim` | `text/1` | Config Id is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `source_document` | string, e.g. `PhoenixDrone official Gazebo SITL model + retained v2 integration assumptions` | `text/1` | Source Document is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `model.name` | string, e.g. `Phoenix` | `text/1` | Name is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `model.type` | string, e.g. `dual_rotor_tailsitter` | `text/1` | Type is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `model.airframe_class` | string, e.g. `fixed_wing_vtol` | `text/1` | Airframe Class is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `model.airfoil` | string, e.g. `Eppler_E168` | `text/1` | Airfoil is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `model.gravity_m_s2` | number, e.g. `9.80665` | `m/s2` | Gravity M S2 is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `mass.empty_or_flight_mass_kg` | number, e.g. `0.65` | `kg` | Empty Or Flight Mass Kg represents mass or fuel state; use it in dynamics, propulsion, or resource accounting. |
| `mass.payload_nominal_kg` | number, e.g. `0.05` | `kg` | Payload Nominal Kg is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `mass.payload_max_estimated_kg` | number, e.g. `0.1` | `kg` | Payload Max Estimated Kg is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `mass.battery_mass_estimated_kg` | number, e.g. `0.18` | `kg` | Battery Mass Estimated Kg represents mass or fuel state; use it in dynamics, propulsion, or resource accounting. |
| `mass.source_gazebo_base_link_mass_kg` | number, e.g. `0.5` | `kg` | Source Gazebo Base Link Mass Kg represents mass or fuel state; use it in dynamics, propulsion, or resource accounting. |
| `mass.source_gazebo_imu_mass_kg` | number, e.g. `0.015` | `kg` | Source Gazebo Imu Mass Kg represents mass or fuel state; use it in dynamics, propulsion, or resource accounting. |
| `mass.source_gazebo_rotor_mass_each_kg` | number, e.g. `0.005` | `kg` | Source Gazebo Rotor Mass Each Kg represents mass or fuel state; use it in dynamics, propulsion, or resource accounting. |
| `mass.operational_mass_note` | string, e.g. `0.65 kg is retained from v2 as the integration/mission mass; the official Gazebo base link is 0.5 kg plus explicit components.` | `1` | Operational Mass Note represents mass or fuel state; use it in dynamics, propulsion, or resource accounting. |
| `geometry.wing_span_m` | number, e.g. `0.64` | `m` | Wing Span M is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `geometry.wing_area_m2` | number, e.g. `0.12` | `m2` | Wing Area M2 is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `geometry.mean_aerodynamic_chord_m` | number, e.g. `0.19` | `m` | Mean Aerodynamic Chord M is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `geometry.root_chord_m` | number, e.g. `0.21` | `m` | Root Chord M is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `geometry.tip_chord_m` | number, e.g. `0.17` | `m` | Tip Chord M is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `geometry.aspect_ratio` | number, e.g. `3.41` | `1` | Aspect Ratio is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `geometry.taper_ratio` | number, e.g. `0.81` | `1` | Taper Ratio is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `geometry.elevon_area_total_m2` | number, e.g. `0.03` | `m2` | Elevon Area Total M2 is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `geometry.elevon_area_each_m2` | number, e.g. `0.015` | `m2` | Elevon Area Each M2 is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.cl_max` | number, e.g. `1.05` | `1` | Cl Max is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `aerodynamics.cl_min` | number, e.g. `-1.05` | `min` | Cl Min is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `aerodynamics.cd0` | number, e.g. `0.045` | `1` | Cd0 is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.oswald_efficiency` | number, e.g. `0.7` | `1` | Oswald Efficiency is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.induced_drag_factor` | number, e.g. `0.134` | `1` | Induced Drag Factor is a drag-related aerodynamic quantity; use it in wing-borne aerodynamic and power calculations. |
| `aerodynamics.stall_angle_deg` | number, e.g. `12.0` | `deg` | Stall Angle Deg is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `aerodynamics.lift_to_drag_max` | number, e.g. `8.0` | `text/1` | Lift To Drag Max is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `aerodynamics.official_propwash_plugin.k_lift` | number, e.g. `3.48e-06` | `text/1` | K Lift is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `aerodynamics.official_propwash_plugin.k_drag` | number, e.g. `1.75e-06` | `text/1` | K Drag is a drag-related aerodynamic quantity; use it in wing-borne aerodynamic and power calculations. |
| `aerodynamics.official_propwash_plugin.k_pitch` | number, e.g. `-3.44e-07` | `text/1` | K Pitch is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `aerodynamics.official_propwash_plugin.left_cp_m` | YAML/JSON array, e.g. `[0.0, 0.195, 0.036]` | `m` | Left Cp M is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.official_propwash_plugin.right_cp_m` | YAML/JSON array, e.g. `[0.0, -0.195, 0.036]` | `m` | Right Cp M is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.official_propwash_plugin.forward_axis` | YAML/JSON array, e.g. `[0.0, 0.0, 1.0]` | `text/1` | Forward Axis is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.official_propwash_plugin.upward_axis` | YAML/JSON array, e.g. `[1.0, 0.0, 0.0]` | `text/1` | Upward Axis is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.official_propwash_plugin.provenance` | string, e.g. `source_identified_official_phoenix_sdf_calibrated_plugin` | `text/1` | Provenance is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.CL0` | number, e.g. `0.1` | `text/1` | Cl0 is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.CL_alpha_per_rad` | number, e.g. `3.4` | `rad` | Cl Alpha Per Rad is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `aerodynamics.jsbsim_forward_flight_estimates.CL_q` | number, e.g. `2.5` | `1` | Cl Q is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `aerodynamics.jsbsim_forward_flight_estimates.CL_de_per_rad` | number, e.g. `0.45` | `rad` | Cl De Per Rad is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `aerodynamics.jsbsim_forward_flight_estimates.Cm0` | number, e.g. `0.02` | `1` | Cm0 is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.Cm_alpha_per_rad` | number, e.g. `-0.55` | `rad` | Cm Alpha Per Rad is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.Cm_q` | number, e.g. `-5.0` | `1` | Cm Q is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.Cm_de_per_rad` | number, e.g. `-0.8` | `rad` | Cm De Per Rad is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.CY_beta_per_rad` | number, e.g. `-0.35` | `rad` | Cy Beta Per Rad is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.CY_dr_per_rad` | number, e.g. `0.12` | `rad` | Cy Dr Per Rad is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.Cl_beta_per_rad` | number, e.g. `-0.08` | `rad` | Cl Beta Per Rad is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `aerodynamics.jsbsim_forward_flight_estimates.Cl_p` | number, e.g. `-0.45` | `1` | Cl P is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `aerodynamics.jsbsim_forward_flight_estimates.Cl_da_per_rad` | number, e.g. `0.18` | `rad` | Cl Da Per Rad is a lift-related aerodynamic quantity; use it in wing-borne aerodynamic calculations. |
| `aerodynamics.jsbsim_forward_flight_estimates.Cn_beta_per_rad` | number, e.g. `0.08` | `rad` | Cn Beta Per Rad is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.Cn_r` | number, e.g. `-0.18` | `1` | Cn R is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.Cn_dr_per_rad` | number, e.g. `-0.08` | `rad` | Cn Dr Per Rad is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.confidence` | string, e.g. `low` | `1` | Confidence is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.provenance` | string, e.g. `engineering_estimate_for_source_informed_JSBSim_forward_flight_only` | `text/1` | Provenance is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.warning` | string, e.g. `Not measured Phoenix stability derivatives; replace with identified data before claiming validated Phoenix dynamics.` | `text/1` | Warning is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.normalized_surface_reference_rad` | number, e.g. `0.53` | `rad` | Normalized Surface Reference Rad is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `aerodynamics.jsbsim_forward_flight_estimates.normalized_surface_reference_provenance` | string, e.g. `source_identified_elevon_joint_limit; derivatives_remain_engineering_estimates` | `text/1` | Normalized Surface Reference Provenance is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `speed.stall_speed_m_s` | number, e.g. `9.1` | `m/s` | Stall Speed M S is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `speed.minimum_command_speed_m_s` | number, e.g. `12.0` | `m/s` | Minimum Command Speed M S is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `speed.cruise_speed_m_s` | number, e.g. `13.0` | `m/s` | Cruise Speed M S is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `speed.maximum_speed_m_s` | number, e.g. `18.0` | `m/s` | Maximum Speed M S is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `propulsion.motor_count` | number, e.g. `2` | `text/1` | Motor Count is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |
| `propulsion.motor_kv_rpm_v` | number, e.g. `1100.0` | `rpm/V` | Motor Kv Rpm V is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `propulsion.motor_max_current_A_each` | number, e.g. `18.0` | `text/1` | Motor Max Current A Each is an electrical current quantity or limit; use it in motor, inverter, or battery calculations. |
| `propulsion.motor_cont_current_A_each` | number, e.g. `11.0` | `text/1` | Motor Cont Current A Each is an electrical current quantity or limit; use it in motor, inverter, or battery calculations. |
| `propulsion.motor_efficiency` | number, e.g. `0.8` | `1` | Motor Efficiency is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `propulsion.propeller_diameter_m` | number, e.g. `0.2032` | `m` | Propeller Diameter M is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `propulsion.propeller_pitch_m` | number, e.g. `0.1143` | `m` | Propeller Pitch M is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `propulsion.propeller_mass_each_kg` | number, e.g. `0.007` | `kg` | Propeller Mass Each Kg represents mass or fuel state; use it in dynamics, propulsion, or resource accounting. |
| `propulsion.propeller_efficiency` | number, e.g. `0.75` | `1` | Propeller Efficiency is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `propulsion.maximum_thrust_each_N` | number, e.g. `5.03296` | `text/1` | Maximum Thrust Each N is a thrust quantity or limit; use it in propulsion and force balance calculations. |
| `propulsion.maximum_total_thrust_N` | number, e.g. `10.06592` | `text/1` | Maximum Total Thrust N is a thrust quantity or limit; use it in propulsion and force balance calculations. |
| `propulsion.continuous_power_total_W` | number, e.g. `240.0` | `W` | Continuous Power Total W is a power quantity or power limit; use it for propulsion, energy, or feasibility evaluation. |
| `propulsion.peak_power_total_W` | number, e.g. `350.0` | `W` | Peak Power Total W is a power quantity or power limit; use it for propulsion, energy, or feasibility evaluation. |
| `propulsion.hover_power_W` | number, e.g. `80.0` | `W` | Hover Power W is a power quantity or power limit; use it for propulsion, energy, or feasibility evaluation. |
| `propulsion.esc_current_limit_A_each` | number, e.g. `20.0` | `text/1` | Esc Current Limit A Each is an electrical current quantity or limit; use it in motor, inverter, or battery calculations. |
| `propulsion.inverter_efficiency` | number, e.g. `0.95` | `1` | Inverter Efficiency is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `propulsion.source_motor_model.time_constant_up_s` | number, e.g. `0.016` | `text/1` | Time Constant Up S is a time quantity; use it for synchronization, filtering, or mission timing. |
| `propulsion.source_motor_model.time_constant_down_s` | number, e.g. `0.02` | `text/1` | Time Constant Down S is a time quantity; use it for synchronization, filtering, or mission timing. |
| `propulsion.source_motor_model.max_rot_velocity_rad_s` | number, e.g. `800.0` | `rad/s` | Max Rot Velocity Rad S is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `propulsion.source_motor_model.motor_constant_N_per_rad_s_squared` | number, e.g. `7.864e-06` | `N/(rad/s)^2` | Motor Constant N Per Rad S Squared is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `propulsion.source_motor_model.moment_constant_m` | number, e.g. `0.023` | `m` | Moment Constant M is a torque or moment quantity; use it in rotational dynamics or propulsion reaction calculations. |
| `propulsion.source_motor_model.rotor_velocity_slowdown_sim` | number, e.g. `10.0` | `text/1` | Rotor Velocity Slowdown Sim is a velocity component or magnitude; use it in the stated body/local/world frame. |
| `propulsion.source_motor_model.left_turning_direction` | string, e.g. `cw` | `text/1` | Left Turning Direction is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `propulsion.source_motor_model.right_turning_direction` | string, e.g. `ccw` | `text/1` | Right Turning Direction is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `propulsion.source_motor_model.source_max_thrust_each_N_from_motor_law` | number, e.g. `5.03296` | `text/1` | Source Max Thrust Each N From Motor Law is a thrust quantity or limit; use it in propulsion and force balance calculations. |
| `propulsion.source_motor_model.provenance` | string, e.g. `source_identified_official_phoenix_sdf` | `text/1` | Provenance is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `battery.chemistry` | string, e.g. `LiPo` | `text/1` | Chemistry is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `battery.cells_series` | number, e.g. `3` | `text/1` | Cells Series is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `battery.nominal_voltage_V` | number, e.g. `11.1` | `V` | Nominal Voltage V is an electrical voltage quantity; use it in motor, inverter, or battery calculations. |
| `battery.full_voltage_V` | number, e.g. `12.6` | `V` | Full Voltage V is an electrical voltage quantity; use it in motor, inverter, or battery calculations. |
| `battery.capacity_Ah` | number, e.g. `2.2` | `Ah` | Capacity Ah is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `battery.nominal_energy_Wh` | number, e.g. `24.42` | `Wh` | Nominal Energy Wh is an energy quantity or accumulated energy state; use it for mission resource accounting. |
| `battery.usable_energy_Wh` | number, e.g. `20.5` | `Wh` | Usable Energy Wh is an energy quantity or accumulated energy state; use it for mission resource accounting. |
| `battery.internal_resistance_ohm_estimated` | number, e.g. `0.08` | `text/1` | Internal Resistance Ohm Estimated is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `battery.estimated_C_rating` | number, e.g. `20.0` | `1` | Estimated C Rating is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `battery.maximum_current_A_estimated` | number, e.g. `44.0` | `text/1` | Maximum Current A Estimated is an electrical current quantity or limit; use it in motor, inverter, or battery calculations. |
| `battery.initial_soc` | number, e.g. `1.0` | `1` | Initial Soc is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `control_limits.elevon_min_deg` | number, e.g. `-30.36676314193363` | `deg` | Elevon Min Deg is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `control_limits.elevon_max_deg` | number, e.g. `30.36676314193363` | `deg` | Elevon Max Deg is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `control_limits.max_roll_rate_deg_s` | number, e.g. `300.0` | `deg/s` | Max Roll Rate Deg S is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `control_limits.max_pitch_rate_deg_s` | number, e.g. `200.0` | `deg/s` | Max Pitch Rate Deg S is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `control_limits.max_yaw_rate_deg_s` | number, e.g. `150.0` | `deg/s` | Max Yaw Rate Deg S is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `control_limits.max_bank_angle_deg` | number, e.g. `45.0` | `deg` | Max Bank Angle Deg is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `control_limits.max_flightpath_angle_deg` | number, e.g. `20.0` | `deg` | Max Flightpath Angle Deg is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `control_limits.max_load_factor` | number, e.g. `2.5` | `1` | Max Load Factor is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `control_limits.max_sideslip_deg` | number, e.g. `12.0` | `deg` | Max Sideslip Deg is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `control_limits.elevon_joint_limit_rad` | number, e.g. `0.53` | `rad` | Elevon Joint Limit Rad is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `control_limits.elevon_limit_provenance` | string, e.g. `source_identified_official_phoenix_sdf_joint_limit_comment_minus30_plus30_deg` | `text/1` | Elevon Limit Provenance is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `mission.hover_endurance_min` | number, e.g. `20.0` | `min` | Hover Endurance Min is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `mission.forward_endurance_min` | number, e.g. `27.0` | `min` | Forward Endurance Min is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `mission.theoretical_range_km` | number, e.g. `21.0` | `km` | Theoretical Range Km is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `mission.operational_path_range_km` | number, e.g. `12.0` | `km` | Operational Path Range Km is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `mission.maximum_hover_wind_m_s` | number, e.g. `5.0` | `m/s` | Maximum Hover Wind M S represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `mission.maximum_cruise_wind_m_s` | number, e.g. `8.0` | `m/s` | Maximum Cruise Wind M S represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `mission.maximum_gust_m_s` | number, e.g. `10.0` | `m/s` | Maximum Gust M S is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `mission.recommended_service_ceiling_m_msl` | `null` | `m` | Recommended Service Ceiling M Msl is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `mission.estimated_service_ceiling_m_msl` | number, e.g. `2000.0` | `m` | Estimated Service Ceiling M Msl is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `mission.service_ceiling_note` | string, e.g. `No source-validated MSL service ceiling was identified; 2000 m MSL is retained only as the previous low-confidence engineering estimate. Runtime mission altitude is governed by terrain/route clearance, not this value.` | `text/1` | Service Ceiling Note is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `navigation.imu_dt_s` | number, e.g. `0.01` | `text/1` | Imu Dt S is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `navigation.pitot_scale_initial` | number, e.g. `1.0` | `text/1` | Pitot Scale Initial is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `navigation.pressure_scale_height_m` | number, e.g. `8400.0` | `m` | Pressure Scale Height M represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |
| `navigation.pressure_time_scale_s` | number, e.g. `30.0` | `text/1` | Pressure Time Scale S represents atmospheric or sensor pressure information; use the stated unit and pressure convention. |
| `navigation.default_sensor_variance` | number, e.g. `1.0` | `text/1` | Default Sensor Variance represents uncertainty or dispersion; use it to propagate confidence rather than as a deterministic state. |
| `navigation.nis_gate` | number, e.g. `6.0` | `text/1` | Nis Gate is a normalized innovation-squared statistic; use it for measurement consistency gating. |
| `navigation.student_t_nu` | number, e.g. `4.0` | `text/1` | Student T Nu is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `navigation.rls_forgetting_factor` | number, e.g. `0.99` | `1` | Rls Forgetting Factor is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `navigation.wind_filter_tau_s` | number, e.g. `10.0` | `text/1` | Wind Filter Tau S represents a wind-related component, derivative, estimate, or limit; use it in the frame stated for this operation. |
| `uncertainty.wing_area_m2.min` | number, e.g. `0.11` | `text/1` | Min is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.wing_area_m2.nominal` | number, e.g. `0.12` | `text/1` | Nominal is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.wing_area_m2.max` | number, e.g. `0.14` | `text/1` | Max is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.wing_area_m2.confidence` | string, e.g. `medium` | `1` | Confidence is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.cl_max.min` | number, e.g. `0.9` | `text/1` | Min is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.cl_max.nominal` | number, e.g. `1.05` | `text/1` | Nominal is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.cl_max.max` | number, e.g. `1.2` | `text/1` | Max is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.cl_max.confidence` | string, e.g. `low` | `1` | Confidence is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.stall_speed_m_s.min` | number, e.g. `7.9` | `text/1` | Min is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.stall_speed_m_s.nominal` | number, e.g. `9.1` | `text/1` | Nominal is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.stall_speed_m_s.max` | number, e.g. `10.3` | `text/1` | Max is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.stall_speed_m_s.confidence` | string, e.g. `low` | `1` | Confidence is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.cruise_speed_m_s.min` | number, e.g. `10.0` | `text/1` | Min is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.cruise_speed_m_s.nominal` | number, e.g. `13.0` | `text/1` | Nominal is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.cruise_speed_m_s.max` | number, e.g. `17.0` | `text/1` | Max is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.cruise_speed_m_s.confidence` | string, e.g. `low` | `1` | Confidence is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.maximum_speed_m_s.min` | number, e.g. `15.0` | `text/1` | Min is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.maximum_speed_m_s.nominal` | number, e.g. `18.0` | `text/1` | Nominal is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.maximum_speed_m_s.max` | number, e.g. `22.0` | `text/1` | Max is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.maximum_speed_m_s.confidence` | string, e.g. `low` | `1` | Confidence is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.battery_mass_kg.min` | number, e.g. `0.16` | `text/1` | Min is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.battery_mass_kg.nominal` | number, e.g. `0.18` | `text/1` | Nominal is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.battery_mass_kg.max` | number, e.g. `0.2` | `text/1` | Max is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `uncertainty.battery_mass_kg.confidence` | string, e.g. `medium` | `1` | Confidence is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.contract_version` | string, e.g. `1.1` | `text/1` | Contract Version is a dimensionless identifier/count/version field; use it to select or identify the corresponding operation or record. |
| `sensor_layout.deployment_scope` | string, e.g. `ArduPilot_SITL_plus_JSBSim_JSON_integration` | `text/1` | Deployment Scope is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.pt_lib_boundary_policy` | string, e.g. `latest_value_hold_at_10_Hz_control_tick; producer/native rates remain unchanged` | `1` | Pt Lib Boundary Policy is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.imu.role` | string, e.g. `3_axis_accelerometer_and_3_axis_gyroscope` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.imu.simulator_source` | string, e.g. `JSBSim_bridge_JSON_imu.accel_body_and_imu.gyro` | `text/1` | Simulator Source is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.imu.ardupilot_backend` | string, e.g. `JSON_SITL_simulated_IMU` | `text/1` | Ardupilot Backend is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.imu.mavlink_messages` | YAML/JSON array, e.g. `["SCALED_IMU", "RAW_IMU", "SCALED_IMU2"]` | `text/1` | Mavlink Messages is a time quantity; use it for synchronization, filtering, or mission timing. |
| `sensor_layout.sensors.imu.pt_lib_group` | string, e.g. `IMU` | `text/1` | Pt Lib Group is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.imu.pt_lib_access` | string, e.g. `read_latest_valid_sample` | `text/1` | Pt Lib Access is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.imu.required_for_ready` | `true` or `false` | `text/1` | Required For Ready is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.magnetometer.role` | string, e.g. `3_axis_magnetic_field` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.magnetometer.simulator_source` | string, e.g. `ArduPilot_SITL_environment_derived_from_simulated_state` | `text/1` | Simulator Source is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.magnetometer.ardupilot_backend` | string, e.g. `SITL_magnetometer` | `text/1` | Ardupilot Backend is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.magnetometer.mavlink_messages` | YAML/JSON array, e.g. `["SCALED_IMU", "RAW_IMU", "SCALED_IMU2"]` | `text/1` | Mavlink Messages is a time quantity; use it for synchronization, filtering, or mission timing. |
| `sensor_layout.sensors.magnetometer.pt_lib_group` | string, e.g. `MAGNETOMETER` | `text/1` | Pt Lib Group is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.magnetometer.pt_lib_access` | string, e.g. `read_latest_valid_sample` | `text/1` | Pt Lib Access is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.magnetometer.required_for_ready` | `true` or `false` | `text/1` | Required For Ready is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.barometer.role` | string, e.g. `pressure_altitude_pressure_temperature` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.barometer.simulator_source` | string, e.g. `ArduPilot_SITL_atmosphere_from_simulated_state` | `text/1` | Simulator Source is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.barometer.ardupilot_backend` | string, e.g. `SITL_barometer` | `text/1` | Ardupilot Backend is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.barometer.mavlink_messages` | YAML/JSON array, e.g. `["SCALED_PRESSURE", "SCALED_PRESSURE2", "SCALED_PRESSURE3"]` | `text/1` | Mavlink Messages is a time quantity; use it for synchronization, filtering, or mission timing. |
| `sensor_layout.sensors.barometer.pt_lib_group` | string, e.g. `PRESSURE` | `text/1` | Pt Lib Group is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.barometer.pt_lib_access` | string, e.g. `read_latest_valid_sample` | `text/1` | Pt Lib Access is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.barometer.required_for_ready` | `true` or `false` | `text/1` | Required For Ready is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.airspeed.role` | string, e.g. `pitot_true_or_calibrated_airspeed_integration_signal` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.airspeed.simulator_source` | string, e.g. `JSBSim_bridge_JSON_airspeed` | `text/1` | Simulator Source is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.airspeed.ardupilot_backend` | string, e.g. `SITL_airspeed_ARSPD_TYPE_100` | `text/1` | Ardupilot Backend is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.airspeed.mavlink_messages` | YAML/JSON array, e.g. `["AIRSPEED", "VFR_HUD"]` | `text/1` | Mavlink Messages is a time quantity; use it for synchronization, filtering, or mission timing. |
| `sensor_layout.sensors.airspeed.pt_lib_group` | string, e.g. `AIRSPEED` | `text/1` | Pt Lib Group is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.airspeed.pt_lib_access` | string, e.g. `read_latest_valid_sample` | `text/1` | Pt Lib Access is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.airspeed.required_for_ready` | `true` or `false` | `text/1` | Required For Ready is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.position.role` | string, e.g. `integration_truth_position_not_validated_GNSS_denied_estimator` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.position.simulator_source` | string, e.g. `JSBSim_bridge_JSON_latitude_longitude_altitude` | `text/1` | Simulator Source is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.position.ardupilot_backend` | string, e.g. `JSON_SITL_position` | `text/1` | Ardupilot Backend is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.position.mavlink_messages` | YAML/JSON array, e.g. `["GLOBAL_POSITION_INT"]` | `text/1` | Mavlink Messages is a time quantity; use it for synchronization, filtering, or mission timing. |
| `sensor_layout.sensors.position.pt_lib_group` | string, e.g. `POSITION` | `text/1` | Pt Lib Group is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.position.pt_lib_access` | string, e.g. `read_latest_valid_sample` | `text/1` | Pt Lib Access is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.position.required_for_ready` | `true` or `false` | `text/1` | Required For Ready is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.velocity.role` | string, e.g. `NED_velocity` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.velocity.simulator_source` | string, e.g. `JSBSim_bridge_JSON_velocity` | `text/1` | Simulator Source is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.velocity.ardupilot_backend` | string, e.g. `JSON_SITL_velocity` | `text/1` | Ardupilot Backend is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.velocity.mavlink_messages` | YAML/JSON array, e.g. `["GLOBAL_POSITION_INT", "VFR_HUD"]` | `text/1` | Mavlink Messages is a time quantity; use it for synchronization, filtering, or mission timing. |
| `sensor_layout.sensors.velocity.pt_lib_group` | string, e.g. `VELOCITY` | `text/1` | Pt Lib Group is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.velocity.pt_lib_access` | string, e.g. `read_latest_valid_sample` | `text/1` | Pt Lib Access is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.velocity.required_for_ready` | `true` or `false` | `text/1` | Required For Ready is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.attitude.role` | string, e.g. `roll_pitch_yaw_and_body_rates` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.attitude.simulator_source` | string, e.g. `JSBSim_bridge_JSON_attitude` | `text/1` | Simulator Source is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.attitude.ardupilot_backend` | string, e.g. `simulator_primary_AHRS_for_this_SITL_profile` | `text/1` | Ardupilot Backend is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.attitude.mavlink_messages` | YAML/JSON array, e.g. `["ATTITUDE"]` | `text/1` | Mavlink Messages is a time quantity; use it for synchronization, filtering, or mission timing. |
| `sensor_layout.sensors.attitude.pt_lib_group` | string, e.g. `ATTITUDE` | `text/1` | Pt Lib Group is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.attitude.pt_lib_access` | string, e.g. `read_latest_valid_sample` | `text/1` | Pt Lib Access is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.attitude.required_for_ready` | `true` or `false` | `text/1` | Required For Ready is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.battery.role` | string, e.g. `integration_voltage_current_remaining` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.battery.simulator_source` | string, e.g. `JSBSim_bridge_JSON_battery_integration_model` | `text/1` | Simulator Source is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.battery.ardupilot_backend` | string, e.g. `battery_monitor_BATT_MONITOR_4` | `text/1` | Ardupilot Backend is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.battery.mavlink_messages` | YAML/JSON array, e.g. `["BATTERY_STATUS", "SYS_STATUS"]` | `text/1` | Mavlink Messages is a time quantity; use it for synchronization, filtering, or mission timing. |
| `sensor_layout.sensors.battery.pt_lib_group` | string, e.g. `BATTERY` | `text/1` | Pt Lib Group is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.battery.pt_lib_access` | string, e.g. `read_latest_valid_sample` | `text/1` | Pt Lib Access is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.battery.required_for_ready` | `true` or `false` | `text/1` | Required For Ready is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.gps_bootstrap.role` | string, e.g. `SITL_bootstrap_only_disableable_for_GNSS_denied_test` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.gps_bootstrap.simulator_source` | string, e.g. `ArduPilot_SITL_GPS_from_simulated_position` | `text/1` | Simulator Source is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.gps_bootstrap.ardupilot_backend` | string, e.g. `SIM_GPS1_ENABLE_runtime_switch` | `text/1` | Ardupilot Backend is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.gps_bootstrap.mavlink_messages` | YAML/JSON array, e.g. `["GPS_RAW_INT"]` | `text/1` | Mavlink Messages is a time quantity; use it for synchronization, filtering, or mission timing. |
| `sensor_layout.sensors.gps_bootstrap.pt_lib_group` | string, e.g. `GPS` | `text/1` | Pt Lib Group is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.gps_bootstrap.pt_lib_access` | string, e.g. `read_and_enable_disable_for_integration_test` | `text/1` | Pt Lib Access is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.gps_bootstrap.required_for_ready` | `true` or `false` | `text/1` | Required For Ready is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.wind.role` | string, e.g. `ardupilot_wind_estimate_telemetry` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.wind.simulator_source` | string, e.g. `simulator_environment` | `text/1` | Simulator Source is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.wind.ardupilot_backend` | string, e.g. `SITL_wind_state` | `text/1` | Ardupilot Backend is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.wind.mavlink_messages` | YAML/JSON array, e.g. `["WIND"]` | `text/1` | Mavlink Messages is a time quantity; use it for synchronization, filtering, or mission timing. |
| `sensor_layout.sensors.wind.pt_lib_group` | string, e.g. `WIND` | `text/1` | Pt Lib Group is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.wind.pt_lib_access` | string, e.g. `read_latest_valid_sample` | `text/1` | Pt Lib Access is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.wind.required_for_ready` | `true` or `false` | `text/1` | Required For Ready is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.wind.truth_source` | string, e.g. `JSBSim bridge current_state.wind / atmosphere wind properties` | `text/1` | Truth Source is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.wind.mavlink_semantics` | string, e.g. `WIND is an ArduPilot estimate/telemetry signal and may differ from simulator environment truth` | `text/1` | Mavlink Semantics is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.wind.reporting_policy` | string, e.g. `show JSBSim truth and MAVLink WIND estimate separately; never relabel estimate as truth` | `1` | Reporting Policy is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.role` | string, e.g. `3_axis_ultrasonic_wind_measurement` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.physical_sensor` | `true` or `false` | `text/1` | Physical Sensor is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.installed_on_vehicle` | `true` or `false` | `text/1` | Installed On Vehicle is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.original_phoenixdrone_sensor` | `true` or `false` | `text/1` | Original Phoenixdrone Sensor is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.integration_status` | string, e.g. `contract_and_decoder_ready_for_real_vehicle; optional_in_current_SITL` | `1` | Integration Status is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `sensor_layout.sensors.ultrasonic_wind.ardupilot_backend` | string, e.g. `external_ultrasonic_sensor_forwarded_by_ArduPilot_or_ArduPilot_side_companion` | `text/1` | Ardupilot Backend is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.transport_contract` | string, e.g. `MAVLink NAMED_VALUE_FLOAT triplet UWIND_N/UWIND_E/UWIND_D in m/s` | `text/1` | Transport Contract is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.transport_messages` | YAML/JSON array, e.g. `["NAMED_VALUE_FLOAT"]` | `text/1` | Transport Messages is a time quantity; use it for synchronization, filtering, or mission timing. |
| `sensor_layout.sensors.ultrasonic_wind.mavlink_messages` | YAML/JSON array, e.g. `["ULTRASONIC_WIND"]` | `text/1` | Mavlink Messages is a time quantity; use it for synchronization, filtering, or mission timing. |
| `sensor_layout.sensors.ultrasonic_wind.pt_lib_group` | string, e.g. `ULTRASONIC_WIND` | `text/1` | Pt Lib Group is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.pt_lib_access` | string, e.g. `read_latest_valid_sample` | `text/1` | Pt Lib Access is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.required_for_ready` | `true` or `false` | `text/1` | Required For Ready is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.frame` | string, e.g. `NED` | `text/1` | Frame is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.units` | string, e.g. `m/s` | `text/1` | Units is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.truth_source` | string, e.g. `independent_from_JSBSim_truth_and_ArduPilot_WIND_estimate` | `text/1` | Truth Source is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.sitl_policy` | string, e.g. `do_not_synthesize_from_JSBSim_truth; absence remains explicit unless a sensor emulator/backend publishes the triplet` | `1` | Sitl Policy is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.sensors.ultrasonic_wind.reporting_policy` | string, e.g. `preserve as independent sensor_observation for truth/estimate accuracy analysis` | `1` | Reporting Policy is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `sensor_layout.note` | string, e.g. `Sensor producers remain at their native rates. PT_LIB normalizes observation only at its 10 Hz control boundary; it does not down-clock JSBSim or ArduPilot inner loops. JSBSim wind truth, the physical ultrasonic wind observation, and ArduPilot WIND estimate are three independent semantics.` | `text/1` | Note is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.flight_mode_scope` | string, e.g. `forward_fixed_wing_integration_test` | `text/1` | Flight Mode Scope is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.left_elevon.servo_output` | number, e.g. `1` | `text/1` | Servo Output is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.left_elevon.ardupilot_function` | number, e.g. `77` | `text/1` | Ardupilot Function is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.left_elevon.role` | string, e.g. `elevon_left` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.left_elevon.min_deg` | number, e.g. `-30.36676314193363` | `deg` | Min Deg is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.left_elevon.max_deg` | number, e.g. `30.36676314193363` | `deg` | Max Deg is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.left_elevon.trim_deg` | number, e.g. `0.0` | `deg` | Trim Deg is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.left_elevon.joint_limit_rad` | number, e.g. `0.53` | `rad` | Joint Limit Rad is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.left_elevon.limit_provenance` | string, e.g. `source_identified_official_phoenix_sdf` | `text/1` | Limit Provenance is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.right_elevon.servo_output` | number, e.g. `2` | `text/1` | Servo Output is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.right_elevon.ardupilot_function` | number, e.g. `78` | `text/1` | Ardupilot Function is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.right_elevon.role` | string, e.g. `elevon_right` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.right_elevon.min_deg` | number, e.g. `-30.36676314193363` | `deg` | Min Deg is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.right_elevon.max_deg` | number, e.g. `30.36676314193363` | `deg` | Max Deg is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.right_elevon.trim_deg` | number, e.g. `0.0` | `deg` | Trim Deg is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.right_elevon.joint_limit_rad` | number, e.g. `0.53` | `rad` | Joint Limit Rad is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.control_surfaces.right_elevon.limit_provenance` | string, e.g. `source_identified_official_phoenix_sdf` | `text/1` | Limit Provenance is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.motors.left_motor.servo_output` | number, e.g. `3` | `text/1` | Servo Output is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.motors.left_motor.ardupilot_function` | number, e.g. `73` | `text/1` | Ardupilot Function is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.motors.left_motor.role` | string, e.g. `throttle_left` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.motors.left_motor.min_norm` | number, e.g. `0.0` | `text/1` | Min Norm is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.motors.left_motor.max_norm` | number, e.g. `1.0` | `text/1` | Max Norm is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.motors.right_motor.servo_output` | number, e.g. `4` | `text/1` | Servo Output is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.motors.right_motor.ardupilot_function` | number, e.g. `74` | `text/1` | Ardupilot Function is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.motors.right_motor.role` | string, e.g. `throttle_right` | `text/1` | Role is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.motors.right_motor.min_norm` | number, e.g. `0.0` | `text/1` | Min Norm is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.motors.right_motor.max_norm` | number, e.g. `1.0` | `text/1` | Max Norm is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.logical_control_input.roll` | string, e.g. `aileron_norm [-1,+1]` | `text/1` | Roll is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `actuator_layout.logical_control_input.pitch` | string, e.g. `elevator_norm [-1,+1]` | `text/1` | Pitch is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `actuator_layout.logical_control_input.throttle` | string, e.g. `throttle_norm [0,1]` | `text/1` | Throttle is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `actuator_layout.logical_control_input.yaw` | string, e.g. `rudder_norm [-1,+1]` | `text/1` | Yaw is an angular quantity; use it with the angle unit and frame stated for this operation. |
| `actuator_layout.mixing_note` | string, e.g. `ArduPilot performs elevon mixing and optional differential-thrust yaw; pt_lib sends pilot-domain roll/pitch/throttle/yaw, not direct motor RPM.` | `text/1` | Mixing Note is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.vehicle` | string, e.g. `ArduPlane` | `text/1` | Vehicle is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.forward_flight_only` | `true` or `false` | `text/1` | Forward Flight Only is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO1_FUNCTION` | number, e.g. `77` | `text/1` | Servo1 Function is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO2_FUNCTION` | number, e.g. `78` | `text/1` | Servo2 Function is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO3_FUNCTION` | number, e.g. `73` | `text/1` | Servo3 Function is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO4_FUNCTION` | number, e.g. `74` | `text/1` | Servo4 Function is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO1_MIN` | number, e.g. `1000` | `min` | Servo1 Min is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO1_TRIM` | number, e.g. `1500` | `text/1` | Servo1 Trim is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO1_MAX` | number, e.g. `2000` | `text/1` | Servo1 Max is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO2_MIN` | number, e.g. `1000` | `min` | Servo2 Min is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO2_TRIM` | number, e.g. `1500` | `text/1` | Servo2 Trim is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO2_MAX` | number, e.g. `2000` | `text/1` | Servo2 Max is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO3_MIN` | number, e.g. `1000` | `min` | Servo3 Min is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO3_TRIM` | number, e.g. `1000` | `text/1` | Servo3 Trim is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO3_MAX` | number, e.g. `2000` | `text/1` | Servo3 Max is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO4_MIN` | number, e.g. `1000` | `min` | Servo4 Min is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO4_TRIM` | number, e.g. `1000` | `text/1` | Servo4 Trim is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.SERVO4_MAX` | number, e.g. `2000` | `text/1` | Servo4 Max is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.RUDD_DT_GAIN` | number, e.g. `0.0` | `text/1` | Rudd Dt Gain is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `autopilot_runtime.parameters.AHRS_EKF_TYPE` | number, e.g. `10` | `text/1` | Ahrs Ekf Type is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.ARSPD_TYPE` | number, e.g. `100` | `text/1` | Arspd Type is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.BATT_MONITOR` | number, e.g. `4` | `text/1` | Batt Monitor is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.BATT_CAPACITY` | number, e.g. `2200` | `text/1` | Batt Capacity is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameters.TERRAIN_ENABLE` | number, e.g. `0` | `text/1` | Terrain Enable is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `autopilot_runtime.parameters.TERRAIN_FOLLOW` | number, e.g. `0` | `text/1` | Terrain Follow is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `autopilot_runtime.parameter_provenance.servo_functions` | string, e.g. `ArduPlane documented elevon/twin-throttle output functions` | `text/1` | Servo Functions is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameter_provenance.RUDD_DT_GAIN` | string, e.g. `kept disabled in the simplified JSBSim forward-flight model; source motor law is recorded but differential-thrust control has not been validated in ArduPlane` | `text/1` | Rudd Dt Gain is a dimensionless tuning, weighting, gain, or ratio quantity; use it only in the formula that declares it. |
| `autopilot_runtime.parameter_provenance.AHRS_EKF_TYPE` | string, e.g. `SITL-only simulator attitude backend; do not transfer blindly to real hardware` | `text/1` | Ahrs Ekf Type is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameter_provenance.ARSPD_TYPE` | string, e.g. `SITL-only simulator airspeed backend so JSON airspeed is used consistently` | `text/1` | Arspd Type is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameter_provenance.BATT_MONITOR` | string, e.g. `SITL integration battery monitor enabled so JSON bridge voltage/current are observable` | `text/1` | Batt Monitor is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameter_provenance.BATT_CAPACITY` | string, e.g. `Phoenix profile capacity in mAh; telemetry model remains integration-only` | `text/1` | Batt Capacity is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `autopilot_runtime.parameter_provenance.TERRAIN_ENABLE` | string, e.g. `disabled because ArduPilot terrain-follow requires its own matching terrain database; the supplied DEM is coupled to JSBSim physics in v0.6.0` | `text/1` | Terrain Enable is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `autopilot_runtime.parameter_provenance.TERRAIN_FOLLOW` | string, e.g. `disabled until a validated terrain data source is explicitly provided` | `text/1` | Terrain Follow is a terrain/obstacle geometry or safety quantity; use it for collision and clearance checks. |
| `simulation_assumptions.jsbsim_model_fidelity` | string, e.g. `source_informed_simplified_forward_flight_model` | `text/1` | Jsbsim Model Fidelity is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.jsbsim_aircraft_model` | string, e.g. `phoenix_v3` | `text/1` | Jsbsim Aircraft Model is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.forward_flight_air_start_only` | `true` or `false` | `text/1` | Forward Flight Air Start Only is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.tailsitter_hover_transition_validated` | `true` or `false` | `text/1` | Tailsitter Hover Transition Validated is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.source_identified_data` | YAML/JSON array, e.g. `["base-link inertia and inertial pose", "motor time constants/max speed/thrust constant/moment constant", "calibrated Gazebo propwash aerodynamic coefficients and CP locations"]` | `text/1` | Source Identified Data is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.engineering_estimates_still_required` | YAML/JSON array, e.g. `["conventional forward-flight stability/control derivatives used by phoenix_v3.xml", "JSBSim coordinate-frame reduction of the full Gazebo geometry", "cruise trim control values"]` | `text/1` | Engineering Estimates Still Required is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.initial_agl_m` | number, e.g. `100.0` | `m` | Initial Agl M is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.home_alt_msl_m_default` | number, e.g. `0.0` | `text/1` | Home Alt Msl M Default is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.home_alt_source` | string, e.g. `runtime terrain start sample` | `text/1` | Home Alt Source is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.confidence` | string, e.g. `source_informed_integration_model_not_flight_validated` | `1` | Confidence is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.validation_boundary` | string, e.g. `Suitable for SITL integration/mission-continuity testing only; not a validated replacement for the official Gazebo/Simulink Phoenix dynamics.` | `text/1` | Validation Boundary is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.analytic_release_seed.airspeed_m_s` | number, e.g. `13.5` | `m/s` | Airspeed M S is an air-relative speed quantity; use it for aerodynamic and navigation calculations. |
| `simulation_assumptions.analytic_release_seed.alpha_deg` | number, e.g. `8.8` | `deg` | Alpha Deg is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.analytic_release_seed.elevator_norm` | number, e.g. `-0.15` | `text/1` | Elevator Norm is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.analytic_release_seed.collective_throttle_norm` | number, e.g. `0.3` | `text/1` | Collective Throttle Norm is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.analytic_release_seed.fidelity` | string, e.g. `engineering_equilibrium_seed_using_source_inertia_motor_law_and_estimated_forward_flight_derivatives` | `text/1` | Fidelity is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `simulation_assumptions.analytic_release_seed.validation` | string, e.g. `not_measured_trim; Docker JSBSim runtime readiness/watchdog remains authoritative` | `text/1` | Validation is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `provenance.official_repository` | string, e.g. `https://github.com/utiasSTARS/PhoenixDrone` | `text/1` | Official Repository is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `provenance.official_sitl_repository` | string, e.g. `https://github.com/utiasSTARS/PhoenixDrone-sitl_gazebo` | `text/1` | Official Sitl Repository is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `provenance.official_sitl_commit` | string, e.g. `ed3b70cbd7612746db90d3d091c1ba3767f4f151` | `text/1` | Official Sitl Commit is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `provenance.official_sdf_path` | string, e.g. `models/phoenixdrone/phoenixdrone.sdf` | `text/1` | Official Sdf Path is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `provenance.paper_doi` | string, e.g. `10.1109/ICRA.2019.8794433` | `text/1` | Paper Doi is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `provenance.paper_arxiv` | string, e.g. `1810.03196` | `text/1` | Paper Arxiv is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `provenance.policy` | string, e.g. `Values copied from the official SDF are marked source_identified; conventional forward-flight derivatives not present there remain explicit engineering estimates for SITL only.` | `1` | Policy is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `inertia.frame` | string, e.g. `official Gazebo base_link inertial frame; axis conversion to JSBSim simplified model retains diagonal moments only` | `text/1` | Frame is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `inertia.Ixx_kg_m2` | number, e.g. `0.0147563` | `m2` | Ixx Kg M2 is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `inertia.Iyy_kg_m2` | number, e.g. `0.00638929` | `m2` | Iyy Kg M2 is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `inertia.Izz_kg_m2` | number, e.g. `0.0177` | `m2` | Izz Kg M2 is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `inertia.Ixy_kg_m2` | number, e.g. `0.0` | `m2` | Ixy Kg M2 is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `inertia.Ixz_kg_m2` | number, e.g. `0.0` | `m2` | Ixz Kg M2 is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `inertia.Iyz_kg_m2` | number, e.g. `0.0` | `m2` | Iyz Kg M2 is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `inertia.inertial_pose_xyz_m` | YAML/JSON array, e.g. `[0.0, 0.0, 0.157]` | `m` | Inertial Pose Xyz M is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `inertia.provenance` | string, e.g. `source_identified_official_phoenix_sdf` | `text/1` | Provenance is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `jsbsim_ground_contact_v071.required_by` | string, e.g. `JSBSim_1.3.1_FGFDMExec_LoadModel` | `text/1` | Required By is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `jsbsim_ground_contact_v071.contact_name` | string, e.g. `BELLY_GUARD` | `text/1` | Contact Name is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `jsbsim_ground_contact_v071.contact_type` | string, e.g. `STRUCTURE` | `text/1` | Contact Type is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `jsbsim_ground_contact_v071.purpose` | string, e.g. `air_start_collision_and_ground_reaction_guard_only` | `text/1` | Purpose is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `jsbsim_ground_contact_v071.landing_gear_model_claimed` | `true` or `false` | `text/1` | Landing Gear Model Claimed is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `jsbsim_ground_contact_v071.location_m` | YAML/JSON array, e.g. `[0.0, 0.0, 0.08]` | `m` | Location M is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `jsbsim_ground_contact_v071.static_friction` | number, e.g. `0.8` | `text/1` | Static Friction is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `jsbsim_ground_contact_v071.dynamic_friction` | number, e.g. `0.5` | `text/1` | Dynamic Friction is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `jsbsim_ground_contact_v071.spring_coeff_lbs_per_ft` | number, e.g. `30.0` | `text/1` | Spring Coeff Lbs Per Ft is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `jsbsim_ground_contact_v071.damping_coeff_lbs_per_ft_per_s` | number, e.g. `8.0` | `text/1` | Damping Coeff Lbs Per Ft Per S is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |
| `jsbsim_ground_contact_v071.provenance` | string, e.g. `integration_estimate_not_measured_phoenix_geometry` | `text/1` | Provenance is the semantic configuration value named by the formalism; use it only for the operation that declares this variable. |

### 14.1 MESA_NAV TEP files

- Root: `resources/tddt_layer2/MESA_NAV/tep/`.
- `tep.csv` contains epistemic operating cells; `manifest.json` records build policy/ranges, `heldout_validation.json` records verification, `quality_report.json` summarizes TEP quality, and `VERSION` stores the active TEP version.

### 14.2 WingMPET TEP files

- Root: `resources/tddt_layer2/WingMPET/tep/`.
- `tep.csv` contains epistemic operating cells; `manifest.json` records build policy/ranges, `heldout_validation.json` records verification, `quality_report.json` summarizes TEP quality, and `VERSION` stores the active TEP version.

### 14.3 `tep.csv` columns

| Column | Format | Definition and use |
|---|---|---|
| `twin_id` | string | Twin identifier; use it to prevent cross-twin TEP mixing. |
| `cell_id` | string | Unique epistemic operating-cell identifier; use it for lookup/provenance. |
| `operation_code` | integer | Operation associated with the cell; use it to restrict matching to the same formula operation. |
| `bounds_json` | JSON object | Per-input lower/upper support bounds; use them for local support and novelty evaluation. |
| `center_json` | JSON object | Nominal semantic input values at the cell center; use them as the TEP operating point. |
| `scale_json` | JSON object | Per-input normalization scales; use them when computing normalized TEP distance. |
| `mean_json` | JSON object | Mean output vector from the local ensemble; use it as simulation-prior output statistics. |
| `uncertainty_json` | JSON object | Per-output standard deviations; use them as simulation-prior uncertainty, not field covariance. |
| `variance_json` | JSON object | Per-output diagonal variances; use them when a variance representation is required. |
| `quality_components_json` | JSON object | Component quality scores from convergence/completeness/physical/numerical/support/repeatability/metamorphic checks. |
| `quality_prior` | number [0,1] | Aggregate simulation-prior quality; use it before runtime novelty/freshness modifiers. |
| `validity_prior` | number [0,1] | Simulation-prior validity score; use it before runtime envelope/novelty modifiers. |
| `reliability_prior` | number [0,1] | Beta-regularized verification reliability prior; do not call it operational reliability without field evidence. |
| `evidence_count` | integer | Number of local perturbation trials supporting the cell; use it to judge evidence amount. |
| `generation_method` | string | Method used to build the cell; use it for reproducibility. |
| `source` | string | Evidence source/maturity label; use it to distinguish simulation verification from field evidence. |
| `provenance` | string/object text | Traceability label tying the cell to formalism, FMI, and configuration; use it for governance. |

## 15. TEP rebuilding and versioning

Rebuild the simulation-prior TEP offline:
```bash
PYTHONPATH=python python3 python/build_tddt_layer2_tep.py
```

Versioned field-evidence workflow:
```python
from twins_fmi import TEPVersionManager
mgr = TEPVersionManager("runtime_tep_store", "MESA_NAV")
mgr.bootstrap("resources/tddt_layer2/MESA_NAV")
candidate = mgr.create_posterior(field_evidence=[{"evidence_type":"field_evidence", "operation_code":7}], source="flight_log_001")
mgr.rollback("<previous-version-name>")
```

Only validated `field_evidence` may create a persistent posterior; simulation/CRP/SARG priors may condition runtime priors but must not be mislabeled as field evidence.

## 16. Signal schema files

`resources/MESA_NAV_signal_schema.json` and `resources/WingMPET_signal_schema.json` expose every FMI signal as an eight-field record: `value`, `unit`, `frame`, `timestamp`, `source`, `quality`, `uncertainty`, and `validity`. Semantic operation aliases use names such as `op07__in__air_density` and `op07__out__pitot_nis`; generic `input_###`/`output_###` buses are context-dependent and should not be preferred by application code.

## 17. FMI variable naming and low-level bus rules

- `operation_code` selects an active operation when using the low-level bus interface.
- `input_001...` and `output_001...` are ABI buses whose physical meaning changes with `operation_code`; use semantic `opNN__in__...` / `opNN__out__...` aliases or `FormulaFMU` whenever possible.
- All semantic aliases in the active catalogs are present in `modelDescription.xml` and carry FMI units; frame/provenance metadata is carried by the signal schema.
- Removed/reserved operation codes preserve internal ABI spacing but must not be called as active formulas.

## 18. External scheduling example

`python/run_fast_slow_external.py` demonstrates that multi-rate orchestration is external: the caller chooses when to step each independent FMU, aggregates outputs, and passes selected data onward; neither FMU contains a hidden fast/slow scheduler.

## 19. Tests

```bash
python3 tests/test_fmus.py
python3 tests/test_library_interface.py
python3 tests/test_signal_schema.py
python3 tests/test_tddt_layer2_alignment.py
python3 tests/test_tddt_layer2_v2_completeness.py
python3 tests/test_vtol_phoenix_v3.py
```

Each test returns a process exit status; console/text artifacts under `tests/` are reference outputs from the package build and validation run.

## 20. Practical input rules

- Supply semantic operation inputs in the exact units and frames listed in Sections 10 and 11; no automatic unit/frame conversion is performed by `FormulaFMU`.
- Prefer explicit inputs for measured/runtime values and reserve `use_config=True` for aircraft constants/configuration values that have an exact YAML mapping.
- Use `require_all_inputs=True` for production integration to catch missing values early.
- Treat `null`, `unknown`, low-confidence, simulation-prior, or unquantified metadata literally; do not replace it with zero certainty or field truth.
- Reset only the target FMU when a clean independent evaluation is required; resetting one twin does not reset the other twin.
- Keep NED/ENU/BODY/FRD semantics explicit when transferring values between twins or into a future Layer-3 coordinator.

## 21. Output interpretation rules

- Raw operation outputs are mathematical/model results; the accompanying Layer-2 packet adds epistemic qualification and provenance.
- `quality.score` describes numerical/evidence quality, not probability of truth.
- `validity.score` describes support/envelope validity, not accuracy.
- `reliability.prior` from `TEP_sim` is verification reliability and must not be called operational reliability.
- `tep_novelty=true` means the runtime point is outside or distant from available TEP support and causes conservative U/Q/V/R modifiers.

## 22. Minimal end-to-end examples

### MESA-NAV pitot consistency
```python
from twins_fmi import DomainTwin
with DomainTwin("fmus/MESA_NAV.fmu", config="config/phoenix_drone_v3.yaml") as twin:
    p = twin.evaluate_packet(7, inputs={"air_density":1.1,"pitot_pressure":92.95,"predicted_airspeed":13.0,"airspeed_variance":1.0}, context_id="CRP_001", stage_id="cruise")
    print(p.to_dict())
```

### WingMPET atmosphere
```python
from twins_fmi import DomainTwin
with DomainTwin("fmus/WingMPET.fmu", config="config/phoenix_drone_v3.yaml") as twin:
    p = twin.evaluate_packet(5, inputs={"altitude":1000.0,"external_temperature":288.15,"external_pressure":90000.0,"external_density":1.1,"relative_humidity":0.45,"airspeed":13.0}, context_id="CRP_001", stage_id="cruise")
    print(p.to_dict())
```

### All-formula dictionary reports
```bash
PYTHONPATH=python python3 test-senarios/mesa_nav_all_formulas_scenario.py --output /tmp/mesa.json
PYTHONPATH=python python3 test-senarios/wingmpet_all_formulas_scenario.py --output /tmp/wing.json
```

The resulting JSON files contain effective inputs, raw formula outputs, Layer-2 packets, per-operation finite status, and a summary suitable for future scenario inspection.
