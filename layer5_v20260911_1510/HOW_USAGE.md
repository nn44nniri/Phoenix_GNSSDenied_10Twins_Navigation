> **STAGE-5 NATIVE PILOT AUTHORITY UPDATE (2026-10-09)**: This standalone source release intentionally blocks `ONLINE_JSBSIM` native pilot `FINAL`/`layer6_package` until an independently verified ArduPilot controller replay provider exists. Historical positive online examples in this document describe an earlier model-only simulation path and are **not flight authorization**. See `README_STAGE5_REPAIR_AND_SITE_VALIDATION_FA.md`.

# HOW_USAGE — TDDT Dynamic N-Twin Layer 5

**Package:** `layer5_v20260911_1510`  
**Python:** `>=3.10`  
**CLI:** `tddt-layer5` or `python -m layer5.cli`  
**Primary public exports:** `Layer5Config`, `Layer5Engine`, `Layer5Result`  
**Runtime formalism:** `Formalism_layer5_v4` with `TDDT_Dynamic_NTwin_Layer5_details_FA_v2.md` as the base Layer-5 document.

This file documents the executable API and data contracts actually shipped in `layer5_v20260911_1510`; it does not assume capabilities that are absent from the source or validation gates.

## 1. What Layer 5 does

Layer 5 consumes Layer-4 verified candidate evidence, applies integrity/freshness and admissibility gates, adapts decision policy/guidance, performs verification-preserving qLPV correction, normalizes and ranks existing candidates lexicographically, computes decision confidence and operational authority, applies PSF/RTA/fallback, builds provenance and an optional Layer-6 package, and streams OFFLINE_SE experience into SS/SETD KStore.

Layer 5 does **not** generate a new Pareto front, commit `W/K/G`, retrain Twin models, call JSBSim in OFFLINE_SE, or write PWM directly.

### 1.1 Fixed architecture invariants

| Invariant | Executable behavior |
|---|---|
| Layer 4 does not actuate | `actuator_command` must be `false`. |
| Layer 4 does not commit the network | `network_commit` must be `false`. |
| Full-fidelity evidence is external | Layer 5 validates Layer-4 verification metadata but does not run full-fidelity simulation itself. |
| Recommendation ≠ Decision ≠ ControlAction | The three objects are stored separately in `Layer5Result`. |
| First MPC move only | Only `corrected_actions[0]` can become `ControlAction.first_move`. |
| Decision safety ≠ execution safety | Layer 6 must revalidate actuator/range/unit/timing/health/acknowledgment/gateway. |
| Online training is forbidden in Layer 5 | `ONLINE_JSBSIM` loads SETD and emits evidence; it does not start another training episode. |
| PT_LIB is external-only | `TDDT_PTLIB_ROOT` is the only PT_LIB root accepted; no PT_LIB source/archive is bundled or placed in `PYTHONPATH`. |
| KStore hot-path RAM is bounded | Fast experience uses bounded deques and segmented/transactional persistence outside the hard decision path. |

## 2. Package layout

```text
layer5_v20260911_1510/
├── configs/configuration_phoenix.yaml
├── configs/environment.sh
├── examples/layer4_result_unverified_example.json
├── examples/layer4_result_verified_TEST_FIXTURE.json
├── resources/phoenix_drone_v3.yaml
├── resources/qlpv_model_contract.json
├── resources/kstore_record_schema.json
├── resources/ss_kstore_manifest_schema.json
├── resources/setd_package_manifest_schema.json
├── src/layer5/*.py
├── tests/test_layer5.py
├── run_demo.sh
├── run_tests.sh
└── HOW_USAGE.md
```

## 3. Installation and import

```bash
cd layer5_v20260911_1510
python -m pip install -e .
source configs/environment.sh
```

Required direct Python dependencies are `numpy>=1.24` and `PyYAML>=6.0`; PT_LIB and its own dependencies are external deployment dependencies and are intentionally not vendored by Layer 5.

Without installation, the package can be invoked with `PYTHONPATH=src python -m layer5.cli ...`.

## 4. Environment variables

Environment values have precedence over same-named `paths.*` YAML values when `Layer5Config.env_path(NAME)` is used.

| Variable | Default from `environment.sh` | Definition and use |
|---|---|---|
| `TDDT_TWINS_ROOT` | `/media/p1/DigitalTwin/TDDT_navigation/layer2/navigation_simulator/code/TDDT_Dynamic_NTwin/layer2_common` | Layer-2 navigation/flight Twin package root reported by preflight and available to OFFLINE_SE callback integration. |
| `TDDT_CLIMATE_ROOT` | `/media/p1/DigitalTwin/TDDT_navigation/layer2/climate/code/TDDT_Dynamic_NTwin/climate_twin_v20260824_0945` | Climate Twin package root reported by preflight and available to the registered Climate callback. |
| `TDDT_UNIT_ADAPTER_ROOT` | `/media/p1/DigitalTwin/TDDT_navigation/adapter/code/TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0914` | External TDOC adapter root used by `TDOCManager` for unit/frame/time/semantic/covariance authority. |
| `TDDT_BOULDER_ROOT` | `/media/p1/DigitalTwin/TDDT_navigation/datasets/CRP_map/code/boulder_multilayer_map_builder_v20260814_1215` | Deployment root used by the shell script to derive `TDDT_MAP_ROOT`; Layer-5 reference resolution itself uses supplied metadata rather than scanning this root. |
| `TDDT_SARG_PACKAGE_ROOT` | `/media/p1/DigitalTwin/TDDT_navigation/datasets/SARG/code/SARG_v20260821_0945` | Deployment root used by the shell script to derive `TDDT_SARG_ROOT`. |
| `TDDT_LAYER3_ROOT` | `/media/p1/DigitalTwin/TDDT_navigation/layer3/code/layer3_v20260907_0608` | Layer-3 package root reported by preflight and added to deployment `PYTHONPATH`. |
| `TDDT_LAYER4_ROOT` | `/media/p1/DigitalTwin/TDDT_navigation/layer4/code/layer4_v20260907_0608` | Layer-4 package root reported by preflight and added to deployment `PYTHONPATH`; serialized JSON execution does not require live Layer-4 import. |
| `TDDT_PTLIB_ROOT` | `unset` | External-only `pt_lib_v20260907_0608` root required for ONLINE_JSBSIM environment dispatch; the adapter rejects incomplete roots or imports resolving elsewhere. |
| `TDDT_LAYER5_ROOT` | `unset` | Future/deployment placeholder exported by the shell script and not consumed by current Layer-5 runtime. |
| `TDDT_LAYER6_ROOT` | `unset` | Future/deployment placeholder exported by the shell script and not consumed by current Layer-5 runtime. |
| `TDDT_LAYER7_ROOT` | `unset` | Future/deployment placeholder exported by the shell script and not consumed by current Layer-5 runtime. |
| `TDDT_SARG_ROOT` | `$TDDT_SARG_PACKAGE_ROOT/generated/SARG` | Derived SARG reference root for surrounding deployment; current Layer-5 resolver consumes supplied reference descriptors. |
| `TDDT_MAP_ROOT` | `$TDDT_BOULDER_ROOT/outputs/region_v1_map` | Derived map root used to derive `TDDT_CRP_ROOT` in the shell environment. |
| `TDDT_CRP_ROOT` | `$TDDT_MAP_ROOT/CRP` | Derived CRP reference root for surrounding deployment; current Layer-5 resolver consumes supplied reference descriptors. |
| `TDDT_ORCHESTRATOR_ROOT` | `current package directory` | Resolved by `environment.sh` to the Layer-5 package root and used in `PYTHONPATH` and the default KStore path. |
| `TDDT_KSTORE_ROOT` | `$TDDT_ORCHESTRATOR_ROOT/runtime/kstore` | Primary FILE/DB KStore root and highest-precedence location for SS/SETD persistence. |
| `PYTHONPATH` | `$TDDT_ORCHESTRATOR_ROOT/src:...` | Adds Layer 5, Layer 3, Layer 4, Twins, Climate and TDOC source paths; PT_LIB is intentionally excluded and is inserted only by the guarded PT_LIB adapter. |

### 4.1 PT_LIB root contract

`TDDT_PTLIB_ROOT` must contain all of the following files under the exact selected root:

```text
$TDDT_PTLIB_ROOT/pt_lib/__init__.py
$TDDT_PTLIB_ROOT/pt_lib/config.py
$TDDT_PTLIB_ROOT/pt_lib/controller.py
$TDDT_PTLIB_ROOT/pt_lib/lifecycle.py
$TDDT_PTLIB_ROOT/config/pt_lib_sitl.yaml
```

Already-loaded `pt_lib` modules from another filesystem location are rejected; the adapter does not fall back to a globally installed or vendored copy.

## 5. CLI reference — all commands and switches

General help:

Argparse automatically provides `-h` / `--help` at the root parser and on every subcommand; it prints usage for that parser and exits without running Layer 5.

```bash
tddt-layer5 --help
# or
python -m layer5.cli --help
```

### 5.1 `preflight`

```bash
tddt-layer5 preflight [--config CONFIG] [--output OUTPUT] [--strict-external]
```

| Switch | Required | Format/default | Definition and use |
|---|---:|---|---|
| `--config` | no | path; default `configs/configuration_phoenix.yaml` | Selects the Layer-5 YAML configuration. |
| `--output` | no | JSON file path | Writes the full preflight result atomically in addition to printing it. |
| `--strict-external` | no | boolean flag; default false | Requires TDOC API availability for `ok=true`; other external package roots remain mode-dependent and are reported. |

Exit code is `0` when preflight `ok=true` and `2` when preflight `ok=false`.

Preflight output top-level fields:

| Field | Type | Definition and use |
|---|---|---|
| `ok` | bool | Overall core-resource and optional strict-external result. |
| `core_resources_ok` | bool | Indicates required documents and core components are present. |
| `tdoc` | object | TDOC probe result with root/version/missing symbols/error. |
| `external_dependencies` | object | Per-root configured/ok/missing status for Layer4/Layer3/Twins/Climate/PTLIB. |
| `phoenix` | object | Phoenix source profile, actuator limits and validation-gate status. |
| `qlpv` | object | qLPV model/calibration/binding/non-zero-correction authorization status. |
| `documents` | object | Presence flags for required embedded reference documents. |
| `components` | object | Implementation coverage flags and immutable false architecture flags. |
| `compute_profile` | object | Resolved EDGE profile plan and enabled compute features. |
| `knowledge_store` | object | KStore backend/root/layout/capacity/health/recovery status. |
| `offline_environment` | object | Registration/readiness status of the three OFFLINE_SE Twin callbacks. |
| `strict_external` | bool | Echo of the strict-external request. |
| `deployment_note` | string | Fail-closed deployment note for unvalidated advanced Phoenix modes. |

### 5.2 `run-layer4`

```bash
tddt-layer5 run-layer4 \
  --input LAYER4_RESULT.json \
  [--config CONFIG] \
  [--output OUT.json] \
  [--learning-mode OFFLINE_SE|ONLINE_JSBSIM] \
  [--human-approval] [--human-approver ID] \
  [--knowledge-refs REFS.json] [--policy-update UPDATE.json] \
  [--requested-mode AUTO|SUPERVISED|ADVISORY|HOLD] \
  [--execute-environment]
```

| Switch | Required | Format/default | Definition and use |
|---|---:|---|---|
| `--config` | no | path; default package config | Selects the Layer-5 YAML configuration. |
| `--input` | yes | JSON path | Serialized Layer-4 result consumed as the decision input. |
| `--output` | no | JSON path; default `runtime/layer5_result.json` | Atomically writes the full `Layer5Result.to_dict()` object. |
| `--learning-mode` | no | `OFFLINE_SE` or `ONLINE_JSBSIM` | Overrides `lifecycle.learning_mode` for this cycle. |
| `--human-approval` | no | flag; default false/config | Supplies human approval to operational/governance logic. |
| `--human-approver` | no | string identifier | Records the human approver identifier in provenance when supplied. |
| `--knowledge-refs` | no | JSON path | Supplies explicit versioned/hashed CRP/SARG/TEP reference descriptors. |
| `--policy-update` | no | JSON path | Supplies a bounded Layer-7-authorized policy delta for this cycle. |
| `--requested-mode` | no | `AUTO|SUPERVISED|ADVISORY|HOLD` | Overrides the configured requested mode for this cycle; HOLD and ADVISORY are hard requests, while AUTO/SUPERVISED still pass confidence/risk logic. |
| `--execute-environment` | no | flag; default false | After FINAL=true, dispatches to three registered Layer-2 callbacks in OFFLINE_SE or PT_LIB/JSBSim in ONLINE_JSBSIM. |

The command returns exit code `0` when the CLI cycle completes, including a valid fail-closed `HOLD/fallback` result; uncaught configuration/runtime exceptions are not converted into a special success code.

### 5.3 `demo`

```bash
tddt-layer5 demo [--config CONFIG] [--input INPUT.json] [--output OUTPUT.json]
```

| Switch | Required | Format/default | Definition and use |
|---|---:|---|---|
| `--config` | no | path | Selects the YAML configuration. |
| `--input` | no | default `examples/layer4_result_unverified_example.json` | Selects the demonstration Layer-4 result. |
| `--output` | no | default `runtime/demo_result.json` | Writes the full Layer-5 result JSON. |

The shipped real/unverified demonstration is expected to fail closed to `HOLD` because it contains no full-fidelity verified candidate.

### 5.4 `kstore-finalize`

```bash
tddt-layer5 kstore-finalize [--config CONFIG] [--knowledge KNOWLEDGE.json]
```

| Switch | Required | Format/default | Definition and use |
|---|---:|---|---|
| `--config` | no | path | Selects KStore backend/root and Layer-5 policy/model metadata. |
| `--knowledge` | no | JSON object file | Merges extra user knowledge fields into the generated SETD knowledge payload before atomic commit. |

The CLI requires an active offline episode in the current engine process; if none exists it returns `{"ok":false,"reason":"no_active_offline_episode"}` and exit code `2`.

### 5.5 `verify-setd`

```bash
tddt-layer5 verify-setd [--config CONFIG]
```

This command verifies/recover-loads the currently committed SETD package and exits `0` when `load_setd().ok=true` or `2` otherwise.

### 5.6 `inspect-phoenix`

```bash
tddt-layer5 inspect-phoenix [--config CONFIG]
```

This command prints `PhoenixSpecialization.status()` and exits `0`; it is the fastest way to inspect source-profile hashes, actuator limits, motor constants and fail-closed validation gates.

## 6. Python entry points

### 6.1 Primary public import

```python
from layer5 import Layer5Config, Layer5Engine, Layer5Result

cfg = Layer5Config.from_yaml("configs/configuration_phoenix.yaml")
engine = Layer5Engine(cfg)
result = engine.run(layer4_result, learning_mode="OFFLINE_SE")
result_dict = result.to_dict()
```

Only `Layer5Config`, `Layer5Engine`, and `Layer5Result` are exported by `layer5.__all__`; the remaining public classes are imported from their submodules as documented below.

### 6.2 `Layer5Engine.run()` full signature

