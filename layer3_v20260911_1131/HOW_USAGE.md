# HOW_USAGE — TDDT Dynamic N-Twin Layer 3

**Package:** `layer3_v20260911_1131`  
**Language:** Python 3.10+  
**Package version:** `2026.9.7.0608`  
**Primary CLI:** `tddt-layer3` or `python -m layer3.cli`

## 1. Scope and architectural boundary

This document is the complete user-facing invocation and data-contract reference for the Python Layer 3 package implementing TDDT Layer 3.1, Layer 3.2, and Layer 3.3.

Layer 3 aligns Twin packets into the shared trans-domain state, computes epistemic weights/topology/couplings, evaluates the Center of Consistency, aggregates Fast records into Meso/Slow evidence, consumes CRP/SARG knowledge, and produces supervisory guidance without issuing actuator commands.

> **Important A* limitation:** `RasterAStarPlanner`, `examples/run_layer3_scenario.py`, and `./run_scenario_report.sh` exist only to test Layer 3, exercise the three Twins and Fast/Meso/Slow loops, and generate graphical reports; the A* planner is **not** a normative component of the seven-layer Trans-Domain Digital Twin architecture and must not be interpreted as Layer 3 mission-planning/control logic.

The A* scenario is therefore a verification harness around Layer 3, not an operational Layer-4/Layer-5 planner, autopilot, actuator controller, or 6-DOF flight-safety certificate.

---

## 2. External dependencies

Layer 3 intentionally does not vendor the external domain packages.

| Dependency | Canonical package | Purpose |
|---|---|---|
| Twins Layer 2 | `layer2_common` | Provides `MESA_NAV.fmu`, `WingMPET.fmu`, FMI Python bindings, Twin contracts, and TEP resources. |
| Climate Twin | `climate_twin_v20260911_0922` | Provides `MicroMetTwin`, MicroMet estimation code, Climate Layer-2 packet contracts, and 3DW outputs. |
| TDOC | `TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0914` | Normalizes units, frames, semantics, time references, attitude conventions, air-data quantities, and covariance. |
| SARG | `SARG_v20260821_0945` | Provides the generated SARG dataset indexed by regime, phase/stage, and CRP. |
| Boulder map/CRP | `boulder_multilayer_map_builder_v20260814_1215` | Provides raster/terrain/obstacle data, `region_v1.geojson`, and the CRP dataset. |

### 2.1 Environment variables

Load deployment paths into the current shell with:

```bash
source configs/environment.sh
```

| Variable | Definition and use |
|---|---|
| `TDDT_TWINS_ROOT` | Absolute root of `layer2_common`; used to locate FMUs, Python bindings, config, and TEP resources. |
| `TDDT_CLIMATE_ROOT` | Absolute root of `climate_twin_v20260911_0922`; used to locate MicroMet code, FMU/resources, and climate datasets. |
| `TDDT_TDOC_ROOT` | Absolute root of the TDOC package; used by the strict unit/frame/semantic normalization gateway. |
| `TDDT_BOULDER_ROOT` | Absolute root of the Boulder map-builder package; used to locate region, raster, and CRP products. |
| `TDDT_SARG_PACKAGE_ROOT` | Absolute root of the SARG package; used to locate SARG metadata, docs, and generated products. |
| `TDDT_MAP_ROOT` | Derived Boulder `outputs/region_v1_map` directory; used by runtime map/terrain sampling. |
| `TDDT_CRP_ROOT` | Derived Boulder `outputs/region_v1_map/CRP` directory; used by `CRPRepository`. |
| `TDDT_SARG_ROOT` | Derived `generated/SARG` directory; used by `SARGRepository`. |
| `PYTHONPATH` | Must include `<layer3-root>/src` when the package is not installed; used for importing `layer3`. |
| `L3_SCENARIO_STEPS` | Optional shell override for the A* report harness Fast-tick limit; used only by `run_scenario_report.sh`. |
| `L3_SCENARIO_TERRAIN_GRID_N` | Optional shell override for the 3D terrain downsampling grid; used only by `run_scenario_report.sh`. |
| `L3_SCENARIO_OUTPUT` | Optional shell override for the A* report output directory; used only by `run_scenario_report.sh`. |

`configs/environment.sh` must be sourced with `source` or `.`, because executing it as a child process does not persist exported variables.

---

## 3. Installation

### 3.1 Editable installation

```bash
python -m pip install -e .
```

### 3.2 Direct source execution

```bash
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
```

### 3.3 Python dependencies

| Package | Minimum version | Use |
|---|---:|---|
| `numpy` | `1.24` | Numerical linear algebra, covariance, consistency, aggregation, and A* calculations. |
| `PyYAML` | `6.0` | Loads `configuration_boulder.yaml`. |
| `rasterio` | `1.3` | Reads Boulder raster terrain/obstacle products and report surfaces. |
| `pyproj` | `3.5` | Converts CRS/geographic coordinates where required by map/report utilities. |
| `pandas` | `2.0` | Supports tabular external/data workflows. |
| `shapely` | `2.0` | Supports geospatial geometry operations used by the scenario/reporting stack. |
| `plotly` | `6.0` | Generates standalone 2D/3D HTML scenario reports. |

---

## 4. Quick start

### 4.1 Validate the installation and external packages

```bash
python -m layer3.cli preflight --config configs/configuration_boulder.yaml
```

### 4.2 Execute one real three-Twin Layer-3 request

```bash
python -m layer3.cli run-request \
  --config configs/configuration_boulder.yaml \
  --request examples/runtime_request.json \
  --output runtime/run_request_result.json
```

### 4.3 Execute multiple Fast ticks

```bash
python -m layer3.cli demo \
  --config configs/configuration_boulder.yaml \
  --request examples/runtime_request.json \
  --steps 6 \
  --output runtime/demo_result.json
```

### 4.4 Convenience demo wrapper

```bash
./run_demo.sh
```

### 4.5 Test/report-only A* scenario

```bash
./run_scenario_report.sh
```

> `run_scenario_report.sh` is a Layer-3 verification/reporting utility only; its A* route planner is not part of the normative seven-layer TDDT architecture.

---

# Part I — CLI reference

## 5. `tddt-layer3 run-request`

```text
tddt-layer3 run-request [--config PATH] [--request PATH] [--output PATH]
```

| Switch | Type | Default | Definition and use |
|---|---|---|---|
| `--config` | path | `configs/configuration_boulder.yaml` | Layer-3 YAML configuration loaded before constructing the runtime. |
| `--request` | path | `examples/runtime_request.json` | JSON `RuntimeRequest` executed once against the real Twins/Climate runtime. |
| `--output` | path | `runtime/run_request_result.json` | Destination JSON containing one serialized `StepResult`. |

Standard output contains `ok`, output path, policy version, mismatch, and consistency margin.

## 6. `tddt-layer3 preflight`

```text
tddt-layer3 preflight [--config PATH]
```

| Switch | Type | Default | Definition and use |
|---|---|---|---|
| `--config` | path | `configs/configuration_boulder.yaml` | Configuration used to resolve and validate all external dependencies and datasets. |

The command exits with code `0` when Python runtime, package roots, API contracts, and datasets are valid and with code `2` otherwise.

## 7. `tddt-layer3 demo`

```text
tddt-layer3 demo [--config PATH] [--request PATH] [--steps N] [--output PATH]
```

| Switch | Type | Default | Definition and use |
|---|---|---|---|
| `--config` | path | `configs/configuration_boulder.yaml` | Layer-3 YAML configuration used for the repeated Fast-tick run. |
| `--request` | path | `examples/runtime_request.json` | Base request copied for each Fast tick. |
| `--steps` | integer | `6` | Number of Fast ticks executed, with `reference_time_s` incremented by `fast_dt_s`. |
| `--output` | path | `runtime/demo_result.json` | JSON file containing all serialized step results and Meso/Slow event counts. |

## 8. `examples/run_layer3_scenario.py` — test/report only

```text
python examples/run_layer3_scenario.py [--config PATH] [--request PATH] [--steps N] [--output-dir DIR] [--terrain-grid-n N]
```

| Switch | Type | Default | Definition and use |
|---|---|---|---|
| `--config` | path | `configs/configuration_boulder.yaml` | Configuration used by the test/report harness and the real Layer-3 runtime. |
| `--request` | path | `examples/runtime_request.json` | Base strict-TDOC request used to initialize the scenario harness. |
| `--steps` | integer | `36` | Maximum Fast ticks; the harness may stop earlier after arrival and a Slow boundary. |
| `--output-dir` | path | `reports/scenario` | Directory receiving result JSON, summary JSON, CSV, and Plotly reports. |
| `--terrain-grid-n` | integer | `90` | Downsampled raster-grid dimension used only to draw the standalone 3D terrain surface. |

> **Architecture rule:** this script's A* planner exists only to exercise Layer 3 and generate evidence; it must not be used as a normative Layer-3 planner in the seven-layer TDDT architecture.

---

# Part II — Configuration reference

## 9. Configuration loading

```python
from layer3 import Layer3Config

cfg = Layer3Config.from_yaml("configs/configuration_boulder.yaml")
```

`Layer3Config.default(package_root)` creates code defaults, while `Layer3Config.from_yaml(path)` merges YAML overrides into those defaults.

## 10. `time` configuration

| Variable | Type | Canonical value | Unit | Definition and use |
|---|---|---:|---|---|
| `fast_dt_s` | float | `1.0` | s | Nominal Fast-loop interval used by the Layer-3.3 scheduler and aggregation timestamps. |
| `meso_fast_steps` | int | `3` | Fast ticks | Number of Fast records aggregated before one Meso boundary is emitted. |
| `slow_meso_windows` | int | `2` | Meso windows | Number of Meso events aggregated before one Slow boundary is emitted. |
| `mission_epoch_utc` | ISO-8601 string | `2026-08-24T11:00:00+00:00` | UTC | Common mission epoch used by TDOC mission-elapsed/common-time conversion. |
| `freshness_lambda_per_s.MESA_NAV` | float | `0.02` | 1/s | Exponential freshness-decay coefficient for MESA-NAV packets. |
| `freshness_lambda_per_s.WingMPET` | float | `0.02` | 1/s | Exponential freshness-decay coefficient for WingMPET packets. |
| `freshness_lambda_per_s.MicroMetTwin` | float | `0.0005555555555555556` | 1/s | Exponential freshness-decay coefficient for Climate packets. |

Derived canonical loop periods are `meso_dt_s = fast_dt_s × meso_fast_steps = 3 s` and `slow_dt_s = meso_dt_s × slow_meso_windows = 6 s`.

## 11. `alignment` configuration

| Variable | Type | Default/canonical | Definition and use |
|---|---|---|---|
| `min_quality` | map | `{default: 0.20}` | Minimum packet quality gate; per-Twin keys may override `default`. |
| `min_validity` | map | `{default: 0.20}` | Minimum packet validity gate; per-Twin keys may override `default`. |
| `min_freshness` | map | `{default: 0.05}` | Minimum freshness gate below which the aligned representation is rejected. |
| `uncertainty_epsilon` | float | `1e-9` | Numerical floor preventing zero uncertainty in alignment/weight calculations. |
| `strict_semantics` | bool | `true` | Requires explicit compatible semantics or authorized semantic mapping at external boundaries. |
| `strict_units` | bool | `true` | Requires declared units and normalizes them through TDOC before use. |
| `strict_frames` | bool | `true` | Requires declared frames and explicit frame conversion/resolution before use. |
| `preserve_unmapped_signals` | bool | `true` | Retains unmapped raw signals in the aligned representation for diagnostics/provenance. |

## 12. `network` configuration

