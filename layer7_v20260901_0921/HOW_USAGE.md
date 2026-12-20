# HOW_USAGE.md — TDDT Layer 7 v0.3.0

This is the complete calling and usage reference for the implementation contained in `layer7_v20260901_0921.tar.gz`.

Layer 7 is an **Edge-oriented Gaussian/Bayesian error-feedback and safe-adaptation side module managed by TDOC**; it never owns actuator execution, never writes direct PWM/RPM/servo commands, and never owns the lifecycle of Layers 2–6.

## 1. Core execution path

```text
TDOC/PT_LIB evidence
 -> EvidenceGate
 -> ResidualEngine
 -> SparseGP + Bayesian attribution + drift
 -> Deterministic Route
 -> Fast/Meso/Slow Trigger
 -> CandidateUpdate
 -> Bounds/Stability/Shadow/Governance
 -> TDOC safe-commit handshake
 -> typed feedback to L2/L3
```

The implementation preserves these mandatory invariants: `tdoc_managed=true`, `direct_actuation_allowed=false`, `require_field_for_persistent=true`, and `fail_closed_structural=true`.

## 2. Requirements and installation

| Item | Value |
| --- | --- |
| Python | `>=3.10` |
| Runtime dependency | `numpy>=1.24` |
| Regression dependency | `pytest>=7.0` |
| Package | `tddt-layer7` |
| Package version | `0.3.0` |
| Console command | `tddt-layer7` |
| TDOC contract | `tdoc-layer7-v2` |
| Trigger owner | `TDOC` |

```bash
tar -xzf layer7_v20260901_0921.tar.gz
cd layer7_v20260901_0921
python3 -m venv env
. env/bin/activate
python -m pip install -e .
tddt-layer7 --config configs/default.json preflight
tddt-layer7 --config configs/default.json demo
python -m pytest -q
```

`pip install -e .` must be run from the extracted directory containing `pyproject.toml`.

### 2.1 Helper scripts

```bash
./scripts/install_editable.sh
./scripts/preflight.sh
./scripts/run_demo.sh
./scripts/run_tests.sh
./scripts/run_tests.sh -k routing
```

`run_tests.sh` forwards additional arguments to `pytest`.

## 3. Environment variables


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `TDDT_TDOC_ROOT` | filesystem path | Unset | External TDOC installation/root path. | Shown by preflight for deployment discovery; TDOC is not vendored. |
| `TDDT_PTLIB_ROOT` | filesystem path | Unset | External PT_LIB root path. | Used by `PTLibExternalAdapter` to detect PT_LIB and locate its data contract. |
| `TDDT_KSTORE_ROOT` | filesystem path | Unset | Persistent knowledge-store root. | Enables bounded disk-backed `layer7/SS-KStore` and `layer7/SETD-KStore`; otherwise knowledge storage is memory-only. |
| `TDDT_LAYER7_STATE_ROOT` | filesystem path | Unset | Persistent Layer-7 commit/rollback state root. | Used unless `state_root=` is explicitly passed to the Python constructor. |



When no `state_root` and no `TDDT_LAYER7_STATE_ROOT` are supplied, persistent commit state defaults to `$PWD/.layer7_state`.

## 4. Command-line interface

```text
usage: tddt-layer7 [-h] [--config CONFIG] {preflight,demo,process,offline,manifest} ...
```


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `-h`, `--help` | CLI switch | n/a | Shows parser help. | Use at the global or subcommand level. |
| `--config CONFIG` | Global option | None | Selects a Layer-7 JSON configuration file. | Place it before the subcommand; omission uses dataclass defaults. |
| `preflight` | Subcommand | n/a | Runs packaging and architecture preflight checks. | Use immediately after installation. |
| `demo` | Subcommand | n/a | Runs the built-in nonstructural FIELD demonstration. | Use as an end-to-end smoke test. |
| `manifest` | Subcommand | n/a | Prints the TDOC registration manifest. | Use during TDOC side-module discovery/registration. |
| `process` | Subcommand | n/a | Processes one online TDOC transaction. | Use for runtime FIELD/HIL/simulation/reference evidence. |
| `--input INPUT` | `process`/`offline` option | Required | Points to an input JSON file. | The file is parsed and passed to the corresponding side-module method. |
| `--output OUTPUT` | `process`/`offline` option | stdout | Selects a JSON output file. | If omitted, JSON is printed to standard output. |
| `offline` | Subcommand | n/a | Processes one offline simulation/reference error packet. | Use to build tempered non-field knowledge without operational commit authority. |



Canonical commands:

```bash
tddt-layer7 --config configs/default.json preflight
tddt-layer7 --config configs/default.json manifest
tddt-layer7 --config configs/default.json demo
tddt-layer7 --config configs/default.json process --input input.json --output output.json
tddt-layer7 --config configs/default.json offline --input offline.json --output offline_output.json
```

All CLI JSON uses indentation and sorted keys; uncaught parsing/validation errors produce a non-zero process exit.

## 5. Complete configuration reference

`load_config(None)` uses dataclass defaults; a partial nested JSON file overrides only supplied keys.



### 5.1 `gp`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `gp.max_points` | int | 32 | Maximum sparse-GP dictionary points per family. | Caps GP memory and update cost. |
| `gp.length_scale` | float | 1.0 | RBF-kernel length scale. | Controls correlation decay in feature space. |
| `gp.signal_variance` | float | 1.0 | RBF-kernel signal variance. | Sets prior function amplitude. |
| `gp.noise_variance` | float | 0.05 | Default GP observation-noise variance. | Regularizes prediction and anomaly calculation. |
| `gp.jitter` | float | 1e-08 | Small diagonal numerical jitter. | Improves GP matrix stability. |
| `gp.novelty_variance` | float | 0.2 | Variance threshold for admitting a new GP basis point. | Controls sparse dictionary growth. |
| `gp.min_variance` | float | 1e-09 | Minimum variance floor. | Prevents unstable division/log-density operations. |


### 5.2 `drift`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `drift.max_run_length` | int | 32 | Maximum retained changepoint run length. | Bounds Bayesian drift memory/CPU. |
| `drift.hazard` | float | 0.02 | Per-sample prior changepoint hazard. | Controls prior regime-reset probability. |
| `drift.prior_mean` | float | 0.0 | Prior changepoint-model mean. | Seeds Bayesian drift inference. |
| `drift.prior_precision` | float | 1.0 | Prior precision of the changepoint mean. | Controls prior confidence. |
| `drift.observation_variance` | float | 1.0 | Observation variance for changepoint inference. | Scales run-length likelihoods. |
| `drift.persistence_lambda` | float | 0.2 | EWMA coefficient for drift persistence. | Controls persistence responsiveness. |
| `drift.anomaly_threshold` | float | 3.0 | Anomaly threshold for drift evidence. | Used with bias threshold to declare drift. |
| `drift.bias_threshold` | float | 0.1 | Absolute GP-mean threshold for drift evidence. | Avoids treating zero-mean surprises as persistent bias. |


### 5.3 `thresholds`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `thresholds.domain` | float | 1.0 | Domain-route threshold. | Activates Layer-2 routing. |
| `thresholds.alignment` | float | 0.5 | Alignment-route threshold. | Activates Layer-3.1 routing. |
| `thresholds.coupling` | float | 1.0 | Coupling adaptation rate. | Must not exceed `meso_relation`. |
| `thresholds.synchronization` | float | 0.5 | Synchronization-route threshold. | Activates Layer-3.3 routing. |
| `thresholds.decision` | float | 0.5 | Decision-error threshold. | Activates policy routing. |
| `thresholds.execution` | float | 0.25 | Execution-mismatch threshold. | Activates execution diagnosis/anti-compensation. |
| `thresholds.latency` | float | 0.25 | Absolute execution-latency threshold. | Activates execution route on timing error. |
| `thresholds.attribution_confidence` | float | 0.45 | Confidence threshold for low-confidence route tagging. | Does not veto deterministic routes. |
| `thresholds.fast_anomaly` | float | 2.0 | Minimum anomaly for the Fast trigger. | Used with accepted evidence. |
| `thresholds.meso_persistence` | float | 0.45 | Minimum persistence for Meso trigger. | Applied on a Meso boundary. |
| `thresholds.meso_attr_confidence` | float | 0.35 | Minimum attribution confidence for Meso trigger. | Applied on a Meso boundary. |
| `thresholds.meso_min_evidence` | int | 3 | Minimum evidence count for Meso trigger. | Prevents premature Meso adaptation. |
| `thresholds.slow_structural_error` | float | 0.75 | Minimum structural-error score for Slow trigger. | Required for persistent adaptation. |
| `thresholds.slow_ess_min` | float | 3.0 | Minimum ESS for Slow trigger/validation. | Provides evidence-sufficiency gating. |
| `thresholds.slow_maturity_min` | float | 0.6 | Minimum maturity for Slow trigger. | Prevents immature persistent adaptation. |
| `thresholds.catastrophic` | float | 4.0 | Catastrophic post-commit score threshold. | Triggers degraded/rollback handling. |
| `thresholds.topology_chatter` | float | 0.5 | Maximum topology change ratio. | Blocks graph change and starts dwell lock when exceeded. |
| `thresholds.oscillation` | float | 0.6 | Maximum update sign-flip ratio. | Damps oscillating corrections. |
| `thresholds.stability_margin` | float | 0.001 | Minimum stability/shadow margin. | Used by structural validation. |
| `thresholds.shadow_min_improvement` | float | -1e-09 | Minimum active-minus-shadow loss improvement. | Allows numerically equal performance within tolerance. |
| `thresholds.rollback_degradation` | float | 0.25 | Relative post-commit loss degradation tolerance. | Triggers rollback monitoring above baseline*(1+value). |
| `thresholds.max_uncertainty` | float | 10.0 | Maximum allowed post-commit uncertainty. | Triggers rollback monitoring if exceeded. |


### 5.4 `rates`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `rates.fast_state` | float | 0.5 | Fast state-correction rate. | Must be at least the Meso and Slow rates. |
| `rates.meso_relation` | float | 0.1 | Maximum relation-level adaptation rate. | Upper-bounds W/K rates. |
| `rates.slow_structural` | float | 0.02 | Maximum Slow structural adaptation rate. | Upper-bounds epsilon/omega/policy/constraint rates. |
| `rates.weight` | float | 0.05 | Trust-weight adaptation rate. | Must not exceed `meso_relation`. |
| `rates.coupling` | float | 0.05 | Coupling adaptation rate. | Must not exceed `meso_relation`. |
| `rates.epsilon` | float | 0.02 | Consistency-tolerance adaptation rate. | Must not exceed `slow_structural`. |
| `rates.omega` | float | 0.01 | Omega-region adaptation rate. | Must not exceed `slow_structural`. |
| `rates.policy` | float | 0.02 | Policy adaptation rate. | Must not exceed `slow_structural`. |
| `rates.constraints` | float | 0.02 | Constraint adaptation rate. | Must not exceed `slow_structural`. |
| `rates.oscillation_decay` | float | 0.5 | Multiplier for excessive oscillation. | Damps repeated sign-flip updates. |


### 5.5 `edge`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `edge.fast_period_s` | float | 1.0 | Declared Fast-loop period in seconds. | Documents expected cadence; boundaries are call-count based. |
| `edge.fast_per_meso` | int | 3 | Fast calls per Meso boundary. | Defines Meso cadence. |
| `edge.meso_per_slow` | int | 2 | Meso boundaries per Slow boundary. | Defines Slow cadence. |
| `edge.max_cycle_candidates` | int | 8 | Maximum hidden-loop cycle candidates per call. | Bounds cycle/LCI processing. |
| `edge.max_edges` | int | 64 | Maximum topology edge count. | Bounds graph size. |
| `edge.topology_dwell_ticks` | int | 2 | Topology hysteresis/dwell ticks. | Suppresses graph chattering. |
| `edge.shadow_window` | int | 24 | Maximum shadow-validation sample count. | Bounds external validation effort. |
| `edge.post_commit_monitor_ticks` | int | 6 | Matching-version calls monitored after commit. | Bounds rollback surveillance. |
| `edge.evidence_window` | int | 64 | Maximum ESS evidence weights retained. | Bounds evidence memory. |
| `edge.oscillation_window` | int | 8 | Maximum recent updates retained per parameter. | Bounds anti-oscillation memory. |
| `edge.kstore_max_records` | int | 256 | Maximum SS-KStore records in RAM. | Bounds streaming memory. |
| `edge.kstore_segment_records` | int | 64 | Records per persistent SS-KStore segment. | Controls segment rotation. |
| `edge.kstore_max_segments` | int | 8 | Maximum persistent SS-KStore segments. | Bounds disk use and must be positive. |
| `edge.setd_max_packages` | int | 32 | Maximum persistent SETD packages. | Bounds slow-knowledge disk use and must be positive. |
| `edge.freshness_max_s` | float | 2.0 | Maximum execution/prediction/network timestamp span in seconds. | Rejects stale or inconsistent evidence. |
| `edge.require_semantic_metadata` | bool | True | Requires canonical output semantic metadata. | Rejects common outputs with missing semantics when true. |
| `edge.require_ptlib_correlation` | bool | True | Requires PT_LIB correlation equalities. | Rejects broken FIELD/HIL chains when true. |


### 5.6 `knowledge`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `knowledge.simulation_prior_cap` | float | 10.0 | Maximum effective non-field reliability mass. | Prevents simulation/reference/HIL from dominating field reliability. |
| `knowledge.simulation_power` | float | 0.2 | Discount weight for each non-field reliability observation. | Tempers non-field prior influence. |
| `knowledge.epsilon_quantile` | float | 0.95 | Residual quantile used for epsilon candidates. | Builds robust consistency tolerance from bounded history. |
| `knowledge.require_context_for_persistent` | bool | True | Requires CRP and SARG IDs for persistent adaptation. | Blocks persistent learning without context/reference conditioning. |


