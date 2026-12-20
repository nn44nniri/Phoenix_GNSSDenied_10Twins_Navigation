# R4.04 — accepted dataset time and explicit clock mappings

The TDOC preparation binding revision is `native-unified-binding-r4.04-v1`.
Older binding publications are rejected; build a new execution binding from the
same preserved handoff/forcing. This does not rewrite or upgrade Offline evidence.
The policy is packaged in `resources/native_binding/r4_04_v1/BINDING_POLICY.json`.

| Field/domain | Meaning and authority |
| --- | --- |
| `effective_climate_epoch` | Exact accepted handoff string; never host wall time |
| forcing CSV `time` | Original dataset clock; SHA-256 of all 120 raw point/time entries is retained |
| `plant_time_s` | Observed FCU `time_boot_ms / 1000`; not JSBSim absolute time |
| `plant_epoch_s` | Explicit immutable preparation anchor; canonical default 0 s |
| `mission_elapsed_s` | FCU plant time minus declared anchor |
| `simulation_time_dataset` | Accepted effective epoch plus mission elapsed |
| monotonic observation | Actual receipt instant, identified by host/kernel boot and clock implementation |
| monotonic sample/publication | Actual query completion and verified parameter publication |
| `prepared_at_utc` | Audit timestamp only; never used to project forcing |

The first observed packet does not become mission zero. Attaching later or
reattaching creates a new runtime session ID while preserving the binding anchor,
accepted epoch and forcing clock. Epoch 16:00 plus FCU boot 9 s and anchor 0 s
means dataset query 16:00:09, even if the first packet arrives at that point.
No monotonic timestamp for the unobserved plant zero is manufactured.

Naive timestamps remain naive and `timezone_status=unspecified` is explicit.
Download metadata `timezone=auto`, the request's offset and host timezone do not
establish the response timezone. No `Z`, host-local conversion or UTC rebase is
added. When timestamps explicitly contain an offset, that offset is retained;
instant comparison is permitted by the explicit offsets, without normalizing the
stored source clock to UTC. Original CSV bytes and exact handoff epoch remain
unchanged. Datetime serialization of queries is separate from raw source strings.

`layer6.timebase.NativeClock` records source packet type/system/component/raw boot
milliseconds, receipt monotonic time, mission elapsed and dataset query, binding
identity, runtime session and monotonic-domain identity. The mapping is hashed.
The previous observation and measured plant/monotonic deltas provide a diagnostic
rate, never an assumed 1:1 rate or an extrapolation. An accelerated or paused
simulator does not redefine the accepted forcing epoch.

`runtime_clock_mapping_verified=true` means this observed projection/correlation
validated. `runtime_clock_synchronization_verified=false` and
`synchronized_absolute_clocks=false` remain explicit: absolute clock synchronization,
UTC authority for naive data, and FCU/JSBSim clock equality are not established.

Missing/noninteger source time, per-channel reversal/restart/uint32 wrap, reversed
monotonic receipt, unknown host boot, mixed domains, mismatched equations,
unsupported conversion and exhausted forcing windows fail closed. Duplicates
cannot refresh readiness or position. Late packets retain their source timestamps
and cannot advance the forcing query. Monotonic times never replace plant time.

The bound Environment Adapter publishes the mapping with each live application;
prepare/dry-run have no observed clock mapping. GUI and TDOC validate the mapping
and the R4.03 wind readback together. One-second receipt/sample/publication
freshness applies. Environment clock evidence is passed through TDOC ingress and
ExecutionEvidence with its explicit scope; it does not supply missing flight
telemetry or command correlation (R5/R8).

The Online workflow uses the accepted handoff clock and observed FCU plant time,
never a cycle counter or a zero-time fallback. A configured Layer3 epoch in a
different clock domain is diagnostic only when the accepted handoff is present.
Mixed aware/naive domains are rejected; the Online loader never uses the legacy
Offline conversion helper. Existing Offline artifacts and preparation semantics
are not recomputed or relabeled by this repair.

`tddt_tdoc.native_time` transfers a hash-bound projection to Layer3. Its climate
envelope uses `ACCEPTED_DATASET_NAIVE` or `OFFSET_EXPLICIT`, and binds the exact
forcing path/hash, accepted epoch and observed plant time. Layer3 normalization
does not call UTC conversion for this path; an unbound dataset clock or a UTC
relabel rejects. `_climate_args` retains the offset; the MESA-coupled query cannot
replace the bound time with the static configuration epoch. The raw MicroMet
timestamp remains in the packet; CoC age uses its explicit projection into the
observed plant domain. An isolated replay override cannot supersede this clock.

The actual Online workflow source is now included in model compatibility hashes.
It remains a source file in the bundle's `scripts/` directory and is checked for
preservation through the private reset and wheel deployment; an independent TDOC
wheel alone does not replace the complete bundle's runtime scripts/configuration.

Installation keeps the R4.02 canonical Environment Adapter overlay, now with the
R4.04 clock revision. Its hash-pinned helper is invoked by
`install_flightstack_rev1.sh`. TDOC/Layer3/Layer6/Environment wheels and a private reset
must retain the code and policy; no active reset, accepted dataset regeneration,
FMU/native rebuild, retraining or handoff modification is needed for this change.

`scripts/audit_r4_04_clock_alignment.py --output-dir reports/online/...` runs the
existing isolated disarmed native forcing audit under `TZ=Pacific/Honolulu`,
captures three real production updates, independently projects their raw FCU
times, validates historical mappings at their actual publication instants, and
compares all source timestamps/handoff/forcing bytes before and after. Historical
records are never treated as current readiness. It also rejects altered UTC,
host-boot and rebase projections. No pilot or ARM/DISARM command is sent.
The same captured plant times also pass through the actual workflow, Layer3
climate boundary and real MicroMet FMU; their dataset query strings must agree,
and CoC source time must equal the observed plant time. This is a temporal
boundary audit, not an assertion that a full Layer3 graph or mission has executed.

Offline remains a prior; current Layer2–Layer7 state/prediction/decision/execution
and residuals retain control authority. R4.05 and later roadmap gates remain.