| Variable | Type | Default/canonical | Definition and use |
|---|---|---|---|
| `uncertainty_epsilon` | float | `1e-6` | Numerical floor used by network uncertainty/weight calculations. |
| `consistency_regularizer` | float | `1e-6` | Regularization applied to Center-of-Consistency numerical solves. |
| `crp_quality_penalty` | float | `1.0` | Penalty applied to CRP matching when context quality is reduced. |
| `crp_regularizer` | float | `1e-6` | Numerical regularizer used by CRP covariance/Mahalanobis calculations. |
| `crp_acceptance_probability` | float | `0.999` | Statistical acceptance probability used to distinguish a valid CRP match from OOD context. |
| `crp_min_features` | int | `6` | Minimum number of usable CRP features required for a statistically assessed match. |
| `crp_min_quality` | float | `0.0` | Minimum CRP context quality accepted by the repository. |
| `crp_require_spatial_prior_agreement` | bool | `false` | Requires the statistical CRP match to agree with the spatial-prior cluster when enabled. |
| `topology_persistence_threshold` | float | `0.5` | Persistence threshold used when proposing topology changes at Meso scale. |
| `coupling_min` | float | `0.0` | Global minimum scalar coupling bound used when an edge-specific bound is absent. |
| `coupling_max` | float | `1.0` | Global maximum scalar coupling bound used when an edge-specific bound is absent. |
| `default_weight_min` | float | `0.01` | Default lower epistemic-weight bound for a Twin without an explicit policy bound. |
| `default_weight_max` | float | `0.95` | Default upper epistemic-weight bound for a Twin without an explicit policy bound. |
| `stability_decay` | float | `0.65` | Decay factor used by the topology-based diagnostic stability fallback. |
| `cycle_lci_threshold` | float | `0.5` | Hidden-loop LCI threshold used for routing excessive cyclic influence to Layer 7. |
| `top_b_per_node` | int | `3` | Maximum number of removable dynamic incoming/outgoing relations retained per Top-B sparsification policy. |
| `chatter_max_changes_per_window` | int | `2` | Maximum structural topology changes accepted in one safe-commit window. |
| `health_min` | float | `0.35` | Minimum aggregate health score before degraded/hold-last-safe behavior is considered. |
| `hidden_loop_max_cycle_length` | int | `8` | Maximum graph-cycle length examined by the generic hidden-loop monitor. |
| `coc_observations` | map | configured | Registry-driven projection specifications mapping Twin canonical states into the shared CoC dimensions. |
| `coc_constraints` | list | configured | Registry of hard/soft consistency constraints evaluated across shared dimensions. |
| `edges` | list | configured | Directed dynamic/mandatory cross-Twin coupling specifications used by topology and coupling managers. |

### 12.1 `EdgeSpec` variables

| Variable | Type | Definition and use |
|---|---|---|
| `source` | string | Source Twin identifier used to construct the directed edge key. |
| `target` | string | Destination Twin identifier receiving the coupling effect. |
| `coupling_types` | list[string] | Enabled typed coupling classes selected from `Data`, `Model`, `State`, `Error`, `Objective`, and `Control`. |
| `base_strength` | float | Nominal edge strength before weights, topology state, policy bounds, and transient guidance are applied. |
| `tolerance` | float | Edge residual tolerance used when normalizing cross-domain mismatch. |
| `mandatory` | bool | Marks a structural edge that cannot be removed by normal dynamic Top-B sparsification. |
| `active` | bool | Administrative switch enabling or disabling the edge before dynamic topology evaluation. |
| `delay_ticks` | int | Number of source-history Fast ticks required before the coupling effect becomes delay-ready. |
| `on_threshold` | float | Relevance threshold above which an inactive dynamic edge may switch on. |
| `off_threshold` | float | Relevance threshold below which an active dynamic edge may switch off. |
| `dwell_windows` | int | Minimum persistence windows used by hysteresis/dwell behavior before a topology transition. |
| `risk_weight` | float | Optional risk term applied to edge relevance/coupling evaluation. |
| `criticality` | float | Edge importance used by topology/relevance ranking. |
| `coupling_type_scales` | map | Per-type multiplicative scale applied independently to typed `K_ij` values. |
| `coupling_type_bounds` | map | Optional per-type `[min,max]` bounds overriding general coupling bounds. |
| `phi` | map | Maps each coupling type to its named cross-domain transformation/operator provenance. |
| `execution_threshold` | float | Minimum required typed coupling level before a destination operation is allowed to execute. |
| `key` | derived string | Canonical edge identifier formatted as `source->target`. |

### 12.2 Default five-edge profile

| Edge | Type(s) | Mandatory | Main role |
|---|---|---:|---|
| `MicroMetTwin->WingMPET` | `Data, Model` | no | Supplies normalized atmospheric/wind evidence to flight-mechanics operations. |
| `MicroMetTwin->MESA_NAV` | `Data, Model` | no | Supplies gated environmental anchor candidates to navigation estimation. |
| `MESA_NAV->WingMPET` | `State` | yes | Supplies navigation state required by the configured flight model. |
| `WingMPET->MESA_NAV` | `Model, Error` | no | Supplies flight feasibility/model-error evidence without overwriting navigation state. |
| `MESA_NAV->MicroMetTwin` | `Data` | no | Supplies position/time/altitude to the actual Climate query when a geodetic origin exists. |

## 13. Center-of-Consistency observation specification

| Variable | Type | Definition and use |
|---|---|---|
| `key` | string | Canonical state key read from the Twin representation for one CoC observation. |
| `dimensions` | list[string] | Shared-dimension names implementing a selection projection `P_i`. |
| `shared_dimensions` | list[string] | Optional explicit shared state basis used when a full projection matrix is supplied. |
| `P` | matrix | Optional explicit observation projection matrix mapping source values into shared dimensions. |
| `projection` | matrix | Alias for an explicit observation projection matrix. |
| `covariance` | matrix | Optional observation covariance used by weighted CoC estimation. |

## 14. Center-of-Consistency constraint specification

| Variable | Type | Definition and use |
|---|---|---|
| `name` | string | Unique constraint identifier used in CoC residual/provenance reports. |
| `type` | string | Constraint implementation type such as `builtin`, linear, or a programmatically registered nonlinear residual. |
| `lambda` | float | Constraint weight applied to a soft constraint or recorded for a hard constraint. |
| `hard` | bool | Selects exact constrained solving when true and penalty treatment when false. |
| `edges` | list[string] | Active network edges whose evidence is required to assess the constraint. |
| `coefficients` | map | Linear coefficients keyed by shared dimension when using a linear constraint. |
| `rhs` | float | Right-hand-side value used by a linear constraint. |

## 15. `planner` configuration — test/report harness only

> Every variable in this section belongs to the A* verification/report harness and is **not** a normative Layer-3 or seven-layer TDDT control parameter.

| Variable | Type | Canonical value | Unit | Definition and use |
|---|---|---:|---|---|
| `enabled` | bool | `true` | Enables the A* scenario harness; it does not enable a normative Layer-3 planner. |
| `planner_name` | string | `A*_DEM_Wind_Wing_MESA` | Human-readable identifier stored in scenario provenance and reports. |
| `min_terrain_clearance_m` | float | `90.0` | Minimum test-harness altitude above sampled terrain used when building/assessing A* waypoints. |
| `min_obstacle_clearance_m` | float | `20.0` | Minimum obstacle clearance used by the scenario objective and planner safety checks. |
| `base_obstacle_buffer_m` | float | `15.0` | Base A* obstacle buffer before uncertainty expansion. |
| `uncertainty_buffer_gain_m` | float | `40.0` | Additional obstacle-buffer gain multiplied by normalized MESA uncertainty. |
| `wind_headwind_weight` | float | `0.8` | A* cost coefficient penalizing headwind along a candidate raster step. |
| `wind_crosswind_weight` | float | `0.25` | A* cost coefficient penalizing crosswind on a candidate raster step. |
| `slope_weight` | float | `0.015` | A* cost coefficient applied to local terrain slope. |
| `elevation_gain_weight` | float | `0.02` | A* cost coefficient applied to positive terrain-elevation gain. |
| `risk_weight` | float | `1.25` | A* cost multiplier coupling Layer-3 risk to obstacle-proximity penalty. |
| `lookahead_m` | float | `120.0` | Distance used by the scenario harness to choose the next A* waypoint. |
| `cruise_airspeed_m_s` | float | `13.0` | Nominal test-harness airspeed supplied to WingMPET during scenario accounting. |
| `arrival_tolerance_m` | float | `25.0` | Goal-distance threshold used by the scenario harness to declare arrival. |
| `max_cross_track_m` | float | `45.0` | Fast-objective maximum cross-track error. |
| `max_bank_deg` | float | code default `35.0` | Maximum bank assumption available to scenario/flight-feasibility accounting. |
| `max_flightpath_deg` | float | code default `8.0` | Maximum flight-path-angle assumption available to scenario/flight-feasibility accounting. |
| `replan_cross_track_m` | float | `35.0` | Cross-track threshold that requests an A* replan in the scenario harness. |
| `replan_on_meso` | bool | `true` | Requests an A* replan at each Meso boundary in the scenario harness. |
| `max_steps` | int | `36` | Default maximum scenario Fast ticks when the CLI `--steps` switch is omitted. |
| `natural_obstacle_block_class` | int | `7` | Raster class treated as an impassable natural obstacle by the A* harness. |
| `energy_budget_j` | float | `12000.0` | Slow-objective energy budget used only for scenario mission accounting. |
| `time_budget_s` | float | YAML `320.0` | Slow-objective mission-time budget used by the canonical scenario configuration. |

`PlannerConfig` code default for `time_budget_s` is `260.0 s`, but `configuration_boulder.yaml` explicitly overrides it to `320.0 s` in the canonical packaged run.

## 16. Objective specification

| Variable | Type | Definition and use |
|---|---|---|
| `id` | string | Stable objective identifier used in reports and baseline lookup. |
| `metric` | string | Observation key read by `ObjectiveRegistry.evaluate`. |
| `relation` | string | Target relation selected from `le`, `ge`, `eq`, or `bool`. |
| `target` | float | Required threshold/reference value for the objective. |
| `unit` | string | Unit attached to target, actual, and error values in reports. |
| `weight` | float | Weight used when computing aggregate horizon achievement percentage. |
| `achievement_mode` | string | Optional achievement rule such as `progress_to_target` instead of simple threshold scaling. |
| `tolerance` | float | Optional equality tolerance used only by `relation: eq`. |
| `required` | bool | Marks whether missing/failing objective evidence makes `all_required_satisfied` false. |

### 16.1 Canonical Fast objectives

| ID | Metric | Target | Unit | Meaning |
|---|---|---:|---|---|
| `distance_to_goal` | `distance_to_goal_m` | `<=25` | m | Measures progress/arrival relative to the scenario destination. |
| `cross_track` | `cross_track_error_m` | `<=45` | m | Measures deviation from the active A* test path. |
| `terrain_clearance` | `terrain_clearance_m` | `>=90` | m | Measures instantaneous terrain separation in the scenario harness. |
| `obstacle_clearance` | `obstacle_clearance_m` | `>=20` | m | Measures instantaneous separation from raster obstacles. |
| `wing_feasibility` | `wing_feasible` | boolean true | 1 | Requires the test-harness Wing feasibility flag to be true. |
| `risk` | `risk` | `<=0.8` | 1 | Requires the active Layer-3 risk signal to remain below threshold. |

### 16.2 Canonical Meso objectives

| ID | Metric | Target | Unit | Meaning |
|---|---|---:|---|---|
| `mean_cross_track` | `mean_cross_track_error_m` | `<=45` | m | Measures mean path deviation across one Meso Fast-record window. |
| `minimum_clearance` | `min_terrain_clearance_m` | `>=90` | m | Requires the minimum terrain clearance in the Meso window to remain acceptable. |
| `feasible_fraction` | `feasible_fraction` | `>=1.0` | 1 | Requires all Fast samples in the Meso window to be feasible in the scenario harness. |
| `mean_risk` | `mean_risk` | `<=0.8` | 1 | Requires average Layer-3 risk over the Meso window to remain bounded. |
| `mean_fast_attainment` | `mean_fast_achievement_pct` | `>=90` | % | Requires average Fast-objective achievement across the Meso window to remain high. |

### 16.3 Canonical Slow objectives

| ID | Metric | Target | Unit | Meaning |
|---|---|---:|---|---|
| `arrival` | `distance_to_goal_m` | `<=25` | m | Requires final/periodic mission distance to satisfy the arrival criterion. |
| `safety_fraction` | `safety_fraction` | `>=0.99` | 1 | Requires at least 99% of accumulated Fast samples to satisfy the scenario feasibility gate. |
| `energy_budget` | `cumulative_energy_j` | `<=12000` | J | Requires accumulated Wing mission-accounting energy to remain within budget. |
| `time_budget` | `mission_time_s` | `<=320` | s | Requires accumulated scenario mission time to remain within the YAML-configured budget. |
| `mean_fast_attainment` | `mean_fast_achievement_pct` | `>=90` | % | Requires mean Fast-objective attainment across the Slow evidence period to remain high. |

## 17. `paths` configuration