### 5.7 Architecture-level configuration


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `fail_closed_structural` | boolean | True, invariant | Requires structural adaptation to fail closed. | Setting false raises `ValueError`. |
| `require_field_for_persistent` | boolean | True, invariant | Requires FIELD evidence for persistent operational adaptation. | Setting false raises `ValueError`. |
| `tdoc_managed` | boolean | True, invariant | Declares TDOC as orchestration/trigger owner. | Setting false raises `ValueError`. |
| `direct_actuation_allowed` | boolean | False, invariant | Forbids direct Layer-7 actuator control. | Setting true raises `ValueError`. |



The rate hierarchy is enforced as `fast_state >= meso_relation >= slow_structural >= 0`; `weight` and `coupling` may not exceed `meso_relation`, and `epsilon`, `omega`, `policy`, and `constraints` may not exceed `slow_structural`.

The shipped `configs/default.json` omits supported keys `gp.jitter`, `gp.min_variance`, `drift.prior_mean`, `drift.prior_precision`, and `drift.observation_variance`; they retain the defaults documented above.

## 6. Common data conventions


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `NumberMap` | object<string, number> | n/a | A named scalar vector represented as a JSON object. | Use matching keys for maps that must be differenced. |
| Bounds | JSON `[lo, hi]` | n/a | A closed lower/upper numeric interval. | Supply explicit physical bounds for safety-sensitive updates. |
| Vector | array<number> | n/a | An ordered numeric vector. | Keep ordering identical across theta mean/residual/Jacobian/bounds. |
| Matrix | array<array<number>> | n/a | A row-major numeric matrix. | Dimensions must match the corresponding vector update. |
| Topology edge | `[source,destination]` | n/a | One directed twin-to-twin edge. | Use identifiers consistent with W/K/TEP keys. |
| Coupling key | string `A->B[:type]` | n/a | Identifier of a directed coupling parameter. | Use consistently across coupling maps and hints. |
| Timestamp | number | n/a | Time in the deployment common time base, normally seconds. | Execution/prediction/network span must satisfy `freshness_max_s`. |
| Version | string or integer JSON | n/a | Immutable configuration/snapshot identifier normalized to string. | Execution/prediction/network must match before evidence is accepted. |
| Semantic record | object `{quantity,unit,frame}` | n/a | Canonical TDOC meaning of one output signal. | Execution and prediction records must match exactly on common outputs. |
| `sigma_pred` | variance | n/a | Predictive variance in squared output units. | Used for normalized residuals and corrected uncertainty. |
| Generic physical units | TDOC/application-defined | n/a | Layer 7 does not invent or convert arbitrary domain units. | Canonicalize units/frames upstream and describe them in semantics. |



Canonical semantic form:

```json
{"x":{"quantity":"position","unit":"m","frame":"ENU"}}
```

Semantic comparison is exact and case-sensitive after trimming for `quantity`, `unit`, and `frame`; runtime accepts `semantic` as a fallback for `quantity`, but the shipped JSON schema requires `quantity`.

## 7. Online TDOC input format

Canonical top-level object:

```json
{
  "transaction_id": "txn-001",
  "v": "42",
  "ExecutionEvidence": {},
  "PredictionEvidence": {},
  "NetworkSnapshot": {},
  "DecisionTrace": {},
  "AdaptationHints": {}
}
```

Lowercase aliases `execution`, `prediction`, `network`, `decision`, and `hints` are also accepted by the mapping adapter.


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `transaction_id` | string | `""` | Unique TDOC invocation identifier. | Returned in output and provenance. |
| `v` | string/integer | `"0"` fallback | Common transaction version fallback. | Used when a nested record omits its own version. |
| `ExecutionEvidence` | object | Required | Layer-6/PT_LIB execution evidence. | Supplies real behavior, correlation IDs, and evidence authority. |
| `PredictionEvidence` | object | Required | Version-matched Layer-4/TDDT prediction evidence. | Supplies predicted output/state/variance. |
| `NetworkSnapshot` | object | Required | Atomic Layer-3/TDOC network snapshot. | Supplies STD/W/K/G/CoC/validity and commit boundary. |
| `DecisionTrace` | object | Optional | Layer-5 decision trace. | Supplies regret, violations, and decision provenance. |
| `AdaptationHints` | object | Optional | Explicit application-specific diagnostics/bounds/validation/context. | Supplies information Layer 7 is forbidden to invent. |


### 7.1 `ExecutionEvidence`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `y_real` | NumberMap | Required | Observed post-execution output map. | Compared with `y_hat_td` to form runtime residuals. |
| `u_cmd` | NumberMap | {} / [] | Requested command map. | Compared with `u_applied` for execution diagnosis. |
| `u_applied` | NumberMap | {} / [] | Actually applied command/actuator map. | Detects command-to-actuator mismatch. |
| `x_obs` | NumberMap | {} / [] | Observed state map. | Compared with `x_hat_td` for state residuals. |
| `d_real` | NumberMap | {} / [] | Observed disturbance map. | Carried as execution evidence/context. |
| `actuator_status` | Dict[str, Any] | {} / [] | Execution-device health/status metadata. | Available to diagnostics without granting actuation authority. |
| `timestamp` | float | 0.0 | Execution timestamp. | Used by freshness and latency checks. |
| `planned_timestamp` | Optional[float] | None | Optional planned execution time. | Used to compute latency error. |
| `provenance` | Dict[str, Any] | {} / [] | Execution source/trace metadata. | Preserved for audit. |
| `version` | str | '0' | Execution configuration version. | Must match prediction/network versions. |
| `evidence_type` | EvidenceType | <EvidenceType.FIELD: 'field'> | Evidence authority class. | Only `field` can authorize persistent operational adaptation. |
| `observation_id` | Optional[str] | None | PT_LIB source-observation identifier. | Must match `input_observation_id` for FIELD/HIL. |
| `decision_id` | Optional[str] | None | PT_LIB decision identifier. | Must match `correlates_to_decision_id` for FIELD/HIL. |
| `command_id` | Optional[str] | None | PT_LIB actuator-command identifier. | Must match `correlates_to_actuator_command_id` for FIELD/HIL. |
| `input_observation_id` | Optional[str] | None | Observation identifier referenced by the decision. | Provides the second half of observation correlation. |
| `correlates_to_decision_id` | Optional[str] | None | Decision identifier referenced by the command chain. | Provides the second half of decision correlation. |
| `correlates_to_actuator_command_id` | Optional[str] | None | Command identifier referenced by actuator feedback. | Provides the second half of command correlation. |
| `actuator_feedback_id` | Optional[str] | None | Actuator-feedback record identifier. | Required by the canonical JSON schema and retained at the PT_LIB boundary. |
| `output_semantics` | Dict[str, Dict[str, Any]] | {} / [] | Canonical TDOC semantics keyed by real-output name. | Matched with prediction semantics before Bayesian processing. |



With default `require_ptlib_correlation=true`, FIELD/HIL evidence must satisfy:

```text
observation_id == input_observation_id
decision_id == correlates_to_decision_id
command_id == correlates_to_actuator_command_id
```

The shipped JSON schema also requires non-empty `actuator_feedback_id`; provide it in production even though the runtime equality gate does not pair it to another identifier.



### 7.2 `PredictionEvidence`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `y_hat_td` | NumberMap | Required | Version-matched TDDT predicted-output map. | Subtracted from `y_real`. |
| `x_hat_td` | NumberMap | {} / [] | Predicted state map. | Compared with `x_obs`. |
| `xi_hat` | NumberMap | {} / [] | Predicted composite/network-state map. | Carried for integrations needing extra predicted network state. |
| `sigma_pred` | NumberMap | {} / [] | Predictive variance map. | Normalizes residuals and is combined with GP variance. |
| `jc_pred` | float | 0.0 | Predicted CoC mismatch. | Carried as prediction context. |
| `margin_pred` | float | 0.0 | Predicted consistency/admissibility margin. | Carried as prediction context. |
| `timestamp` | float | 0.0 | Prediction timestamp. | Participates in freshness gating. |
| `provenance` | Dict[str, Any] | {} / [] | Prediction source/trace metadata. | Preserved for audit. |
| `version` | str | '0' | Prediction configuration version. | Must match execution/network versions. |
| `output_semantics` | Dict[str, Dict[str, Any]] | {} / [] | Canonical semantics keyed by predicted-output name. | Must match execution semantics on common keys. |


### 7.3 `NetworkSnapshot`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `std` | NumberMap | {} / [] | Current Shared Trans-Domain State map. | Provides active network-state context and committed snapshot content. |
| `weights` | NumberMap | {} / [] | Current epistemic twin weights `W`. | Base values for bounded `DeltaW`. |
| `couplings` | NumberMap | {} / [] | Current coupling strengths `K`. | Base values for bounded `DeltaK`. |
| `topology` | List[Tuple[str, str]] | {} / [] | Current directed N-Twin edge list. | Used for SCC/cycle analysis and topology candidates. |
| `coc_cost` | float | 0.0 | Current Center-of-Consistency cost `J_C`. | Contributes to network residual/routing/monitoring. |
| `margin` | float | 0.0 | Current consistency/stability margin. | Used by validation and post-commit monitoring. |
| `uncertainty` | float | 0.0 | Aggregate trans-domain uncertainty scalar. | Used in trust and post-commit monitoring. |
| `guidance` | Dict[str, Any] | {} / [] | Current supervisory guidance envelope. | Stored in active snapshots/context. |
| `constraints` | Dict[str, Any] | {} / [] | Current constraint envelope. | Provides baseline context for constraint candidates. |
| `epsilon` | NumberMap | {} / [] | Current consistency tolerances. | Base values for epsilon adaptation. |
| `omega` | NumberMap | {} / [] | Current admissibility/consistency-region parameters. | Base values for `DeltaOmega`. |
| `hidden_loop_lci` | NumberMap | {} / [] | LCI scores keyed by bounded cycle identifier. | Used for hidden-loop attribution and L3.2 routing. |
| `twin_validity` | NumberMap | {} / [] | Validity score per twin. | A value `<=0` hard-gates that twin target weight to zero. |
| `twin_quality` | NumberMap | {} / [] | Quality score per twin. | Multiplies trust score. |
| `twin_freshness` | NumberMap | {} / [] | Freshness score per twin. | Multiplies trust score. |
| `twin_reliability` | NumberMap | {} / [] | External reliability score per twin. | Combined with Layer-7 Bayesian reliability for trust. |
| `timestamp` | float | 0.0 | Atomic network-snapshot timestamp. | Participates in freshness gate. |
| `version` | str | '0' | Atomic network-snapshot version. | Must match execution/prediction versions. |
| `content_hash` | str | '' | Optional upstream snapshot-content hash. | Carried for provenance; v0.3.0 EvidenceGateway does not independently verify it. |
| `boundary_safe` | bool | True | TDOC safe synchronization/commit-boundary flag. | Must be true for persistent safe commit. |
| `metadata` | Dict[str, Any] | {} / [] | Auxiliary network metadata object. | Carries optional baseline bias/UQ/lambda/policy and post-monitor stability state. |



Reserved optional `NetworkSnapshot.metadata` subkeys:


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `bias` | object<string,number> | Optional | Active bias baseline by key. | Used when bounded bias targets are formed. |
| `uncertainty` | object<string,number> | Optional | Active uncertainty baseline by key. | Used when explicit uncertainty targets are formed. |
| `lambda_c` | object<string,number> | Optional | Active CoC-weight baseline. | Used for `DeltaLambda_C`. |
| `policy` | object<string,number> | Optional | Active policy baseline. | Used for policy candidates. |
| `stability_ok` | boolean | Optional | Post-commit runtime stability observation. | A false value can trigger rollback monitoring. |


### 7.4 `DecisionTrace`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `real_cost` | Optional[float] | None | Observed cost of the executed decision. | Compared with feasible reference cost. |
| `feasible_reference_cost` | Optional[float] | None | Feasible reference cost for the same context. | Provides decision-regret baseline. |
| `constraint_violations` | int | 0 | Count of known decision/execution constraint violations. | Activates policy route and post-commit penalty. |
| `decision_confidence` | Optional[float] | None | Layer-5 decision confidence. | Carried for integration/audit. |
| `timestamp` | float | 0.0 | Decision-trace timestamp. | Provides temporal context; not part of the main freshness span in v0.3.0. |
| `version` | str | '0' | Decision-trace version. | Participates in version matching unless empty/`0`. |
| `provenance` | Dict[str, Any] | {} / [] | Decision source/trace metadata. | Preserved for audit. |


### 7.5 `AdaptationHints` — every supported field

Unknown fields in `AdaptationHints` raise `ValueError` by design.