```python
run(
    layer4: dict[str, Any],
    learning_mode: str | None = None,
    human_approval: bool | None = None,
    human_approver: str | None = None,
    knowledge_refs: dict[str, Any] | None = None,
    now_s: float | None = None,
    policy_update: dict[str, Any] | None = None,
    execute_environment: bool = False,
    layer2_contexts: dict[str, dict[str, Any]] | None = None,
    requested_mode: str | None = None,
) -> Layer5Result
```

| Parameter | Type/units | Definition and use |
|---|---|---|
| `layer4` | mapping | Serialized Layer-4 result containing snapshot identity and candidate evidence. |
| `learning_mode` | string | `OFFLINE_SE` or `ONLINE_JSBSIM`; defaults to lifecycle.learning_mode. |
| `human_approval` | bool | Cycle-specific human approval; `None` uses operational.human_approval. |
| `human_approver` | string or null | Human identity written to decision provenance when supplied. |
| `knowledge_refs` | mapping or null | Explicit CRP/SARG/TEP descriptors; if absent the engine attempts to derive refs from Layer-4 provenance. |
| `now_s` | seconds since Unix epoch or caller clock | Optional clock used only by absolute snapshot freshness checks; `None` uses `time.time()`. |
| `policy_update` | mapping or null | Layer-7-authorized bounded policy delta; rejected if unauthorized, unversioned or above norm limits. |
| `execute_environment` | bool | Requests post-decision environment execution after FINAL=true. |
| `layer2_contexts` | mapping keyed by WingMPET/MESA_NAV/Climate | Per-Twin context passed only to registered OFFLINE_SE callbacks. |
| `requested_mode` | string or null | Cycle-specific `AUTO|SUPERVISED|ADVISORY|HOLD` request; `None` uses configuration. |

## 7. Layer-4 input JSON contract

### 7.1 Top-level fields

| Field | Required for normal path | Type/units | Definition and use |
|---|---:|---|---|
| `actuator_command` | yes | bool | Must be exactly false; true/missing when the boundary requirement is enabled rejects the envelope. |
| `network_commit` | yes | bool | Must be exactly false; true/missing when the boundary requirement is enabled rejects the envelope. |
| `snapshot_version` | yes | string | Immutable Layer-3/4 snapshot version that every candidate must match. |
| `snapshot_hash` | yes | string, normally SHA-256 | Immutable snapshot content hash that every candidate must match. |
| `snapshot_epoch_s` | conditional | Unix epoch seconds | Optional absolute timestamp used for max-decision-age freshness checking. |
| `provenance.snapshot_epoch_s` | conditional | Unix epoch seconds | Alternative location for the absolute snapshot time and takes part in freshness checking. |
| `candidates` | yes | array of candidate objects | Layer-4 candidate population from which Layer 5 can select; registry truncates to edge.candidates_max. |
| `verified_candidates` | yes for verified execution | array of objects containing candidate_id | Top-level verification registry; a candidate must appear here as well as carry executed/verified metadata. |
| `pareto_front` | optional | array of objects containing candidate_id | If non-empty, Layer4ContractAdapter filters candidates to IDs present in this upstream Pareto set. |
| `objective_weights` | optional | mapping objective→number | Optional direct Layer-5 decision weights before bounded processing and simplex normalization. |
| `guidance` | optional | mapping | Layer-3.3 guidance source consumed by PolicyAdapter. |
| `budget` | optional | mapping | Read-only upstream compute/budget context included in qLPV context/provenance. |
| `robust_summary` | optional | mapping | Read-only upstream robust-analysis context included in qLPV context. |
| `provenance` | optional | mapping | Carries knowledge references/guidance/Layer7 policy update/test-fixture flags and other upstream provenance. |

### 7.2 Candidate fields

| Field | Required for normal path | Type/units | Definition and use |
|---|---:|---|---|
| `candidate_id` | yes | non-empty string | Stable Layer-4 candidate identifier used by registry, ranking and provenance. |
| `snapshot_version` | yes/effective fallback | string | Candidate snapshot version; falls back to the top-level snapshot_version during adaptation. |
| `snapshot_hash` | yes/effective fallback | string | Candidate snapshot hash; falls back to the top-level snapshot_hash during adaptation. |
| `actions` | yes unless explicit logical-only flow is otherwise supplied | H×5 numeric array | Layer-4 hypothetical action sequence in `[delta_thrust_norm,delta_lift_norm,delta_pitch_rad,delta_yaw_rate_rad_s,delta_airspeed_m_s]` order. |
| `logical_actions` | recommended/required with unvalidated mapping | H×4 numeric array | Explicit Phoenix pilot-domain sequence `[aileron,elevator,throttle,rudder]`; accepted without guessing a 5D→4D mapping. |
| `provenance.phoenix_logical_actions` | alternative | H×4 numeric array | Alternative provenance location for explicit Phoenix logical actions. |
| `objective_vector` | yes for meaningful ranking | mapping objective→raw cost | Raw Layer-4/Layer-5 objective costs; Layer 5 enriches missing formal objectives and normalizes per invocation. |
| `normalized_objectives` | optional | mapping objective→[0,1] | Upstream normalized costs are accepted but are recomputed by ObjectiveNormalizer for solved candidates. |
| `network_trajectory` | yes for network admissibility | array of mappings | Predicted network sequence; each step should supply J_C and mu and may supply W/K/G. |
| `uncertainty or predicted_uncertainty` | optional but used by uncertainty gate | array of covariance matrices | Covariance sequence whose matrix traces are averaged for the Layer-5 uncertainty limit. |
| `feasible` | yes | bool | Layer-4 feasibility evidence required when admissibility.require_feasible=true. |
| `violation_probability` | yes/effective fallback | dimensionless probability | Candidate chance-risk value; falls back to chance_constraint_risk and is compared with alpha_risk. |
| `verified or candidate_verified` | yes | bool | Candidate-local verification flag that is necessary but not sufficient by itself. |
| `verification.executed` | yes | bool | Must be true to prove the full-fidelity verification procedure actually ran. |
| `verification.verified or verification.candidate_verified` | yes | bool | Must be true and agree with top-level verified_candidates for c.verified=true. |
| `verification.CVaR/cvar/cvar_risk` | conditional | scalar | Explicit CVaR evidence used when CVaR checking is active. |
| `tail_losses or verification.tail_losses` | conditional | array of numeric losses | Optional tail-loss samples from which a bounded CVaR estimate is computed if no explicit CVaR scalar exists. |
| `predicted_physical_states` | optional | array of state mappings | Phoenix physical state sequence used by scheduling and physical actuator tube checks. |
| `provenance.qlpv_initial_error` | conditional for calibrated non-zero correction | length-n numeric vector | Initial qLPV state-error vector whose dimension must match model A. |
| `provenance.qlpv_disturbance` | optional | H disturbance vectors | Explicit qLPV disturbances applied through model E when dimensions match. |
| `provenance.qlpv_chance_certificate` | required for non-zero correction | mapping | Explicit verified ε allocation proving corrected control still satisfies alpha_risk. |
| `provenance.test_fixture` | testing only | bool | When true, verification is forcibly rejected unless testing.allow_fixture_verification=true. |

### 7.3 Action orders and units

| Vector | Order | Units/domain |
|---|---|---|
| Layer-4 hypothetical action | `[delta_thrust_norm, delta_lift_norm, delta_pitch_rad, delta_yaw_rate_rad_s, delta_airspeed_m_s]` | dimensionless, dimensionless, rad, rad/s, m/s |
| Phoenix logical/pilot command | `[aileron_domain, elevator_domain, throttle_domain, rudder_domain]` | normalized `[-1,1]`, `[-1,1]`, `[0,1]`, `[-1,1]` |
| Local physical mixer result | `[left_elevon, right_elevon, left_motor, right_motor]` | rad, rad, normalized motor command `[0,1]`, normalized motor command `[0,1]` |
| Phoenix state scheduler | `[p_n_3,v_n_3,q_wxyz_4,omega_body_3,omega_L,omega_R,delta_L,delta_R,SOC]` | physical units are defined by the Phoenix state source; rotor speed is rad/s, elevons are rad, SOC is dimensionless |

`ControlAction.first_move` and `Layer6ActionPackage.command` remain the **pilot-domain 4-vector**; `actuator_targets` names the affected physical devices but does not redefine the command ordering.

### 7.4 Minimal production-shaped input example

```json
{
  "actuator_command": false,
  "network_commit": false,
  "snapshot_version": "L3-SNAPSHOT-001",
  "snapshot_hash": "<snapshot-content-hash>",
  "verified_candidates": [{"candidate_id": "C1"}],
  "pareto_front": [{"candidate_id": "C1"}],
  "candidates": [{
    "candidate_id": "C1",
    "snapshot_version": "L3-SNAPSHOT-001",
    "snapshot_hash": "<same-snapshot-content-hash>",
    "actions": [[0.0, 0.0, 0.0, 0.0, 0.0]],
    "logical_actions": [[0.1, -0.05, 0.55, 0.0]],
    "objective_vector": {"mission": 1.0, "time": 1.0, "energy": 0.5, "risk": 0.02},
    "network_trajectory": [{"J_C": 0.02, "mu": 0.9, "W": {}, "K": {}, "G": {}}],
    "uncertainty": [[[0.1, 0.0], [0.0, 0.1]]],
    "feasible": true,
    "violation_probability": 0.02,
    "candidate_verified": true,
    "verification": {"executed": true, "verified": true},
    "provenance": {"source": "Layer4 full-fidelity verification"}
  }]
}
```

The example shows field shape only; production verification evidence must originate from the actual Layer-4 verification pipeline rather than hand-edited JSON.

## 8. Knowledge reference input format

`knowledge_refs` can contain `CRP`, `SARG`, and `TEP`; CRP/SARG are one descriptor each, while TEP may be a list, one descriptor, or a dictionary keyed by Twin name.

### 8.1 CRP/SARG descriptor

```json
{
  "id": "reference-id",
  "version": "reference-version",
  "hash": "<sha256-or-versioned-hash>",
  "snapshot_version": "optional-compatible-snapshot-version",
  "snapshot_hash": "optional-compatible-snapshot-hash",
  "guidance": {"objective_weights": {"risk": 2.0}},
  "lookup": "ID",
  "timestamp": 0.0,
  "evidence_type": "reference",
  "provenance": {}
}
```

| Field | Type | Definition and use |
|---|---|---|
| `id/ref_id` | string | Reference identifier required when hashed-reference enforcement is enabled. |
| `version` | string | Dataset/reference version required when hashed-reference enforcement is enabled. |
| `hash/sha256` | string | Reference integrity hash required when hashed-reference enforcement is enabled. |
| `snapshot_version` | string/null | If supplied, must equal the Layer-4 snapshot version. |
| `snapshot_hash` | string/null | If supplied, must equal the Layer-4 snapshot hash. |
| `guidance` | mapping | Read-only derived guidance, including optional objective_weights, forwarded without raw dataset scanning. |
| `lookup` | string | Reference lookup method label stored in the resolved descriptor; default is `ID`. |
| `timestamp` | number/null | Reference dataset timestamp stored for provenance. |
| `evidence_type` | string/null | Evidence classification stored with the resolved descriptor. |
| `provenance` | mapping/null | Reference provenance stored read-only. |

### 8.2 TEP descriptor

```json
{
  "TEP": {
    "MESA_NAV": {
      "id": "tep-mesa",
      "version": "v1",
      "hash": "<hash>",
      "source_layer": "Layer2",
      "coverage": 0.95,
      "derivatives": {"U": {}, "Q": {}, "V": {}, "R": {}}
    }
  }
}
```

| TEP-only field | Type | Definition and use |
|---|---|---|
| `twin` | string/null | Optional Twin name; dictionary-key form automatically supplies it. |
| `source_layer` | string | Must be `Layer2`, `Layer 2`, or `L2` when `knowledge.require_tep_layer2_provenance=true`. |
| `coverage` | numeric/null | Optional coverage score compared with `knowledge.tep_coverage_min`. |
| `derivatives` | mapping | Read-only TEP-derived `U/Q/V/R/...` metadata consumed without rewriting raw TEP. |

A low-coverage TEP or snapshot-incoherent reference makes `use_for_normal_decision=false`, causes lifecycle fail-closed behavior, and creates Layer-7 evidence metadata.

## 9. Layer-7 policy update format

```json
{
  "authorized_by_layer7": true,
  "version": "L7-policy-delta-v2",
  "delta": {
    "risk_bias": 0.02,
    "energy_bias": -0.01,
    "uncertainty_bias": 0.00
  }
}
```

| Field | Type | Definition and use |
|---|---|---|
| `authorized_by_layer7` | bool | Must be exactly true or the update is rejected. |
| `version` | non-empty string | Version identifier required for accepted online adaptation. |
| `delta` | mapping | Numeric parameter changes filtered to `policy.allowed_online_update_keys`. |
| `delta.<key>` | float | Each accepted key contributes to Euclidean norm and is projected into `policy.safe_parameter_bounds.<key>`. |

The total Euclidean norm of accepted delta values must be `<= policy.online_delta_max`; Layer 5 applies the bounded parameters for decision logic but does not persist a new online SETD by itself.

## 10. Guidance, decision weights and active constraints

PolicyAdapter searches guidance in this order: `layer4.guidance`, `layer4.provenance.knowledge.guidance`, `layer4.provenance.knowledge.Gamma`, then `layer4.provenance.guidance`.

Decision-weight sources are the configured `objectives.guidance_weights`, optional verified SETD prior, direct `provenance.knowledge.objective_weights` or top-level `objective_weights`, Meso/MRG guidance, and Slow guidance; the final nonnegative `beta_dec` mapping is always normalized so its values sum to `1.0`.

`epistemic_weights_read_only` contains upstream Twin/network `W` values and is intentionally separate from `decision_weights`; Layer 5 never commits `W`.

| Active constraint key | Enforced where | Definition and use |
|---|---|---|
| `risk_max` | candidate policy gate | Rejects a candidate whose violation probability exceeds the supplied bound. |
| `J_C_max` | candidate policy gate | Rejects a candidate whose peak J_C exceeds the supplied bound. |
| `mu_min` | candidate policy gate | Rejects a candidate whose minimum μ falls below the supplied bound. |
| `throttle_max` | PSF | Rejects a pilot command whose throttle element exceeds the supplied bound. |
| `abs_rudder_max` | PSF | Rejects a pilot command whose absolute rudder element exceeds the supplied bound. |
| any other key | forwarded to Layer 6 | Unknown constraints are retained for execution-level revalidation and are not silently interpreted by Layer 5. |

## 11. Learning modes and environment execution

### 11.1 `OFFLINE_SE`

`OFFLINE_SE` is the single-episode learning route; Layer 6/JSBSim calls are always false, and optional `execute_environment=True` requires all three registered Layer-2 callbacks.

```python
engine = Layer5Engine.from_yaml("configs/configuration_phoenix.yaml")

engine.register_layer2_twin_adapter("WingMPET", wing_step)
engine.register_layer2_twin_adapter("MESA_NAV", mesa_step)
engine.register_layer2_twin_adapter("Climate", climate_step)

result = engine.run(
    layer4_result,
    learning_mode="OFFLINE_SE",
    execute_environment=True,
    layer2_contexts={
        "WingMPET": {"mission": "..."},
        "MESA_NAV": {"state": "..."},
        "Climate": {"time": "..."},
    },
)
```