| Variable | Definition and use |
|---|---|
| `twins_root` | Root of the Twins Layer-2 package used for FMUs, contracts, config, and Python bindings. |
| `climate_root` | Root of the Climate Twin package used for MicroMet estimation and Layer-2 climate packets. |
| `tdoc_root` | Root of the TDOC package loaded by `TDOCAdapter`. |
| `sarg_package_root` | Root of the complete SARG package used for metadata/API validation. |
| `sarg_root` | Root of the generated SARG dataset used for runtime reference selection. |
| `boulder_root` | Root of the Boulder map-builder package used for region/raster discovery. |
| `map_root` | Runtime Boulder `region_v1_map` directory used for raster and map sampling. |
| `crp_root` | CRP dataset directory used by `CRPRepository`. |
| `ss_kstore` | JSONL path storing every Layer-3 Fast record. |
| `setd_kstore` | JSONL path storing Slow events/knowledge. |
| `provenance_log` | JSONL path storing provenance events such as Fast updates, safe commits, and rollbacks. |
| `tdoc_health` | JSON path storing TDOC conversion/failure counters and recent events. |
| `snapshots_dir` | Directory receiving serialized atomic network snapshots by Fast index. |
| `versions_dir` | Directory storing active/safe policy state and version history. |

## 18. `runtime` switches

| Variable | Type | Canonical | Definition and use |
|---|---|---:|---|
| `strict_python_dependency_validation` | bool | `true` | Makes Python package/runtime validation a startup requirement. |
| `persist_every_snapshot` | bool | `true` | Writes every successful Fast network snapshot to `snapshots_dir`. |
| `strict_dependency_validation` | bool | `true` | Makes missing/invalid external dependency paths or API contracts a startup error. |
| `require_contract_normalization` | bool | `true` | Rejects bare external cross-domain values and requires explicit TDOC-compatible envelopes. |
| `require_structural_authorization` | bool | `true` | Requires authorization before Layer-7 structural adaptations can be committed. |
| `hold_last_safe_on_validation_failure` | bool | `true` | Returns the last safe snapshot when health validation fails and a safe snapshot exists. |
| `failure_containment` | bool | `true` | Removes/isolates unhealthy Twin nodes from active network planning when possible. |
| `use_boulder_runtime_sampling` | bool | `true` | Enables Boulder raster/CRP sampling to enrich runtime context. |
| `enable_runtime_couplings` | bool | `true` | Enables actual cross-Twin destination operations after the G/K/Phi planning phase. |
| `enable_counterfactual_ablation` | bool | `true` | Enables actual/proxy counterfactual records used for emergence and hidden-loop diagnostics. |
| `allow_dynamic_twin_registration` | bool | `true` | Allows an unseen Twin packet to auto-register with a generic/provenance-declared adapter. |
| `twin_registry` | map | optional | Optional deployment registry entries overriding/adding Twin adapters/contracts/requirements. |

## 19. `policy` variables

| Variable | Definition and use |
|---|---|
| `version` | Active Layer-3 policy version recorded in every snapshot and safe-commit history. |
| `weight_bounds` | Per-Twin `[min,max]` epistemic-weight bounds applied after raw weight computation. |
| `coupling_bounds` | Per-edge `[min,max]` bounds applied to coupling values before execution. |
| `consistency_bounds.minimum_margin` | Minimum allowed consistency margin used by supervisory policy/guidance. |
| `consistency_bounds.maximum_mismatch` | Maximum mismatch envelope used by supervisory policy/guidance. |
| `risk_threshold` | Risk threshold used by Slow/Meso supervisory behavior and default policy interpretation. |
| `objective_envelope` | Extensible supervisory objective envelope reserved for deployment-specific long-horizon policy constraints. |

---

# Part III — Strict TDOC external data contract

## 20. Canonical signal envelope

External physical quantities should be sent in the following form:

```json
{
  "value": 1800.0,
  "unit": "m",
  "frame": "ENU",
  "semantic": "state_h",
  "uncertainty": null,
  "timestamp": null,
  "source": "caller",
  "provenance": {"origin": "caller"}
}
```

| Field | Type | Definition and use |
|---|---|---|
| `value` | scalar/vector/object | Physical or semantic value to normalize and deliver to the destination contract. |
| `unit` | string | Source unit consumed by TDOC and converted to the destination unit. |
| `frame` | string | Source coordinate/body/reference frame consumed by TDOC frame adapters. |
| `semantic` | string | Source semantic name/role validated against the destination contract or explicit Phi mapping. |
| `uncertainty` | number/null | Optional standard uncertainty propagated by supported scalar/specialized conversions. |
| `covariance` | matrix | Optional covariance propagated by supported vector/CRS/quaternion transformations. |
| `timestamp` | number/string/null | Optional source timestamp retained for audit/alignment. |
| `source` | string | Human/machine-readable source identifier retained in provenance. |
| `provenance` | object | Explicit origin/mapping metadata required for auditable semantic relabeling. |
| `adapter_kind` | string | Optional specialized TDOC route such as heading, air-data, quaternion, time, CRS, vertical, wind, or pressure-reference. |

Bare external values are rejected when `require_contract_normalization=true`.

## 21. Supported TDOC specialized metadata

### 21.1 Heading

| Field | Definition and use |
|---|---|
| `adapter_kind="heading"` | Selects the TDOC heading-convention route. |
| `heading_convention` | Declares `TRUE_NAV`, `TRUE_ENU`, `MAGNETIC_NAV`, or `GRID_NAV` for source/target interpretation. |
| `magnetic_variation_rad` | Context magnetic variation used for true↔magnetic conversion. |
| `grid_convergence_rad` | Context grid convergence used for true↔grid conversion. |

### 21.2 Air data

| Field | Definition and use |
|---|---|
| `adapter_kind="air_data"` | Selects the TDOC IAS/CAS/EAS/TAS/Mach conversion route. |
| `air_data_type` | Declares source/target air-data type as `IAS`, `CAS`, `EAS`, `TAS`, or `MACH`. |
| `temperature_k` | Context static temperature used by Mach/TAS and compressibility conversions. |
| `static_pressure_pa` | Context static pressure used by CAS/TAS conversions. |
| `density_kg_m3` | Context air density used by EAS/TAS and applicable CAS/TAS conversions. |
| `speed_of_sound_m_s` | Optional explicit speed of sound used instead of deriving it from temperature. |
| `ias_calibration` | Optional calibration information passed to TDOC IAS↔CAS conversion. |

### 21.3 Quaternion

| Field | Definition and use |
|---|---|
| `adapter_kind="quaternion"` | Selects the TDOC quaternion convention/frame route. |
| `quaternion_metadata` | Declares ordering, algebra, rotation direction, active/passive interpretation, body frame, and navigation frame. |

### 21.4 Time

| Field | Definition and use |
|---|---|
| `adapter_kind="time"` | Selects the TDOC UTC/GPS/TAI/mission/FMI time route. |
| `time_reference` | Declares the source/target scale such as `UTC`, `TAI`, `GPS_SECONDS`, `GPS_WEEK_TOW`, `MISSION_ELAPSED`, or `FMI_TIME`. |
| `epoch` | Mission/common epoch used when converting mission/FMI elapsed seconds. |

### 21.5 CRS/geodesy

| Field | Definition and use |
|---|---|
| `adapter_kind="crs"` | Selects generic TDOC CRS transformation with optional covariance propagation. |
| `crs` | Declares source/target CRS identifier accepted by the underlying CRS adapter. |
| `horizontal_datum` | Alternate datum/CRS metadata used by the generic specialized route. |

### 21.6 Vertical reference

| Field | Definition and use |
|---|---|
| `adapter_kind="vertical"` | Selects MSL/AGL, ellipsoidal/orthometric, or NED-Down/altitude conversion. |
| `vertical_reference` | Declares the source/target vertical reference. |
| `terrain_msl_m` | Context terrain elevation required for MSL↔AGL. |
| `geoid_undulation_m` | Context geoid undulation required for ellipsoidal↔orthometric conversion. |
| `origin_altitude_m` | Context origin altitude required for NED-Down↔altitude conversion. |

### 21.7 Meteorological wind

| Field | Definition and use |
|---|---|
| `adapter_kind="wind_from"` | Selects meteorological wind-FROM direction to vector-TO conversion. |
| `value.speed` | Wind speed magnitude converted to `m/s` before vectorization. |
| `value.direction` | Meteorological FROM direction converted to radians before vectorization. |
| `value.vertical` | Optional vertical component converted to `m/s`. |
| `speed_unit` | Unit of `value.speed`. |
| `direction_unit` | Unit of `value.direction`. |
| `vertical_unit` | Unit of `value.vertical`. |

### 21.8 Pressure reference

| Field | Definition and use |
|---|---|
| `adapter_kind="pressure_reference"` | Selects QNH/QFE/QNE reference conversion. |
| `pressure_reference` | Declares the source/target pressure-reference convention. |
| `elevation_m` | Context elevation needed by reference-pressure conversion. |

---

# Part IV — RuntimeRequest input format

## 22. `RuntimeRequest`

```python
from layer3 import RuntimeRequest

req = RuntimeRequest.from_mapping(data)
```

| Variable | Type | Unit/frame | Definition and use |
|---|---|---|---|
| `reference_time_s` | float | s, mission elapsed | Common Layer-3 reference time used by alignment, scheduler, and packet-age calculations. |
| `regime_id` | int/null | 1 | SARG regime key used with stage/phase and CRP ID at Meso boundaries. |
| `stage` | string/int | semantic | Mission stage/phase input resolved by `SARGRepository.resolve_phase`; default is `cruise`. |
| `mesa_operation` | int | FMI operation ID | Layer-2 MESA operation executed to produce the base navigation packet; default is `5`. |
| `mesa_inputs` | map | strict envelopes | Operation-specific MESA input values normalized against the actual FMU input contract. |
| `wing_operation` | int | FMI operation ID | Layer-2 WingMPET operation executed to produce the base flight packet; default is `4`. |
| `wing_inputs` | map | strict envelopes | Operation-specific WingMPET input values normalized against the actual FMU input contract. |
| `climate` | map | strict climate contract | Climate query and terrain/model switches consumed by `estimate_climate`/`ClimateDomainTwin`. |
| `context` | map | deployment/context | Shared Layer-3 context including target, terrain, magnetic, geodetic, and caller metadata. |
| `prediction` | map | semantic | Optional prediction candidate routed toward Layer 5 without actuator execution in Layer 3. |
| `action` | map | semantic | Optional action candidate routed toward Layer 5 without actuator execution in Layer 3. |
| `safety_gates` | map[string,bool] | boolean | Optional per-edge safety gates applied before dynamic coupling execution. |
| `constraints` | map | semantic | Additional shared constraints inserted into `STD.constraints`. |
| `risks` | map | semantic | Additional caller-provided risks inserted into `STD.risks`. |
| `objectives` | map | semantic | Additional caller-provided objectives inserted into `STD.objectives`. |
| `mesa_anchor` | map | strict envelopes/config | Optional externally supplied MESA environmental-anchor settings/measurements. |

## 23. Canonical `mesa_inputs` for the packaged example

| Variable | Type | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `dt` | float envelope | s | `SCALAR` | MESA operation time increment supplied to operation 5. |

Other MESA input names are operation-specific and are validated dynamically against `DomainTwin.fmu.operation_signature(operation)` and `signal_metadata`.

## 24. Canonical `wing_inputs` for the packaged example

| Variable | Type | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `state_x` | float envelope | m | ENU | Current East-position component supplied to WingMPET operation 4. |
| `state_y` | float envelope | m | ENU | Current North-position component supplied to WingMPET operation 4. |
| `state_h` | float envelope | m | ENU | Current Up/height component supplied to WingMPET operation 4. |
| `air_velocity_x` | float envelope | m/s | ENU | East component of air-relative velocity supplied to WingMPET. |
| `air_velocity_y` | float envelope | m/s | ENU | North component of air-relative velocity supplied to WingMPET. |
| `air_velocity_h` | float envelope | m/s | ENU | Up component of air-relative velocity supplied to WingMPET. |

Other WingMPET input names are operation-specific and are validated dynamically against the FMU contract.

## 25. `climate` request variables

The following physical fields are recognized by the Layer-3 strict Climate request normalizer.