#### Diagnostic residual and raw/reference inputs


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `observation_error` | NumberMap | {} / [] | Precomputed observation-residual map. | Overrides local observation residual calculation. |
| `model_error` | NumberMap | {} / [] | Precomputed model/twin residual map. | Feeds domain residual and attribution. |
| `alignment_error` | NumberMap | {} / [] | Precomputed alignment-residual map. | Feeds L3.1 route/network residual. |
| `coupling_error` | NumberMap | {} / [] | Precomputed coupling-residual map. | Feeds L3.2 route/coupling update. |
| `synchronization_error` | NumberMap | {} / [] | Precomputed synchronization-residual map. | Feeds L3.3 route. |
| `emergent_error` | float | 0.0 | Precomputed emergent network-error magnitude. | Contributes to network residual. |
| `observation_measurements` | NumberMap | {} / [] | Raw observation values. | Compared with `observation_reference` when explicit residual is absent. |
| `observation_reference` | NumberMap | {} / [] | Reference values for raw observations. | Provides local observation-residual baseline. |
| `model_reference` | NumberMap | {} / [] | Reference model outputs. | Compared with `model_prediction` when explicit model residual is absent. |
| `model_prediction` | NumberMap | {} / [] | Model-predicted outputs paired with references. | Used for local model-residual calculation. |
| `alignment_expected` | NumberMap | {} / [] | Expected canonical aligned values. | Compared with `alignment_actual`. |
| `alignment_actual` | NumberMap | {} / [] | Actual aligned values. | Used for local alignment residual. |
| `coupling_observed` | NumberMap | {} / [] | Observed coupling relation values. | Compared with `coupling_predicted`. |
| `coupling_predicted` | NumberMap | {} / [] | Predicted coupling relation values. | Provides coupling-residual baseline. |
| `synchronization_source_times` | NumberMap | {} / [] | Source timestamps keyed by signal/domain. | Compared with canonical time. |
| `synchronization_canonical_time` | Optional[float] | None | Canonical synchronization time. | Enables local synchronization residual calculation. |
| `emergent_observed` | NumberMap | {} / [] | Observed emergent behavior descriptor. | Compared with `emergent_baseline`. |
| `emergent_baseline` | NumberMap | {} / [] | Baseline emergent behavior descriptor. | Provides emergent-error reference. |


#### Attribution, evidence quality, maturity, and governance


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `twin_error_scores` | NumberMap | {} / [] | Optional upstream scores keyed by twin. | Override/supplement internal twin sub-attribution. |
| `edge_error_scores` | NumberMap | {} / [] | Optional upstream scores keyed by edge. | Override/supplement internal edge sub-attribution. |
| `edge_dependency_scores` | NumberMap | {} / [] | Dependency evidence keyed by edge. | Contributes to topology structural score. |
| `edge_risk_scores` | NumberMap | {} / [] | Risk penalty keyed by edge. | Reduces topology activation score. |
| `source_quality` | float | 1.0 | Current evidence quality factor. | Multiplied into ESS weight. |
| `source_validity` | float | 1.0 | Current evidence validity factor. | Multiplied into ESS weight. |
| `source_freshness` | float | 1.0 | Current evidence freshness factor. | Multiplied into ESS weight. |
| `source_credibility` | float | 1.0 | Current evidence credibility factor. | Multiplied into ESS weight. |
| `maturity` | float | 0.0 | Current adaptation evidence maturity score. | Compared with Slow maturity threshold. |
| `structural_error` | float | 0.0 | Aggregate structural mismatch evidence. | Compared with Slow structural threshold. |
| `authorized` | bool | False | Persistent-update authorization flag. | Must be true for persistent/structural governance. |
| `identity_ok` | bool | False | Source/component identity-valid flag. | Must be true for persistent/structural governance. |
| `policy_ok` | bool | False | Policy-conformance flag. | Must be true for persistent/structural governance. |
| `trace_ok` | bool | False | Trace/provenance completeness flag. | Must be true for persistent/structural governance. |
| `approver` | Optional[str] | None | Human/system approver identifier. | Recorded in provenance. |


#### Twin-parameter, state, W, and K inputs


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `theta_mean` | Dict[str, Sequence[float]] | {} / [] | Current parameter mean vector keyed by twin. | Acts as Gaussian/Kalman prior mean. |
| `theta_cov` | Dict[str, Sequence[Sequence[float]]] | {} / [] | Current parameter covariance keyed by twin. | Defines prior parameter uncertainty. |
| `theta_H` | Dict[str, Sequence[Sequence[float]]] | {} / [] | Local parameter-sensitivity/Jacobian matrix keyed by twin. | Maps parameter deviations to residual space. |
| `theta_R` | Dict[str, Sequence[Sequence[float]]] | {} / [] | Residual/noise covariance keyed by twin. | Forms innovation covariance. |
| `theta_residual` | Dict[str, Sequence[float]] | {} / [] | Attributed residual vector keyed by twin. | Drives `DeltaTheta`. |
| `theta_bounds` | Dict[str, Sequence[Tuple[float, float]]] | {} / [] | Per-parameter safe bound pairs keyed by twin. | Projects candidate parameters into admissible domain. |
| `state_gain` | NumberMap | {} / [] | Fast state-correction gain by state key. | Scales `DeltaX`. |
| `state_bounds` | Dict[str, Tuple[float, float]] | {} / [] | Safe corrected-state bounds by key. | Required to project fast state corrections. |
| `weight_bounds` | Dict[str, Tuple[float, float]] | {} / [] | Admissible trust-weight bounds by twin. | Bounds `DeltaW`. |
| `coupling_bounds` | Dict[str, Tuple[float, float]] | {} / [] | Admissible coupling bounds by edge. | Bounds `DeltaK`. |
| `coupling_sensitivity` | NumberMap | {} / [] | Local scalar coupling sensitivity by edge. | Used by Gaussian coupling update. |
| `coupling_variance` | NumberMap | {} / [] | Residual variance by edge. | Controls coupling innovation uncertainty. |
| `coupling_prior_variance` | NumberMap | {} / [] | Prior coupling variance by edge. | Sets prior confidence for coupling update. |


#### Typed Layer-2 correction hints


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `bias_delta` | NumberMap | {} / [] | Requested bias correction by key. | Produces typed `DeltaB`. |
| `bias_bounds` | Dict[str, Tuple[float, float]] | {} / [] | Safe bias bounds by key. | Bounds explicit bias correction. |
| `uncertainty_delta` | NumberMap | {} / [] | Requested uncertainty correction by key. | Produces typed `DeltaU`. |
| `uncertainty_bounds` | Dict[str, Tuple[float, float]] | {} / [] | Safe uncertainty bounds by key. | Bounds explicit uncertainty correction. |
| `quality_delta` | NumberMap | {} / [] | Requested quality correction by key. | Produces typed `DeltaQ`. |
| `quality_bounds` | Dict[str, Tuple[float, float]] | {} / [] | Safe quality bounds by key. | Bounds explicit quality correction. |
| `validity_delta` | NumberMap | {} / [] | Requested validity correction by key. | Produces typed `DeltaV`. |
| `validity_bounds` | Dict[str, Tuple[float, float]] | {} / [] | Safe validity bounds by key. | Bounds explicit validity correction. |
| `reliability_delta` | NumberMap | {} / [] | Requested reliability correction distinct from TEP. | Produces typed `DeltaR`. |
| `reliability_bounds` | Dict[str, Tuple[float, float]] | {} / [] | Safe reliability bounds by key. | Bounds explicit reliability correction. |


#### Policy, constraints, epsilon, omega, and CoC/cycle inputs


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `policy_delta` | NumberMap | {} / [] | Requested policy-parameter correction. | Applied only on policy route through persistent validation. |
| `policy_bounds` | Dict[str, Tuple[float, float]] | {} / [] | Safe policy-parameter bounds. | Projects policy candidates. |
| `constraint_delta` | NumberMap | {} / [] | Requested constraint-parameter correction. | Applied only on policy route through persistent validation. |
| `constraint_bounds` | Dict[str, Tuple[float, float]] | {} / [] | Safe constraint-parameter bounds. | Projects constraint candidates. |
| `omega_delta` | NumberMap | {} / [] | Requested admissibility-region parameter change. | Applied only on L3.2 route. |
| `omega_bounds` | Dict[str, Tuple[float, float]] | {} / [] | Safe omega bounds. | Bounds `DeltaOmega`. |
| `lambda_c_delta` | NumberMap | {} / [] | Requested CoC-weight change. | Produces `DeltaLambda_C` on L3.2 route. |
| `lambda_c_bounds` | Dict[str, Tuple[float, float]] | {} / [] | Safe CoC-weight bounds. | Bounds `DeltaLambda_C`. |
| `cycle_policy_delta` | Dict[str, Any] | {} / [] | Requested hidden-loop policy change. | Produces structural `DeltaCyclePolicy`. |
| `epsilon_residual_history` | Dict[str, Sequence[float]] | {} / [] | Bounded residual history by epsilon key. | Supplies samples for quantile epsilon adaptation. |
| `epsilon_bounds` | Dict[str, Tuple[float, float]] | {} / [] | Safe epsilon-tolerance bounds. | Bounds `DeltaEpsilon`. |


#### TEP coverage and reliability inputs


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `tep_centroids` | Dict[str, Sequence[Sequence[float]]] | {} / [] | Validated TEP centroid vectors keyed by twin. | Define known operating coverage. |
| `tep_descriptor` | Dict[str, Sequence[float]] | {} / [] | Current operating descriptor vector keyed by twin. | Compared with nearest TEP centroid. |
| `tep_max_distance` | NumberMap | {} / [] | Maximum validated centroid distance keyed by twin. | Out-of-range persistent adaptation becomes `COLLECT_ONLY`. |
| `tep_cell` | Dict[str, str] | {} / [] | Current TEP cell identifier keyed by twin. | Keys Bayesian reliability update/candidate. |
| `tep_success` | Dict[str, bool] | {} / [] | Current TEP success/failure outcome keyed by twin. | Updates operational Beta reliability only for FIELD evidence. |


#### Candidate-specific stability and shadow inputs


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `network_A` | Optional[Sequence[Sequence[float]]] | None | Candidate-bound linearized network matrix. | Used for spectral stability check when no boolean certificate is supplied. |
| `stability_certificate_ok` | Optional[bool] | None | External candidate stability-certificate result. | Accepted only when version/hash bindings match. |
| `stability_base_version` | Optional[str] | None | Base version bound to fallback stability evidence. | Must equal current network version. |
| `stability_candidate_hash` | Optional[str] | None | Candidate hash bound to fallback stability evidence. | Must equal exact candidate hash. |
| `shadow_active_metrics` | NumberMap | {} / [] | Shadow metrics for the active configuration. | Provide active baseline loss. |
| `shadow_candidate_metrics` | NumberMap | {} / [] | Shadow metrics for the candidate configuration. | Provide candidate loss. |
| `shadow_violation_count` | int | 0 | Hard violation count in candidate shadow run. | Must be zero for structural commit. |
| `shadow_coverage_ok` | Optional[bool] | None | Shadow-domain coverage flag. | Must be true for structural commit. |
| `shadow_margin` | Optional[float] | None | Candidate shadow safety/stability margin. | Must satisfy configured margin. |
| `shadow_base_version` | Optional[str] | None | Base version bound to fallback shadow evidence. | Must equal current network version. |
| `shadow_candidate_hash` | Optional[str] | None | Candidate hash bound to fallback shadow evidence. | Must equal exact candidate hash. |
| `shadow_sample_count` | int | 0 | Number of shadow samples. | Must be positive and <= `edge.shadow_window`. |
| `post_metrics` | NumberMap | {} / [] | Legacy same-call post metric map. | Diagnostic compatibility only; not a substitute for asynchronous monitoring. |


#### CRP/SARG/MRG knowledge conditioning


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `crp_id` | Optional[str] | None | Matched CRP identifier. | Required with SARG by default for persistent adaptation. |
| `sarg_id` | Optional[str] | None | Selected SARG identifier. | Required with CRP by default for persistent adaptation. |
| `crp_match_quality` | float | 1.0 | CRP match quality. | Stored in candidate knowledge context. |
| `sarg_deviation` | float | 0.0 | Deviation from selected SARG. | Stored in candidate knowledge context/diagnostics. |
| `mrg_confidence` | float | 1.0 | Confidence assigned to MRG. | Stored with supervisory guidance context. |
| `mrg` | Dict[str, Any] | {} / [] | Meso Reference Guidance payload. | Can produce transient `DeltaGamma` on a Slow boundary. |


#### Layer-3.1 alignment feedback hints


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `alignment_unit_delta` | Dict[str, Any] | {} / [] | Explicit unit-transform correction. | Produces L3.1 `DeltaT_unit`; Layer 7 never invents transforms. |
| `alignment_frame_delta` | Dict[str, Any] | {} / [] | Explicit frame-transform correction. | Produces L3.1 `DeltaT_frame`. |
| `semantic_map_delta` | Dict[str, Any] | {} / [] | Explicit semantic-map correction. | Produces L3.1 semantic mapping feedback. |
| `shared_uncertainty_delta` | NumberMap | {} / [] | Requested shared-state uncertainty correction. | Produces L3.1 `DeltaSigma_STD`. |
| `freshness_policy_delta` | Dict[str, Any] | {} / [] | Requested alignment freshness-policy change. | Produces L3.1 `DeltaFreshnessPolicy`. |


#### Layer-3.3 temporal/scheduler feedback hints


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `fast_period_delta` | float | 0.0 | Requested Fast-loop period change. | Produces canonical L3.3 `DeltaDelta_t`; TDOC remains scheduler owner. |
| `meso_period_delta` | float | 0.0 | Requested Meso-loop period change. | Produces canonical L3.3 `DeltaDelta_t_m`. |
| `slow_period_delta` | float | 0.0 | Requested Slow-loop period change. | Produces canonical L3.3 `DeltaDelta_T`. |
| `freshness_threshold_delta` | float | 0.0 | Requested temporal freshness-threshold change. | Produces L3.3 freshness feedback. |
| `aggregation_policy_delta` | Dict[str, Any] | {} / [] | Requested temporal aggregation-policy change. | Produces L3.3 aggregation feedback. |
| `commit_boundary_delta` | Dict[str, Any] | {} / [] | Requested commit-boundary policy change. | Produces L3.3 boundary feedback under TDOC ownership. |
| `gamma_envelope_delta` | Dict[str, Any] | {} / [] | Requested guidance-envelope change. | Produces L3.3 `DeltaGammaEnvelope`. |



## 8. Canonical schema-valid online JSON example