Each callback signature is `callback(action_package: dict, context: dict) -> Any`; `action_package` contains `command`, `decision_id`, and `candidate_id`.

### 11.2 `ONLINE_JSBSIM`

`ONLINE_JSBSIM` requires a valid SETD when `lifecycle.setd_required_online=true`; optional environment execution uses `PTLibJSBSimAdapter` and preserves semantic separation between `sensor_observation`, `environment_truth`, and `simulator_event`.

```python
from layer5.environment import PTLibJSBSimAdapter

adapter = PTLibJSBSimAdapter(cfg)
engine.set_online_environment_adapter(adapter)
result = engine.run(
    layer4_result,
    learning_mode="ONLINE_JSBSIM",
    execute_environment=True,
)
adapter.close()
```

PT_LIB receives only the bounded logical pilot-domain `[a,e,t,r]` command; Layer 5 exposes no direct PWM method.

## 12. Operational modes and commit behavior

| Resolved mode | How it is selected | `commit_authorized` behavior |
|---|---|---|
| `AUTO` | Confidence ≥ auto_threshold, risk ≤ auto_risk_max, and system authorization true, unless HOLD/ADVISORY was explicitly requested. | true |
| `SUPERVISED` | AUTO conditions fail but confidence ≥ supervised_threshold. | true only when human_approval=true |
| `ADVISORY` | Explicit ADVISORY request, or confidence ≥ hold_threshold but below supervised threshold. | always false |
| `HOLD` | Explicit HOLD request, or confidence < hold_threshold. | always false |

Current implementation detail: requesting `SUPERVISED` sets `human_required=true`, but it does not hard-force the resolved mode to SUPERVISED; sufficiently high confidence/low risk can still resolve to AUTO.

## 13. Decision confidence

`ConfidenceEngine.compute()` returns `(rho, components)` where `rho` is clipped to `[0,1]` and is distinct from Twin epistemic weights.

| Component | Meaning | Contribution |
|---|---|---|
| `q_delta` | Separation of the two leading candidates at the first lexicographic priority level that distinguishes them beyond that level's epsilon (L5-59a/b); lower-priority objectives cannot cancel this gap. | positive |
| `q_mu` | Minimum network margin quality, clipped to `[0,1]`. | positive |
| `q_FF` | Full-fidelity verification quality, `1` for verified selected candidate. | positive |
| `q_F` | Freshness quality from snapshot age, or `1` when no absolute epoch is supplied. | positive |
| `q_R` | Candidate risk normalized by alpha_risk. | negative |
| `q_U` | Mean covariance trace normalized by the configured uncertainty limit. | negative |
| `q_S` | Bounded sensitivity penalty. | negative |

Offline confidence is explicitly marked `offline_confidence_is_operational=false` in provenance.

## 14. Phoenix specialization

### 14.1 Physical and logical interfaces

| Name | Value/order | Definition and use |
|---|---|---|
| `PHYSICAL_ACTUATORS` | `left_elevon,right_elevon,left_motor,right_motor` | Physical devices affected by the Layer-5 command through ArduPlane allocation. |
| `LOGICAL_ORDER` | `aileron_domain,elevator_domain,throttle_domain,rudder_domain` | Four-dimensional pilot-domain qLPV/PSF/PT_LIB command. |
| `L4_ACTION_ORDER` | `delta_thrust_norm,delta_lift_norm,delta_pitch_rad,delta_yaw_rate_rad_s,delta_airspeed_m_s` | Five-dimensional Layer-4 hypothetical action order that must not be silently equated with the logical order. |
| `STATE_ORDER` | `p_n_3,v_n_3,q_wxyz_4,omega_body_3,omega_L,omega_R,delta_L,delta_R,SOC` | Declared Phoenix physical state contract used for specialization/scheduling context. |

### 14.2 Source-derived shipped limits

| Variable | Units | Shipped source-derived value/use |
|---|---|---|
| `elevon_max` | rad | Elevon joint magnitude limit from the Phoenix profile, approximately `0.53`. |
| `omega_max` | rad/s | Maximum rotor speed, `800`. |
| `k_T` | N/(rad/s)^2 | Motor thrust-law constant, `7.864e-6`. |
| `k_Q` | m | Reaction-torque moment constant, `0.023`, used as `±k_Q·thrust`. |
| `tau_up` | s | Motor acceleration first-order time constant, `0.016`. |
| `tau_down` | s | Motor deceleration first-order time constant, `0.020`. |
| `thrust_max` | N per motor | Source/profile maximum thrust used to cap `k_T·omega²`. |
| `RUDD_DT_GAIN` | dimensionless | Source ArduPlane differential-thrust gain; shipped source value is `0`, so direct DT yaw is not authorized. |

### 14.3 Validation gates

Non-zero physical qLPV correction requires a calibrated/bound qLPV model, a validated mixer with valid 2×2 shape, identified servo dynamics, identified ESC mapping, and an explicit chance certificate; missing evidence preserves the Layer-4 nominal sequence exactly.

Full-envelope authorization additionally requires validated aerodynamics, transition, servo, mixer and differential-thrust evidence; the shipped configuration remains forward-only/fail-closed.

## 15. qLPV NPZ model contract

Set `qlpv.model_file` to a NumPy `.npz` file satisfying `resources/qlpv_model_contract.json`.

| Array | Required | Shape/format | Definition and use |
|---|---:|---|---|
| `A` | yes | `(nx,nx)` or `(nvertex,nx,nx)` | State-transition matrix/matrices for qLPV state-error propagation. |
| `B` | yes | `(nx,4)` or `(nvertex,nx,4)` | Logical pilot-domain input matrix/matrices; the last dimension must be exactly four. |
| `calibrated` | yes | scalar/length-1 integer `1` | Calibration evidence flag required for non-zero correction. |
| `phoenix_profile_sha256` | yes | scalar/length-1 string | Must exactly match the loaded `phoenix_drone_v3.yaml` SHA-256 when binding match is required. |
| `airframe_binding_sha256` | yes | scalar/length-1 string | Must exactly match `PhoenixSpecialization.airframe_binding_hash()` when binding match is required. |
| `E` | no | disturbance matrix/matrices | Maps explicit candidate `qlpv_disturbance` vectors into state-error propagation. |
| `schedule_vertices` | required for nvertex>1 | length nvertex numeric array | Transition scheduling vertices used to interpolate A/B/E using `lambda_transition`. |

A non-zero correction also requires `qlpv_chance_certificate` in candidate provenance or verification:

```json
{
  "verified": true,
  "version": "certificate-v1",
  "epsilon": [0.01, 0.01, 0.02]
}
```

The sum of `epsilon`/`epsilons` must be `<= admissibility.alpha_risk`; otherwise the verification-preserving gate fails.

## 16. Safety, fallback and Runtime Assurance

`PredictiveSafetyFilter.filter()` requires the qLPV verification-preserving gate, Phoenix logical bounds, command-norm limit and recognized active constraints to pass; it never replaces Layer-6 device safety.

Fallback ladder construction is: configured preferred strategy first, then `lastSafe`, `conservative`, `hold`, and `emergency`, with duplicate names removed and only commands within pilot-domain bounds accepted.

`RuntimeAssurance.choose()` selects the advanced PSF command only when final preconditions are true and PSF gate is true; otherwise it returns the baseline-safe command with `fallback_used=true`.

## 17. KStore — SS/SETD persistence

### 17.1 Root precedence

KStore root selection is `TDDT_KSTORE_ROOT` environment → `paths.TDDT_KSTORE_ROOT` through `env_path()` → `knowledge.directory`; the shipped shell script sets `TDDT_KSTORE_ROOT` explicitly, so it normally has precedence.

### 17.2 FILE layout

```text
$TDDT_KSTORE_ROOT/
├── ACTIVE_EPISODE.json
├── OFFLINE_EPISODE_COMPLETED.json
├── MANIFEST.json
├── SETD_KSTORE.json                 # small pointer only
├── ss/
│   ├── SS_MANIFEST.json
│   ├── segments/segment_NNNNNN.jsonl
│   └── checkpoints/checkpoint_NNNNNNNN.json
├── setd/
│   ├── staging/
│   └── packages/SETD_<episode>_<timestamp>/
│       ├── header.json
│       ├── manifest.json
│       └── components/...
└── quarantine/
```

There is no global ever-growing `ss_kstore.jsonl`; FILE records rotate by both record count and bytes, and SETD values are split into semantic JSON shards or raw UTF-8 JSON byte shards when a single value cannot fit the byte budget.

### 17.3 EMBEDDED_DB layout

`knowledge.backend=EMBEDDED_DB` uses `$TDDT_KSTORE_ROOT/kstore.sqlite3` with WAL journaling and transactional `records`, `checkpoints`, and `manifests` tables; FILE-specific SETD sharding does not apply to this backend.

### 17.4 Persistent record envelope

| Field | Type/units | Definition and use |
|---|---|---|
| `seq` | integer ≥1 | Monotonic record sequence within the active episode. |
| `id_E` | string | Offline episode identifier. |
| `k` | integer | Cycle identifier; defaults to sequence when not supplied. |
| `t` | Unix epoch seconds | Persistence timestamp generated by KStore.append(). |
| `kind` | string | Record kind such as FAST_EXPERIENCE, MESO_AGGREGATE, SLOW_AGGREGATE or EPISODE_SUMMARY. |
| `payload` | any JSON-serializable value | Knowledge/experience payload. |
| `schema_version` | `KStore-record-v1` | Persistent record schema identifier. |
| `model_version` | string/null | Configured governance.model_set_id. |
| `data_version` | string/null | Knowledge/reference version supplied by the engine. |
| `h_payload` | 64-hex hash | SHA-256 of the logical payload. |
| `h_prev` | 64-hex/null | Hash-chain pointer to the previous committed record. |
| `provenance` | mapping | Decision/audit provenance associated with the record. |
| `record_hash` | 64-hex hash | SHA-256 over the record envelope excluding record_hash/state_commit. |
| `state_commit` | `COMMITTED` | Visibility marker proving the record is fully committed. |

### 17.5 KStore method sequence

```python
from layer5.knowledge import KStore

k = KStore(cfg)
episode_id = k.start_episode("E-001")
k.append({"state": "..."}, kind="FAST_EXPERIENCE", cycle=1)
k.checkpoint({"meso": "..."})
manifest = k.finalize({"decision_weights": {"risk": 0.7, "energy": 0.3}})
loaded = KStore(cfg).load_setd()
```

| Method | Input | Output | Definition and use |
|---|---|---|---|
| `open()` | none | status mapping | Returns current KStore status; it does not create a new episode. |
| `start_episode(episode_id=None)` | optional string | episode ID string | Starts/resumes the one allowed offline training episode and writes ACTIVE_EPISODE metadata. |
| `append(record, kind="FAST_EXPERIENCE", cycle=None, provenance=None, data_version=None)` | JSON-serializable mapping | committed record mapping | Hashes/chains and persists one critical record; queue overflow or byte-budget failure marks critical loss. |
| `checkpoint(summary, kind="EPISODE_SUMMARY")` | mapping | checkpoint mapping | Writes an atomic FILE checkpoint or transactional DB checkpoint. |
| `finalize(knowledge)` | mapping | root manifest mapping | Requires an active non-empty loss-free episode, verifies SS, publishes SETD atomically, and consumes the one offline episode. |
| `verify_ss()` | none | verification mapping | Verifies FILE segment hashes, segment chain, record hash chain and sequence; DB returns an immediate successful backend result. |
| `verify()` | none | verification mapping | Verifies current root manifest, SETD pointer/package and SS integrity. |
| `load_setd()` | none | mapping with ok/manifest/knowledge/recovery | Loads the current verified logical SETD, invoking recovery if the current pointer/manifest is damaged. |
| `recover()` | none | recovery mapping | Loads the newest committed verified FILE package or reports DB transactional state. |
| `compact()` | none | compact-summary mapping | Quarantines old SETD FILE package versions beyond retention and never collapses SS history into one file. |
| `status()` | none | status mapping | Reports backend/root/layout/capacities/health/faults/recovery and online-write invariants. |

### 17.6 SS/SETD manifest formats

`resources/ss_kstore_manifest_schema.json` defines `SS-KStore-manifest-v2` with `episode_id`, `last_sequence`, `last_hash`, `segments`, optional `checkpoint`, and `committed=true`.

Each SS segment descriptor stores `file`, `first_seq`, `last_seq`, `records`, `bytes`, `sha256`, and `prev_segment_sha256` so both record and segment chains can be verified.

`resources/setd_package_manifest_schema.json` defines `SETD-package-manifest-v2` with `package_id`, `state=COMMITTED`, `logical_content_sha256`, component descriptors, `layout=multi-file-sharded`, `raw_training_trajectory_in_setd=false`, and `loadable=true`.

`SETD_KSTORE.json` is only a pointer containing `package_id`, `manifest_file`, `manifest_sha256`, and `logical_content_sha256`; the logical knowledge object is reconstructed only after physical file hashes and logical component hashes verify.

## 18. Fast → Meso → Slow experience

One successful OFFLINE_SE decision cycle creates a `L5-fast-experience-v1` record after the hard decision/safety path; persistence failure is surfaced as a critical KStore fault rather than weakening safety.

| Fast-experience field | Type | Definition and use |
|---|---|---|
| `schema` | string | Fixed `L5-fast-experience-v1` schema label. |
| `snapshot_version` | string | Snapshot version associated with the selected candidate. |
| `snapshot_hash` | string | Snapshot hash associated with the selected candidate. |
| `candidate_id` | string | Selected candidate identifier. |
| `u_exec` | 4-vector | Advanced command or RTA-selected command recorded as experience. |
| `environment_executed` | bool | Indicates whether the requested environment dispatch actually occurred. |
| `environment_mode` | string | OFFLINE_SE or ONLINE_JSBSIM execution mode. |
| `objectives` | mapping | Enriched Layer-5 objective vector for the selected candidate. |
| `risk` | probability | Selected candidate violation probability. |
| `uncertainty` | scalar | Mean covariance trace from admissibility metrics. |
| `decision_confidence` | [0,1] | Layer-5 decision confidence. |
| `network` | mapping | Read-only J_C, μ, W_epi and K snapshot from the candidate network trajectory. |
| `Gamma` | mapping | Applied guidance package. |
| `Theta5` | mapping | Applied Layer-5 policy parameters/version. |
| `provenance` | mapping | Governance decision provenance. |
| `raw_dataset_scan` | false | Invariant stating Fast experience does not scan raw CRP/SARG/TEP datasets. |

Every `experience.fast_per_meso` Fast records produce one Meso aggregate and an MRG record; every `experience.meso_per_slow` Meso aggregates produce one Slow aggregate.

MRG fields are `kind`, `aggregate_index`, `CRP_ref`, `SARG_ref`, `objective_weights`, `risk_context`, `confidence_context`, `read_only`, and `sha256`; MRG uses only resolved reference guidance and does not scan raw datasets.

## 19. Layer-5 result output contract

`Layer5Engine.run()` always returns a `Layer5Result`; a fail-closed decision normally has `ok=true`, `operational_mode=HOLD`, `gates.FINAL=false`, `fallback.used=true`, and no control action.