| Variable | Type | Unit | Frame/reference | Definition and use |
|---|---|---|---|---|
| `time` | string envelope | ISO8601 | UTC or declared `time_reference` | Requested Climate evaluation time converted to the contract's common time. |
| `latitude` | float envelope | deg | WGS84 | Query latitude for MicroMet/Climate evaluation. |
| `longitude` | float envelope | deg | WGS84 | Query longitude for MicroMet/Climate evaluation. |
| `elevation_sea_level` | float envelope | m | MSL | Sea-level-referenced query elevation. |
| `altitude_msl_m` | float envelope | m | MSL | Alias-style MSL altitude accepted by the Climate normalizer. |
| `elevation_ground_level` | float envelope | m | AGL | Ground-referenced query elevation used by the packaged example. |
| `altitude_agl_m` | float envelope | m | AGL | Alias-style AGL altitude accepted by the Climate normalizer. |
| `ground_elevation_m` | float envelope | m | MSL | Ground MSL elevation supplied to terrain/vertical-reference processing. |
| `slope_deg` | float envelope | deg | scalar | Local terrain slope supplied to MicroMet terrain correction. |
| `aspect_deg` | float envelope | deg | scalar | Local terrain aspect supplied to MicroMet terrain correction. |
| `curvature` | float envelope | 1 | scalar | Dimensionless terrain-curvature quantity supplied to MicroMet. |
| `curvature_radius_m` | float envelope | m | scalar | Terrain-curvature radius supplied to MicroMet where supported. |
| `barnes_filter_km` | float envelope | km | scalar | Barnes-filter spatial scale supplied to Climate processing where supported. |
| `wind_3dw_dx_m` | float envelope | m | scalar | 3DW derivative sampling spacing along local x/East. |
| `wind_3dw_dy_m` | float envelope | m | scalar | 3DW derivative sampling spacing along local y/North. |
| `wind_3dw_dz_m` | float envelope | m | scalar | 3DW derivative sampling spacing along local vertical. |
| `wind_profile_power` | float envelope | 1 | scalar | Power-law exponent used by supported vertical wind-profile calculations. |
| `fmu` | path | n/a | n/a | Optional MicroMet FMU path passed through to the Climate estimator. |
| `input` | path | n/a | n/a | Optional Climate coarse-input dataset path passed through to the estimator. |
| `dem` | path | n/a | n/a | Optional DEM path passed through to supported Climate code. |
| `dem_dir` | path | n/a | n/a | Optional DEM directory passed through to supported Climate code. |
| `terrain_policy` | string | n/a | n/a | Optional Climate terrain-policy switch passed through unchanged. |
| `with_metadata` | bool | n/a | n/a | Optional Climate output metadata switch passed through unchanged. |
| `context_id` | string | n/a | n/a | Optional context identifier passed through to Climate processing. |
| `operation_code` | string/int | n/a | n/a | Optional Climate operation code passed through when supported. |

## 26. `context` variables used by Layer 3

| Variable | Type | Unit/frame | Definition and use |
|---|---|---|---|
| `context_id` | string | semantic | Caller-defined context identifier propagated into Twin packets/provenance. |
| `target_enu_m` | vector envelope | m, ENU | Target/waypoint vector normalized by TDOC and used by WingMPET coupling operation 7. |
| `scenario_destination_enu_m` | vector envelope | m, ENU | Test/report-harness final destination retained separately from the current A* waypoint. |
| `local_relief_m` | float | m | Terrain-relief context consumed by CRP/Boulder context construction. |
| `building_height_m` | float | m | Local building-height context consumed by CRP matching. |
| `magnetic_anomaly_nt` | float | nT | Magnetic-anomaly feature consumed by CRP context. |
| `magnetic_gradient_nt_per_m` | float | nT/m | Magnetic-gradient feature consumed by CRP context. |
| `geodetic_origin` | map | WGS84/MSL | Explicit local-frame origin enabling MESA NED position to be converted into a real Climate WGS84 query. |
| `origin_wgs84` | map | WGS84/MSL | Alternate key accepted as the geodetic origin. |
| `mesa_geodetic_origin` | map | WGS84/MSL | Alternate MESA-specific key accepted as the geodetic origin. |
| `terrain_elevation_m` | float | m MSL | Context terrain elevation used by vertical/coupling fallbacks. |
| `altitude_msl_m` | float | m MSL | Context aircraft/query altitude used by Climate/Wing coupling where available. |
| `regime_id` | int | 1 | Runtime regime inserted automatically from `RuntimeRequest.regime_id` when absent. |
| `stage` | string/int | semantic | Runtime stage inserted automatically from `RuntimeRequest.stage` when absent. |

### 26.1 `geodetic_origin` subfields

| Variable | Type | Unit | Frame | Definition and use |
|---|---|---|---|---|
| `latitude`/`lat` | envelope | deg | WGS84 | Latitude of the local NED origin. |
| `longitude`/`lon` | envelope | deg | WGS84 | Longitude of the local NED origin. |
| `altitude_msl_m`/`h_m`/`altitude` | envelope | m | MSL | Altitude of the local NED origin. |

## 27. `mesa_anchor.wind` variables

| Variable | Type | Unit/frame | Definition and use |
|---|---|---|---|
| `enabled` | bool | boolean | Enables/disables offering the MESA terrain-flow/wind anchor candidate. |
| `terrain_flow_anchor_residual` | envelope | 1, MAP | External terrain-flow residual supplied to MESA operation 11 when explicitly provided. |
| `jacobian_n` | envelope | 1, NED | North sensitivity/Jacobian term supplied to MESA operation 11. |
| `jacobian_e` | envelope | 1, NED | East sensitivity/Jacobian term supplied to MESA operation 11. |
| `measurement_variance` | envelope | destination contract | Optional external measurement variance supplied to the MESA wind-anchor gate. |
| `nis_gate` | envelope | 1, scalar | Optional normalized-innovation-squared gate used by MESA operation 11. |
| `map_variance` | envelope | deployment-defined variance | Optional variance contribution added to the wind-anchor uncertainty budget. |
| `interpolation_variance` | envelope | deployment-defined variance | Optional interpolation variance added to the wind-anchor uncertainty budget. |
| `frame_variance` | envelope | deployment-defined variance | Optional frame-conversion variance added to the wind-anchor uncertainty budget. |
| `time_variance` | envelope | deployment-defined variance | Optional timing variance added to the wind-anchor uncertainty budget. |
| `model_variance` | envelope | deployment-defined variance | Optional model variance added to the wind-anchor uncertainty budget. |

## 28. `mesa_anchor.pressure` variables

| Variable | Type | Unit/frame | Definition and use |
|---|---|---|---|
| `enabled` | bool | boolean | Enables/disables offering the MESA pressure-anchor candidate. |
| `log_pressure_prior` | envelope | 1, scalar | Optional explicit `ln(P[Pa])` prior normalized using the Layer-3 contract override. |
| `log_scale_height` | envelope | 1, scalar | Optional explicit natural-log pressure scale-height representation. |
| `pressure_time_scale` | envelope | s, scalar | Optional pressure-anchor time scale supplied to MESA operation 10. |
| `pressure_variance` | envelope | MESA contract | Optional external pressure variance supplied to the MESA pressure-anchor gate. |
| `pressure_grad_n` | envelope | MESA contract | Optional north pressure-gradient input supplied to MESA operation 10. |
| `pressure_grad_e` | envelope | MESA contract | Optional east pressure-gradient input supplied to MESA operation 10. |
| `nis_gate` | envelope | 1, scalar | Optional normalized-innovation-squared gate used by MESA operation 10. |
| `map_variance` | envelope | deployment-defined variance | Optional map variance added to the pressure-anchor uncertainty budget. |
| `interpolation_variance` | envelope | deployment-defined variance | Optional interpolation variance added to the pressure-anchor uncertainty budget. |
| `frame_variance` | envelope | deployment-defined variance | Optional frame variance added to the pressure-anchor uncertainty budget. |
| `time_variance` | envelope | deployment-defined variance | Optional timing variance added to the pressure-anchor uncertainty budget. |
| `model_variance` | envelope | deployment-defined variance | Optional model variance added to the pressure-anchor uncertainty budget. |

---

# Part V — Python runtime API

## 29. Main imports

```python
from layer3 import (
    Layer3Config,
    Layer3Engine,
    Layer3FMURuntime,
    RuntimeRequest,
    NetworkSnapshot,
    StepResult,
    ObjectiveRegistry,
    RasterAStarPlanner,
)
```

## 30. `Layer3FMURuntime`

### 30.1 Construction

```python
cfg = Layer3Config.from_yaml("configs/configuration_boulder.yaml")
rt = Layer3FMURuntime(cfg)
```

Use as a context manager when possible:

```python
with Layer3FMURuntime(cfg) as rt:
    result = rt.step(req)
```

### 30.2 `step(request)`

```python
result = rt.step(RuntimeRequest.from_mapping(data))
```

`Layer3FMURuntime.step` executes real MESA, WingMPET, and Climate base packets, computes the Layer-3 network plan, executes allowed destination couplings, and passes coupled packets into `Layer3Engine.step`.

### 30.3 `collect_base_packets(request)`

```python
packets, metadata = rt.collect_base_packets(req)
```

| Return | Definition and use |
|---|---|
| `packets` | Map containing the current `MESA_NAV`, `WingMPET`, and `MicroMetTwin` Layer-2 packets. |
| `metadata` | Normalization/context metadata retained for the second-phase coupling execution. |

### 30.4 `execute_couplings(request, packets, plan, metadata)`

This method executes actual destination operations only when topology, typed coupling strengths, delay readiness, and safety gates authorize the operation.

### 30.5 `invoke_dependency(dependency, relative_py, symbol, *args, **kwargs)`

This method invokes an explicitly validated external package symbol through the dependency capability gateway.

### 30.6 `capability_report()`

This method returns current external dependency/API/dataset capabilities without executing a Twin step.

### 30.7 `close()`

This method closes the Layer-2 DomainTwin/FMUs and should be called when the runtime is not used as a context manager.

## 31. `Layer3Engine` direct packet API

Use `Layer3Engine` when the caller already owns Layer-2 packets and does not need this package to execute the external FMUs.

```python
engine = Layer3Engine(cfg)
plan = engine.plan_network(
    packets,
    reference_time_s=10.0,
    context={"regime_id": 3, "stage": "cruise"},
)
result = engine.step(
    packets,
    reference_time_s=10.0,
    regime_id=3,
    stage="cruise",
    network_plan=plan,
)
```

### 31.1 `plan_network` arguments

| Argument | Type | Definition and use |
|---|---|---|
| `packets` | mapping/list | Current Layer-2 Twin packets to align and plan over. |
| `reference_time_s` | float | Common mission-elapsed reference time for alignment. |
| `context` | map/null | Shared context supplied to STD and network computations. |
| `safety_gates` | map/null | Optional per-edge boolean safety gates. |
| `constraints` | map/null | Additional STD constraints. |
| `risks` | map/null | Additional STD risks. |
| `objectives` | map/null | Additional STD objectives. |

### 31.2 `plan_network` return fields

| Field | Definition and use |
|---|---|
| `reference_time_s` | Reference time used to build the plan. |
| `std` | Pre-coupling `SharedTransDomainState`. |
| `weights` | Epistemic Twin weights `W_i`. |
| `weight_details` | Raw terms/bounds used to compute the weights. |
| `graph` | Active dynamic topology including edge state/relevance/safety information. |
| `couplings` | Scalar edge coupling values used for compact diagnostics. |
| `coupling_details` | Typed `K_ij` values and execution metadata. |
| `coupling_effects` | Delayed/gated Phi effects planned before destination execution. |
| `registry` | Twin packet validation/registration status. |
| `unhealthy_nodes` | Twin IDs excluded by failure containment. |
| `pre_coupling_coc` | Center-of-Consistency assessment before runtime destination operations. |
| `formula` | Trace string identifying the Layer-3.2 plan-before-execution formalism. |

### 31.3 `Layer3Engine.step` arguments

| Argument | Type | Definition and use |
|---|---|---|
| `packets` | mapping/list | Current, preferably post-coupling Layer-2 packets used for the final Fast assessment. |
| `reference_time_s` | float | Common Layer-3 reference time. |
| `context` | map/null | Shared context included in the STD. |
| `regime_id` | int/null | SARG regime key used when a Meso boundary occurs. |
| `stage` | string/int | SARG stage/phase key used when a Meso boundary occurs. |
| `prediction` | map/null | Prediction candidate routed to Layer 5 without execution. |
| `action` | map/null | Action candidate routed to Layer 5 without execution. |
| `safety_gates` | map/null | Per-edge boolean safety gates used when a new plan must be computed. |
| `constraints` | map/null | Additional STD constraints. |
| `risks` | map/null | Additional STD risks. |
| `objectives` | map/null | Additional STD objectives. |
| `anchor_results` | map/null | Runtime MESA environmental-anchor results inserted into control status. |
| `runtime_couplings` | map/null | Actual runtime coupling records/counterfactuals inserted into control status. |
| `network_plan` | map/null | Optional exact precomputed plan guaranteeing G/K/Phi precede destination execution. |

### 31.4 `commit_layer7`

