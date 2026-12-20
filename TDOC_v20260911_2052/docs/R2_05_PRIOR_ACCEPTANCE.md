# R2.05 — Acceptance of incomplete, corrupted and incompatible prior

Base: Step R2.05 in `TDDT_Online_Guidance_Repair_Roadmap_FA_v3.md` with Drive ID equal to `1mOjJ5N-t_S5Hk91aKyaWbNnuTnWvLWMt`. End condition: incomplete prior is limited only guide, inconsistent hash/forcing is rejected and FINAL is not made from prior.

## Repeatable matrix

`tests/test_r2_05_prior_acceptance.py` and `scripts/audit_r2_05_acceptance.py` implement a common 32 state matrix:

| Category: | The number of | Admission |
|---|---:|---|
| absent guide, incomplete phase coverage and proportional guide | 3 | prior only; current prediction possible; no final/execute |
| Bad, bad or inconsistent handoff | 12 | Explicit rejection and no file change |
| Unread SETD from loader view or different identifier | 2 | Reject OnlineStart |
| Policy with hash/schema/algorithm/handoff/timeline incompatible or illegible | 6 | Reject startup and trigger prediction; no repair |
| Forcing with mismatched hash/window/epoch, exiting the interval and reuse the correct epoch | 6 | Reject inconsistency; maintain accurate epoch accepted |
| binding with different or missing fingerprinting | 2 | Rejection before writing binding |
| Prior has a non-zero guide and historical capability | 1 | No currentRuntimeRelease and hereditary FINAL license |

From TDOC root, after `source configs/environment_fixed.sh`:

```bash
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B -m pytest -q -p no:cacheprovider tests/test_r2_05_prior_acceptance.py
```

All failures are generated on the fixture in `/tmp`. The actual methods of handoff, policy, startup, clock, `run_cycle`, invocation, and runtime release are checked; the L2–L5 and current state adapters in harness are contractual, artificial, and non-triggered. This test is not physical evidence of flight. No native L6, ARM, or L7 execution is initiated.

## Reforms that the matrix revealed

In `_apply_online_climate_time`, inside the set epoch interval can no longer override the previous alignment error. If the Offline convention is provided and its `ok` is not explicitly true, the function stops before writing the request time. For the valid contract, the registered `effective_climate_epoch` remains the base, even if the L3-set epoch is also inside the interval.

In `OfflineKnowledgeHandoff.resolve`, non-objective JSON and misconfigured containers are rejected prior to consumption/quality reporting. The contract error is explicit; corrupted data is not converted to `{}` and declared valid. `setd_integrity_valid=true` claim also no longer covers the contradictory reality of `setd.ok=false` or unsuccessful finalization. The handoff generation method and accepted bytes/hashes do not change.

These changes do not convert zero joint control or incomplete coverage of control to integrity corruption. The healthy prior remains limited by incomplete usable quality and does not replace the current state.

## Border of Environmental Identity and Control Authority

The old clock recovery from the source cycle and `legacy_window_only_identity` marker is preserved; this marker does not make new hash authentication. The actual `prepare_binding` gate still considers valid forcing fingerprint necessary and rejects different or missing fingerprint forcing. Accepting physical binding, ambient readback, model compatibility and plant time mapping remain the subject of R3/R4 steps.

The supported guide can return a non-zero prior value, but `actuation_authority=false` does. Historical functionality also does not allow the 6 layer's current state, L4, FINAL, freshness and readiness. Native provider certificate, feasibility and L5/L6 gates have not been removed or weakened in R2.05.

## Sustainability and protection

Script audit with `--output-dir` New Below `reports/online`, The Matrix JSON and read-only status prior It records the real. List of options `--check-rebuild`:

1. Copy TDOC sources and Layer5 dependencies to `/tmp`.
2. Runs the actual reset with `include_external=False` on TDOC copy only.
3. Builds two wheels with Debian local backend and installs only in temporary target.
4. Runs the matrix from the wheel; then reproduces the bytecode handoff and the workflow script and re-runs the same matrix.
5. Hash matches the resources used with the local source and the Layer5 dependency hash.

The workflow is a source companion script and is not located inside the wheel; in the test the same script copied with hash is equal, run separately and converted to bytecode. The active virtual environment does not change.

The necessary derivation data of this step is the reception matrix and the time/prior diagnostics that are reproduced. The existing dataset, FMU, native model, KStore, handoff and forcing are not reconstructed. In the end, the protection manifest R1.02 must be non-disputed. Completion of R2 does not imply acceptance of flight or validation of historical control evidence.