### 19.1 Top-level `Layer5Result` fields

| Field | Type | Definition and use |
|---|---|---|
| `ok` | bool | Indicates the Layer-5 cycle produced a structured result; fail-closed HOLD is still a valid structured result. |
| `learning_mode` | string | Resolved OFFLINE_SE or ONLINE_JSBSIM route. |
| `operational_mode` | string | Resolved AUTO, SUPERVISED, ADVISORY or HOLD mode. |
| `snapshot_version` | string/null | Snapshot version used for the decision. |
| `snapshot_hash` | string/null | Snapshot hash used for the decision. |
| `recommendation` | object | Candidate ranking, per-candidate scores, tradeoff stages and evidence. |
| `decision` | object | Final decision identity, selected candidate, mode, confidence and approval state. |
| `control_action` | object/null | First-move pilot-domain action created only when FINAL=true. |
| `layer6_package` | object/null | Formal Layer5→Layer6 package emitted only in ONLINE_JSBSIM when FINAL=true. |
| `gates` | object | Detailed boundary/lifecycle/candidate/solver/safety/governance gate evidence. |
| `fallback` | object | Baseline-safe strategy/command and whether fallback was used. |
| `knowledge` | object | Resolved knowledge references, KStore status, SETD load status and read-only invariants. |
| `tdoc` | object | TDOC probe status. |
| `phoenix` | object | Phoenix specialization/status snapshot. |
| `provenance` | object | Layer-5 cycle provenance and immutable architecture claims. |
| `policy` | object | Decision weights, W_epi separation, Theta5/Gamma, constraints and Layer-7 update result. |
| `explanation` | object | Reason package for a selected normal-path candidate. |
| `layer7_evidence` | object | Versioned evidence packet for online/knowledge/KStore faults when generated. |
| `experience` | object | Fast/Meso/Slow streaming experience event for OFFLINE_SE. |
| `environment_feedback` | object | Result of optional Layer-2 or PT_LIB/JSBSim dispatch. |
| `candidate_registry` | object | Bounded candidate registry status. |
| `compliance` | object | Base-document/formalism implementation coverage and runtime FINAL status. |
| `network_commit` | bool, always false | Architecture invariant preventing Layer-5 network commit. |
| `model_retraining` | bool, always false | Architecture invariant preventing direct model retraining in Layer 5. |
| `direct_pwm` | bool, always false in shipped validated state | Architecture invariant preventing direct PWM emission. |

### 19.2 Recommendation

| Field | Type | Definition and use |
|---|---|---|
| `ranking` | array of candidate IDs | Ordered existing Layer-4 candidates after staged lexicographic selection; no new candidate is created. |
| `scores` | mapping candidate ID→score object | Stores lexicographic vector, raw/normalized objectives, sensitivity and tie score for each ranked candidate. |
| `tradeoff` | mapping | Stores selection rule, lexicographic stages and final decision weights. |
| `evidence` | mapping | Stores candidate count, full-fidelity requirement and `pareto_generation=false`. |

### 19.3 Decision

| Field | Type | Definition and use |
|---|---|---|
| `decision_id` | string | Unique Layer-5 decision identifier. |
| `candidate_id` | string/null | Selected candidate ID, or null in early fallback. |
| `mode` | string | Resolved operational mode. |
| `confidence` | [0,1] | Decision confidence distinct from Twin epistemic weights. |
| `approval` | mapping | Contains governance/human/final-gate approval information. |

### 19.4 ControlAction

| Field | Type/units | Definition and use |
|---|---|---|
| `first_move` | normalized 4-vector | First corrected Phoenix pilot-domain command only. |
| `actuator_targets` | four strings | Physical devices affected downstream: left/right elevons and left/right motors. |
| `constraints` | mapping | Pilot-domain, active-policy and physical-tube constraints plus Layer-6 revalidation requirement. |
| `apply_time` | Unix epoch seconds | Time at which the decision package was constructed for application. |
| `deadline_time` | Unix epoch seconds | Latest application time, equal to apply_time + max_decision_age_s. |
| `source` | string | Source label `ERA-qLPV-MPC/PSF/RTA`. |

### 19.5 Layer6ActionPackage and canonical aliases

| Native field | Canonical alias | Definition and use |
|---|---|---|
| `command` | `u_cmd` | Pilot-domain first-move command. |
| `actuator_targets` | `A_target` | Physical actuator target names. |
| `execution_constraints` | `C_exec` | Execution constraints that Layer 6 must revalidate. |
| `safety_policy` | `S_safe` | PSF/RTA/fallback policy evidence. |
| `apply_time` | `tau_apply` | Application time in Unix epoch seconds. |
| `deadline_time` | `tau_deadline` | Execution deadline in Unix epoch seconds. |
| `decision_confidence` | `rho_decision` | Layer-5 decision confidence. |
| `provenance` | `pi_decision` | Decision provenance with source Layer5 and execution-safety requirement. |
| `version` | `nu` | Layer-5 package version. |

`Layer6ActionPackage.to_dict()` also adds `Source="Layer5"` and a `formal_contract` object containing all canonical aliases.

### 19.6 `gates` structure

| Gate key | Definition and use |
|---|---|
| `tdoc_boundary` | Layer 4→5 actuator/network boundary and snapshot identity checks. |
| `lifecycle` | Learning-mode, reference coherence and SETD-online requirements. |
| `knowledge` | Resolved CRP/SARG/TEP status and Layer-7 evidence routing metadata. |
| `candidate_registry` | Bounded/duplicate-safe current candidate registry. |
| `integrity` | Per-candidate version/hash/freshness GateRecord. |
| `admissibility` | Per-candidate feasibility/full-fidelity/risk/CVaR/J_C/μ/uncertainty GateRecord. |
| `policy_gate` | Per-candidate active risk/J_C/μ policy constraints. |
| `phoenix_binding` | Per-candidate explicit/validated 4D logical action binding status. |
| `solver` | Per-candidate qLPV correction and verification-preserving tube result. |
| `normalization` | Initial and final per-invocation min-max normalization bounds. |
| `sensitivity` | Bounded top-K sensitivity outputs `S` and `q_S`. |
| `compute_profile` | Resolved/degraded Edge complexity plan; safety relaxation flags remain false. |
| `budget` | Deadline evidence measured before safety plus no-safety-relaxation flags. |
| `psf` | PredictiveSafetyFilter result. |
| `rta` | Runtime Assurance advanced/baseline result. |
| `governance` | Identity/policy/authority/traceability/mode-commit and provenance result. |
| `FINAL` | Boolean final normal-execution gate. |

## 20. Common gate/fallback reason codes

| Reason | Source | Meaning |
|---|---|---|
| `layer4_actuator_command_boundary_violation` | TDOC boundary | Layer 4 attempted/missed the required no-actuator boundary. |
| `layer4_network_commit_boundary_violation` | TDOC boundary | Layer 4 attempted/missed the required no-network-commit boundary. |
| `missing_snapshot_version / missing_snapshot_hash` | TDOC boundary | Required immutable snapshot identity is absent. |
| `snapshot_version_mismatch / snapshot_hash_mismatch` | Integrity | Candidate identity does not match the top-level snapshot. |
| `expired_snapshot` | Integrity | Absolute snapshot epoch is older than max_decision_age_s or lies in the future. |
| `missing_absolute_snapshot_time` | Integrity | Absolute epoch is missing while the configuration forbids missing epoch. |
| `layer4_infeasible` | Admissibility | Candidate feasible flag is false. |
| `not_full_fidelity_verified` | Admissibility | Candidate failed the explicit Layer-4 full-fidelity verification contract. |
| `chance_risk` | Admissibility | Violation probability exceeds alpha_risk. |
| `missing_cvar_evidence / cvar_limit` | Admissibility | CVaR is required but absent, or exceeds cvar_max. |
| `consistency_limit` | Admissibility | Peak J_C exceeds j_c_max. |
| `network_margin` | Admissibility | Minimum μ is below mu_min. |
| `uncertainty_limit` | Admissibility | Mean covariance trace exceeds the configured limit. |
| `versioned_hashed_knowledge_reference_required` | Lifecycle | Supplied knowledge references do not meet reference-integrity requirements. |
| `knowledge_snapshot_incoherent` | Lifecycle | Reference snapshot metadata conflicts with current snapshot. |
| `TEP_coverage_below_minimum` | Lifecycle | At least one TEP coverage value is below the configured minimum. |
| `valid_SETD_required_for_online` | Lifecycle | ONLINE_JSBSIM was requested without a verified/recoverable SETD package. |
| `layer4_to_phoenix_mapping_not_validated` | Phoenix binding | No explicit 4D logical sequence exists and the configured 5D→4D mapping is not validated. |
| `no_phoenix_logical_sequence` | qLPV | qLPV kernel cannot run because candidate has no bound logical action sequence. |
| `state_error_tube_violation` | qLPV | Corrected qLPV state-error norm exceeds its tube limit. |
| `control_correction_tube_violation` | qLPV | Non-zero logical input correction exceeds correction_bound. |
| `chance_constraint_certificate_failed` | qLPV | Nominal/corrected risk certificate does not pass alpha_risk. |
| `mixer_not_validated_for_qlpv_correction` | Phoenix physical tube | Non-zero correction requires validated local mixer evidence. |
| `servo_dynamics_not_identified_for_qlpv_correction` | Phoenix physical tube | Non-zero correction requires identified servo dynamics. |
| `esc_mapping_not_identified_for_qlpv_correction` | Phoenix physical tube | Non-zero correction requires identified ESC mapping. |
| `command_norm_limit` | PSF | Pilot-domain command Euclidean norm exceeds safety.max_command_norm. |
| `active_throttle_max / active_rudder_limit` | PSF | Recognized active execution constraint is violated. |
| `advanced_path_not_assured` | RTA | Advanced command is not assured, so baseline fallback is selected. |
| `contract_or_lifecycle_gate` | Engine fallback | Cycle failed before candidate decision due to boundary/lifecycle gate. |
| `no_admissible_bound_candidate` | Engine fallback | No candidate simultaneously passed CI, admissibility, Phoenix binding and policy gate. |
| `no_verification_preserving_solver_candidate` | Engine fallback | No admissible candidate passed the qLPV verification-preserving solver/tube gate. |

## 21. Module-by-module Python API

All constructors below take the shipped `Layer5Config` unless explicitly stated otherwise.

| Module | Public class/function | Definition and use |
|---|---|---|
| `layer5 / layer5.__init__` | `Layer5Config`, `Layer5Engine`, `Layer5Result`, `__version__` | Stable package-level import surface exposing the primary configuration, engine, result type, and package version. |
| `layer5.cli` | `main(argv=None)` | Argparse entry point behind both `tddt-layer5` and `python -m layer5.cli`; parses the six documented subcommands and returns their exit code. |
| `layer5.config` | `Layer5Config(data, source=None)` | Configuration wrapper; `from_yaml(path)`, `default()`, `get(dotted, default)`, `resolve(path)`, `env_path(name)`, and property `version` provide package-relative and environment-aware configuration access. |
| `layer5.engine` | `Layer5Engine(config)` | Top-level orchestrator; use `from_yaml`, `preflight`, `run`, `register_layer2_twin_adapter`, `set_online_environment_adapter`, and `finalize_offline_episode`. |
| `layer5.contract` | `Layer4ContractAdapter`, `IntegrityFreshnessGate`, `AdmissibilitySupervisor` | Adapts Layer-4 JSON into Layer5Candidate objects and evaluates identity/freshness/admissibility evidence. |
| `layer5.compute` | `EdgeProfileManager` | Returns an Edge complexity plan with `plan()` and budget-pressure reduction with `degrade(plan, elapsed_ms, deadline_ms)` without safety relaxation. |
| `layer5.decision` | `ObjectiveNormalizer`, `SensitivityEngine`, `LexicographicDecisionEngine`, `ConfidenceEngine`, `OperationalModeManager` | Implements objective enrichment/normalization, bounded sensitivity, staged lexicographic ranking, confidence and mode resolution. |
| `layer5.environment` | `Layer2VirtualEnvironmentAdapter`, `PTLibJSBSimAdapter` | Implements the explicit three-Twin OFFLINE_SE boundary and guarded external PT_LIB/JSBSim ONLINE boundary. |
| `layer5.execution` | `DecisionExplainer`, `Layer6Assembler`, `Layer7EvidenceRouter` | Builds reason package, formal Layer-6 package and Layer-7 evidence packet. |
| `layer5.experience` | `EpisodeAggregator` | Maintains bounded Fast/Meso/Slow/MRG experience state. |
| `layer5.governance` | `GovernanceManager` | Checks identity/policy/authority/traceability/mode commit and produces decision provenance. |
| `layer5.knowledge` | `KnowledgeReferenceResolver`, `KStore` | Resolves read-only CRP/SARG/TEP descriptors and implements SS/SETD FILE/DB persistence/recovery. |
| `layer5.lifecycle` | `EnvironmentRouter` | Maps OFFLINE_SE to three Layer-2 Twins and ONLINE_JSBSIM to PTLIB_Adapter∘JSBSim_L6. |
| `layer5.models` | dataclasses | Defines GateRecord, Layer5Candidate, Recommendation, Decision, ControlAction, Layer6ActionPackage and Layer5Result. |
| `layer5.phoenix` | `PhoenixSpecialization` | Loads source Phoenix profile, exposes actuator/sensor/airframe contracts, scheduling, motor/servo prediction, mapping/mixing and physical tube checks. |
| `layer5.policy` | `PolicyAdapter` | Combines configuration, SETD prior, Layer-3.3/MRG/Slow guidance and bounded Layer-7 delta into beta_dec/Theta5/constraints. |
| `layer5.qlpv` | `QLPVCorrectionKernel` | Loads optional calibrated NPZ and computes verification-preserving zero/non-zero logical correction. |
| `layer5.registry` | `CandidateRegistry` | Owns a bounded duplicate-safe current candidate set without generating new Pareto points. |
| `layer5.safety` | `PredictiveSafetyFilter`, `BaselineSafeController`, `RuntimeAssurance` | Implements final decision safety, safe fallback ladder and Simplex-style advanced/baseline choice. |
| `layer5.tdoc` | `TDOCManager` | Loads external `tdoc_unit_converter`, validates the Layer-4 boundary and delegates explicit unit conversion. |
| `layer5.utils` | utility functions | Provides finite_float, clip, canonical_json_bytes, sha256_obj, sha256_file, atomic_write_text and atomic_write_json. |

### 21.1 Constructor signatures