```python
result = engine.commit_layer7(adaptation, approved=True, authorization="token-or-record")
```

| Argument | Definition and use |
|---|---|
| `adaptation` | Layer-7 proposed policy/topology adaptation containing `topology_changes` and optional policy updates. |
| `approved` | Boolean approval gate required by safe structural commit. |
| `authorization` | Optional authorization evidence required when structural authorization is enabled. |

### 31.5 `rollback`

```python
state = engine.rollback(reason="operator_or_health_request")
```

`reason` is an audit string stored in policy-version history and provenance.

---

# Part VI — Layer-2 packet contract and Layer 3.1 outputs

## 32. Required packet fields

Each Twin packet must contain the following core fields before registry validation succeeds.

| Field | Type | Definition and use |
|---|---|---|
| `twin_id` | string | Unique Twin identifier used by registry, alignment, topology, and provenance. |
| `state` | map | Raw Twin output state used by the adapter to build canonical state. |
| `uncertainty` | map | Uncertainty/covariance metadata used for normalized uncertainty and CoC weighting. |
| `quality` | number/map | Packet/data quality evidence used by alignment and epistemic weighting. |
| `validity` | number/map | Packet validity evidence used by the alignment gate. |
| `reliability` | number/map | Twin reliability evidence used by epistemic weighting. |
| `timestamp` | number/string | Source timestamp aligned against `reference_time_s`. |
| `provenance` | map | Source/model/adapter information used for audit and dynamic registration. |

## 33. `AlignedTwinState` fields

| Field | Definition and use |
|---|---|
| `twin_id` | Twin represented by this aligned state. |
| `source_time_s` | Source packet time converted to common mission elapsed seconds. |
| `reference_time_s` | Layer-3 alignment reference time. |
| `age_s` | Nonnegative packet age relative to the reference time. |
| `freshness` | Exponential freshness score used by alignment gating/weights. |
| `gate` | `1` when quality/validity/freshness thresholds are satisfied, otherwise `0`. |
| `quality` | Normalized quality score retained after alignment. |
| `validity` | Normalized validity score retained after alignment. |
| `reliability` | Normalized reliability score retained after alignment. |
| `normalized_uncertainty` | Scalar uncertainty summary used by network weighting/diagnostics. |
| `raw_state` | Original Twin state retained for traceability. |
| `canonical_state` | Unit/frame/semantic-normalized state used by Layer 3.2 and CoC. |
| `covariance` | Canonical covariance/variance evidence available after normalization. |
| `context` | Twin-specific aligned context. |
| `provenance` | Transformation/contract/source provenance for the representation. |

## 34. `SharedTransDomainState` fields

| Field | Definition and use |
|---|---|
| `reference_time_s` | Common time at which the STD is assembled. |
| `context` | Shared trans-domain context. |
| `meta` | STD metadata such as Twin list/alignment details. |
| `representations` | Map of Twin ID to `AlignedTwinState`. |
| `constraints` | Caller/network constraints attached to the shared state. |
| `risks` | Caller/network risk evidence attached to the shared state. |
| `objectives` | Caller/network objective evidence attached to the shared state. |
| `control_status` | Runtime coupling/anchor/plan evidence that is diagnostic rather than actuator control. |
| `provenance` | Layer-3.1 construction and normalization provenance. |

---

# Part VII — Layer 3.2 public components

## 35. `TwinRegistry`

### `register(twin_id, contract_path=None, contract=None, adapter="generic", required=False, coc_observations=None, metadata=None)`

| Argument | Definition and use |
|---|---|
| `twin_id` | Registry identifier for the Twin. |
| `contract_path` | Optional JSON contract path loaded into the registry. |
| `contract` | Optional in-memory contract used instead of `contract_path`. |
| `adapter` | Alignment adapter name such as `navigation_ned`, `flight_ned`, `climate_enu`, or `generic`. |
| `required` | Makes a missing packet a registry failure when true. |
| `coc_observations` | Twin-specific CoC observation mappings overriding global configuration. |
| `metadata` | Arbitrary registry metadata retained in snapshots. |

`adapter_for`, `coc_observations_for`, `validate_packet`, `validate_all`, and `snapshot` expose adapter selection, CoC mapping, packet validation, population validation, and registry state respectively.

## 36. `WeightManager.compute(std, slow_policy=None)`

Returns `(weights, details)` where `weights` is the bounded normalized epistemic `W_i` map and `details` contains the evidence/bounds used for each Twin.

## 37. `TopologyManager`

| Method | Inputs | Output/use |
|---|---|---|
| `relevance(edge, std, weights)` | `EdgeSpec`, STD, weights | Returns current edge relevance score. |
| `active_graph(std, weights, safety_gates=None, unhealthy_nodes=None)` | STD/network evidence | Returns the active topology after mandatory/dynamic logic, gates, hysteresis, and Top-B. |
| `generate_candidate(persistence, graph)` | Meso persistence and graph | Returns candidate topology changes without committing them. |
| `commit(changes)` | edge→bool changes | Applies previously authorized topology changes. |

## 38. `CouplingManager`

### `compute(std, weights, graph, slow_policy, transient_delta)`

This method returns scalar couplings plus typed coupling detail for each active edge after policy bounds and Meso transient corrections.

### `matrix(couplings, order)`

This method returns a dense coupling matrix ordered by the supplied Twin-ID list.

## 39. `CouplingOperatorRegistry.apply`

This method constructs delayed/gated typed Phi effects from the current STD and coupling plan without directly overwriting destination Twin state.

## 40. `ConstraintRegistry`

### `register(name, residual, jacobian=None)`

`name` identifies a nonlinear custom constraint, `residual` computes its residual vector, and optional `jacobian` supplies an analytic Jacobian.

### `compile(specs, dims, std)`

This method converts configured hard/soft linear/builtin/programmatic constraints into solver-ready structures and reports uncompiled constraints.

## 41. `ConsistencyManager.evaluate(std, weights, topology, couplings)`

Primary return fields include the CoC estimate, mismatch, margin, consistency region, observation/constraint residuals, shared covariance, structural/observation rank, expected-evidence gaps, edge residuals, and status such as `solved`, `partial_solved`, or `unassessed`.

## 42. `StabilityMonitor.evaluate(context, topology, couplings)`

This method returns certified stability only when a valid Jacobian/eigenvalue certificate is available and otherwise returns an explicitly diagnostic non-certified topology-based assessment.

## 43. `EmergenceMonitor.evaluate(...)`

This method compares coupled behavior with supplied actual counterfactual destination evaluations when available and falls back to a clearly marked proxy otherwise.

## 44. `HiddenLoopMonitor.evaluate(...)`

This method enumerates simple directed cycles up to `hidden_loop_max_cycle_length`, calculates gain/delay/residual evidence, and computes observed-vs-direct LCI when counterfactual states are available.

---

# Part VIII — Layer 3.3 scheduler, aggregation, knowledge, and guidance

## 45. `TimeScheduler`

| Property/method | Definition and use |
|---|---|
| `fast_dt_s` | Configured Fast-loop interval. |
| `meso_fast_steps` | Number of Fast ticks per Meso aggregation window. |
| `slow_meso_windows` | Number of Meso windows per Slow period. |
| `meso_dt_s` | Derived `fast_dt_s × meso_fast_steps`. |
| `slow_dt_s` | Derived `meso_dt_s × slow_meso_windows`. |
| `fast_tick(reference_time_s)` | Increments Fast index and reports whether a Meso boundary is due. |
| `meso_boundary()` | Increments Meso index and reports whether a Slow boundary is due. |
| `slow_boundary()` | Increments Slow index and returns the Slow clock event. |
| `snapshot()` | Returns current Fast/Meso/Slow indices and all configured/derived periods. |

With the canonical configuration, `3 Fast -> 1 Meso`, `2 Meso -> 1 Slow`, and therefore `6 Fast -> 1 Slow`.

## 46. `FastToMesoAggregator.aggregate(records, window_index, fast_dt_s)`

| Argument | Definition and use |
|---|---|
| `records` | Exactly the Fast-record window aggregated into Meso evidence. |
| `window_index` | Meso window identifier stored in the aggregate. |
| `fast_dt_s` | Fast interval used for mismatch integrals and time-aware summaries. |

The aggregate contains state/weight/coupling statistics, mismatch/margin statistics, edge/violation persistence, CoC evidence, Twin score summaries, CRP context, flight metrics, stability, and hidden-loop information.

## 47. `MesoToSlowAggregator.aggregate(events, period_index)`

| Argument | Definition and use |
|---|---|
| `events` | Meso events collected over one Slow period. |
| `period_index` | Slow period identifier stored in knowledge/provenance. |

The Slow aggregate/knowledge includes mean weights/couplings, topology, mean/worst mismatch, stable fraction, LCI, risk, cost, CRP histogram, and SARG deviation.

## 48. `CRPRepository.match(context)`

`context` is a normalized CRP feature map and the return value reports selected cluster, Mahalanobis/statistical evidence, acceptance/OOD state, quality, feature coverage, and spatial-prior agreement when available.

## 49. `SARGRepository`

### `resolve_phase(stage_or_phase)`

This method maps a stage name or numeric phase into the canonical SARG `phase_id`.

### `select(regime_id, stage_or_phase, crp_id, reference_admissible=True)`

| Argument | Definition and use |
|---|---|
| `regime_id` | Canonical SARG regime key. |
| `stage_or_phase` | Stage label or numeric phase resolved to `phase_id`. |
| `crp_id` | Accepted/selected CRP identifier. |
| `reference_admissible` | Prevents authoritative reference injection when the CRP context is OOD. |

The returned SARG reference uses the canonical three-key selector `(regime_id, phase_id, crp_id)` and may switch to diagnostic-nearest-only behavior when reference evidence is not admissible.

### `deviation(meso, selected)`

This static method compares current Meso evidence with the selected SARG reference and returns normalized deviation/reference diagnostics.

## 50. `MesoGuidanceManager.build`

The method consumes Meso aggregate, CRP match, SARG reference/deviation, and a candidate topology to produce transient decision/constraint/optimizer/coupling deltas plus risk/load signals.

## 51. `SlowPolicyManager.update`

This method uses Slow knowledge to update bounded weights/couplings, risk/consistency supervisory policy, and the versioned sample-and-hold policy applied to subsequent Fast ticks.

## 52. `SafeCommitManager.commit`

This method accepts a Layer-7 adaptation only when approval, synchronization barrier, authorization requirements, and anti-chattering constraints are satisfied.

---

# Part IX — Runtime outputs

## 53. `StepResult`

| Field | Type | Definition and use |
|---|---|---|
| `snapshot` | `NetworkSnapshot` | Atomic final Layer-3 network snapshot after the current Fast assessment. |
| `fast_record` | map | Detailed Fast evidence appended to `ss_kstore`. |
| `meso_event` | map/null | Meso aggregate/CRP/SARG/guidance event emitted only at a Meso boundary. |
| `slow_event` | map/null | Slow knowledge/policy event emitted only at a Slow boundary. |

## 54. `NetworkSnapshot` fields

| Field | Definition and use |
|---|---|
| `policy_version` | Active Slow policy version applied to the network. |
| `reference_time_s` | Common snapshot time. |
| `std` | Serialized final `SharedTransDomainState`. |
| `topology` | Active directed graph and edge state. |
| `weights` | Current Twin epistemic weights. |
| `couplings` | Current scalar edge couplings. |
| `center_of_consistency` | Estimated shared consistency-center state. |
| `mismatch` | Current CoC mismatch or `null` when not assessable. |
| `consistency_margin` | Current consistency margin or `null` when evidence is incomplete. |
| `consistency_region` | Region/admissibility details including nullable inside/outside state. |
| `stability` | Certified or diagnostic stability evidence. |
| `emergence` | Counterfactual/proxy emergence evidence. |
| `hidden_loop` | Cycle/LCI hidden-loop diagnostics. |
| `guidance` | Current Meso guidance applied to subsequent Fast network calculations. |
| `slow_policy` | Current versioned Slow supervisory policy. |
| `uncertainty_td` | Cross-domain uncertainty output from CoC. |
| `constraints` | Current STD constraints. |
| `context` | Current STD shared context. |
| `provenance` | Snapshot provenance and scheduler indices. |
| `registry` | Current TwinRegistry state. |
| `coupling_effects` | Planned/applied typed Phi effects. |
| `tdoc_health` | TDOC conversion/failure counters and recent events. |
| `feedback_route` | Diagnostic feedback destinations; `actuator_route` remains false. |
| `decision_route` | Prediction/action candidate route toward Layer 5 with `layer3_executes_actuator=false`. |
| `dependency_status` | External package/API/dataset validation state. |
| `version_state` | Active/safe policy version and history length. |
| `health` | Network health mode/score and validation components. |