This example satisfies the shipped input schema and the default runtime evidence gate.

```json
{
  "transaction_id": "flight-0042",
  "v": "42",
  "ExecutionEvidence": {
    "y_real": {"position_error": 1.4, "energy": 12.2},
    "u_cmd": {"throttle": 0.55},
    "u_applied": {"throttle": 0.54},
    "x_obs": {"x": 1.4},
    "d_real": {},
    "actuator_status": {"healthy": true},
    "timestamp": 1000.0,
    "planned_timestamp": 999.95,
    "version": "42",
    "evidence_type": "field",
    "observation_id": "obs-0042",
    "input_observation_id": "obs-0042",
    "decision_id": "dec-0042",
    "correlates_to_decision_id": "dec-0042",
    "command_id": "cmd-0042",
    "correlates_to_actuator_command_id": "cmd-0042",
    "actuator_feedback_id": "afb-0042",
    "output_semantics": {
      "position_error": {"quantity": "position_error", "unit": "m", "frame": "ENU"},
      "energy": {"quantity": "energy", "unit": "J", "frame": "scalar"}
    },
    "provenance": {"source": "PT_LIB"}
  },
  "PredictionEvidence": {
    "y_hat_td": {"position_error": 0.4, "energy": 11.9},
    "x_hat_td": {"x": 0.5},
    "xi_hat": {},
    "sigma_pred": {"position_error": 0.25, "energy": 0.2},
    "jc_pred": 0.1,
    "margin_pred": 0.5,
    "timestamp": 1000.0,
    "version": "42",
    "output_semantics": {
      "position_error": {"quantity": "position_error", "unit": "m", "frame": "ENU"},
      "energy": {"quantity": "energy", "unit": "J", "frame": "scalar"}
    },
    "provenance": {"source": "Layer4"}
  },
  "NetworkSnapshot": {
    "std": {"x": 0.5},
    "weights": {"MESA-NAV": 0.34, "WingMPET": 0.33, "MicroMetTwin": 0.33},
    "couplings": {"MESA-NAV->WingMPET": 0.5},
    "topology": [["MESA-NAV", "WingMPET"]],
    "coc_cost": 0.15,
    "margin": 0.5,
    "uncertainty": 0.2,
    "guidance": {},
    "constraints": {},
    "epsilon": {},
    "omega": {},
    "hidden_loop_lci": {},
    "twin_validity": {"MESA-NAV": 1.0, "WingMPET": 1.0, "MicroMetTwin": 1.0},
    "twin_quality": {"MESA-NAV": 1.0, "WingMPET": 1.0, "MicroMetTwin": 1.0},
    "twin_freshness": {"MESA-NAV": 1.0, "WingMPET": 1.0, "MicroMetTwin": 1.0},
    "twin_reliability": {"MESA-NAV": 0.5, "WingMPET": 0.5, "MicroMetTwin": 0.5},
    "timestamp": 1000.0,
    "version": "42",
    "content_hash": "",
    "boundary_safe": true,
    "metadata": {}
  },
  "DecisionTrace": {
    "real_cost": 1.2,
    "feasible_reference_cost": 1.0,
    "constraint_violations": 0,
    "decision_confidence": 0.9,
    "timestamp": 1000.0,
    "version": "42",
    "provenance": {}
  },
  "AdaptationHints": {
    "model_error": {"MESA-NAV": 0.4},
    "source_quality": 1.0,
    "source_validity": 1.0,
    "source_freshness": 1.0,
    "source_credibility": 1.0,
    "maturity": 0.4,
    "structural_error": 0.2,
    "tep_centroids": {"MESA-NAV": [[0.5]]},
    "tep_descriptor": {"MESA-NAV": [0.6]},
    "tep_max_distance": {"MESA-NAV": 1.0},
    "crp_id": "CRP-1",
    "sarg_id": "SARG-1",
    "crp_match_quality": 1.0,
    "sarg_deviation": 0.0,
    "mrg_confidence": 1.0,
    "mrg": {"guidance": "reference", "confidence": 1.0}
  }
}
```

## 9. Evidence acceptance rules

### 9.1 Version matching

Execution, prediction, and network versions must match after conversion to strings; `DecisionTrace.version` also participates when it is not empty, `"0"`, or null.

### 9.2 Freshness

```text
max(execution.timestamp, prediction.timestamp, network.timestamp)
- min(execution.timestamp, prediction.timestamp, network.timestamp)
<= edge.freshness_max_s
```

`DecisionTrace.timestamp` is not included in this freshness span in v0.3.0.

### 9.3 Semantics

At least one key must be common to `y_real` and `y_hat_td`; with `require_semantic_metadata=true`, common keys need matching quantity/unit/frame semantics.

### 9.4 Evidence authority

| Type | Diagnostics | Tempered prior | Operational TEP posterior | Persistent operational commit |
| --- | ---: | ---: | ---: | ---: |
| `simulation` | Yes | Yes | No | No |
| `reference` | Yes | Yes | No | No |
| `HIL` | Yes | Yes | No | No |
| `field` | Yes | n/a | Yes when TEP outcome exists | Yes subject to every gate |



## 10. Residual engine and `ResidualBundle`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `vector` | NumberMap | {} / [] | Nine-component residual summary map. | Provides obs/model/state/align/cpl/sync/pred/dec/exec values. |
| `output_residual` | NumberMap | {} / [] | Per-output `y_real-y_hat_td` map. | Feeds per-output GP families. |
| `state_residual` | NumberMap | {} / [] | Per-state `x_obs-x_hat_td` map. | Feeds state/domain diagnosis. |
| `execution_residual` | NumberMap | {} / [] | Per-command `u_applied-u_cmd` map. | Feeds execution diagnosis. |
| `observation_error_map` | NumberMap | {} / [] | Detailed observation residual map. | Preserves explicit or locally computed observation errors. |
| `model_error_map` | NumberMap | {} / [] | Detailed model residual map. | Preserves explicit or locally computed model errors. |
| `alignment_error_map` | NumberMap | {} / [] | Detailed alignment residual map. | Preserves explicit or locally computed alignment errors. |
| `coupling_error_map` | NumberMap | {} / [] | Detailed coupling residual map. | Preserves explicit or locally computed coupling errors. |
| `synchronization_error_map` | NumberMap | {} / [] | Detailed synchronization residual map. | Preserves explicit or locally computed timing errors. |
| `residual_sources` | Dict[str, str] | {} / [] | Origin label for each residual family. | Values identify `explicit`, `computed`, or `unavailable` source. |
| `observation` | float | 0.0 | L2 magnitude of observation residual. | Contributes to domain error. |
| `model` | float | 0.0 | L2 magnitude of model residual. | Contributes to domain error. |
| `state` | float | 0.0 | L2 magnitude of state residual. | Contributes to domain error. |
| `alignment` | float | 0.0 | L2 magnitude of alignment residual. | Feeds L3.1 route/network error. |
| `coupling` | float | 0.0 | L2 magnitude of coupling residual. | Feeds L3.2 route/network error. |
| `synchronization` | float | 0.0 | L2 magnitude of synchronization residual. | Feeds L3.3 route/network error. |
| `prediction` | float | 0.0 | L2 magnitude of output prediction residual. | Feeds GP/attribution. |
| `decision` | float | 0.0 | Decision regret scalar. | Feeds policy route. |
| `execution` | float | 0.0 | L2 magnitude of command execution mismatch. | Feeds execution route/anti-compensation. |
| `latency` | float | 0.0 | Actual-minus-planned execution time. | Feeds execution route. |
| `domain` | float | 0.0 | Aggregate observation+model+state error. | Controls deterministic L2 route. |
| `network` | float | 0.0 | Aggregate alignment+coupling+sync+CoC+emergent error. | Summarizes trans-domain network mismatch. |
| `emergent` | float | 0.0 | Emergent mismatch magnitude. | Represents error not explained by one twin. |
| `coc` | float | 0.0 | Absolute current CoC cost. | Contributes to L3.2 route/coupling update. |
| `lci` | float | 0.0 | Bounded hidden-loop LCI aggregate. | Contributes to L3.2 route/cycle attribution. |
| `normalized` | float | 0.0 | Uncertainty-normalized output residual norm. | Used in post-commit loss/diagnostics. |
| `selected_cycles` | List[str] | {} / [] | Bounded selected cycle keys. | Supports hidden-loop traceability. |



Core implemented differences:

```text
output_residual[k]    = y_real[k] - y_hat_td[k]
state_residual[k]     = x_obs[k] - x_hat_td[k]
execution_residual[k] = u_applied[k] - u_cmd[k]
decision              = real_cost - feasible_reference_cost
latency               = execution.timestamp - planned_timestamp
coc                   = abs(NetworkSnapshot.coc_cost)
```

When explicit diagnostic maps are absent, observation/model/alignment/coupling/synchronization/emergent errors are computed from the matching raw/reference hint pairs when those pairs are available.

## 11. Sparse GP output


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `mean` | float | Required | Posterior discrepancy mean. | Added to base prediction for corrected prediction. |
| `variance` | float | Required | Posterior predictive discrepancy variance. | Added to base variance and used in anomaly normalization. |
| `anomaly` | float | Required | Gaussian surprise/negative-log-likelihood style score. | Feeds Fast trigger and drift detection. |
| `zscore` | float | Required | Standardized residual score. | Provides uncertainty-normalized anomaly magnitude. |
| `added_to_dictionary` | bool | False | Sparse-dictionary admission indicator. | Shows whether the observation became/updated a basis point. |



Typical GP dictionary keys are `prediction`, `domain`, `coupling`, `sync`, `execution`, and `output::<output_key>`.

```text
CorrectedPrediction[key]  = y_hat_td[key] + GP_mean(output::<key>)
CorrectedUncertainty[key] = sigma_pred[key] + GP_variance(output::<key>)
```

Corrected prediction/uncertainty are model evidence and never direct actuator commands.

## 12. Bayesian attribution


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `posterior` | NumberMap | Required | Posterior root-cause probability map. | Contains Domain/Coupling/Align/Sync/Execution/Decision/Prediction/Unknown. |
| `confidence` | float | Required | Normalized inverse-entropy attribution confidence. | Qualifies route certainty without vetoing deterministic route. |
| `dominant_cause` | str | Required | Highest-posterior root-cause label. | Provides the primary diagnostic explanation. |
| `twin_posterior` | NumberMap | {} / [] | Normalized sub-attribution over twins. | Identifies likely domain contributors. |
| `edge_posterior` | NumberMap | {} / [] | Normalized sub-attribution over edges. | Identifies likely coupling contributors. |


## 13. Bayesian drift


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `changepoint_probability` | float | Required | Truncated Bayesian probability of a regime change. | Reports current changepoint evidence. |
| `persistence` | float | Required | EWMA persistence of drift evidence. | Used by Meso trigger. |
| `drift_evidence` | bool | Required | Current anomaly-plus-bias drift indicator. | Separates persistent mismatch evidence from isolated noise. |


## 14. Deterministic routing


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `layer2` | bool | False | Domain feedback route flag. | True when domain error exceeds threshold. |
| `layer31` | bool | False | Alignment feedback route flag. | True when alignment error exceeds threshold. |
| `layer32` | bool | False | Coupling/network feedback route flag. | True when coupling+CoC+LCI exceeds threshold. |
| `layer33` | bool | False | Temporal feedback route flag. | True when synchronization error exceeds threshold. |
| `policy` | bool | False | Decision/policy route flag. | True on decision error or constraint violations. |
| `execution` | bool | False | Execution-diagnostic route flag. | True on execution mismatch or excessive latency. |
| `confidence` | NumberMap | {} / [] | Bayesian confidence per route. | Provides explanation only. |
| `low_confidence` | List[str] | {} / [] | Active routes below attribution-confidence threshold. | Flags uncertainty without suppressing route. |



```text
L2     <- domain > thresholds.domain
L3.1   <- alignment > thresholds.alignment
L3.2   <- coupling + coc + lci > thresholds.coupling
L3.3   <- synchronization > thresholds.synchronization
POLICY <- abs(decision) > thresholds.decision OR constraint_violations > 0
EXEC   <- execution > thresholds.execution OR abs(latency) > thresholds.latency
```

## 15. Fast/Meso/Slow trigger output


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `fast` | bool | False | Fast adaptation trigger. | Requires accepted evidence and anomaly above threshold. |
| `meso` | bool | False | Meso adaptation trigger. | Requires Meso boundary plus persistence/attribution/evidence count. |
| `slow` | bool | False | Slow persistent-adaptation trigger. | Requires Slow boundary plus structural/ESS/maturity/governance gates. |
| `meso_boundary` | bool | False | Meso boundary indicator. | True every `fast_per_meso` trigger-engine calls. |
| `slow_boundary` | bool | False | Slow boundary indicator. | True every `fast_per_meso*meso_per_slow` calls. |
| `ess` | float | 0.0 | Effective sample size of bounded evidence history. | Gates persistent evidence sufficiency. |
| `maturity` | float | 0.0 | Current evidence maturity score. | Compared with Slow maturity threshold. |



With defaults, 3 online calls form a Meso boundary and 6 online calls form a Slow boundary; a boundary is not the same as an adaptation trigger.

Evidence weights are `quality * validity * freshness * credibility` and are retained only up to `edge.evidence_window` for ESS.

## 16. TEP coverage and Bayesian reliability

For each twin, `tep_descriptor` is compared with the nearest `tep_centroids` vector by Euclidean distance; exceeding `tep_max_distance` on a persistent trigger enters `COLLECT_ONLY`.

FIELD observations update the operational Beta reliability cell; simulation/reference/HIL observations update only a tempered prior controlled by `simulation_power` and `simulation_prior_cap`.