| Constructor | Input | Definition and use |
|---|---|---|
| `Layer5Config(data, source=None)` | configuration mapping + optional source Path | Creates the configuration wrapper and infers package_root from the source path when provided. |
| `Layer5Engine(config)` | Layer5Config | Constructs all Layer-5 gates, policy, Phoenix, qLPV, safety, lifecycle, KStore and environment components. |
| `Layer4ContractAdapter(config)` | Layer5Config | Creates the Layer-4 candidate adapter with verification/test-fixture policy. |
| `IntegrityFreshnessGate(config)` | Layer5Config | Creates version/hash/freshness validation using contract limits. |
| `AdmissibilitySupervisor(config)` | Layer5Config | Creates feasibility/full-fidelity/risk/CVaR/consistency/uncertainty admissibility gates. |
| `EdgeProfileManager(config)` | Layer5Config | Creates the EDGE-LIGHT/ROBUST/SAFETY compute planner. |
| `ObjectiveNormalizer(config)` | Layer5Config | Creates formal objective enrichment and per-invocation normalization logic. |
| `SensitivityEngine(config)` | Layer5Config | Creates bounded top-K decision-weight sensitivity logic. |
| `LexicographicDecisionEngine(config)` | Layer5Config | Creates staged lexicographic ranking/tie-break logic. |
| `ConfidenceEngine(config)` | Layer5Config | Creates decision-confidence computation from ranking, risk, uncertainty, margin and freshness. |
| `OperationalModeManager(config)` | Layer5Config | Creates AUTO/SUPERVISED/ADVISORY/HOLD authority resolution. |
| `Layer2VirtualEnvironmentAdapter()` | none | Creates an empty offline adapter that becomes ready only after all three required Twin callbacks are registered. |
| `PTLibJSBSimAdapter(config, ptlib_config=None)` | Layer5Config + optional PT_LIB YAML path | Creates the guarded external-only PT_LIB adapter; the default PT_LIB YAML is resolved under TDDT_PTLIB_ROOT. |
| `Layer6Assembler(config)` | Layer5Config | Creates the formal Layer5→Layer6 package assembler. |
| `EpisodeAggregator(config)` | Layer5Config | Creates bounded Fast/Meso/Slow/MRG in-memory aggregation state. |
| `GovernanceManager(config)` | Layer5Config | Creates identity/policy/authority/traceability and provenance governance checks. |
| `KnowledgeReferenceResolver(config)` | Layer5Config | Creates bounded read-only CRP/SARG/TEP descriptor resolution. |
| `KStore(config)` | Layer5Config | Opens the configured FILE or EMBEDDED_DB knowledge persistence backend and performs recovery/status initialization. |
| `EnvironmentRouter(config)` | Layer5Config | Creates the strict OFFLINE_SE/ONLINE_JSBSIM environment route selector. |
| `PhoenixSpecialization(config)` | Layer5Config | Loads and validates the configured Phoenix source profile and derives source-dependent limits/contracts. |
| `PolicyAdapter(config)` | Layer5Config | Creates decision-weight/guidance/SETD-prior/Layer-7-delta adaptation logic. |
| `QLPVCorrectionKernel(config, phoenix)` | Layer5Config + PhoenixSpecialization | Loads the optional qLPV model and binds its authorization to the Phoenix profile/airframe hashes. |
| `CandidateRegistry(config)` | Layer5Config | Creates the bounded current candidate registry. |
| `PredictiveSafetyFilter(config, phoenix)` | Layer5Config + PhoenixSpecialization | Creates final Layer-5 decision-safety filtering with Phoenix logical/physical checks. |
| `BaselineSafeController(config)` | Layer5Config | Creates the configured safe baseline fallback ladder. |
| `TDOCManager(config)` | Layer5Config | Creates the external TDOC boundary manager and resolves TDDT_UNIT_ADAPTER_ROOT. |

The dataclasses `GateRecord`, `Layer5Candidate`, `Recommendation`, `Decision`, `ControlAction`, `Layer6ActionPackage`, `Layer5Result`, and `RegistryRecord` use field-based constructors documented in §22; the stateless `DecisionExplainer`, `Layer7EvidenceRouter`, and `RuntimeAssurance` require no constructor arguments.

### 21.2 Detailed public method signatures

| Method | Input | Output | Definition and use |
|---|---|---|---|
| `Layer5Config.version` | property, no arguments | string | Returns `package.version` as the runtime/package version string. |
| `layer5.cli.main(argv=None)` | optional argv sequence | integer exit code | Parses and executes the CLI command; `None` uses the process command line. |
| `KStore.open()` | none | mapping | Returns current KStore status without starting a training episode. |
| `KStore.start_episode(episode_id=None)` | optional string | string | Starts or resumes the single allowed offline episode and returns its episode ID. |
| `KStore.append(record, kind="FAST_EXPERIENCE", cycle=None, provenance=None, data_version=None)` | JSON-serializable mapping + metadata | mapping | Persists one hash-chained committed knowledge record and marks critical loss on persistence failure. |
| `KStore.checkpoint(summary, kind="EPISODE_SUMMARY")` | mapping + kind | mapping | Writes an atomic FILE checkpoint or transactional DB checkpoint. |
| `KStore.finalize(knowledge)` | mapping | mapping | Verifies the active loss-free episode and atomically publishes the final loadable SETD package/manifest. |
| `KStore.verify_ss()` | none | mapping | Verifies SS segment/record sequence, hashes and chain integrity for FILE or reports DB backend success. |
| `KStore.verify()` | none | mapping | Verifies current SETD pointer/package/root manifest plus SS integrity. |
| `KStore.load_setd()` | none | mapping | Loads and reconstructs the current verified logical SETD, invoking recovery when required. |
| `KStore.recover()` | none | mapping | Recovers the newest committed verified FILE package or reports transactional DB state. |
| `KStore.compact()` | none | mapping | Quarantines old SETD FILE packages beyond retention while preserving segmented SS history. |
| `KStore.status()` | none | mapping | Reports backend/root/layout/capacity/health/faults/recovery and persistent-write invariants. |
| `GateRecord.to_dict()` | none | dict | Serializes gate status, reasons and metrics to plain JSON-compatible data. |
| `Recommendation.to_dict()` | none | dict | Serializes ranking, scores, tradeoff and evidence. |
| `Decision.to_dict()` | none | dict | Serializes decision identity, selected candidate, mode, confidence and approval. |
| `ControlAction.to_dict()` | none | dict | Serializes first move, actuator targets, constraints, timing and source. |
| `Layer6ActionPackage.to_dict()` | none | dict | Serializes the Layer-6 package and adds canonical aliases, `Source=Layer5`, and the formal-contract field list. |
| `Layer5Result.to_dict()` | none | dict | Serializes the complete Layer-5 cycle result including nested dataclasses and fixed architecture flags. |
| `Layer5Config.from_yaml(path)` | path: str/Path | Layer5Config | Loads a YAML file and sets package_root to its parent package. |
| `Layer5Config.default()` | none | Layer5Config | Loads the package-shipped configuration. |
| `Layer5Config.get(dotted, default=None)` | dotted key string | Any | Reads a nested key or returns default. |
| `Layer5Config.resolve(configured)` | path/string/null | Path/null | Expands environment/home and resolves relative paths under package_root. |
| `Layer5Config.env_path(name)` | environment/config key name | Path/null | Reads environment first then paths.<name> and resolves the path. |
| `Layer5Engine.from_yaml(path)` | config path | Layer5Engine | Constructs the full runtime from YAML. |
| `Layer5Engine.preflight(strict_external=False)` | bool | mapping | Returns package/external/Phoenix/qLPV/KStore readiness. |
| `Layer5Engine.register_layer2_twin_adapter(twin, fn)` | twin name + callable | None | Registers one OFFLINE_SE callback for WingMPET, MESA_NAV or Climate. |
| `Layer5Engine.set_online_environment_adapter(adapter)` | PTLibJSBSimAdapter | None | Installs a preconstructed stateful online environment adapter. |
| `Layer5Engine.run(...)` | see §6.2 | Layer5Result | Executes one deterministic decision cycle. |
| `Layer5Engine.finalize_offline_episode(knowledge=None)` | optional mapping | mapping | Builds Fast/Meso/Slow knowledge payload and commits the active episode to SETD. |
| `Layer4ContractAdapter.candidates(data)` | Layer-4 mapping | list[Layer5Candidate] | Filters optional Pareto IDs, validates full-fidelity metadata and adapts candidate fields. |
| `IntegrityFreshnessGate.evaluate(candidate, layer4, now_s=None)` | candidate + envelope + optional epoch | GateRecord | Checks snapshot identity and optional absolute freshness. |
| `AdmissibilitySupervisor.evaluate(candidate, cvar_enabled=None)` | candidate + optional override | GateRecord | Checks feasibility, verification, risk/CVaR, J_C, μ and covariance-trace limit. |
| `EdgeProfileManager.plan()` | none | mapping | Builds EDGE-LIGHT/ROBUST/SAFETY complexity plan. |
| `EdgeProfileManager.degrade(plan, elapsed_ms, deadline_ms)` | plan + milliseconds | mapping | Reduces solve/sensitivity work after configured deadline fraction without relaxing safety. |
| `ObjectiveNormalizer.enrich(candidate, sensitivity=None)` | candidate + optional scalar | mapping | Adds formal mission/time/energy/risk/uncertainty/consistency/margin/control_effort/sensitivity costs. |
| `ObjectiveNormalizer.normalize(candidates, sensitivities=None)` | candidate list + optional map | mapping | Min-max normalizes formal objectives per invocation and mutates candidate.normalized_objectives. |
| `SensitivityEngine.compute(candidates, weights, top_k=None)` | candidate list + beta weights | mapping | Computes bounded per-candidate S and q_S under weight perturbations. |
| `LexicographicDecisionEngine.rank(candidates, weights=None, sensitivities=None)` | candidate list | (ranked, Recommendation) | Performs staged lexicographic selection and deterministic tie-break among existing candidates. |
| `ConfidenceEngine.compute(ranked, selected, sensitivity_penalty=0)` | ranked candidates | (rho, components) | Computes clipped decision confidence and its component diagnostics. |
| `OperationalModeManager.resolve(confidence, risk, authorized, human_approval, requested=None)` | scalars/bools/mode | mapping | Resolves operational mode, commit authorization and human-required flag. |
| `Layer2VirtualEnvironmentAdapter.register(twin, fn)` | required twin name + callable | None | Registers one of the exactly three offline Twin callbacks. |
| `Layer2VirtualEnvironmentAdapter.ready()` | none | bool | Returns true only when WingMPET, MESA_NAV and Climate are all registered. |
| `Layer2VirtualEnvironmentAdapter.status()` | none | mapping | Returns registration/call status and explicit no-Layer6/no-JSBSim flags. |
| `Layer2VirtualEnvironmentAdapter.rollout(action_package, contexts=None)` | mapping + per-twin contexts | mapping | Synchronously calls all three registered Twin callbacks once. |
| `PTLibJSBSimAdapter.probe()` | none | mapping | Checks exact PT_LIB root files and reports guarded external-only API status without importing all runtime dependencies. |
| `PTLibJSBSimAdapter.prepare()` | none | Any/mapping | Loads external PT_LIB if needed and calls LifecycleManager.prepare once. |
| `PTLibJSBSimAdapter.connect()` | none | Any/mapping | Calls PTLibInterfaceController.connect_session once. |
| `PTLibJSBSimAdapter.safe_control_write(command)` | 4-vector | mapping | Validates pilot-domain bounds and calls persistent_controls_step_session(a,e,t,r). |
| `PTLibJSBSimAdapter.io_snapshot()` | none | mapping | Calls PT_LIB io_snapshot_session on the persistent connection. |
| `PTLibJSBSimAdapter.step(command)` | 4-vector | mapping | Prepare/connect/write/snapshot sequence returning actuator command, observation, truth and event fields. |
| `PTLibJSBSimAdapter.close()` | none | None | Disconnects/closes the persistent PT_LIB session when a supported close method exists. |
| `DecisionExplainer.build(...)` | selected/ranking/recommendation/confidence/constraints/human/policy | mapping | Builds `L5-reason-v1` explainability package. |
| `Layer6Assembler.assemble(...)` | command/targets/constraints/safety/times/confidence/provenance | Layer6ActionPackage | Creates the single-owner formal Layer5→Layer6 package. |
| `Layer7EvidenceRouter.build(...)` | decision/candidate/result/observation/truth/events/faults | mapping | Creates hashed `L5-to-L7-evidence-v1` without persistent-update authority. |
| `EpisodeAggregator.append_fast(record, refs=None)` | Fast experience + refs | mapping | Adds one Fast record and emits Meso/MRG/Slow events at configured boundaries. |
| `EpisodeAggregator.summary()` | none | mapping | Returns bounded Meso/Slow/MRG history counts and records. |
| `GovernanceManager.authorize(...)` | mode/candidate/snapshot/confidence/human/policy/evidence | mapping | Computes governance gate and decision provenance. |
| `KnowledgeReferenceResolver.resolve(refs, snapshot_version=None, snapshot_hash=None)` | reference mapping + snapshot identity | mapping | Returns bounded read-only coherent reference bundle and Layer-7 evidence metadata. |
| `EnvironmentRouter.route(learning_mode)` | mode string | mapping | Returns explicit backend and Layer6/JSBSim call flags or raises on unsupported mode. |
| `PhoenixSpecialization.status()` | none | mapping | Returns source profile, validation gates, limits, motor/sensor/airframe contracts. |
| `PhoenixSpecialization.sensor_contract()` | none | mapping | Returns sensor groups and truth/observation/Twin semantic contract. |
| `PhoenixSpecialization.airframe_binding()` | none | mapping | Returns inertia/geometry/propwash/uncertainty/forward-aero provenance bundle. |
| `PhoenixSpecialization.airframe_binding_hash()` | none | SHA-256 string | Hashes the logical airframe binding used by qLPV model compatibility. |
| `PhoenixSpecialization.correction_validation_gates()` | none | mapping | Returns mixer/servo/ESC/transition/full-envelope/direct-PWM evidence gates and hashes. |
| `PhoenixSpecialization.bind_candidate(candidate)` | candidate mapping | (sequence, record) | Uses explicit 4D sequence or a validated configured 4×5 mapping; otherwise fails closed. |
| `PhoenixSpecialization.schedule(state=None, context=None, guidance=None, network=None)` | state/context/guidance/network | mapping | Returns forward/transition scheduler vector and lambda_transition; unvalidated full envelope is forced FORWARD. |
| `PhoenixSpecialization.predict_motor_step(omega, omega_cmd, dt, rotor="L")` | rad/s, rad/s, s, side | mapping | Applies asymmetric first-order motor lag, thrust cap and signed reaction torque. |
| `PhoenixSpecialization.predict_servo_step(delta, delta_cmd, dt, index=0)` | rad, rad, s, servo index | mapping | Applies identified first-order/rate-limited elevon dynamics or fails closed when unidentified. |
| `PhoenixSpecialization.mix_physical(logical)` | 4-vector | mapping | Maps logical a/e/t/r to local elevon radians and motor norms only when mixer validation allows it. |
| `PhoenixSpecialization.physical_feasibility(logical, correction_requested=False, state=None, dt=None)` | 4-vector + flags | mapping | Checks logical bounds and validation gates, returning physical tube metadata. |
| `PhoenixSpecialization.physical_trajectory_feasibility(sequence, correction_requested=False, states=None)` | H×4 + states | mapping | Checks the full corrected logical/physical actuator trajectory using motor/servo dynamics when non-zero correction is requested. |
| `PolicyAdapter.adapt(layer4, external_policy=None, episode_mrg=None, setd_prior=None)` | Layer-4 mapping + optional inputs | mapping | Builds simplex-normalized beta_dec, read-only W_epi, Theta5/Gamma/constraints and bounded Layer-7 update result. |
| `QLPVCorrectionKernel.status()` | none | mapping | Reports model load/calibration/vertex/binding/Phoenix-gate/nonzero authorization status. |
| `QLPVCorrectionKernel.solve(candidate, context=None, guidance=None)` | Layer5Candidate + context | mapping | Returns zero or calibrated scheduled correction, chance/physical tube evidence and corrected actions. |
| `CandidateRegistry.load(candidates)` | iterable | list[Layer5Candidate] | Truncates to candidates_max and rejects empty/duplicate IDs. |
| `CandidateRegistry.items()` | none | list | Returns a copy of current candidate list. |
| `CandidateRegistry.record(candidate_id)` | string | RegistryRecord/null | Returns immutable registry metadata for one candidate. |
| `CandidateRegistry.status()` | none | mapping | Returns bounded count/errors/IDs and `pareto_generation=false`. |
| `PredictiveSafetyFilter.filter(command, vp_ok, active_constraints=None)` | 4-vector + bool + mapping | mapping | Returns final decision-safety gate and bounded command or reasons. |
| `BaselineSafeController.action(last_safe=None)` | optional 4-vector | mapping | Selects first admissible fallback from preferred/lastSafe/conservative/hold/emergency ladder. |
| `RuntimeAssurance.choose(advanced, fallback, final_preconditions)` | PSF mapping + fallback mapping + bool | mapping | Selects advanced command only when assured; otherwise selects baseline. |
| `TDOCManager.probe()` | none | mapping | Reports external TDOC API root/version/symbol readiness. |
| `TDOCManager.validate_layer4_envelope(data)` | Layer-4 mapping | mapping | Enforces no-actuator/no-network-commit and required snapshot identity. |
| `TDOCManager.convert(value, source_unit, target_unit)` | value + unit strings | converted value | Delegates explicit unit conversion to external TDOC and returns result.value when present. |
| `finite_float(value, default=0.0)` | Any | float | Returns finite float or supplied default. |
| `clip(x, lo=0.0, hi=1.0)` | float bounds | float | Clamps a numeric value to an inclusive range. |
| `canonical_json_bytes(obj)` | JSON-serializable object | bytes | Serializes canonical sorted compact UTF-8 JSON used for hashing. |
| `sha256_obj(obj)` | JSON-serializable object | 64-hex string | SHA-256 hashes canonical JSON bytes. |
| `sha256_file(path)` | file path | 64-hex string | SHA-256 hashes file bytes. |
| `atomic_write_text(path, text)` | path + string | None | Writes text through a temporary file and atomic replace. |
| `atomic_write_json(path, obj)` | path + JSON object | None | Writes pretty/sorted JSON through atomic text replacement. |