## 55. `fast_record` primary fields

| Field | Definition and use |
|---|---|
| `kind` | Constant `Layer3FastRecord` record discriminator. |
| `fast_index` | Monotonic Fast-tick index. |
| `reference_time_s` | Common Fast-record reference time. |
| `std` | Serialized final shared state for this Fast tick. |
| `packets` | Serialized input/post-coupling Twin packets used for this Fast assessment. |
| `registry` | Packet validation and active/registered Twin state. |
| `weights` | Current `W_i` values. |
| `weight_details` | Inputs/bounds/details of weight computation. |
| `couplings` | Current scalar `K_ij` values. |
| `coupling_details` | Typed coupling and gating details. |
| `coupling_effects` | Delayed typed Phi effects. |
| `topology` | Current graph state. |
| `center_of_consistency` | Current CoC shared-state estimate. |
| `mismatch` | CoC mismatch or `null`. |
| `network_residual_raw_ned_m_s` | Raw default velocity-triangle residual in NED when available. |
| `consistency_margin` | CoC margin or `null`. |
| `consistency_region` | CoC admissibility region result. |
| `edge_residuals` | Per-edge consistency residual evidence. |
| `edge_normalized_residuals` | Per-edge normalized residual evidence. |
| `constraint_residuals` | Per-constraint residuals. |
| `observation_residuals` | Per-observation residuals. |
| `coc_observation_rank` | Numeric observation-system rank. |
| `coc_structural_rank` | Structural shared-dimension rank. |
| `coc_missing_expected_observations` | Required observation specifications not available in this tick. |
| `uncertainty_td` | Cross-domain CoC uncertainty. |
| `coc_status` | `solved`, `partial_solved`, `unassessed`, or another explicit CoC status. |
| `stability` | Stability evidence. |
| `emergence` | Emergence/counterfactual evidence. |
| `hidden_loop` | Hidden-cycle/LCI evidence. |
| `feedback_route` | Diagnostic feedback routing. |
| `decision_route` | Layer-5 candidate routing without actuator execution. |
| `prediction` | Caller-supplied prediction candidate. |
| `action_candidate_only` | Caller-supplied action candidate explicitly marked non-actuating. |
| `previous_meso_guidance` | Meso guidance currently influencing this Fast tick. |
| `current_slow_policy` | Slow policy currently constraining this Fast tick. |
| `gate_fault` | True when at least one aligned Twin representation fails its gate. |
| `health` | Current network health result. |
| `time_scheduler` | Fast/Meso/Slow clock snapshot. |
| `coupling_execution_order` | Actual destination coupling operation order recorded by the FMU runtime. |
| `provenance` | Layer/formula/two-phase/non-actuator provenance. |

## 56. `MesoGuidance` fields

| Field | Definition and use |
|---|---|
| `window_index` | Meso window identifier. |
| `crp_match` | CRP selected/matched/OOD evidence for this Meso window. |
| `sarg_reference` | SARG reference selected using regime/phase/CRP when admissible. |
| `sarg_deviation` | Deviation of current aggregate from SARG reference. |
| `decision_weight_delta` | Transient decision-weight guidance intended for downstream decision coordination. |
| `constraint_delta` | Transient constraint guidance such as consistency/clearance/reference guards. |
| `optimizer_delta` | Transient optimizer/reference-objective guidance. |
| `transient_coupling_delta` | Temporary per-edge coupling adjustment applied in subsequent Fast ticks. |
| `candidate_topology` | Non-committed topology proposal requiring the structural adaptation path. |
| `risk_signal` | Meso risk signal applied to subsequent Fast behavior/policy interpretation. |
| `load_signal` | Meso load signal available for supervisory coordination. |
| `provenance` | CRP/SARG/MRG provenance for the guidance. |

## 57. `SlowKnowledge` fields

| Field | Definition and use |
|---|---|
| `period_index` | Slow period identifier. |
| `mean_weights` | Mean Twin weights over the Slow evidence period. |
| `mean_couplings` | Mean edge couplings over the Slow evidence period. |
| `topology` | Aggregated/current topology evidence. |
| `mean_mismatch` | Mean CoC mismatch across contributing Meso windows. |
| `worst_mismatch` | Worst CoC mismatch observed in the Slow period. |
| `stable_fraction` | Fraction of assessed windows judged stable when stability evidence exists. |
| `lci_summary` | Hidden-loop LCI summary over the period. |
| `risk` | Aggregated Slow risk. |
| `cost` | Aggregated Slow cost. |
| `crp_histogram` | Frequency of CRP IDs across contributing Meso events. |
| `sarg_deviation` | Aggregated deviation from SARG references. |
| `provenance` | Slow aggregation provenance. |

---

# Part X — ObjectiveRegistry API

## 58. `ObjectiveRegistry(config)`

This registry evaluates data-defined Fast/Meso/Slow goals and never issues actuator commands.

### `register(horizon, spec)`

`horizon` must be `fast`, `meso`, or `slow`, and `spec` follows the objective specification in Section 16.

### `set_baseline(objective_id, value)`

This method stores a baseline used by `achievement_mode: progress_to_target` objectives such as distance-to-goal.

### `evaluate(horizon, observations, provenance=None)`

| Argument | Definition and use |
|---|---|
| `horizon` | Objective horizon selected from `fast`, `meso`, or `slow`. |
| `observations` | Metric-name to observed-value map evaluated against registered objective specifications. |
| `provenance` | Optional evidence describing tick/window/period/source of the objective assessment. |

### 58.1 Objective evaluation output

| Field | Definition and use |
|---|---|
| `horizon` | Evaluated objective horizon. |
| `objectives` | Map of objective ID to detailed `ObjectiveResult`. |
| `achievement_pct` | Weighted aggregate achievement percentage over assessed objectives. |
| `all_required_satisfied` | True only when every required assessed objective is satisfied and at least one was assessed. |
| `assessed_count` | Number of objectives with finite observed metrics. |
| `total_count` | Number of registered objective specifications for the horizon. |
| `observations` | Exact observation map used for evaluation. |
| `provenance` | Registry/non-actuator plus caller provenance. |

### 58.2 `ObjectiveResult` fields

| Field | Definition and use |
|---|---|
| `objective_id` | Stable objective identifier. |
| `horizon` | `fast`, `meso`, or `slow`. |
| `metric` | Observation metric used by the objective. |
| `relation` | Comparison relation applied to the target. |
| `target` | Configured target value. |
| `actual` | Finite observed value or `null` when unavailable. |
| `unit` | Unit of target/actual/error. |
| `satisfied` | Boolean satisfaction or `null` when unassessed. |
| `error` | Signed/absolute error defined by the objective relation. |
| `achievement_pct` | 0–100 percentage calculated by threshold/progress rules. |
| `weight` | Contribution weight used by aggregate horizon achievement. |
| `provenance` | Source/evaluation provenance or missing-metric reason. |

---

# Part XI — TDOCAdapter public API

## 59. Frame/unit primitives

| Method | Input | Output/use |
|---|---|---|
| `enu_to_ned(vector)` | 3-vector ENU | Returns NED vector through TDOC. |
| `ned_to_enu(vector)` | 3-vector NED | Returns ENU vector through TDOC. |
| `frd_to_flu(vector)` | 3-vector FRD | Returns FLU vector through TDOC. |
| `flu_to_frd(vector)` | 3-vector FLU | Returns FRD vector through TDOC. |
| `covariance_enu_ned(matrix)` | 3x3 covariance | Returns covariance transformed between ENU/NED. |
| `covariance_frd_flu(matrix)` | 3x3 covariance | Returns covariance transformed between FRD/FLU. |
| `to_kelvin(value_c)` | degC scalar | Returns Kelvin scalar. |
| `deg_to_rad(value_deg)` | degree scalar | Returns radians. |

## 60. Time/geodesy/vertical public methods

| Method | Definition and use |
|---|---|
| `common_time_to_elapsed(common_time, epoch=...)` | Converts common UTC-like time to mission elapsed seconds and returns a TDOC audit record. |
| `elapsed_to_common_time(elapsed_s, epoch=...)` | Converts mission elapsed seconds to common-time ISO representation and returns a TDOC audit record. |
| `transform_vector(vector, source_frame, target_frame, covariance=None, context=None)` | Performs supported vector-frame/geodesy conversion and propagates covariance where implemented. |
| `transform_crs(point, source_crs=..., target_crs=..., covariance=None)` | Transforms a CRS coordinate through TDOC and optionally propagates covariance numerically. |
| `local_ned_to_wgs84(ned_m, origin_lat_deg, origin_lon_deg, origin_h_m, covariance_ned=None)` | Converts a local MESA NED position to WGS84 using the declared geodetic origin. |
| `msl_to_agl(h_msl, terrain_msl)` | Converts MSL altitude to AGL. |
| `agl_to_msl(h_agl, terrain_msl)` | Converts AGL altitude to MSL. |
| `transform_vertical(value_m, source_reference, target_reference, context=...)` | Converts MSL/AGL, ellipsoidal/orthometric, or Down/altitude references. |

## 61. Aviation/specialized public methods

| Method | Definition and use |
|---|---|
| `transform_heading(value_rad, source_convention=..., target_convention=..., context=None)` | Converts true/magnetic/grid and navigation/ENU heading conventions. |
| `wind_from_to_vector(speed_m_s, from_rad, vertical_m_s=0, target_frame="ENU", covariance_enu=None)` | Converts meteorological wind-FROM to vector-TO and target frame. |
| `transform_airdata(value, source_type=..., target_type=..., context=...)` | Converts IAS/CAS/EAS/TAS/Mach using required atmospheric context. |
| `transform_quaternion(quaternion, source_metadata=..., target_metadata=..., covariance=None)` | Converts quaternion conventions/frames and propagates covariance. |
| `transform_time(value, source_reference=..., target_reference=..., context=None)` | Converts UTC/TAI/GPS/mission/FMI time references. |
| `normalize_specialized(envelope, target_metadata=..., context=None, external=True)` | Dispatches a specialized envelope using `adapter_kind`. |
| `pressure_to_log_ratio(p_pa, p_ref=101325)` | Converts physical pressure to TDOC log-pressure ratio. |
| `log_ratio_to_pressure(value, p_ref=101325)` | Converts TDOC log-pressure ratio back to physical pressure. |
| `convert_scalar(...)` | Converts scalar unit/frame/semantic representation with strict semantic validation and uncertainty propagation. |
| `normalize_envelope(...)` | Normalizes one external/internal envelope into a destination unit/frame/semantic contract. |
| `validate_envelope(envelope, external=True)` | Enforces required value/unit/frame/semantic metadata under strict configuration. |
| `semantic_check(...)` | Validates a semantic role/name transition and requires explicit mapping provenance for relabeling. |
| `climate_wind_to_mesa_ned(state, covariance_enu=None)` | Extracts Climate 3DW ENU wind and converts it into MESA NED form. |
| `flush_health()` | Persists TDOC conversion/failure counters to `paths.tdoc_health`. |

---

# Part XII — SignalContractRegistry API

## 62. `normalize_operation_inputs`

```python
norm = registry.normalize_operation_inputs(
    domain_twin,
    operation,
    inputs,
    context=context,
    trusted_internal=False,
    semantic_mapping=None,
)
```

| Argument | Definition and use |
|---|---|
| `domain_twin` | Real Twins Layer-2 `DomainTwin` whose FMI metadata defines destination contracts. |
| `operation` | FMI operation number whose allowed inputs are validated. |
| `inputs` | Input map containing strict envelopes for external values. |
| `context` | Context used by TDOC specialized/frame conversion. |
| `trusted_internal` | Allows Layer-3-generated bare values only when they are explicitly wrapped using destination contract metadata. |
| `semantic_mapping` | Explicit destination→source/Phi provenance authorizing cross-domain semantic relabeling. |

`NormalizationResult.values` contains destination-ready values, `NormalizationResult.envelopes` contains canonical envelopes, and `NormalizationResult.records` contains TDOC audit records.

## 63. Other contract methods

| Method | Definition and use |
|---|---|
| `normalize_climate_request(climate, context=None, trusted_internal=False)` | Normalizes physical Climate query fields while passing recognized non-physical switches through. |
| `climate_output_envelopes(packet)` | Wraps recognized Climate states in source-contract envelopes. |
| `output_envelopes(domain_twin, operation, packet, twin_id=...)` | Wraps FMU outputs using real Layer-2 signal metadata for downstream cross-domain use. |