## 17. `CandidateUpdate` — complete output


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `delta_x` | Dict[str, Any] | {} / [] | Bounded fast state correction candidate. | Returned to L2 as `DeltaX`. |
| `delta_b` | NumberMap | {} / [] | Bounded bias correction candidate. | Returned to L2 as `DeltaB`. |
| `delta_theta` | Dict[str, Any] | {} / [] | Gaussian/Bayesian twin-parameter correction. | Returned to L2 as `DeltaTheta`. |
| `delta_u` | NumberMap | {} / [] | Uncertainty correction including GP variance. | Returned to L2 as `DeltaU`. |
| `delta_q` | NumberMap | {} / [] | Quality correction candidate. | Returned to L2 as `DeltaQ`. |
| `delta_v` | NumberMap | {} / [] | Validity correction candidate. | Returned to L2 as `DeltaV`. |
| `delta_r` | NumberMap | {} / [] | Reliability correction distinct from TEP. | Returned to L2 as `DeltaR`. |
| `delta_w` | NumberMap | {} / [] | Bounded twin trust-weight correction. | Returned to L3.2 as `DeltaW`. |
| `delta_k` | NumberMap | {} / [] | Bounded coupling correction. | Returned to L3.2 as `DeltaK`. |
| `graph_candidate` | List[Tuple[str, str]] | {} / [] | Candidate N-Twin topology. | Returned to L3.2 after hysteresis/dwell checks. |
| `delta_epsilon` | NumberMap | {} / [] | Consistency-tolerance correction. | Returned to L3.2. |
| `delta_omega` | NumberMap | {} / [] | Admissibility-region correction. | Returned to L3.2. |
| `delta_lambda_c` | NumberMap | {} / [] | CoC-weight correction. | Returned to L3.2. |
| `delta_cycle_policy` | Dict[str, Any] | {} / [] | Hidden-loop policy correction. | Returned to L3.2 as structural policy. |
| `delta_constraints` | NumberMap | {} / [] | Constraint-parameter correction. | Validated as persistent policy-level change. |
| `delta_policy` | NumberMap | {} / [] | Policy-parameter correction. | Validated as persistent policy-level change. |
| `tep_candidate` | Dict[str, Any] | {} / [] | Field-backed TEP posterior candidate. | Returned to L2 and versioned on commit. |
| `delta_gamma` | Dict[str, Any] | {} / [] | Transient supervisory guidance correction. | Can be returned at Slow boundary without structural commit. |
| `alignment_update` | Dict[str, Any] | {} / [] | Typed L3.1 update object. | Expanded into `feedback_layer31`. |
| `temporal_update` | Dict[str, Any] | {} / [] | Typed L3.3 update object. | Expanded into `feedback_layer33`. |
| `corrected_prediction` | NumberMap | {} / [] | GP-corrected prediction map. | Returned to L2 as model evidence. |
| `corrected_uncertainty` | NumberMap | {} / [] | GP-corrected predictive variance map. | Returned to L2 as UQ evidence. |
| `knowledge_context` | Dict[str, Any] | {} / [] | CRP/SARG/MRG conditioning context. | Used for traceability/persistent knowledge gating. |
| `reasons` | List[str] | {} / [] | Candidate/guard reason messages. | Returned in feedback/provenance. |
| `structural` | bool | False | Structural/safety-sensitive candidate flag. | Forces candidate-bound stability/shadow/governance. |
| `persistent` | bool | False | Persistent commit-required candidate flag. | Controls TDOC safe-commit handshake. |



Candidate rules: Fast state correction requires a Fast trigger, L2 route, gain, and explicit bounds; persistent candidates require a Slow trigger, FIELD evidence, valid TEP coverage, and CRP/SARG context by default; execution-dominant faults clear model/K/G/Omega structural updates; a twin with `twin_validity<=0` is driven to zero trust weight.

## 18. Validation result


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `evidence_ok` | bool | Required | Evidence gate result. | Must be true for persistent commit. |
| `ess_ok` | bool | Required | Persistent ESS result. | Must be true for persistent commit. |
| `route_ok` | bool | Required | Persistent feedback-route validity. | Prevents unrouteable persistent change. |
| `bounds_ok` | bool | Required | Physical/parameter bounds result. | Must be true for safe commit. |
| `stability_ok` | bool | Required | Candidate stability/admissibility result. | Must be true for structural candidates. |
| `shadow_ok` | bool | Required | Candidate shadow-validation result. | Must be true for structural candidates. |
| `governance_ok` | bool | Required | Governance-gate result. | Must be true for persistent/structural candidates. |
| `boundary_ok` | bool | Required | Safe TDOC boundary result. | Must be true for persistent commit. |
| `coverage_ok` | bool | Required | TEP/validation coverage result. | Must be true for persistent commit. |
| `active_loss` | float | 0.0 | Validation loss of active configuration. | Baseline for candidate comparison. |
| `shadow_loss` | float | 0.0 | Validation loss of candidate configuration. | Compared with active loss. |
| `improvement` | float | 0.0 | `active_loss-shadow_loss`. | Must satisfy configured minimum improvement. |
| `candidate_hash` | str | '' | Hash of exact candidate dataclass. | Binds external validation to candidate. |
| `stability_source` | str | '' | Origin of stability decision. | Explains nonstructural/external/spectral path. |
| `shadow_source` | str | '' | Origin of shadow decision. | Explains nonstructural/external/fallback path. |
| `reasons` | List[str] | {} / [] | Validation explanation/rejection messages. | Used for diagnostics/provenance. |



`ValidationResult.commit_gate` is true only when all nine boolean gates are true.

Structural shadow loss weights numeric metrics as: `error=1`, `nlpd=1`, `coc=1`, `risk=1`, `violations=10`, and unknown numeric metrics `=1`.



## 19. Candidate-specific TDOC validation callback

Preferred production integration supplies `tdoc_validation_callback` after the candidate hash exists.

```python
def validate_candidate(req):
    return {
        "base_version": req["base_version"],
        "candidate_hash": req["candidate_hash"],
        "stability_ok": True,
        "active_metrics": {"error": 2.0, "coc": 0.2, "risk": 0.1},
        "candidate_metrics": {"error": 1.0, "coc": 0.1, "risk": 0.1},
        "violation_count": 0,
        "coverage_ok": True,
        "margin": 0.5,
        "sample_count": 6
    }
```

### 19.1 Validation request sent by Layer 7


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `operation` | string | `validate_candidate` | Validation operation selector. | Dispatches request to TDOC validation executor. |
| `transaction_id` | string | Input value | Originating transaction identifier. | Correlates validation with evidence. |
| `base_version` | string | Current network version | Active configuration version. | Must be echoed by candidate-bound response. |
| `candidate_hash` | string | Computed | Exact candidate hash. | Must be echoed by candidate-bound response. |
| `candidate` | object | Computed | Serialized candidate update. | Provides full candidate to external evaluator. |
| `shadow_window` | integer | Configured | Maximum requested validation sample count. | Bounds shadow effort. |


### 19.2 Expected validation response


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `base_version` | string | Required | Version externally validated. | Must equal current base version. |
| `candidate_hash` | string | Required | Candidate externally validated. | Must equal exact candidate hash. |
| `stability_ok` | boolean | One stability option | External certificate result. | Use this or provide `network_A`. |
| `network_A` | matrix<number> | Alternative | Candidate linearized network matrix. | Used for spectral check if boolean certificate is absent. |
| `active_metrics` | object<string,number> | Required structural | Metrics for active configuration. | Provides shadow baseline loss. |
| `candidate_metrics` | object<string,number> | Required structural | Metrics for candidate configuration. | Provides candidate shadow loss. |
| `violation_count` | integer | Required structural | Hard violations in candidate shadow run. | Must be zero. |
| `coverage_ok` | boolean | Required structural | Validation-domain coverage flag. | Must be true. |
| `margin` | number | Required structural | Candidate safety/stability margin. | Must satisfy `stability_margin`. |
| `sample_count` | integer | Required structural | Bounded number of validation samples. | Must be >0 and <= `shadow_window`. |



A validation callback exception becomes a fail-closed response; structural commit is not authorized.

## 20. Safe commit and rollback callbacks

```python
from tddt_layer7 import Layer7SideModule

module = Layer7SideModule(
    tdoc_validation_callback=validate_candidate,
    tdoc_commit_callback=commit_callback,
    tdoc_rollback_callback=rollback_callback,
    state_root="/var/lib/tddt/layer7"
)
```

### 20.1 Commit request fields


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `operation` | string | `commit` | Commit operation selector. | Dispatches to TDOC safe-commit logic. |
| `transaction_id` | string | Input value | Originating transaction ID. | Correlates commit with evidence/provenance. |
| `base_version` | string | Current version | Version active before candidate. | Allows TDOC stale-commit rejection. |
| `candidate_version` | string | Generated | Proposed next version. | Default committed version if TDOC accepts without renaming. |
| `candidate_hash` | string | Computed | Hash of exact candidate. | Binds commit to validation. |
| `candidate` | object | Computed | Serialized candidate. | Carries all proposed changes. |
| `validation` | object | Computed | Serialized validation result. | Carries safe-commit gate state. |
| `prepared_at` | number | Runtime timestamp | Candidate staging time. | Supports audit. |
| `hash` | string | Computed | Integrity hash of request. | Supports staged-request traceability. |



Callback acknowledgement may be a version string, `{"accepted":true,"version":"43"}`, `{"accepted":true,"committed_version":"43"}`, or `None` (defaults to candidate version); `{"accepted":false,"reason":"..."}` rejects the operation.

### 20.2 Rollback request fields


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `operation` | string | `rollback` | Rollback operation selector. | Dispatches restore request. |
| `current_version` | string | Runtime | Version under monitoring. | Identifies version being abandoned. |
| `target_version` | string | Last-safe | Persisted last-safe target. | Identifies version TDOC must restore. |
| `reason` | string | Runtime | Rollback reason. | Recorded in audit/result. |
| `requested_at` | number | Runtime timestamp | Rollback request time. | Supports traceability. |
| `hash` | string | Computed | Integrity hash of rollback request. | Supports audit. |



If no explicit rollback callback exists, rollback uses the commit callback; if neither exists, the rollback request is staged but not applied.

## 21. `CommitResult` and statuses


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `status` | str | Required | Commit/rollback lifecycle status. | Determines whether persistent state changed. |
| `current_version` | str | Required | Version active at operation start. | Provides base traceability. |
| `candidate_version` | str | Required | Proposed next version. | Identifies staged candidate. |
| `committed_version` | Optional[str] | None | TDOC-acknowledged active version or null. | Use as active version after successful commit/rollback. |
| `rollback_version` | Optional[str] | None | Last-safe target version or null. | Identifies restore point. |
| `reason` | str | '' | Human-readable lifecycle explanation. | Used for diagnostics. |
| `candidate_hash` | str | '' | Hash of candidate associated with result. | Binds result to candidate/validation. |



| Status | Meaning |
| --- | --- |
| `NO_CHANGE` | Candidate is empty. |
| `REJECTED` | Persistent safe-commit gate failed or evidence was rejected. |
| `TRANSIENT_ONLY` | Only nonpersistent correction exists. |
| `STAGED_NOT_COMMITTED` | Persistent candidate was staged but no TDOC commit callback exists. |
| `TDOC_COMMIT_REJECTED` | TDOC rejected/failed the commit. |
| `COMMITTED` | TDOC acknowledged and Layer 7 persisted active/last-safe metadata. |
| `ROLLBACK_UNAVAILABLE` | No last-safe version is known. |
| `ROLLBACK_STAGED_NOT_APPLIED` | Rollback was staged but no callback could apply it. |
| `TDOC_ROLLBACK_REJECTED` | TDOC rejected/failed rollback. |
| `ROLLED_BACK` | TDOC acknowledged restoration. |

Bounded post-commit records also use monitoring statuses such as `MONITORING` and `MONITOR_ACCEPTED`.

## 22. Post-commit monitoring and persistent state

After a successful structural commit, Layer 7 monitors up to `edge.post_commit_monitor_ticks` later transactions whose network version equals the watched version.

Rollback can be triggered by excessive relative loss degradation, hard violations, aggregate uncertainty above threshold, margin below threshold, `NetworkSnapshot.metadata.stability_ok=false`, or catastrophic score.

Persistent state files under `state_root`:


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `versions/candidate_<version>.json` | JSON file | Created on persistent staging | Prepared candidate request. | Audit/recovery of candidate content. |
| `prepared.json` | JSON file | Created on staging | Pointer/hash for latest prepared candidate. | Inspect staged state. |
| `last_safe.json` | JSON file | Created on commit | Last known safe version. | Persistent rollback target. |
| `active_pointer.json` | JSON file | Created on commit/rollback | Current active version pointer. | Used to restore active TEP state on restart. |
| `active_snapshot.json` | JSON file | Created on commit | Atomic next-Fast snapshot with base STD/G/W/K and candidate. | Supports recovery/audit. |
| `rollback_prepared.json` | JSON file | Created on rollback request | Latest staged rollback request. | Diagnose pending restore. |
| `rollback_applied.json` | JSON file | Created on rollback ACK | Latest acknowledged rollback record. | Verify restore. |
| `post_commit_watch.json` | JSON file | Temporary bounded state | Active monitoring watch. | Persists monitor across calls/restarts. |
| `post_commit_latest.json` | JSON file | Atomically replaced | Latest post-commit metrics/status. | Bounded audit without per-tick file growth. |
| `tep_versions/<version>.json` | JSON file | Versioned | Bayesian TEP reliability state. | Restored on active-version load/rollback. |



## 23. KStore

`BoundedKStore` (SS-KStore) keeps at most `edge.kstore_max_records` records in RAM; with `TDDT_KSTORE_ROOT`, JSONL segments rotate at `edge.kstore_segment_records` and only `edge.kstore_max_segments` segments are retained.

