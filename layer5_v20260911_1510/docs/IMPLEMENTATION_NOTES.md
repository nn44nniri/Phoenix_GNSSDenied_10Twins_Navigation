# Layer 5 Implementation Notes

## Source hierarchy

1. `Formalism_layer5_v4.md` is the primary normative design for ERA-qLPV-MPC v4, single-episode lifecycle, knowledge persistence, and Phoenix specialization.
2. `TDDT_Dynamic_NTwin_Layer5_details_FA_v2.md` is the base Dynamic N-Twin Layer-5 contract and invariant source.
3. `HOW_USAGE_layer4.md` defines the executable Layer-4 output and non-commit boundary.
4. `Summary_layer2_layer3_layer4.md` defines the upstream Twin/TDOC/STD/multi-rate architecture.
5. `phoenix_drone_v3.yaml` is the source parameter/validation profile used for the Phoenix specialization.
6. `2608.27185v1.pdf` is the implementation-pattern source for append-only low-memory SS-KStore and compact/loadable SETD-KStore edge memory.

## Intentional fail-closed decisions

The implementation does not invent calibration data absent from the sources. In particular, the package does not guess an elevon mixer sign matrix, ESC command-to-speed map, servo bandwidth/rate, Layer4 5D hypothetical-action to Phoenix 4D pilot-domain allocation, or validated VTOL transition dynamics. Those mechanisms have explicit configuration/plugin contracts and remain disabled until validated evidence is supplied.

## Layer-4 integration rule

`Candidate.verified=true` alone is insufficient. A candidate must also appear in the Layer-4 `verified_candidates` collection and its verification record must state `executed=true` and `verified=true`. This protects Layer 5 from hand-edited JSON that attempts to promote a surrogate candidate.

## qLPV realization

`QLPVCorrectionKernel` is a bounded correction kernel around a full-fidelity verified Layer-4 nominal candidate. It never creates a new Pareto point. With a calibrated logical-command qLPV model, it can perform fixed-size projected-gradient correction. Without the model and Phoenix mixer/servo validation, `delta_u=0` and the verification-preserving nominal action is retained.

## TDOC ownership

`TDOCManager` probes the external TDOC package and owns the Layer4/Layer5 boundary checks for unit/frame/time/semantic/covariance authority. Layer 5 does not re-own canonicalization implemented upstream; it verifies the contract and exposes TDOC conversion entry points when a boundary conversion is explicitly needed.

## External execution adapters

`Layer2VirtualEnvironmentAdapter` requires three registered validated callbacks for WingMPET, MESA-NAV and Climate. This avoids inventing action-to-FMU operation mappings. `PTLibJSBSimAdapter` binds the exact PT_LIB lifecycle/controller API (`prepare`, `connect_session`, `persistent_controls_step_session`, `io_snapshot_session`) and remains side-effect free until explicitly invoked.


## File-backed KStore realization

`TDDT_KSTORE_ROOT` overrides the package-relative `knowledge.directory`. The FILE backend is deliberately segmented: SS records are stored under `ss/segments/` with a hashed manifest; no monolithic `ss_kstore.jsonl` is maintained. SETD knowledge is split by component and further sharded for large list/dictionary values. `SETD_KSTORE.json` is only a pointer to the current versioned package. The loader verifies and reconstructs the logical SETD snapshot before it can affect online policy.

This layout is transparent to the decision pipeline and does not change the one-episode invariant or Layer-7 ownership of persistent online adaptation.