Known upstream physical metadata corrections are versioned in `resources/tdoc_contract_overrides.json` rather than modifying external dependencies.

---

# Part XIII — Boulder/CRP/SARG/dependency APIs

## 64. `BoulderRuntimeAdapter.sample(longitude, latitude, hour=None)`

| Argument | Unit | Definition and use |
|---|---|---|
| `longitude` | deg WGS84 | Geographic longitude sampled against Boulder raster/assignments. |
| `latitude` | deg WGS84 | Geographic latitude sampled against Boulder raster/assignments. |
| `hour` | UTC hour/null | Optional time-bin selector used by CRP assignment products. |

The returned map contains terrain/map/CRP assignment evidence available at the queried pixel.

## 65. `DependencyRegistry`

| Method | Definition and use |
|---|---|
| `validate_python_runtime(strict=...)` | Validates required Python modules/runtime capabilities. |
| `validate(strict=...)` | Validates configured external package roots/files. |
| `validate_api_contracts(strict=...)` | Validates required symbols/API behavior documented by each external `HOW_USAGE`. |
| `validate_datasets(strict=...)` | Validates required CRP/SARG/map/region data products. |
| `capability_report()` | Returns a consolidated machine-readable dependency capability report. |
| `invoke(dependency, relative_py, symbol, *args, **kwargs)` | Invokes one explicitly validated external Python symbol. |
| `write_capabilities()` | Persists capability information where configured by the dependency subsystem. |

---

# Part XIV — A* test/report harness API

## 66. Architectural warning

`RasterAStarPlanner`, `run_layer3_scenario`, `ObjectiveRegistry` scenario wiring, and Plotly report generation are **verification tools** for exercising Layer 3 with realistic path/terrain/wind/feedback stimuli.

They do not change the normative responsibility of Layer 3, do not make Layer 3 an operational path planner, and must not be used to claim that the seven-layer TDDT architecture locates A* in Layer 3.

## 67. `RasterAStarPlanner`

```python
planner = RasterAStarPlanner(
    cfg,
    origin_projected_m=(x0, y0),
    hour_utc=12,
)
path = planner.plan(
    start_local=(0.0, 0.0),
    goal_local=(east_m, north_m),
    start_altitude_msl_m=altitude_m,
    runtime_feedback=feedback,
)
```

### 67.1 `plan` arguments

| Argument | Unit | Definition and use |
|---|---|---|
| `start_local` | m ENU | Current local East/North position used as the A* start cell. |
| `goal_local` | m ENU | Local East/North destination used as the A* goal cell. |
| `start_altitude_msl_m` | m MSL | Starting altitude used to construct terrain-clearance-safe test altitudes. |
| `runtime_feedback.risk` | 1 | Layer-3 risk signal increasing risk-weighted obstacle proximity cost. |
| `runtime_feedback.mesa_uncertainty` | 1 | MESA normalized uncertainty expanding the A* obstacle buffer. |
| `runtime_feedback.wind_e_m_s` | m/s | Runtime east wind added to map wind for directional A* cost. |
| `runtime_feedback.wind_n_m_s` | m/s | Runtime north wind added to map wind for directional A* cost. |
| `runtime_feedback.hard_buffer_m` | m | Optional explicit hard obstacle buffer used during path feasibility checks. |
| `runtime_feedback.relaxation_count` | int | Internal retry count used when progressively relaxing a hard obstacle buffer after no path is found. |

### 67.2 A* cost terms

The planner uses 8-neighbour moves and combines step distance, terrain slope, positive elevation gain, obstacle proximity, headwind, crosswind, Layer-3 risk, and MESA uncertainty-expanded obstacle buffering.

### 67.3 `AStarPath` fields

| Field | Definition and use |
|---|---|
| `cells` | Ordered raster row/column cells forming the selected A* route. |
| `local_enu_m` | Ordered local ENU path points in metres. |
| `altitudes_msl_m` | Test-harness MSL altitude assigned to each path cell. |
| `cost` | Total accumulated weighted A* cost. |
| `path_length_m` | Geometric length of the selected path. |
| `minimum_obstacle_clearance_m` | Minimum raster obstacle distance along the selected path. |
| `minimum_terrain_clearance_m` | Minimum assigned altitude minus terrain height along the selected path. |
| `expanded_nodes` | Number of A* nodes expanded while finding the route. |
| `feedback` | Risk/uncertainty/wind/buffer values used for this planning pass. |

### 67.4 Helper functions

| Function | Definition and use |
|---|---|
| `nearest_path_index(path, point)` | Returns the nearest discrete A* path index to the supplied local point. |
| `cross_track_error(path, point)` | Returns minimum Euclidean cross-track distance from the point to the polyline. |
| `point_along_path(path, start_index, distance_m)` | Returns the point reached after advancing a specified distance along the polyline. |

## 68. Scenario report functions

| Function | Definition and use |
|---|---|
| `region_geojson_path(config)` | Resolves `boulder_root/region/region_v1.geojson`. |
| `load_region_definition(config)` | Loads the authoritative start/destination/region GeoJSON for the test harness. |
| `prepare_region_scenario_request(config, base)` | Converts region start/destination into a strict-TDOC test request/context. |
| `run_layer3_scenario(config, request, steps=None)` | Executes the A*-stimulated real three-Twin Fast/Meso/Slow verification run. |
| `extract_timeseries(run)` | Flattens step results into report-friendly timeseries rows. |
| `build_summary(run, rows)` | Builds mission, loop, A*, safety, objective, and TDOC summary metrics. |
| `write_3d_report(config, run, rows, summary, output, terrain_grid_n=90)` | Writes the standalone raster/path/wind/position Plotly 3D report. |
| `write_2d_report(rows, summary, output)` | Writes the standalone objective/network/loop Plotly 2D report. |
| `write_timeseries(rows, output)` | Writes flattened scenario rows to CSV. |
| `generate_scenario_reports(config, request, steps=None, output_dir="reports/scenario", terrain_grid_n=90)` | Runs the scenario and writes all JSON/CSV/HTML artifacts in one call. |

## 69. Scenario output files

| File | Format | Definition and use |
|---|---|---|
| `scenario_result.json` | JSON | Full nested A* test-harness run including every real Layer-3 step result. |
| `scenario_summary.json` | JSON | Compact mission/loop/replan/objective/safety/TDOC summary. |
| `scenario_timeseries.csv` | CSV | Flattened per-Fast-tick values used for plotting and external analysis. |
| `layer3_scenario_3d.html` | standalone HTML | Raster terrain, region, A* plans/replans, executed route, positions, and wind visualization. |
| `layer3_scenario_2d.html` | standalone HTML | Fast/Meso/Slow objective, risk, consistency, weight, coupling, energy/time, and event trends. |

## 70. Scenario summary fields

| Field | Definition and use |
|---|---|
| `ok` | Overall report-harness generation status. |
| `schema` | Scenario/report schema identifier. |
| `runtime_execution` | Fast/Meso/Slow counts and configured aggregation ratios. |
| `planner` | A* algorithm/cost/replan summary. |
| `mission` | Distance, time, energy, arrival, and path metrics. |
| `safety` | Terrain/obstacle clearance, cross-track, and feasibility summaries. |
| `objective_attainment` | Fast/Meso/Slow mean/final achievement and detailed final objective results. |
| `tdoc` | Final TDOC conversion/failure counters. |
| `interpretation` | Explicit warning that the A* scenario is a guidance/mission-accounting harness, not an actuator/6-DOF certificate. |

---

# Part XV — Persistence and validation outputs

## 71. Runtime persistence

| Path | Content |
|---|---|
| `runtime/ss_kstore.jsonl` | One JSON object per Fast record. |
| `runtime/setd_kstore.jsonl` | One JSON object per Slow event. |
| `runtime/provenance.jsonl` | Provenance events for Fast updates, commits, and rollbacks. |
| `runtime/tdoc_health.json` | TDOC health/conversion/failure counters. |
| `runtime/snapshots/` | Atomic snapshot JSON files by Fast index. |
| `runtime/versions/active.json` | Active policy state. |
| `runtime/versions/safe.json` | Last safe policy state. |
| `runtime/versions/history.json` | Policy commit/rollback history. |

## 72. Packaged validation/report evidence

| File/path | Definition and use |
|---|---|
| `TEST_REPORT.json` | Release regression/dependency/preflight/demo/scenario result summary. |
| `CONFORMANCE_MATRIX.json` | Requirement-by-requirement Layer-3/TDOC/A* harness conformance evidence. |
| `MANIFEST.json` | Release content manifest. |
| `SHA256SUMS.txt` | SHA-256 checksums for packaged files excluding the checksum file itself. |
| `reports/validation/` | Raw/reduced release validation evidence retained intentionally in the package. |
| `reports/scenario/` | Current packaged test/report-harness artifacts retained intentionally in the package. |

---

# Part XVI — Example Python programs

## 73. One real runtime step

```python
import json
from pathlib import Path
from layer3 import Layer3Config, Layer3FMURuntime, RuntimeRequest

cfg = Layer3Config.from_yaml("configs/configuration_boulder.yaml")
data = json.loads(Path("examples/runtime_request.json").read_text())
req = RuntimeRequest.from_mapping(data)

with Layer3FMURuntime(cfg) as runtime:
    result = runtime.step(req)

print(result.snapshot.health)
print(result.snapshot.mismatch)
print(result.meso_event)
print(result.slow_event)
```

## 74. Direct Layer-2 packet mode

```python
from layer3 import Layer3Config, Layer3Engine

cfg = Layer3Config.from_yaml("configs/configuration_boulder.yaml")
engine = Layer3Engine(cfg)

plan = engine.plan_network(
    packets,
    reference_time_s=12.0,
    context={"regime_id": 3, "stage": "cruise"},
)

result = engine.step(
    packets,
    reference_time_s=12.0,
    regime_id=3,
    stage="cruise",
    network_plan=plan,
)
```

## 75. Add a fourth Twin to the generic registry

```python
engine.registry.register(
    "DT4",
    adapter="generic",
    required=False,
    coc_observations=[{"key": "shared_state", "dimensions": ["x4"]}],
    metadata={"deployment": "example"},
)
```

The packet still must satisfy the Layer-2 packet fields in Section 32 and provide canonical/shared data compatible with its configured adapter/CoC observation mapping.

## 76. Register a custom nonlinear CoC constraint

```python
engine.consistency.constraint_registry.register(
    "my_constraint",
    residual=my_residual_function,
    jacobian=my_optional_jacobian_function,
)
```

The configured `network.coc_constraints` entry must reference the same constraint name/type expected by the deployment.

## 77. Evaluate deployment objectives outside the A* harness

```python
from layer3 import ObjectiveRegistry

registry = ObjectiveRegistry(cfg)
result = registry.evaluate(
    "fast",
    {
        "distance_to_goal_m": 20.0,
        "cross_track_error_m": 5.0,
        "terrain_clearance_m": 120.0,
        "obstacle_clearance_m": 30.0,
        "wing_feasible": 1.0,
        "risk": 0.2,
    },
    provenance={"source": "external evaluator"},
)
```

`ObjectiveRegistry` itself is non-actuating and may be used as an auditable metric evaluator independently of the A* report harness.

---

# Part XVII — Operational rules and common errors

## 78. Strict external values

Do not send `{"state_h": 1800}` when strict contract normalization is enabled; send an explicit envelope containing `value`, `unit`, `frame`, and `semantic`.

## 79. `CONTEXT_DEPENDENT`, `BODY`, and `MAP` frames

A context-dependent vector frame cannot be silently treated as another frame; supply an explicit resolver such as `source_frame_resolved`, `body_frame`, or `map_frame` when conversion is required.

## 80. Semantic relabeling

A cross-domain signal name may change only through explicit semantic mapping provenance associated with a Layer-3 Phi/coupling operator; arbitrary relabeling is rejected in strict mode.

## 81. SARG reference authority

Runtime SARG selection is two-stage: the exact canonical `(regime_id, phase_id, crp_id)` row may be retained as a diagnostic reference, but it is guidance-admissible only when the external context gate passes **and** the SARG row proves both flight and navigation validity (`record_status` is `VALID`/`VALID_LOW_CONF`, `wing_status=OK`, `mesa_status=OK`, `flight_ok=1`, `nav_ok=1`, and `phase_used=1`). `NAV_ONLY`, `FLIGHT_ONLY`, `FMU_REJECTED`, `NOT_TRIGGERED`, or otherwise invalid rows are diagnostic-only and cannot seed Layer-4 objectives/constraints or MRG risk/coupling guidance. The selector never silently switches regime to find a more convenient reference.