Every SS record receives `stored_at` and `record_hash`.

`SETDKStore` creates compact Slow packages with numeric residual `mean`, `max`, and `min`, plus version, count, context, and hash; only `edge.setd_max_packages` packages are retained.

## 24. Offline error API

`process_offline()` accepts only `simulation` or `reference`; FIELD and HIL are rejected for this dedicated offline packet API.


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `delta_sarg` | number | 0.0 | Deviation from SARG in offline evaluation. | Stored in offline residual record. |
| `coc_cost` | number | 0.0 | Offline CoC mismatch. | Stored as non-field evidence. |
| `constraint_violations` | integer | 0 | Offline constraint-violation count. | Stored for knowledge aggregation. |
| `simulation_residual` | number | 0.0 | Simulator/reference residual. | Stored without operational commit authority. |
| `evidence_type` | `simulation` or `reference` | simulation | Offline source class. | Controls tempered-prior handling. |
| `version` | string/integer | `0` | Offline dataset/reference version. | Stored with record. |
| `context` | object | {} | Offline CRP/SARG/TEP context. | Carries knowledge metadata and optional prior updates. |
| `provenance` | object | {} | Offline source/audit metadata. | Stored with record. |



Optional non-field reliability updates:

```json
{"context":{"tep_updates":[{"twin":"MESA-NAV","cell":"CRP-1","success":true}]}}
```


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `twin` | string | Required per update | Twin identifier. | Selects Bayesian reliability cell. |
| `cell` | string | `default` fallback | TEP cell identifier. | Selects context cell. |
| `success` | boolean | Required per update | Non-field success/failure observation. | Updates only tempered prior. |


Offline output:


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `stored` | boolean | Runtime | Whether record was appended to SS-KStore. | Normally true after successful processing. |
| `record_hash` | string/null | Runtime | Hash of stored record. | References exact evidence. |
| `operational_commit_allowed` | boolean | Always false | Operational authority flag. | Prevents offline packet from authorizing commit. |
| `evidence_type` | string | Runtime | Echoed offline source class. | Confirms processing path. |
| `tempered_prior_updates` | array<object> | Runtime | Summaries of optional non-field reliability updates. | Inspect discounted prior changes. |


## 25. Full online output format

`Layer7Output.to_dict()` and `Layer7SideModule.process()` return a JSON-compatible object.


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `transaction_id` | string | Always | TDOC transaction identifier. | Correlates output with input. |
| `mode` | enum | Always | Current ACTIVE/REJECT/COLLECT_ONLY/LOCKED/DEGRADED mode. | Controls operational interpretation. |
| `evidence_ok` | boolean | Always | Evidence-Gateway result. | False means fail-closed rejection. |
| `residuals` | ResidualBundle | Always | Structured residual decomposition. | Feeds diagnosis/routing/monitoring. |
| `gp` | object<string,GPResult> | Always | Sparse-GP results by family/output. | Provides mean/variance/anomaly/zscore. |
| `attribution` | AttributionResult | Always | Bayesian root-cause result. | Explains likely cause without owning route. |
| `drift` | DriftResult | Always | Changepoint/persistence result. | Feeds Meso trigger. |
| `route` | RouteDecision | Always | Deterministic feedback route. | Controls typed L2/L3 packets. |
| `trigger` | TriggerDecision | Always | Fast/Meso/Slow trigger/boundary result. | Controls eligible adaptation actions. |
| `candidate` | CandidateUpdate | Always | Bounded proposed corrections. | Validated and optionally committed. |
| `validation` | ValidationResult | Always | Safety/shadow/governance result. | Its gate controls persistent commit. |
| `commit` | CommitResult | Always | Commit/staging/rollback lifecycle result. | Reports active/candidate versions. |
| `feedback_layer2` | object | {} if inactive | Typed Layer-2 feedback. | Carries state/model/UQ/reliability/TEP corrections. |
| `feedback_layer31` | object | {} if inactive | Typed Layer-3.1 feedback. | Carries alignment/shared-state corrections. |
| `feedback_layer32` | object | {} if inactive | Typed Layer-3.2 feedback. | Carries W/K/G/epsilon/omega/CoC/cycle corrections. |
| `feedback_layer33` | object | {} if inactive | Typed Layer-3.3 feedback. | Carries temporal/aggregation/guidance corrections. |
| `provenance` | object | Always | Versioned audit record. | Supports governance/reconstruction/rollback. |
| `compliance` | object<string,boolean> | Always | Transaction-specific conformance flags. | `Compliance_7` is logical AND of required dimensions. |



The complete nested `ResidualBundle`, `GPResult`, attribution, drift, route, trigger, candidate, validation, and commit fields are defined in Sections 10–21.

## 26. Typed feedback packets

An inactive route returns `{}`.

### 26.1 `feedback_layer2`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `DeltaX` | object | Route output | Bounded state correction. | Apply in Layer 2 under TDOC/version control. |
| `DeltaB` | object | Route output | Bias correction. | Apply to twin bias state. |
| `DeltaTheta` | object | Route output | Twin model-parameter correction. | Apply only according to persistent/commit status. |
| `DeltaU` | object | Route output | Uncertainty correction including GP variance. | Update Layer-2 UQ representation. |
| `DeltaQ` | object | Route output | Quality correction. | Update Layer-2 quality metadata. |
| `DeltaV` | object | Route output | Validity correction. | Update Layer-2 validity metadata. |
| `DeltaR` | object | Route output | Reliability correction distinct from TEP. | Update Layer-2 reliability metadata. |
| `TEP_candidate` | object | Route output | Candidate TEP posterior update. | Persist only through field-backed commit. |
| `CorrectedPrediction` | object | Route output | GP-corrected prediction. | Use as model evidence, never actuator command. |
| `CorrectedUncertainty` | object | Route output | GP-corrected variance. | Use for uncertainty-aware downstream processing. |
| `Reason` | array<string> | Route output | Candidate/guard reasons. | Use for diagnostics. |
| `rho_attr` | number | Route output | Attribution confidence. | Communicates diagnostic certainty. |
| `nu_new` | string | Route output | Committed version if available, otherwise candidate version. | Check `commit.status` before treating it as active. |


### 26.2 `feedback_layer31`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `DeltaT_unit` | object | Route output | Explicit unit-transform correction. | Apply in L3.1 under TDOC ownership. |
| `DeltaT_frame` | object | Route output | Explicit frame-transform correction. | Apply in L3.1. |
| `Delta_h` | object | Route output | Explicit semantic/alignment mapping correction. | Apply in L3.1. |
| `DeltaSigma_STD` | object | Route output | Shared-state uncertainty correction. | Update STD uncertainty. |
| `DeltaSemanticMap` | object | Route output | Semantic-map correction. | Update versioned semantic mapping. |
| `DeltaFreshnessPolicy` | object | Route output | Freshness/alignment policy correction. | Update L3.1 freshness handling. |
| `Reason` | array<string> | Route output | Candidate/guard reasons. | Use for diagnostics. |
| `nu_new` | string | Route output | Committed or candidate version. | Check commit status before activation. |


### 26.3 `feedback_layer32`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `DeltaW` | object | Route output | Trust-weight correction. | Apply to L3.2 W through correct version path. |
| `DeltaK` | object | Route output | Coupling correction. | Apply to L3.2 K through safe commit when persistent. |
| `G_candidate` | array edges | Route output | Candidate topology. | Apply only after structural validation/commit. |
| `DeltaEpsilon` | object | Route output | Consistency-tolerance correction. | Update L3.2 tolerance state. |
| `DeltaOmega` | object | Route output | Admissibility-region correction. | Apply only on L3.2 route and safe commit. |
| `DeltaLambda_C` | object | Route output | CoC weighting correction. | Update Center-of-Consistency parameters. |
| `DeltaCyclePolicy` | object | Route output | Hidden-loop policy correction. | Apply as versioned structural policy. |
| `Reason` | array<string> | Route output | Candidate/guard reasons. | Use for diagnostics. |
| `nu_new` | string | Route output | Committed or candidate version. | Check commit status before activation. |


### 26.4 `feedback_layer33`


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `DeltaDelta_t` | number | Route output | Fast-loop period correction. | TDOC decides whether scheduler change is supported. |
| `DeltaDelta_t_m` | number | Route output | Meso-loop period correction. | TDOC remains scheduler owner. |
| `DeltaDelta_T` | number | Route output | Slow-loop period correction. | TDOC remains scheduler owner. |
| `DeltaFreshnessThreshold` | number | Route output | Freshness-threshold correction. | Apply to temporal policy. |
| `DeltaAggregationPolicy` | object | Route output | Aggregation-policy correction. | Apply in L3.3. |
| `DeltaCommitBoundary` | object | Route output | Commit-boundary policy correction. | Apply only under TDOC synchronization ownership. |
| `DeltaGammaEnvelope` | object | Route output | Guidance-envelope correction. | Use according to transient/persistent status. |
| `Reason` | array<string> | Route output | Candidate/guard reasons. | Use for diagnostics. |
| `nu_new` | string | Route output | Committed or candidate version. | Check commit status before activation. |



For backward compatibility, actual L3.3 temporal output can also include aliases `DeltaFastPeriod`, `DeltaMesoPeriod`, and `DeltaSlowPeriod` in addition to canonical names.

## 27. Provenance fields


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `updateID` | string | Runtime | Unique adaptation-record identifier. | Primary audit identifier. |
| `transaction_id` | string | Runtime | Originating TDOC transaction ID. | Correlates audit with input/output. |
| `time` | number | Runtime | Provenance timestamp. | Supports temporal audit. |
| `old_version` | string | Runtime | Base version before adaptation. | Identifies prior configuration. |
| `new_version` | string | Runtime | Candidate/committed next version label. | Identifies target configuration. |
| `candidate_version` | string | Runtime | Commit-manager candidate version. | Tracks staging lifecycle. |
| `candidate_hash` | string | Runtime | Exact candidate hash. | Binds provenance to validation/commit. |
| `evidence_type` | string | Runtime | Evidence authority class. | Shows field/HIL/simulation/reference source. |
| `route` | object | Runtime | Boolean route map. | Shows feedback destinations. |
| `cause_posterior` | object | Runtime | Bayesian root-cause posterior. | Explains diagnosis. |
| `attribution_confidence` | number | Runtime | Attribution confidence. | Shows diagnostic certainty. |
| `deltaTheta` | object | Runtime | Serialized full candidate update. | Records every proposed correction. |
| `candidate_reasons` | array<string> | Runtime | Guard/candidate reason messages. | Explains changed/blocked updates. |
| `Metrics_pre` | object | Runtime | Pre-adaptation loss/uncertainty/margin/violations. | Provides validation baseline. |
| `Metrics_shadow` | object | Runtime | Shadow loss/improvement/stability/coverage/source. | Provides pre-commit candidate evidence. |
| `Metrics_post` | object/null | Usually null | Same-transaction post metric slot. | Asynchronous post evidence is referenced separately. |
| `post_metrics_ref` | string/null | Runtime | Reference to bounded asynchronous post metrics. | Supports post-commit audit. |
| `validation` | object | Runtime | Validation summary and sources. | Explains safe-commit gate. |
| `approver` | string/null | Runtime | Governance approver. | Records authorization identity. |
| `commit_status` | string | Runtime | Commit lifecycle status. | Shows staged/committed/rejected state. |
| `rollback_ref` | string/null | Runtime | Rollback target/reference. | Supports recovery traceability. |
| `trigger_owner` | string | `TDOC` | Orchestration owner. | Confirms TDOC ownership. |
| `direct_actuation` | boolean | false | Direct-actuation invariant. | Confirms L7 never actuates. |
| `tep_distances` | object | Runtime | Nearest TEP distances. | Explains coverage/collect-only decision. |
| `evidence_gate_reasons` | array<string> | Runtime | Evidence-gate messages. | Explains rejection/acceptance context. |
| `selected_cycles` | array<string> | Runtime | Bounded selected hidden-loop cycles. | Supports LCI traceability. |
| `hidden_loop_active` | boolean | Runtime | Whether selected-cycle LCI is active. | Supports network diagnosis. |
| `external_validation_used` | boolean | Runtime | Whether TDOC candidate-bound validation was used. | Distinguishes external from local/nonstructural path. |



## 28. Compliance fields

`Compliance_7` is computed per transaction, not hard-coded.


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `real_offline_separation` | boolean | Runtime | Operational/offline authority separation result. | Confirms evidence-class isolation. |
| `error_decomposition` | boolean | Runtime | Required residual-decomposition result. | Confirms traceable error structure. |
| `deterministic_route` | boolean | Runtime | Deterministic routing conformance result. | Confirms route authority remains deterministic. |
| `evidence_sufficiency` | boolean | Runtime | Evidence/ESS conformance result. | Confirms evidence gating. |
| `bounded_WKG` | boolean | Runtime | Bounded W/K/G adaptation result. | Confirms network-adaptation limits. |
| `shadow_validation` | boolean | Runtime | Shadow-validation conformance result. | Confirms candidate-validation path. |
| `safe_commit` | boolean | Runtime | Safe-commit lifecycle result. | Confirms no uncontrolled persistent write. |
| `rollback` | boolean | Runtime | Rollback-capability result. | Confirms recovery path. |
| `version_provenance` | boolean | Runtime | Version/provenance result. | Confirms traceability. |
| `typed_feedback` | boolean | Runtime | Typed-feedback contract result. | Confirms active routes have required packet keys. |
| `Compliance_7` | boolean | Runtime | Logical AND of required conformance dimensions. | Transaction-level conformance is not independent proof of physical-model validity. |



## 29. Adaptation modes