## 22. Dataclass field reference

### 22.1 `GateRecord`

| Field | Type/units | Definition and use |
|---|---|---|
| `ok` | bool | Gate pass/fail state. |
| `reasons` | list[str] | Machine-readable rejection reasons. |
| `metrics` | mapping | Gate-specific numeric/diagnostic evidence. |

### 22.2 `Layer5Candidate`

| Field | Type/units | Definition and use |
|---|---|---|
| `candidate_id` | string | Candidate identifier. |
| `raw` | mapping | Original Layer-4 candidate object. |
| `snapshot_version` | string | Candidate snapshot version. |
| `snapshot_hash` | string | Candidate snapshot hash. |
| `actions` | H×5 | Original Layer-4 hypothetical actions. |
| `objective_vector` | mapping | Raw/enriched Layer-5 objectives. |
| `normalized_objectives` | mapping | Per-invocation normalized objectives. |
| `network_trajectory` | array | Predicted network evidence sequence. |
| `uncertainty` | array | Candidate uncertainty/covariance sequence. |
| `feasible` | bool | Layer-4 feasibility flag. |
| `violation_probability` | float | Chance-risk probability. |
| `verified` | bool | Effective full-fidelity verification flag after all verification metadata checks. |
| `verification` | mapping | Copied Layer-4 verification evidence. |
| `provenance` | mapping | Copied candidate provenance. |
| `ci` | GateRecord/null | Integrity/freshness gate result. |
| `adm` | GateRecord/null | Admissibility gate result. |
| `vp` | GateRecord/null | Verification-preserving qLPV/physical-tube gate result. |
| `logical_actions` | H×4 | Bound Phoenix pilot-domain sequence. |
| `solver` | mapping | qLPV solver/correction result. |

### 22.3 `Recommendation`

| Field | Type/units | Definition and use |
|---|---|---|
| `ranking` | list[str] | Ordered candidate IDs. |
| `scores` | mapping | Per-candidate objective/sensitivity/tie evidence. |
| `tradeoff` | mapping | Lexicographic stages and decision weights. |
| `evidence` | mapping | Candidate/full-fidelity/Pareto-generation metadata. |

### 22.4 `Decision`

| Field | Type/units | Definition and use |
|---|---|---|
| `decision_id` | string | Unique decision ID. |
| `candidate_id` | string/null | Selected candidate. |
| `mode` | string | Resolved operational mode. |
| `confidence` | float | Decision confidence. |
| `approval` | mapping | Governance/human/final approval metadata. |

### 22.5 `ControlAction`

| Field | Type/units | Definition and use |
|---|---|---|
| `first_move` | 4-vector | Committable receding-horizon pilot command. |
| `actuator_targets` | list[str] | Affected physical actuator names. |
| `constraints` | mapping | Execution constraints. |
| `apply_time` | epoch seconds | Application timestamp. |
| `deadline_time` | epoch seconds | Application deadline. |
| `source` | string | Decision/safety source label. |

### 22.6 `Layer6ActionPackage`

| Field | Type/units | Definition and use |
|---|---|---|
| `command` | 4-vector | Pilot-domain command. |
| `actuator_targets` | list[str] | Physical target names. |
| `execution_constraints` | mapping | Constraints for Layer-6 revalidation. |
| `safety_policy` | mapping | PSF/RTA/fallback evidence. |
| `apply_time` | epoch seconds | Apply timestamp. |
| `deadline_time` | epoch seconds | Deadline timestamp. |
| `decision_confidence` | float | Decision confidence. |
| `provenance` | mapping | Decision provenance. |
| `version` | string | Layer-5 version. |

### 22.7 `RegistryRecord`

| Field | Type/units | Definition and use |
|---|---|---|
| `candidate_id` | string | Registry candidate ID. |
| `snapshot_version` | string | Registry snapshot version. |
| `snapshot_hash` | string | Registry snapshot hash. |
| `verified` | bool | Effective verified flag. |
| `feasible` | bool | Effective feasible flag. |
| `provenance` | mapping | Candidate provenance copy. |

`Layer5Result` fields are documented in §19.1 because it is the primary serialized output.

## 23. Complete configuration reference

The table below includes **every leaf value** in `configs/configuration_phoenix.yaml`; `Runtime status` distinguishes active switches from metadata or declared compatibility keys that current source does not read as a behavioral switch.