When CRP matching is OOD/not accepted, SARG may be returned only as diagnostic-nearest reference and must not inject authoritative reference objective/constraint guidance.

## 82. Layer-3 actuator boundary

`DecisionCoordinator` always marks `layer3_executes_actuator=false`, and `FeedbackRouter` always marks `actuator_route=false`; actual actuator commands belong outside Layer 3.

## 83. A* report-harness boundary

A* route selection/replanning in `run_scenario_report.sh` is only a stimulus and verification mechanism for Layer 3 and is not a functional component of the seven-layer TDDT architecture.

## 84. Fast/Meso/Slow interpretation

The canonical package uses `3` Fast records per Meso aggregation and `2` Meso windows per Slow aggregation; change `meso_fast_steps` and `slow_meso_windows` to configure different aggregation ratios without changing the Layer-3 architecture.

## 85. External Twin operation variables

MESA/Wing operation-specific signal names, units, frames, and semantics are not duplicated as a hard-coded Layer-3 table because `SignalContractRegistry` reads the authoritative operation signature and `signal_metadata` directly from the supplied Layer-2 FMUs.

## 86. External Climate variables

Climate options not explicitly normalized as physical quantities are passed only when recognized by `normalize_climate_request`; consult the exact Climate package `HOW_USAGE.md` for Climate-internal switches beyond the Layer-3 boundary listed here.

---

# Part XVIII — Public module index

| Module | Public API role |
|---|---|
| `layer3.config` | Configuration dataclasses, YAML loading, path resolution, thresholds, and dependency roots. |
| `layer3.runtime` | Real FMU/Climate execution, strict contracts, actual cross-domain coupling, and one-step orchestration. |
| `layer3.engine` | Layer 3.1/3.2/3.3 packet-mode network engine, scheduler, aggregation, policy, commit, and rollback. |
| `layer3.models` | Serializable data models for aligned state, STD, edges, guidance, Slow knowledge, snapshots, and step results. |
| `layer3.alignment` | Time alignment, canonical Twin adapters, and STD construction. |
| `layer3.weights` | Epistemic Twin weight computation. |
| `layer3.topology` | Dynamic/mandatory topology selection, Top-B, candidate generation, and commit. |
| `layer3.coupling` | Typed coupling computation/matrix construction and Phi-effect planning. |
| `layer3.consistency` | Generic observation/constraint registry and Center-of-Consistency solve. |
| `layer3.stability` | Certified-Jacobian or diagnostic stability monitoring. |
| `layer3.emergence` | Emergence counterfactual and generic hidden-loop/LCI monitoring. |
| `layer3.aggregation` | Fast→Meso and Meso→Slow evidence aggregation. |
| `layer3.knowledge` | CRP matching, SARG selection/deviation, and CRP histogram. |
| `layer3.guidance` | Meso reference guidance, Slow policy update, and safe structural commit. |
| `layer3.management` | Twin registry, health, feedback/decision routing, versioning, provenance, and anti-chattering. |
| `layer3.scheduler` | Explicit Fast/Meso/Slow clock and boundary management. |
| `layer3.contracts` | FMU/Climate signal contract discovery, strict normalization, and output envelopes. |
| `layer3.tdoc_adapter` | TDOC unit/frame/semantic/time/geodesy/aviation conversion gateway. |
| `layer3.boulder_runtime` | Boulder terrain/map/CRP runtime sampling. |
| `layer3.dependency` | External dependency/API/dataset validation and capability invocation. |
| `layer3.stores` | JSONL Fast/Slow stores and atomic snapshot persistence. |
| `layer3.objectives` | Non-actuating Fast/Meso/Slow objective registry and achievement accounting. |
| `layer3.astar_guidance` | **Test/report-only** A* route-planning harness and path helpers. |
| `layer3.scenario_report` | **Test/report-only** real three-Twin scenario execution and 2D/3D report generation. |
| `layer3.cli` | `run-request`, `preflight`, and `demo` command-line entry points. |

---

# Part XIX — Canonical output interpretation

A healthy Layer-3 run may still report `coc_status="partial_solved"`, `consistency_margin=null`, or `consistency_region.inside=null` when complete cross-domain consistency evidence is unavailable; these values are intentionally not replaced with a false perfect-consistency result.

A successful A* test/report-harness arrival must not be interpreted as proof of actuator-level safety, because the harness is designed only to exercise Layer 3 and to measure objective/network behavior while the normative seven-layer architecture keeps planning/decision/execution responsibilities in their appropriate layers.

---

# Part XX — Exhaustive public-symbol appendix

This appendix lists every public top-level class/function exported by the `layer3` source modules, including low-level helpers that most applications should not call directly.

## 87. Configuration dataclasses

| Symbol | Definition and use |
|---|---|
| `TimeConfig` | Dataclass holding Fast/Meso/Slow timing, mission epoch, and per-Twin freshness-decay parameters. |
| `AlignmentConfig` | Dataclass holding packet quality/validity/freshness thresholds and strict TDOC alignment switches. |
| `NetworkConfig` | Dataclass holding CoC, CRP, topology, coupling, health, hidden-loop, and edge parameters. |
| `PlannerConfig` | Dataclass holding **test/report-only** A* scenario settings and objective budgets. |
| `PathsConfig` | Dataclass holding external dependency paths and Layer-3 persistence locations. |
| `Layer3Config` | Top-level configuration combining timing, alignment, network, planner, paths, policy, objectives, and runtime switches. |

`TimeConfig.freshness_lambda_per_s` is the complete per-Twin map of exponential freshness decay coefficients used by `TimeSynchronizer/STDAlignment`.

## 88. Alignment public symbols

### `TimeAlignmentResult`

| Field | Definition and use |
|---|---|
| `source_time_s` | Packet timestamp converted to common mission-elapsed seconds. |
| `age_s` | Packet age relative to the current Layer-3 reference time. |
| `warning` | Optional alignment warning such as future/stale timestamp interpretation. |

### `TimeSynchronizer`

| Method | Definition and use |
|---|---|
| `to_elapsed(timestamp)` | Converts numeric/ISO/common timestamp input into mission-elapsed seconds. |
| `align(packet, reference_time_s)` | Returns source time/age/alignment warning for one Layer-2 packet. |

### `STDAlignment`

| Method | Definition and use |
|---|---|
| `align_packet(packet, reference_time_s)` | Applies time alignment, strict contract/canonical adapter mapping, gate scores, uncertainty, and provenance to one packet. |
| `build_std(packets, reference_time_s, ...)` | Builds one `SharedTransDomainState` from all supplied Twin packets and shared context/constraints/risks/objectives. |

## 89. Dependency public symbols

### `DependencySpec`

| Field | Definition and use |
|---|---|
| `key` | Stable dependency key such as Twins, Climate, TDOC, SARG, or Boulder. |
| `root` | Resolved filesystem root for the dependency. |
| `expected_basename` | Expected package-directory basename used by validation. |
| `required` | Marks whether validation failure must fail strict startup. |

### `DependencyRegistry.write_capabilities(path)`

`path` is the destination JSON path receiving the current machine-readable capability report.

## 90. Management public symbols

### `ProvenanceManager.record(kind, payload)`

`kind` identifies the provenance event and `payload` is appended as a JSONL object to `paths.provenance_log`.

### `HealthManager.evaluate(registry_ok, dependency_ok, tdoc_ok, gate_fraction)`

| Argument | Definition and use |
|---|---|
| `registry_ok` | Indicates whether required Twin packets/contracts are valid. |
| `dependency_ok` | Indicates whether external package/API/dataset validation is healthy. |
| `tdoc_ok` | Indicates whether TDOC has zero active conversion failures. |
| `gate_fraction` | Fraction of aligned Twin representations passing their Layer-3.1 gates. |

The output contains `mode`, `score`, each component flag, and `gate_fraction`, with mode selected from normal/degraded/hold-last-safe behavior.

### `FeedbackRouter.route(std, mismatch, stability, hidden_loop)`

This method returns diagnostic feedback destinations for alignment, trans-domain consistency, stability, or hidden-loop issues and always sets `actuator_route=false`.

### `DecisionCoordinator.route(prediction, action)`

This method packages prediction/action candidates for Layer 5 and always sets `layer3_executes_actuator=false`.

### `VersionManager`

| Method | Definition and use |
|---|---|
| `commit(policy, reason=..., safe=True)` | Makes a policy active, optionally updates the safe rollback copy, records version history, and persists it. |
| `rollback(reason=...)` | Restores the last safe policy and records the rollback event. |
| `snapshot()` | Returns active/safe version identifiers and history length. |

### `AntiChatteringManager.allow(topology_changes)`

This method returns `(allowed, reason)` after limiting structural changes to `chatter_max_changes_per_window`.

## 91. Store public symbols

### `JSONLStore`

```python
store = JSONLStore(path)
store.append(record)
```

`path` is the JSONL destination and `record` is serialized/appended as one line.

### `SnapshotStore`

```python
store = SnapshotStore(directory)
path = store.write(fast_index, snapshot)
```

`directory` stores snapshot JSON files, `fast_index` identifies the file, and `snapshot` is the serialized network snapshot.

## 92. Scenario artifact dataclass — test/report only

### `ScenarioArtifacts`

| Field | Definition and use |
|---|---|
| `output_dir` | Root directory containing all generated scenario artifacts. |
| `result_json` | Path to full nested scenario result JSON. |
| `summary_json` | Path to scenario summary JSON. |
| `timeseries_csv` | Path to flattened per-Fast-tick CSV. |
| `report_3d_html` | Path to standalone Plotly 3D report. |
| `report_2d_html` | Path to standalone Plotly 2D report. |

`ScenarioArtifacts.to_dict()` converts all artifact paths into a JSON-serializable map.

## 93. CLI handler symbols

| Function | Definition and use |
|---|---|
| `cmd_run_request(args)` | Implements the `run-request` subcommand for one real runtime step. |
| `cmd_preflight(args)` | Implements the dependency/API/dataset preflight subcommand. |
| `cmd_demo(args)` | Implements the repeated Fast-tick demo subcommand. |
| `main()` | Parses CLI arguments, selects a subcommand, and returns its process exit code. |

These handlers are public Python symbols but normal users should call the CLI rather than importing them directly.

## 94. Utility functions

| Function | Definition and use |
|---|---|
| `clamp(value, lo, hi)` | Returns `value` clipped to inclusive lower/upper numeric bounds. |
| `finite(value)` | Returns whether a value can be interpreted as a finite number. |
| `safe_float(value, default)` | Converts a value to finite float and returns `default` when conversion fails or is non-finite. |
| `mean(values, default)` | Returns the arithmetic mean of usable values or `default` when none exist. |
| `rms(values, default)` | Returns root-mean-square of usable values or `default` when none exist. |
| `norm3(v)` | Returns Euclidean norm of a three-component vector. |
| `jsonable(obj)` | Recursively converts dataclasses/arrays/objects into JSON-compatible values. |
| `write_json(path, obj)` | Atomically writes strict JSON with non-finite values disallowed. |
| `append_jsonl(path, obj)` | Appends one strict JSON object as one JSONL record. |
| `sha256_file(path)` | Returns lowercase SHA-256 hex digest of a file. |
| `parse_iso(value)` | Parses supported ISO-8601 timestamp text into a Python datetime. |
| `covariance(samples)` | Computes sample covariance for numeric sample rows. |
| `recursive_numeric_mean(dicts)` | Recursively computes means for matching numeric fields across dictionaries. |

## 95. Remaining public model serialization

Every model dataclass (`AlignedTwinState`, `SharedTransDomainState`, `MesoGuidance`, `SlowKnowledge`, `NetworkSnapshot`, `StepResult`, `ObjectiveResult`, `AStarPath`, and `ScenarioArtifacts`) provides `to_dict()` when defined so its current state can be written to JSON/report artifacts.

---

# Part XXI — Final architectural statement about A*

The A* code is deliberately packaged next to Layer 3 because it is a repeatable way to stimulate terrain, wind, risk, uncertainty, Twin coupling, Fast/Meso/Slow aggregation, objective accounting, and graphical evidence in one test.

It does **not** mean A* belongs to Layer 3, and production architecture should place operational route planning/decision responsibilities in the appropriate higher layers while Layer 3 remains responsible for trans-domain fusion, consistency, dynamic coupling, aggregation, and supervisory network evidence.

## 96. `CRPHistogram`

### `CRPHistogram.from_events(events)`

`events` is a list of Meso events, and the method returns a `{crp_id: count}` map summarizing how often each CRP cluster occurred across the supplied events.