| Mode | Definition | Use |
| --- | --- | --- |
| `ACTIVE` | Normal accepted-evidence operation. | Consume diagnostics/candidates according to route and commit status. |
| `REJECT` | Evidence gate failed. | Do not apply candidate feedback; inspect evidence-gate reasons. |
| `COLLECT_ONLY` | Persistent adaptation is outside validated TEP coverage. | Store evidence without persistent update. |
| `LOCKED` | Persistent adaptation is safety-locked. | Continue diagnosis while blocking persistent learning. |
| `DEGRADED` | Post-commit degradation/catastrophic condition is active. | Prefer rollback/safe behavior until recovery/authorization. |

Mode priority is effectively `DEGRADED` > `LOCKED` > `COLLECT_ONLY` > `ACTIVE`.



## 30. Supported top-level Python API

Objects exported by `tddt_layer7.__all__` are the preferred deployment API.


| API | Definition | Use |
| --- | --- | --- |
| `Layer7Config()` | Create default configuration. | Use for programmatic configuration. |
| `Layer7Config.from_dict(d)` | Create configuration from nested mapping. | Use when TDOC owns config in memory. |
| `load_config(path=None)` | Load defaults or JSON config. | Use for CLI-equivalent config resolution. |
| `EvidenceType` | Evidence-source enum. | Use exact values simulation/reference/HIL/field. |
| `AdaptationMode` | Runtime adaptation-mode enum. | Read ACTIVE/REJECT/COLLECT_ONLY/LOCKED/DEGRADED. |
| `ExecutionEvidence(...)` | Typed execution-evidence dataclass. | Use for direct typed pipeline integration. |
| `PredictionEvidence(...)` | Typed prediction-evidence dataclass. | Use for direct typed pipeline integration. |
| `NetworkSnapshot(...)` | Typed network-snapshot dataclass. | Use for direct typed pipeline integration. |
| `DecisionTrace(...)` | Typed decision-trace dataclass. | Use for direct typed pipeline integration. |
| `AdaptationHints(...)` | Typed explicit hint/bounds/context dataclass. | Use to supply application information L7 must not invent. |
| `OfflineErrorPacket(...)` | Typed offline error dataclass. | Use with `Layer7Pipeline.process_offline`. |
| `TDOCInput(...)` | Typed online aggregate input. | Use when bypassing mapping parsing. |
| `Layer7Output` | Typed full online result. | Call `.to_dict()` for JSON-compatible result. |
| `CandidateUpdate` | Typed candidate result. | Inspect all proposed corrections. |
| `RouteDecision` | Typed deterministic route result. | Inspect route booleans/confidence. |
| `Layer7Pipeline(...)` | Typed end-to-end processing engine. | Use for embedded TDOC integration with dataclasses. |
| `Layer7SideModule(...)` | Mapping/JSON-facing TDOC facade. | Preferred application integration API. |
| `TDOCModuleManifest` | TDOC side-module descriptor dataclass. | Use for discovery/registration. |



### 30.1 Mapping-facing use

```python
from tddt_layer7 import Layer7Config, Layer7SideModule

module = Layer7SideModule(config=Layer7Config())
result = module.process(payload)
print(result["mode"])
print(result["commit"]["status"])
print(result["compliance"]["Compliance_7"])
```

### 30.2 `Layer7SideModule` constructor

```python
Layer7SideModule(
    config=None,
    tdoc_commit_callback=None,
    tdoc_validation_callback=None,
    tdoc_rollback_callback=None,
    state_root=None
)
```


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `config` | Layer7Config/null | None | Layer-7 configuration instance. | Omission uses defaults. |
| `tdoc_commit_callback` | callable/null | None | TDOC safe-commit callback. | Required to convert persistent staging into `COMMITTED`. |
| `tdoc_validation_callback` | callable/null | None | Candidate-bound shadow/stability callback. | Preferred for structural validation. |
| `tdoc_rollback_callback` | callable/null | None | TDOC rollback callback. | Applies last-safe restore; commit callback is fallback. |
| `state_root` | path/null | None | Persistent Layer-7 state directory. | Overrides environment/default state path. |



Public methods:

```python
Layer7SideModule.input_from_dict(payload)  -> TDOCInput
Layer7SideModule.process(payload)          -> dict
Layer7SideModule.process_offline(payload)  -> dict
Layer7SideModule.registration_descriptor() -> dict
```

### 30.3 Typed `Layer7Pipeline`

```python
from tddt_layer7 import Layer7Pipeline, TDOCInput

pipeline = Layer7Pipeline(
    config=None,
    tdoc_commit_callback=None,
    tdoc_validation_callback=None,
    tdoc_rollback_callback=None,
    state_root=None
)
output = pipeline.process(typed_input)       # Layer7Output
result = output.to_dict()
```

`Layer7Pipeline.process_offline(OfflineErrorPacket(...))` returns the offline result mapping described in Section 24.

## 31. Advanced importable module APIs

These APIs are useful for tests/research/custom orchestration but are not all re-exported by `tddt_layer7.__all__`; normal deployment should prefer `Layer7SideModule` or `Layer7Pipeline`.


| API | Return | Definition | Use |
| --- | --- | --- | --- |
| `EvidenceGateway.check(inp)` | EvidenceGateResult | Validate version/correlation/freshness/semantics. | Use for standalone evidence diagnostics. |
| `EvidenceGateway.persistent_field_allowed(inp)` | bool | Check FIELD authority. | Use for explicit persistent-authority checks. |
| `ResidualEngine.compute(inp)` | ResidualBundle | Compute residual decomposition. | Use for standalone diagnostics. |
| `SparseOnlineGP.kernel(a,b)` | float | Evaluate RBF kernel. | Use only in custom GP work. |
| `SparseOnlineGP.predict(x)` | (mean,variance) | Predict sparse-GP discrepancy. | Use for low-level probabilistic estimation. |
| `SparseOnlineGP.update(x,y)` | bool | Update bounded GP dictionary. | Use for manual GP streaming. |
| `SparseOnlineGP.observe(x,y,measurement_variance=0)` | GPResult | Predict/score/update one observation. | Use for a single GP family. |
| `SparseGPBank.evaluate(feature_vector,targets,update=True)` | dict | Evaluate named GP families. | Use to mirror pipeline GP behavior. |
| `ObjectOrientedBayesAttributor.infer(residuals,gp,inp)` | AttributionResult | Infer root-cause/twin/edge posterior. | Use for standalone diagnosis. |
| `TruncatedBayesianChangePoint.update(x,anomaly,gp_mean)` | DriftResult | Update bounded drift state. | Use for streaming drift detection. |
| `RouteEngine.route(r,a,constraint_violations=0)` | RouteDecision | Apply deterministic route thresholds. | Use when isolating routing logic. |
| `EvidenceSufficiency.add(q,v,f,c)` | float | Append one bounded evidence weight. | Feed ESS history. |
| `EvidenceSufficiency.ess()` | float | Return current ESS. | Inspect evidence sufficiency. |
| `TriggerEngine.decide(...)` | TriggerDecision | Advance boundary counters and evaluate triggers. | Use only if preserving pipeline cadence semantics. |
| `BetaCell.tempered_prior_mean()` | float | Return tempered non-field prior mean. | Inspect simulation/reference/HIL influence. |
| `BetaCell.effective_mean()` | float | Return effective field+tempered mean. | Inspect combined reliability evidence. |
| `BayesianReliabilityStore.cell(twin,cell)` | BetaCell | Return/create reliability cell. | Use for direct TEP state access. |
| `BayesianReliabilityStore.observe(...)` | float | Update field posterior or tempered prior. | Use for explicit reliability ingestion. |
| `BayesianReliabilityStore.preview_summary(...)` | dict | Preview a proposed reliability observation. | Use to form candidate TEP changes. |
| `BayesianReliabilityStore.summary(twin,cell)` | dict | Return reliability summary. | Inspect operational/effective state. |
| `BayesianReliabilityStore.export_state()` | dict | Serialize reliability state. | Use for versioned persistence. |
| `BayesianReliabilityStore.import_state(data)` | None | Restore reliability state. | Use for recovery/testing. |
| `AdaptationEngine.build(...)` | CandidateUpdate | Build bounded candidate. | Use only with required upstream gate results. |
| `TarjanSCC.compute(vertices,edges)` | list[list[str]] | Compute strongly connected components. | Use for graph diagnostics. |
| `TarjanSCC.selected_cycles(vertices,edges,budget=8)` | list[list[str]] | Select bounded cycle candidates. | Avoid all-simple-cycle enumeration. |
| `TopologyManager.key(edge)` | string | Canonicalize edge key. | Use with topology score maps. |
| `TopologyManager.candidate(current,scores,all_edges=None)` | edge list | Generate hysteresis/dwell/budget graph candidate. | Use for L3.2 topology adaptation. |
| `TopologyManager.chattering_rate(old,new)` | float | Compute graph change ratio. | Use for chatter guard. |
| `TopologyManager.lock_for_dwell()` | None | Start dwell lock. | Suppress immediate topology switching. |
| `bounded_cycle_lci(edges,lci_by_cycle,budget=8)` | dict | Filter LCI to bounded topology-valid cycles. | Use before cycle attribution. |
| `cycle_attribution(edges,lci_by_cycle,threshold=0,budget=8)` | dict | Distribute cycle evidence to edges. | Use for hidden-loop diagnosis. |
| `AntiCompensationGuard.execution_dominant(r,a)` | bool | Detect execution-dominant error. | Freeze model/K/G/Omega changes when true. |
| `TEPCoverageGuard.check(inp)` | (bool,distances) | Check descriptor-to-TEP coverage. | Gate persistent adaptation. |
| `StabilityGuard.check(inp,candidate,external=None)` | (bool,source) | Check candidate stability/admissibility. | Use candidate-bound external evidence where possible. |
| `BoundsGuard.check(inp,candidate)` | (bool,reason) | Check candidate against explicit bounds. | Use before structural commit. |
| `CatastrophicGuard.score(...)` | float | Compute post-commit catastrophic score. | Use in rollback surveillance. |
| `ShadowValidator.check(inp,candidate,external=None)` | tuple | Compare active/candidate validation metrics. | Use for candidate shadow validation. |
| `GovernanceGate.check(inp,candidate)` | (bool,reason) | Check authorization/identity/policy/trace. | Use before persistent commit. |
| `ValidationEngine.validate(...)` | ValidationResult | Combine validation gates. | Use to obtain safe-commit gate. |
| `CommitManager.prepare(inp,candidate,validation)` | CommitResult | Stage/request TDOC commit. | Use only under TDOC ownership. |
| `CommitManager.rollback(current_version,reason=...)` | CommitResult | Stage/request last-safe restore. | Use after detected degradation. |
| `CommitManager.begin_post_commit_watch(...)` | None | Persist bounded monitor watch. | Start after successful structural commit. |
| `CommitManager.post_commit_watch()` | dict/null | Read active monitor watch. | Use in recovery/monitoring. |
| `CommitManager.update_post_commit_watch(watch)` | None | Atomically update watch. | Advance bounded monitor state. |
| `CommitManager.record_post_commit_metrics(...)` | None | Write latest bounded post metrics. | Support audit without unbounded files. |
| `CommitManager.clear_post_commit_watch()` | None | Clear active watch. | Use after acceptance/rollback. |
| `BoundedKStore.from_environment(...)` | BoundedKStore | Build SS-KStore using env root when configured. | Use for deployment-consistent knowledge storage. |
| `BoundedKStore.append(record)` | dict | Append bounded SS record. | Store fast/offline evidence. |
| `BoundedKStore.snapshot()` | list[dict] | Return bounded in-memory records. | Feed Slow aggregation. |
| `SETDKStore.from_environment(max_packages)` | SETDKStore | Build SETD store from env root. | Use for deployment-consistent slow knowledge. |
| `SETDKStore.aggregate(records,version,context=None)` | dict | Create compact versioned aggregate. | Use at Slow boundary. |
| `ProvenanceManager.build(...)` | dict | Build adaptation audit record. | Use in custom pipelines. |
| `ComplianceEvaluator.evaluate(...)` | dict[str,bool] | Compute runtime conformance flags. | Avoid hard-coded compliance claims. |
| `PTLibExternalAdapter.available()` | bool | Check configured external PT_LIB root. | Use in deployment preflight. |
| `PTLibExternalAdapter.locate_contract()` | Path/null | Find PT_LIB data contract. | Use to inspect exact external contract. |
| `PTLibExternalAdapter.normalize_record(record)` | dict | Extract canonical PT_LIB metadata. | Use at PT_LIB boundary. |
| `PTLibExternalAdapter.validate_correlation_chain(normalized)` | (bool,reasons) | Validate three core ID equalities. | Use before FIELD/HIL construction. |
| `l2_map(values)` | float | Compute L2 norm of numeric map. | Use in custom residual logic. |
| `diff_maps(a,b)` | dict | Compute differences on common keys. | Use in custom residual logic. |
| `clip(x,lo,hi)` | float | Clamp scalar. | Use for bounded preprocessing. |
| `project_vector(x,bounds)` | numpy array | Project vector into per-entry bounds. | Use for bounded parameter candidates. |
| `stable_softmax(logp)` | dict | Compute numerically stable softmax. | Use for custom Bayesian scoring. |
| `gaussian_logpdf(x,mean,variance)` | float | Compute scalar Gaussian log density. | Use for custom likelihood diagnostics. |
| `sha256_json(obj)` | string | Hash canonical JSON. | Use for deterministic integration records. |
| `atomic_write_json(path,data)` | None | Atomically replace JSON file. | Use for crash-safer local state. |
| `dataclass_hash(obj)` | string | Hash dataclass via canonical JSON. | Bind validation/commit evidence to candidate. |