| Key | Shipped value | Runtime status | One-line definition/use |
|---|---|---|---|
| `package.version` | `2026.9.6.1534` | active | Package/runtime version returned by Layer5Config.version and embedded in Layer-6 packages. |
| `package.architecture` | `Layer 5 / ERA-qLPV-MPC / PhoenixDrone specialization` | metadata only | Human-readable architecture label for the shipped Layer-5 configuration. |
| `package.formalism` | `Formalism_layer5_v4` | metadata only | Human-readable formalism label associated with this configuration. |
| `paths.TDDT_LAYER4_ROOT` | `` | active for preflight/deployment integration; not a direct serialized-decision dependency | Optional Layer-4 package root reported by preflight; serialized Layer-4 JSON does not require live import from this root. |
| `paths.TDDT_UNIT_ADAPTER_ROOT` | `` | active | YAML fallback for the external TDOC unit/frame/time/semantic/covariance adapter root; the environment variable has precedence. |
| `paths.TDDT_LAYER3_ROOT` | `` | active for preflight/deployment integration; not a direct serialized-decision dependency | Optional Layer-3 package root reported by preflight and available to deployment integration. |
| `paths.TDDT_TWINS_ROOT` | `` | active for preflight/deployment integration; not a direct serialized-decision dependency | Layer-2 navigation/flight Twin root reported by preflight; OFFLINE_SE callbacks may use it outside Layer 5. |
| `paths.TDDT_CLIMATE_ROOT` | `` | active for preflight/deployment integration; not a direct serialized-decision dependency | Climate Twin root reported by preflight; OFFLINE_SE Climate callback may use it outside Layer 5. |
| `paths.TDDT_SARG_ROOT` | `` | declared path; current resolver consumes supplied reference metadata and does not scan this root | Declared SARG reference root for deployment integration; current KnowledgeReferenceResolver consumes supplied ID/version/hash metadata instead of scanning it. |
| `paths.TDDT_CRP_ROOT` | `` | declared path; current resolver consumes supplied reference metadata and does not scan this root | Declared CRP reference root for deployment integration; current KnowledgeReferenceResolver consumes supplied ID/version/hash metadata instead of scanning it. |
| `paths.TDDT_PTLIB_ROOT` | `` | active | YAML fallback for the external-only PT_LIB root used by ONLINE_JSBSIM; the environment variable has precedence. |
| `paths.TDDT_KSTORE_ROOT` | `` | active | YAML fallback for the KStore root; TDDT_KSTORE_ROOT in the process environment has precedence over this key and knowledge.directory. |
| `contract.require_layer4_no_actuator_command` | `true` | active | Requires Layer-4 top-level actuator_command to be exactly false at the Layer 4→5 boundary. |
| `contract.require_layer4_no_network_commit` | `true` | active | Requires Layer-4 top-level network_commit to be exactly false at the Layer 4→5 boundary. |
| `contract.require_verified_candidate` | `true` | declared/reserved; current enforcement uses admissibility.require_full_fidelity_verified | Compatibility/declaration flag for verified-candidate intent; current executable gate uses admissibility.require_full_fidelity_verified. |
| `contract.max_decision_age_s` | `5.0` | active | Maximum allowed age in seconds when snapshot_epoch_s is present, and also the Layer-6 application deadline interval. |
| `contract.allow_missing_absolute_snapshot_time` | `true` | active | Allows decisions when no absolute epoch exists and freshness relies on the upstream atomic snapshot boundary. |
| `admissibility.j_c_max` | `25.0` | active | Maximum allowed predicted Center-of-Consistency cost J_C across the candidate network trajectory. |
| `admissibility.mu_min` | `0.0` | active | Minimum allowed network consistency/admissibility margin μ across the candidate trajectory. |
| `admissibility.alpha_risk` | `0.1` | active | Maximum allowed chance-constraint violation probability and maximum sum of ε in a non-zero qLPV chance certificate. |
| `admissibility.uncertainty_trace_mean_max` | `1000000.0` | active | Maximum allowed mean trace of supplied covariance matrices for a candidate. |
| `admissibility.require_feasible` | `true` | active | Rejects candidates whose Layer-4 feasible flag is false. |
| `admissibility.require_full_fidelity_verified` | `true` | active | Rejects candidates that are not explicitly full-fidelity verified by Layer 4. |
| `admissibility.cvar_enabled` | `false` | active | Enables CVaR evidence checking in EDGE-ROBUST; EDGE-SAFETY forces CVaR on and EDGE-LIGHT forces it off. |
| `admissibility.cvar_max` | `1.0` | active | Maximum accepted CVaR value when CVaR checking is active. |
| `objectives.order` | `["risk","consistency","margin","uncertainty","mission","time","energy"]` | declared/reserved; current ranking order is driven by objectives.lexicographic_levels | Declared objective ordering metadata; current lexicographic stages come from objectives.lexicographic_levels. |
| `objectives.epsilon` | `1e-06` | active | Default lexicographic survivor tolerance when a per-level epsilon is absent. |
| `objectives.sensitivity_perturbation` | `0.05` | active | Relative perturbation used for bounded top-K decision-weight sensitivity. |
| `objectives.tie_break_weights.margin` | `1.0` | active | Tie-break coefficient applied to the margin quality/penalty term when lexicographic survivors remain tied. |
| `objectives.tie_break_weights.full_fidelity` | `1.0` | active | Tie-break coefficient applied to the full_fidelity quality/penalty term when lexicographic survivors remain tied. |
| `objectives.tie_break_weights.risk` | `1.0` | active | Tie-break coefficient applied to the risk quality/penalty term when lexicographic survivors remain tied. |
| `objectives.tie_break_weights.uncertainty` | `0.5` | active | Tie-break coefficient applied to the uncertainty quality/penalty term when lexicographic survivors remain tied. |
| `objectives.tie_break_weights.control_effort` | `0.25` | active | Tie-break coefficient applied to the control_effort quality/penalty term when lexicographic survivors remain tied. |
| `objectives.tie_break_weights.sensitivity` | `0.5` | active | Tie-break coefficient applied to the sensitivity quality/penalty term when lexicographic survivors remain tied. |
| `objectives.guidance_weights.mission` | `1.0` | active | Initial nonnegative Layer-5 decision-weight prior for the mission objective before guidance updates and simplex projection. |
| `objectives.guidance_weights.time` | `1.0` | active | Initial nonnegative Layer-5 decision-weight prior for the time objective before guidance updates and simplex projection. |
| `objectives.guidance_weights.energy` | `1.0` | active | Initial nonnegative Layer-5 decision-weight prior for the energy objective before guidance updates and simplex projection. |
| `objectives.guidance_weights.risk` | `1.0` | active | Initial nonnegative Layer-5 decision-weight prior for the risk objective before guidance updates and simplex projection. |
| `objectives.guidance_weights.uncertainty` | `1.0` | active | Initial nonnegative Layer-5 decision-weight prior for the uncertainty objective before guidance updates and simplex projection. |
| `objectives.guidance_weights.consistency` | `1.0` | active | Initial nonnegative Layer-5 decision-weight prior for the consistency objective before guidance updates and simplex projection. |
| `objectives.guidance_weights.margin` | `1.0` | active | Initial nonnegative Layer-5 decision-weight prior for the margin objective before guidance updates and simplex projection. |
| `objectives.guidance_weights.control_effort` | `1.0` | active | Initial nonnegative Layer-5 decision-weight prior for the control_effort objective before guidance updates and simplex projection. |
| `objectives.guidance_weights.sensitivity` | `1.0` | active | Initial nonnegative Layer-5 decision-weight prior for the sensitivity objective before guidance updates and simplex projection. |
| `objectives.normalization_epsilon` | `1e-09` | active | Small denominator floor used by per-invocation min-max objective normalization. |
| `objectives.margin_target` | `0.05` | active | Desired μ target used to convert low network margin into a minimization cost. |
| `objectives.sensitivity_keys` | `["mission","time","energy","risk","uncertainty","consistency","margin","control_effort"]` | active | Objective names whose decision weights are perturbed by SensitivityEngine. |
| `objectives.lexicographic_levels` | `[["risk","consistency","margin"],["mission"],["time","energy"],["control_effort","sensitivity"]]` | active | Ordered objective groups evaluated stage-by-stage by the lexicographic selector. |
| `objectives.lexicographic_epsilon.1` | `1e-06` | active | Survivor tolerance for lexicographic level 1; candidates within best+epsilon remain for the next level. |
| `objectives.lexicographic_epsilon.2` | `1e-06` | active | Survivor tolerance for lexicographic level 2; candidates within best+epsilon remain for the next level. |
| `objectives.lexicographic_epsilon.3` | `1e-06` | active | Survivor tolerance for lexicographic level 3; candidates within best+epsilon remain for the next level. |
| `objectives.lexicographic_epsilon.4` | `1e-06` | active | Survivor tolerance for lexicographic level 4; candidates within best+epsilon remain for the next level. |
| `confidence.weights.separation` | `0.2` | active | Coefficient for the separation confidence component, which is added in the decision-confidence calculation. |
| `confidence.weights.margin` | `0.2` | active | Coefficient for the margin confidence component, which is added in the decision-confidence calculation. |
| `confidence.weights.full_fidelity` | `0.2` | active | Coefficient for the full_fidelity confidence component, which is added in the decision-confidence calculation. |
| `confidence.weights.freshness` | `0.15` | active | Coefficient for the freshness confidence component, which is added in the decision-confidence calculation. |
| `confidence.weights.risk` | `0.1` | active | Coefficient for the risk confidence component, which is subtracted in the decision-confidence calculation. |
| `confidence.weights.uncertainty` | `0.1` | active | Coefficient for the uncertainty confidence component, which is subtracted in the decision-confidence calculation. |
| `confidence.weights.sensitivity` | `0.05` | active | Coefficient for the sensitivity confidence component, which is subtracted in the decision-confidence calculation. |
| `confidence.auto_threshold` | `0.8` | active | Minimum confidence required for AUTO eligibility when risk and authorization also pass. |
| `confidence.supervised_threshold` | `0.55` | active | Minimum confidence that can resolve to SUPERVISED when AUTO conditions do not pass. |
| `confidence.auto_risk_max` | `0.05` | active | Maximum candidate risk allowed for AUTO mode. |
| `confidence.hold_threshold` | `0.15` | active | Minimum confidence that can resolve to ADVISORY; lower values resolve to HOLD. |
| `operational.requested_mode` | `AUTO` | active | Default requested operational mode used when run() or CLI does not supply requested_mode. |
| `operational.autonomous_authorized` | `true` | active | System-level authorization boolean required for AUTO selection. |
| `operational.human_approval` | `false` | active | Default human approval value used when run() does not supply human_approval. |
| `operational.advisory_never_actuates` | `true` | declared/reserved; ADVISORY/HOLD non-commit behavior is hard-coded in OperationalModeManager | Declaration of advisory non-actuation; current code always disables commit in ADVISORY/HOLD independent of this key. |
| `operational.human_required_below` | `0.8` | active | Confidence threshold below which the result reports that human approval is required. |
| `operational.human_required_risk` | `0.05` | active | Risk threshold above which the result reports that human approval is required. |
| `edge.profile` | `EDGE-ROBUST` | active | Compute profile selector: EDGE-LIGHT, EDGE-ROBUST, or EDGE-SAFETY. |
| `edge.horizon_max` | `12` | active | Maximum number of command steps processed by the qLPV correction horizon. |
| `edge.candidates_max` | `12` | active | Maximum Layer-4 candidates retained in the bounded CandidateRegistry. |
| `edge.solve_max` | `12` | active | Base maximum number of admissible candidates passed through the qLPV kernel. |
| `edge.cvar_samples_max` | `16` | active | Maximum tail-loss samples used if CVaR must be estimated from candidate tail_losses. |
| `edge.sensitivity_top_k` | `3` | active | Base maximum number of leading candidates subjected to decision-weight sensitivity analysis. |
| `edge.deadline_ms` | `75.0` | active | Hard L5-95 deadline for CI→ADM→qLPV→PSF→RTA→GOV only; KStore/reference/policy/boundary setup is outside the hard timer, while all safety/governance stages are included. |
| `edge.knowledge_ram_records` | `128` | active | Maximum number of recent knowledge/experience records retained in bounded in-memory deques. |
| `edge.degrade_at_fraction` | `0.6` | active | Fraction of deadline consumption at which EdgeProfileManager reduces solve/sensitivity complexity. |
| `edge.degraded_solve_max` | `3` | active | Maximum solver candidate count after compute-budget degradation is activated. |
| `edge.light.solve_max` | `6` | active | Solver-candidate cap used by EDGE-LIGHT. |
| `edge.safety.solve_max` | `12` | active | Solver-candidate cap used by EDGE-SAFETY. |
| `edge.safety.sensitivity_top_k` | `12` | active | Sensitivity-candidate cap used by EDGE-SAFETY, additionally bounded by edge.candidates_max. |
| `phoenix.profile_file` | `resources/phoenix_drone_v3.yaml` | active | Path, relative to package root unless absolute, of the Phoenix source profile YAML. |
| `phoenix.environment_mode` | `FORWARD_SITL` | declared deployment metadata; current authorization is derived from Phoenix validation gates | Declared deployment mode label; current runtime derives environment authorization from validation gates. |
| `phoenix.direct_pwm_allowed` | `false` | active | Requests direct-PWM authorization, but effective direct PWM also requires phoenix.pwm.validated and remains false in the shipped profile. |
| `phoenix.aerodynamics.full_envelope_validated` | `false` | active | Evidence gate declaring full-envelope aerodynamic data validated for Phoenix specialization. |
| `phoenix.esc_mapping.identified` | `false` | active | Evidence gate declaring the ESC command-to-rotor mapping identified for non-zero physical qLPV correction. |
| `phoenix.mapping.validated` | `false` | active | Authorizes use of the configured 4×5 Layer4-to-Phoenix logical action mapping. |
| `phoenix.mapping.version` | `UNVALIDATED` | active | Version/provenance label for the configured Layer4-to-Phoenix mapping. |
| `phoenix.mapping.matrix` | `[]` | active | 4×5 matrix mapping Layer-4 action order to Phoenix [aileron,elevator,throttle,rudder] when mapping.validated=true. |
| `phoenix.mapping.bias` | `[]` | active | Length-4 bias added after phoenix.mapping.matrix when the validated mapping is used. |
| `phoenix.mixer.validated` | `false` | active | Evidence gate declaring the local 2×2 elevon mixer valid for physical non-zero qLPV verification. |
| `phoenix.mixer.version` | `ARDUPLANE_EXTERNAL` | declared provenance metadata; current mixer authorization uses phoenix.mixer.validated and matrix/trim shape | Declared mixer provenance/version label; current authorization uses validated plus matrix/trim validity. |
| `phoenix.mixer.elevon_matrix` | `[[1.0,1.0],[-1.0,1.0]]` | active | 2×2 matrix mapping [aileron,elevator] to [left_elevon,right_elevon] radians when local mixer use is authorized. |
| `phoenix.mixer.trim_rad` | `[0.0,0.0]` | active | Length-2 elevon trim vector in radians added by the validated local mixer. |
| `phoenix.differential_thrust.validated` | `false` | active | Evidence gate for differential-thrust yaw allocation; source RUDD_DT_GAIN must also be non-zero. |
| `phoenix.differential_thrust.gain` | `0.0` | active | Configured normalized motor differential gain applied to rudder when differential thrust is authorized. |
| `phoenix.servo_dynamics.identified` | `false` | active | Evidence gate enabling local first-order/rate-limited servo dynamics. |
| `phoenix.servo_dynamics.tau_s` | `[]` | active | At least two positive servo time constants in seconds for left and right elevons. |
| `phoenix.servo_dynamics.rate_limit_rad_s` | `[]` | active | At least two positive elevon rate limits in rad/s for left and right servos. |
| `phoenix.transition.v_hover_max` | `3.0` | active | Airspeed in m/s at or below which a validated full-envelope scheduler would use the hover vertex. |
| `phoenix.transition.v_forward_min` | `9.0` | active | Airspeed in m/s at or above which a validated full-envelope scheduler would use the forward vertex. |
| `phoenix.pwm.validated` | `false` | active | Evidence gate required together with phoenix.direct_pwm_allowed before direct PWM could be authorized. |
| `qlpv.model_file` | `` | active | Optional NPZ path for a calibrated Phoenix logical-input qLPV correction model; empty means zero-correction mode. |
| `qlpv.require_calibrated_model_for_correction` | `true` | declared/reserved; current runtime always requires calibrated=1 for non-zero correction | Declaration that calibrated evidence is required; current implementation always requires calibrated=1 for non-zero correction. |
| `qlpv.max_iterations` | `20` | active | Projected-gradient iteration count used by the calibrated qLPV correction solver. |
| `qlpv.step_size` | `0.08` | active | Projected-gradient step size for the calibrated qLPV correction solver. |
| `qlpv.correction_bound` | `0.1` | active | Absolute per-input correction tube bound applied to each of the four logical pilot-domain inputs. |
| `qlpv.state_error_tube_norm_max` | `1000000.0` | active | Maximum allowed norm of predicted qLPV state error over the correction horizon. |
| `qlpv.require_airframe_binding_match` | `true` | active | Requires exact Phoenix profile and airframe-binding SHA-256 matches before non-zero correction is authorized. |
| `qlpv.dt_s` | `0.1` | active | Discrete time step in seconds used by Phoenix physical actuator trajectory checks. |
| `safety.fallback.strategy` | `hold` | active | Preferred fallback strategy name evaluated before the remaining safe-controller ladder. |
| `safety.fallback.pilot_domain` | `[0.0,0.0,0.0,0.0]` | active | Hold fallback command in normalized [aileron,elevator,throttle,rudder] pilot-domain order. |
| `safety.fallback.conservative_pilot_domain` | `[0.0,0.0,0.2,0.0]` | active | Conservative fallback command in normalized [aileron,elevator,throttle,rudder] pilot-domain order. |
| `safety.fallback.emergency_pilot_domain` | `[0.0,0.0,0.0,0.0]` | active | Emergency fallback command in normalized [aileron,elevator,throttle,rudder] pilot-domain order. |
| `safety.first_move_only` | `true` | declared invariant metadata; current engine always exposes only the first MPC move | Declaration of receding-horizon first-move-only behavior; the engine enforces this invariant directly. |
| `safety.max_command_norm` | `2.0` | active | Maximum Euclidean norm of the four-dimensional pilot-domain command accepted by the PSF. |
| `governance.policy_version` | `L5-policy-v1` | active | Default Layer-5 policy version stored in decision provenance and SETD metadata. |
| `governance.model_set_id` | `PHX-forward-unvalidated-qLPV` | active | Identifier of the model/Twin set stored in provenance and KStore records. |
| `governance.evidence_type` | `simulation` | active | Default evidence label used by GovernanceManager when no explicit evidence_type is supplied. |
| `governance.identity_valid` | `true` | active | Governance identity gate that must be true for final decision authorization. |
| `governance.policy_valid` | `true` | active | Governance policy-compliance gate that must be true for final decision authorization. |
| `governance.authority_valid` | `true` | active | Governance authority gate that must be true for final decision authorization. |
| `knowledge.backend` | `FILE` | active | Persistence backend selector, either FILE or EMBEDDED_DB. |
| `knowledge.directory` | `runtime/kstore` | active | Package-relative/absolute KStore fallback directory used only when TDDT_KSTORE_ROOT is not set. |
| `knowledge.require_hashed_references` | `true` | active | Requires CRP/SARG/TEP references to carry id, version and hash/sha256. |
| `knowledge.online_persistent_writes` | `false` | declared invariant metadata; current online persistent writes are hard-coded false | Declared online-write policy; current engine hard-codes persistent online writes to false. |
| `knowledge.reference_cache_max` | `32` | active | Maximum number of resolved reference descriptors held in the bounded LRU-style reference cache. |
| `knowledge.persist_queue_max` | `64` | active | Maximum number of queued persistence records before critical-loss fail-closed behavior. |
| `knowledge.tep_coverage_min` | `0.0` | active | Minimum numeric TEP coverage accepted for normal decisions when coverage is supplied. |
| `knowledge.segment_records` | `256` | legacy/declaration key; FILE segmentation uses knowledge.file_segment_records | Legacy/declaration record-count key; current FILE backend uses knowledge.file_segment_records. |
| `knowledge.file_segment_records` | `256` | active | Maximum number of committed SS records stored in one FILE segment before rotation. |
| `knowledge.require_tep_layer2_provenance` | `true` | active | Requires each TEP reference source_layer to be Layer2, Layer 2, or L2. |
| `knowledge.min_experience_records` | `1` | active | Minimum persisted offline experience records required before SETD finalization. |
| `knowledge.file_segment_max_bytes` | `1048576` | active | Maximum SS segment size in bytes; also contributes to the hard per-record upper bound. |
| `knowledge.file_record_max_bytes` | `262144` | active | Maximum serialized SS record size in bytes; oversized critical records fail closed. |
| `knowledge.setd_component_items` | `128` | active | Maximum semantic list items or dictionary entries targeted per SETD component shard. |
| `knowledge.setd_component_max_bytes` | `1048576` | active | Maximum physical SETD component-part size in bytes, with raw JSON-byte sharding fallback for oversized values. |
| `knowledge.setd_keep_versions` | `3` | active | Number of newest valid SETD FILE packages retained by KStore.compact(). |
| `knowledge.layout` | `segmented-ss+multi-file-setd-v2` | declared layout metadata; current FILE layout is implemented as segmented-ss+multi-file-setd-v2 | Declared layout label matching the implemented segmented SS plus multi-file SETD FILE backend. |
| `knowledge.monolithic_ss_stream` | `false` | declared invariant metadata; current FILE backend hard-codes monolithic stream=false | Declared false invariant; current FILE implementation never creates one global ss_kstore.jsonl. |
| `lifecycle.learning_mode` | `OFFLINE_SE` | active | Default learning mode used when run() or CLI does not specify OFFLINE_SE or ONLINE_JSBSIM. |
| `lifecycle.offline_episode_limit` | `1` | declared invariant metadata; current KStore enforces exactly one completed offline episode via marker files | Declared single-episode limit; current KStore enforces one completed offline episode by OFFLINE_EPISODE_COMPLETED.json. |
| `lifecycle.online_retraining_episodes` | `0` | declared invariant metadata; current ONLINE_JSBSIM path hard-codes no new training episode/retraining | Declared zero-online-retraining invariant; current ONLINE_JSBSIM path does not start a training episode. |
| `lifecycle.setd_required_online` | `true` | active | Requires a verified/recoverable SETD-KStore before ONLINE_JSBSIM can continue beyond lifecycle gate. |
| `testing.allow_fixture_verification` | `false` | active | Testing-only flag allowing candidates marked provenance.test_fixture=true to be treated as verified; shipped false. |
| `policy.decision_weight_min` | `0.0` | active | Lower bound applied to intermediate guidance-adjusted decision weights before simplex normalization. |
| `policy.decision_weight_max` | `10.0` | active | Upper bound applied to intermediate guidance-adjusted decision weights before simplex normalization. |
| `policy.meso_gain` | `1.0` | active | Gain applied to Meso/MRG objective-weight guidance relative to configured base weights. |
| `policy.slow_gain` | `1.0` | active | Gain applied to Slow objective-weight guidance relative to configured base weights. |
| `policy.allowed_runtime_keys` | `["risk_bias","energy_bias","uncertainty_bias"]` | active | Policy-parameter keys that current-cycle Layer-3.3 guidance may modify in Theta5. |
| `policy.allowed_online_update_keys` | `["risk_bias","energy_bias","uncertainty_bias"]` | active | Policy-parameter keys accepted from a Layer-7-authorized bounded online update. |
| `policy.online_delta_max` | `0.1` | active | Maximum Euclidean norm allowed for a Layer-7 online policy delta. |
| `policy.safe_parameter_bounds.risk_bias` | `[-0.1,0.1]` | active | Inclusive safe [min,max] projection bounds for the Layer-7-updatable policy parameter risk_bias. |
| `policy.safe_parameter_bounds.energy_bias` | `[-0.1,0.1]` | active | Inclusive safe [min,max] projection bounds for the Layer-7-updatable policy parameter energy_bias. |
| `policy.safe_parameter_bounds.uncertainty_bias` | `[-0.1,0.1]` | active | Inclusive safe [min,max] projection bounds for the Layer-7-updatable policy parameter uncertainty_bias. |
| `experience.fast_per_meso` | `3` | active | Number of Fast experience records aggregated into one Meso aggregate/MRG update. |
| `experience.meso_per_slow` | `2` | active | Number of Meso aggregates combined into one Slow aggregate. |
| `experience.meso_history_max` | `64` | active | Maximum Meso aggregates retained in bounded RAM. |
| `experience.slow_history_max` | `32` | active | Maximum Slow aggregates retained in bounded RAM. |
| `experience.mrg_history_max` | `64` | active | Maximum MRG guidance records retained in bounded RAM. |

## 24. Configuration precedence and path behavior

`Layer5Config.resolve()` expands `$ENV` and `~`; absolute paths are resolved directly and relative paths are resolved against the package root inferred from the configuration source file.

`Layer5Config.env_path(NAME)` reads `os.environ[NAME]` first, then `paths.NAME`; KStore additionally falls back to `knowledge.directory` when neither root source is configured.

## 25. Typical workflows

### 25.1 Serialized decision only — no environment execution

```bash
source configs/environment.sh
tddt-layer5 run-layer4 \
  --input /path/to/layer4_result.json \
  --output runtime/layer5_result.json \
  --learning-mode OFFLINE_SE
```

This evaluates and records OFFLINE_SE experience but does not invoke Layer-2 callbacks unless `--execute-environment` is also supplied.

### 25.2 One offline single episode in Python

```python
cfg = Layer5Config.from_yaml("configs/configuration_phoenix.yaml")
engine = Layer5Engine(cfg)

engine.register_layer2_twin_adapter("WingMPET", wing_step)
engine.register_layer2_twin_adapter("MESA_NAV", mesa_step)
engine.register_layer2_twin_adapter("Climate", climate_step)

for layer4_result in episode_inputs:
    r = engine.run(layer4_result, learning_mode="OFFLINE_SE", execute_environment=True)
    if not r.ok:
        raise RuntimeError("Layer-5 cycle failed")

manifest = engine.finalize_offline_episode()
```

A second completed offline episode at the same KStore root is rejected by `OFFLINE_EPISODE_COMPLETED.json`.

### 25.3 Online JSBSim decision

```bash
export TDDT_PTLIB_ROOT=/absolute/path/to/pt_lib_v20260907_0608
export TDDT_KSTORE_ROOT=/persistent/path/to/layer5_kstore
source configs/environment.sh   # re-export after setting/adjust as needed

tddt-layer5 verify-setd
tddt-layer5 run-layer4 \
  --input /path/to/layer4_result.json \
  --learning-mode ONLINE_JSBSIM \
  --execute-environment \
  --output runtime/layer5_online_result.json
```

Because the shipped `environment.sh` defines `TDDT_PTLIB_ROOT` with `${TDDT_PTLIB_ROOT:-}`, setting it before sourcing preserves the external path.

### 25.4 Human-supervised cycle

```bash
tddt-layer5 run-layer4 \
  --input /path/to/layer4_result.json \
  --requested-mode SUPERVISED \
  --human-approval \
  --human-approver operator-01
```

See §12 for the exact current SUPERVISED request semantics.

### 25.5 Layer-7 bounded policy update

```bash
tddt-layer5 run-layer4 \
  --input /path/to/layer4_result.json \
  --policy-update /path/to/layer7_policy_delta.json
```

## 26. Test and validation commands

```bash
./run_tests.sh
# equivalent:
PYTHONPATH=src python -m unittest discover -s tests -v

./run_demo.sh

tddt-layer5 preflight --strict-external
tddt-layer5 inspect-phoenix
tddt-layer5 verify-setd
```

The package regression suite contains 100 tests covering Layer-4 boundaries, candidate verification, CI/admissibility, Phoenix fail-closed behavior, qLPV, PSF/RTA, offline/online lifecycle, KStore chunking/recovery, policy/guidance, formal Layer-6 fields, Edge profiles, TEP provenance, SETD prior, and PT_LIB externalization.

## 27. Notes on shipped examples

`examples/layer4_result_unverified_example.json` is a real unverified Layer-4-style example and should produce fail-closed `HOLD`.

`examples/layer4_result_verified_TEST_FIXTURE.json` is explicitly marked `test_fixture=true` and is rejected as verified under the shipped configuration because `testing.allow_fixture_verification=false`; enabling that flag is for tests only and is not flight evidence.

## 28. Safety and deployment interpretation

A feature can be fully implemented yet intentionally unavailable for execution when its evidence gate is false; in this package the unvalidated full-envelope/transition path, local mixer/servo/ESC-dependent non-zero qLPV correction, differential-thrust yaw, and direct PWM remain fail-closed by design.

Layer 5 validates **decision safety** only; Layer 6 remains responsible for independent execution safety, including actuator identity, range, unit, timing, health, acknowledgment and gateway checks.

---

**End of complete usage reference for `layer5_v20260911_1510`.**


## v20260904_1028 orchestration hardening

- Valid `OFFLINE_SE` HOLD results caused by normal admissibility/verification fail-closed gates are persisted as non-actuating Fast knowledge. Invalid contract/lifecycle input is not learned.
- This permits the one allowed offline episode to finalize SS-KStore into SETD-KStore even when physical Phoenix mapping remains intentionally unvalidated.
- `PTLibJSBSimAdapter.prepare()` and `connect()` no longer latch successful state after explicit negative external readiness results.
- No actuator mapping, mixer validation, direct PWM, or safety gate has been relaxed.

## Runtime Phoenix commissioning certificate — v20260905_1908

`PhoenixSpecialization.apply_runtime_validation_certificate(cert)` accepts legacy `PTLIB-Phoenix-control-commission-v1` for nominal control and `PTLIB-Phoenix-control-commission-v2` for nominal control plus simulation-only effective actuator identification. V2 servo/ESC evidence must be measured from the held-SITL ArduPilot output path, carry `scope=effective_sitl_command_path`, and is never real-aircraft evidence. `QLPVCorrectionKernel.bind_runtime_actuator_model(cert)` then builds the exact-profile-bound actuator-local qLPV realization; per-candidate chance/PSF/RTA/Governance gates remain mandatory.

`PTLibJSBSimAdapter.commission_control_path()` invokes the external PT_LIB bounded commissioning API.

`PTLibJSBSimAdapter.ensure_external_control_ready()` establishes FBWA, arm, GNSS-denied and trim readiness immediately before the first authorized external Layer5 command.

The nominal tracker consumes Layer4 `trajectory`; Layer4's five-dimensional `actions` retain their hypothetical optimization semantics and are never treated as physical actuator commands.

## TDOC external-control stream bridge — v20260906_1234

When TDOC supplies rate-sync configuration, `PTLibJSBSimAdapter.safe_control_write()` forwards the FINAL normalized pilot-domain command to PT_LIB's TDOC stream API. The command is refreshed by PT_LIB at the configured boundary rate until TDOC/Layer5 provides a newer FINAL command or the TTL expires. Layer5 does not delegate route, MPC, FINAL, RTA, or governance decisions to PT_LIB.


## PT_LIB FMI 0.8.0 migration (v20260909_1144)

`ONLINE_JSBSIM` now uses external `pt_lib_v20260909_0932` through its documented `PTLibFmiClient` facade and resolves the external FMI 2.0 Co-Simulation artifacts exclusively through `EXT_FMU_SIM_ROOT`. The required FMUs are `ArduPilotController.fmu` and `JSBSimPhoenix.fmu`; Docker/container runtime is not part of this online execution path. The command order is prepare, set initial geospatial state before connect, connect, precheck, set FBWA, set HOME, arm, enable GNSS-denied mode, acquire trim, set environment, then use `send_pilot_command` with `read_state`/`read_actuator_feedback`. ArduPilot remains the mixer owner and direct PWM remains prohibited. `OFFLINE_SE` remains independent of PT_LIB and these FMUs.


### Problem-19 runtime actuator identification

| Variable | Default | Meaning |
|---|---:|---|
| `qlpv.allow_runtime_sitl_actuator_model` | `true` | Allows a calibrated actuator-local qLPV realization to be built only from an accepted PT_LIB commissioning-v2 certificate. |
| `qlpv.runtime_model_scope` | `layer5_local_actuator_correction_only` | Declares that the runtime model corrects actuator-local error around an already Layer4-verified trajectory and is not an aircraft-identification model. |

## Offline model certificate v3

`Layer5-Phoenix-offline-model-certificate-v3` is accepted as OFFLINE simulation-only nominal-control evidence and may contain phase-specific verification throttle paths. A phase-specific path does not authorize online actuation or physical feasibility; it only bounds the Layer4→WingMPET verification command mapping. PT_LIB/ArduPilot commissioning remains the online execution authority.

### Solution 1 — Monotonic offline control-validity finalization

When TDOC supplies `knowledge_quality.control_knowledge_valid` and `phase_control_coverage`, Layer5 finalization may downgrade the claim but must never upgrade an explicit false claim; reusable control knowledge requires global control evidence and complete required-phase coverage.

### Solution 2 vertical-regime nominal seed

`PhoenixSpecialization.offline_vtol_seed_controls()` returns simulation-only nominal pilot-domain seed commands for `vertical_takeoff` and `hover`; these values are derived from the Phoenix analytic hover equilibrium plus configurable bounded margins and are never evidence by themselves, never direct PWM, and remain subject to Layer4 Full-Fidelity, Layer5 safety/governance/FINAL, and Layer2 control-effect validation.

### Solution 3: physics-derived vertical_takeoff seed

`PhoenixSpecialization.offline_vtol_seed_controls()` derives the `vertical_takeoff` normalized collective from the source Phoenix motor thrust law, mission mass and `phoenix.nominal_tracking.vertical_takeoff_thrust_margin_fraction`.  The result is a simulation-only nominal seed for Layer-4 Full-Fidelity testing and is not control evidence or Online actuator authorization.

### Solution 4 — Hover nominal vertical-regime control

The hover nominal control is centered on a source-motor-law force-balance collective and may add bounded recovery correction for altitude loss or downward NED velocity; it does not reduce the collective below the force-balance base, and a neutral hover elevon trim is used only by the OFFLINE WingMPET verification mapping.

## Solution 5 hover operating-point context
`PhoenixSpecialization.offline_vtol_seed_controls(operating_context)` accepts optional `air_density_kg_m3`, `battery_soc`, and `environment_fingerprint`. Density and SOC gate the validity of the source-motor-law hover operating point; they do not create unsupported `k_T` or voltage derating. The returned `physics_basis.pilot_to_motor_mapping` defines the auditable normalized-command chain.

## Solution 6 — Regime-aware nominal tracking
`PhoenixSpecialization._trajectory_nominal_controls(candidate)` now selects one regime inside the existing Phoenix specialization: `vertical_takeoff_force_vertical_rate`, `hover_force_altitude_vertical_rate`, `transition_blended_qLPV_reference`, `vertical_landing_descent_rate`, or `wing_borne_airspeed`.

`vertical_takeoff_climb_rate_gain_per_m_s` adds bounded collective for requested upward vertical rate during vertical takeoff.
`vertical_takeoff_max_feedback_correction_norm` bounds takeoff vertical-rate collective correction.
`vertical_landing_descent_feedforward_gain_per_m_s` reduces collective according to the verified Layer4 descent-rate reference.
`vertical_landing_descent_error_gain_per_m_s` adds bounded braking collective when downward velocity exceeds the reference.
`vertical_landing_max_collective_reduction_norm` bounds landing feed-forward collective reduction.
`vertical_landing_max_braking_boost_norm` bounds landing braking correction.

The terminal AGL corridor is not recreated in Layer5; Layer4 remains its verification owner.

## Solution 7 OFFLINE hover certificate binding
`Layer5-Phoenix-offline-model-certificate-v4` carries a phase-bound `Layer5-Phoenix-hover-command-map-v2`. The hover mapping certificate is simulation-only and includes model/airframe identity plus climate/state/action validity envelopes. It never authorizes Online execution or direct PWM; WingMPET Full-Fidelity verification remains mandatory.


## Solution 14 — Offline finalization monotonic validity contract

`Layer5Engine.finalize_offline_episode()` is fail-closed for reusable control knowledge. TDOC must explicitly provide both `knowledge_quality.control_knowledge_valid` and `knowledge_quality.phase_control_coverage.all_required_control_phases`. Missing inputs are treated as `false`; positive global counters alone can never synthesize a `true` control-validity result. Layer5 may downgrade an explicit TDOC `true` when global evidence is insufficient, but it may never upgrade `false` or absent evidence to `true`. The audit contract is `Layer5-offline-control-validity-monotonic-v1`.

## Solution 2 v2 — vertical_takeoff physics-derived surface trim

`PhoenixSpecialization.offline_vtol_seed_controls()` now derives the `vertical_takeoff` symmetric elevon operating trim from the source Phoenix propwash pitch-moment equilibrium instead of inheriting the forward-flight trim. The takeoff phase record exposes `surface_trim_rad`, `symmetric_elevon_trim_rad`, and `surface_trim_basis=phoenix_source_propwash_pitch_equilibrium`; the physics basis records the source propwash coefficients, center-of-pressure geometry, rotor speed, `Iyy`, pitch-moment slope, residual, climb-rate reference and vertical-acceleration request. Full-Fidelity WingMPET verification remains mandatory.

## Solution 3 v2 — Vertical landing physics basis

`offline_vtol_seed_controls()` emits `physics_basis.vertical_landing_physics_basis` with schema `Phoenix-vertical-landing-physics-basis-v1`. The record binds the landing reference to the Phoenix source motor law, mass/weight support, same-cycle density/SOC validity, descent-rate target, bounded collective reduction/braking boost, terminal AGL corridor authority, and the pilot-to-motor normalization contract. The landing operating point is a reference around which the existing descent-rate controller modulates collective; WingMPET Full-Fidelity remains the physical feasibility authority.

## P2-4 — claim scope versus SITL execution readiness

`PhoenixSpecialization.claim_scope()` separates current simulation execution capability from broader validation evidence. `phase_execution_capability()` may report supported SITL phases after runtime commissioning while `claim_scope.status=CLAIM_LIMITED_TO_SITL` remains in force. Runtime commissioning is not allowed to promote autonomous-ArduPilot VTOL, full-envelope aerodynamic, or real-aircraft flight validation claims.