## 31.1 Advanced class constructor signatures

| Class | Constructor | Purpose |
| --- | --- | --- |
| `EvidenceGateway` | `EvidenceGateway(config: Layer7Config)` | Creates the version/correlation/freshness/semantic evidence gate. |
| `ResidualEngine` | `ResidualEngine(max_cycle_candidates=8)` | Creates the residual decomposer with bounded cycle budget. |
| `SparseOnlineGP` | `SparseOnlineGP(cfg: GPConfig)` | Creates one bounded sparse Gaussian-process estimator. |
| `SparseGPBank` | `SparseGPBank(cfg: GPConfig, families=None)` | Creates a named family bank of sparse GPs. |
| `ObjectOrientedBayesAttributor` | `ObjectOrientedBayesAttributor()` | Creates the lightweight Bayesian diagnostic attributor. |
| `TruncatedBayesianChangePoint` | `TruncatedBayesianChangePoint(cfg: DriftConfig)` | Creates bounded Bayesian changepoint/drift state. |
| `RouteEngine` | `RouteEngine(config: Layer7Config)` | Creates deterministic L2/L3/policy/execution routing. |
| `EvidenceSufficiency` | `EvidenceSufficiency(config: Layer7Config)` | Creates bounded ESS history. |
| `TriggerEngine` | `TriggerEngine(config: Layer7Config)` | Creates Fast/Meso/Slow call counters and gates. |
| `AdaptationEngine` | `AdaptationEngine(config, reliability=None)` | Creates bounded candidate-generation logic. |
| `TarjanSCC` | `TarjanSCC()` | Provides stateless SCC/cycle-selection functions. |
| `TopologyManager` | `TopologyManager(max_edges=64, on_threshold=1.0, off_threshold=0.25, dwell_ticks=2)` | Creates topology hysteresis/dwell/budget state. |
| `BetaCell` | `BetaCell(alpha=1.0, beta=1.0, sim_success=0.0, sim_failure=0.0, simulation_mass=0.0)` | Represents one operational plus tempered-prior reliability cell. |
| `BayesianReliabilityStore` | `BayesianReliabilityStore(cfg: KnowledgeConfig)` | Creates per-twin/per-cell Bayesian reliability storage. |
| `AntiCompensationGuard` | `AntiCompensationGuard(cfg: Layer7Config)` | Creates execution-dominance protection. |
| `TEPCoverageGuard` | `TEPCoverageGuard()` | Provides stateless TEP coverage checking. |
| `StabilityGuard` | `StabilityGuard(cfg: Layer7Config)` | Creates candidate stability validation logic. |
| `BoundsGuard` | `BoundsGuard(cfg: Layer7Config)` | Creates candidate bounds validation logic. |
| `CatastrophicGuard` | `CatastrophicGuard(cfg: Layer7Config)` | Creates post-commit catastrophic scoring logic. |
| `ShadowValidator` | `ShadowValidator(cfg: Layer7Config)` | Creates candidate shadow-comparison logic. |
| `GovernanceGate` | `GovernanceGate()` | Provides stateless governance checks. |
| `ValidationEngine` | `ValidationEngine(cfg: Layer7Config)` | Combines evidence/ESS/route/bounds/stability/shadow/governance/boundary/coverage gates. |
| `CommitManager` | `CommitManager(root=None, callback=None, rollback_callback=None)` | Creates persistent staging/commit/rollback state. |
| `BoundedKStore` | `BoundedKStore(max_records=256, root=None, segment_records=64, max_segments=8)` | Creates bounded SS-KStore memory/disk storage. |
| `SETDKStore` | `SETDKStore(root=None, max_packages=32)` | Creates bounded SETD aggregate storage. |
| `ProvenanceManager` | `ProvenanceManager()` | Provides provenance record construction. |
| `ComplianceEvaluator` | `ComplianceEvaluator()` | Provides transaction-specific `Compliance_7` evaluation. |
| `PTLibExternalAdapter` | `PTLibExternalAdapter(root=None)` | Creates PT_LIB discovery/correlation helper. |

## 32. PT_LIB external adapter

```python
from tddt_layer7.ptlib_adapter import PTLibExternalAdapter
pt = PTLibExternalAdapter()  # uses TDDT_PTLIB_ROOT when root omitted
print(pt.available())
print(pt.locate_contract())
```

`locate_contract()` searches `resources/data_contract_v1.json` then `docs/Data_Contract_v1.md` under the external PT_LIB root.

PT_LIB is not vendored into Layer 7.

## 33. TDOC registration manifest

```python
from tddt_layer7 import Layer7SideModule
manifest = Layer7SideModule.registration_descriptor()
```

```text
module_name          = tddt_layer7
module_version       = 0.3.0
contract_version     = tdoc-layer7-v2
trigger_owner        = TDOC
direct_actuation     = false
side_module          = true
validation_handshake = candidate_hash+base_version -> shadow/stability evidence
rollback_handshake   = rollback target version -> TDOC acknowledgement
```

Logical manifest inputs: `ExecutionEvidence`, `PredictionEvidence`, `NetworkSnapshot`, `DecisionTrace`, `AdaptationHints`, `v`.

Logical manifest outputs: `DeltaX`, `DeltaB`, `DeltaTheta`, `DeltaU`, `DeltaQ`, `DeltaV`, `DeltaR`, `TEP_candidate`, `DeltaW`, `DeltaK`, `Gcand`, `DeltaEpsilon`, `DeltaOmega`, `DeltaLambda_C`, `DeltaCyclePolicy`, `DeltaGamma`, `CorrectedPrediction`, `CorrectedUncertainty`, `vcand`.

## 34. `preflight` output fields


| Variable / field | Type / format | Default / required | Definition | Use |
| --- | --- | --- | --- | --- |
| `ok` | boolean | Runtime | Basic architecture/package check result. | Does not require TDOC/PT_LIB to be present. |
| `tdoc_managed` | boolean | Runtime | TDOC ownership invariant. | Must be true. |
| `direct_actuation_allowed` | boolean | Runtime | Actuation invariant. | Must be false. |
| `TDDT_TDOC_ROOT` | string/null | Environment | External TDOC path. | Inspect deployment configuration. |
| `TDDT_PTLIB_ROOT` | string/null | Environment | External PT_LIB path. | Inspect deployment configuration. |
| `TDDT_KSTORE_ROOT` | string/null | Environment | Persistent KStore path. | Inspect storage configuration. |
| `ptlib_external_available` | boolean | Runtime | Whether PT_LIB root exists. | Optional dependency visibility. |
| `ptlib_contract` | string/null | Runtime | Located PT_LIB contract path. | Inspect external data contract. |
| `project_root` | string | Runtime | Detected package project root. | Diagnose installation path. |
| `pyproject_present` | boolean | Runtime | Whether pyproject exists. | Diagnose editable-install issues. |
| `setup_py_present` | boolean | Runtime | Whether compatibility setup exists. | Diagnose packaging compatibility. |
| `pytest_available` | boolean | Runtime | Whether pytest is importable. | Check regression readiness. |
| `console_entrypoint` | string | `tddt-layer7` | Expected CLI command. | Verify installed command name. |
| `note` | string | Runtime | External dependency note. | Reminds TDOC/PT_LIB are not vendored. |



## 35. Fail-closed behavior and expected failures

| Condition | Result |
| --- | --- |
| Unknown `evidence_type` | Raises `ValueError`; it is never coerced to `field`. |
| Unknown `AdaptationHints` key | Raises `ValueError`. |
| Version mismatch | Evidence rejected and mode becomes `REJECT`. |
| Broken FIELD/HIL PT_LIB correlation pair | Evidence rejected when correlation is required. |
| Timestamp span above `freshness_max_s` | Evidence rejected. |
| Missing/mismatched required semantics | Evidence rejected. |
| No common `y_real`/`y_hat_td` key | Evidence rejected. |
| Persistent trigger with non-FIELD evidence | Persistent operational update is not authorized. |
| Persistent trigger without required CRP/SARG context | Persistent update is blocked. |
| Persistent context outside TEP coverage | Mode becomes `COLLECT_ONLY`. |
| Structural candidate without sufficient bounds/stability/shadow evidence | Validation fails closed. |
| Structural/persistent candidate without governance authorization | Validation fails closed. |
| `boundary_safe=false` | Persistent safe commit fails. |
| No commit callback | Persistent candidate can be `STAGED_NOT_COMMITTED`. |
| No rollback-capable callback | Rollback can be `ROLLBACK_STAGED_NOT_APPLIED`. |
| Excessive topology chatter | Graph candidate is removed and dwell lock starts. |
| Execution-dominant fault | Model/K/G/Omega adaptation is frozen for that cycle. |

## 36. JSON Schema notes

The release ships:

```text
schemas/tdoc_layer7_input.schema.json
schemas/tdoc_layer7_output.schema.json
```

The CLI does **not** automatically invoke a JSON Schema validator; it parses JSON and applies the runtime mapping and gates.

For the strongest integration, validate against the shipped schema and also obey the runtime rules in this document.

The shipped `examples/tdoc_input.json` omits `actuator_feedback_id` although the shipped input schema marks it required; production integrations should provide a non-empty `actuator_feedback_id` as shown in Section 8.

The output schema enforces required top-level/typed-feedback keys but does not fully constrain every nested diagnostic object; the dataclasses and this document define the complete runtime shape.

## 37. Operational interpretation rules

- `feedback_layer* == {}` means that route is inactive, not that the destination layer is invalid.
- `nu_new` can be a candidate version when no commit occurred, so inspect `commit.status` before treating it as active.
- `CorrectedPrediction` and `CorrectedUncertainty` are probabilistic evidence and must never be mapped directly to actuators.
- Simulation/reference/HIL can update tempered prior knowledge but never the operational FIELD posterior.
- `Compliance_7=true` is transaction-level implementation conformance, not independent proof of model validity or physical flight safety.
- `NetworkSnapshot.content_hash` is carried for provenance but not independently verified by `EvidenceGateway` in v0.3.0.
- `edge.fast_period_s` describes the expected Fast period; Meso/Slow boundaries in v0.3.0 are driven by process-call counters.
- Layer 7 expects TDOC/upstream modules to provide physically meaningful units, bounds, Jacobians, policies, and candidate validation evidence rather than inventing them.

## 38. End-to-end production callback example

```python
from tddt_layer7 import Layer7SideModule, Layer7Config


def validate_candidate(req: dict) -> dict:
    # TDOC executes bounded replay/shadow/stability validation externally.
    return {
        "base_version": req["base_version"],
        "candidate_hash": req["candidate_hash"],
        "stability_ok": True,
        "active_metrics": {"error": 2.0, "coc": 0.2, "risk": 0.1},
        "candidate_metrics": {"error": 1.0, "coc": 0.1, "risk": 0.1},
        "violation_count": 0,
        "coverage_ok": True,
        "margin": 0.5,
        "sample_count": 6,
    }


def commit_or_rollback(req: dict):
    if req["operation"] == "commit":
        # TDOC atomically installs the prepared candidate at a safe boundary.
        return {"accepted": True, "version": req["candidate_version"]}
    if req["operation"] == "rollback":
        # TDOC atomically restores the requested last-safe version.
        return {"accepted": True, "version": req["target_version"]}
    return {"accepted": False, "reason": "unsupported operation"}


module = Layer7SideModule(
    config=Layer7Config(),
    tdoc_validation_callback=validate_candidate,
    tdoc_commit_callback=commit_or_rollback,
    tdoc_rollback_callback=commit_or_rollback,
    state_root="/var/lib/tddt/layer7",
)

result = module.process(payload)
```

## 39. Verification commands

Run from the extracted package root:

```bash
python -m pip install -e .
command -v tddt-layer7

tddt-layer7 --config configs/default.json preflight
tddt-layer7 --config configs/default.json manifest
tddt-layer7 --config configs/default.json demo

tddt-layer7 --config configs/default.json process   --input examples/tdoc_input.json   --output /tmp/layer7_output.json

tddt-layer7 --config configs/default.json offline   --input examples/offline_error.json   --output /tmp/layer7_offline_output.json

python -m pytest -q
sha256sum -c SHA256SUMS.txt
```

## 40. Troubleshooting

### `pip install -e .` reports that this is not a Python project

```bash
pwd
ls -l pyproject.toml setup.py
```

Change into the extracted package root before running `pip install -e .`.

### `tddt-layer7: command not found`

Activate the same environment used for installation and rerun `python -m pip install -e .`.

### `pytest: command not found`

Use `python -m pytest -q` inside the installed virtual environment.

### Online transaction returns `mode=REJECT`

Inspect `evidence_ok` and `provenance.evidence_gate_reasons`, then verify version equality, correlation IDs, freshness, common outputs, and quantity/unit/frame semantics.

### Persistent candidate is `STAGED_NOT_COMMITTED`

Configure `tdoc_commit_callback`; Layer 7 intentionally does not self-authorize persistent changes.

### Structural candidate is rejected

Inspect `validation.reasons`, candidate-bound hash/version bindings, TEP coverage, governance flags, explicit bounds, shadow metrics, stability evidence, and `NetworkSnapshot.boundary_safe`.

## 41. Source-of-truth files in this release

```text
docs/Formalism_layer7_v2.md
docs/TDDT_Dynamic_NTwin_Layer7_details_FA_v2.md
docs/TDOC_INTEGRATION.md
docs/FORMALISM_MAPPING.md
configs/default.json
schemas/tdoc_layer7_input.schema.json
schemas/tdoc_layer7_output.schema.json
src/tddt_layer7/
tests/
```

This `HOW_USAGE.md` documents `layer7_v20260901_0921` / `tddt-layer7` version `0.3.0` and does not assume capabilities outside that release.
