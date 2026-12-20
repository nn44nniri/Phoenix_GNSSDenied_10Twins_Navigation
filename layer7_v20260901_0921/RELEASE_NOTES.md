# Release notes — layer7_v20260901_0921

This release closes the conformance gaps identified in `layer7_v20260901_0848` against `Formalism_layer7_v2.md` and `TDDT_Dynamic_NTwin_Layer7_details_FA_v2.md` while preserving the TDOC-managed side-module architecture.

## Conformance hardening

- Replaced hard-coded `Compliance_7=true` with a transaction-level evaluator implementing L7-171/L7-172.
- Unknown `evidence_type` values now fail closed and can never be promoted to `field`.
- Added strict PT_LIB correlation-chain checks and TDOC quantity/unit/frame compatibility checks.
- Added Layer-2 `V_i` hard-gating: `V_i=0 => w_i=0`.
- Added local computation fallbacks for observation/model/alignment/coupling/synchronization/emergent residuals from raw/reference pairs.
- Extended Twin/Edge Bayesian sub-attribution using locally available residual evidence and bounded cycle evidence.
- Integrated capped/power-tempered simulation prior into candidate reliability while keeping the operational TEP posterior FIELD-only.
- TEP FIELD updates are now candidates until safe commit; TEP state is versioned and restored on rollback.
- CRP/SARG/MRG now condition persistent adaptation; missing required context blocks structural learning.
- Enforced Fast >= Meso >= Slow adaptation-rate hierarchy in configuration and candidate updates.
- Added bounded persistent SS-KStore segments and bounded SETD-KStore package retention.
- Enforced bounded cycle selection in the runtime path and persistent dwell locking after topology chattering.
- Replaced finite-only bounds checks with candidate-target checks against state/model/W/K/epsilon/Omega/policy/constraint safety envelopes.
- Added candidate-hash/base-version binding for shadow/stability evidence. Production shadow/stability execution is supplied through a TDOC validation callback after the candidate exists.
- Added shadow margin requirement in addition to improvement, zero violations, coverage and stability.
- Added TDOC rollback handshake, persistent last-safe metadata, active snapshot and automatic post-commit monitoring across future cycles.
- Added full L2/L3.1/L3.2/L3.3 feedback fields, including distinct `DeltaR` vs `TEP_candidate`, `DeltaLambda_C`, `DeltaCyclePolicy`, and canonical temporal-delta names.
- Added per-output Gaussian corrected prediction and corrected uncertainty; GP uncertainty is exposed through `DeltaU`/typed output.
- Restricted `DeltaOmega` to Layer 3.2 route.
- Added formal coupling-loss components (`residual^2 + J_C + cycle`) to the bounded Bayesian K update specialization.
- Architecture invariants (`TDOC-managed`, fail-closed structural adaptation, FIELD-only persistent update, no direct actuation) can no longer be disabled by normal configuration.

## TDOC ownership preserved

Layer 7 still does not invoke Layers 2–6 or actuators. TDOC remains owner of external candidate shadow/stability execution, network commit, safe-boundary application and final rollback. Layer 7 now exposes explicit candidate-hash validation and rollback request/acknowledgement contracts for those TDOC-owned actions.

## Verification

The package is validated by a clean editable install, CLI preflight/demo, example processing, offline processing and the full regression suite. Results are recorded in `TEST_REPORT.json`, `INSTALL_REPORT.json`, `CONFORMANCE_MATRIX.json`, `MANIFEST.json` and `SHA256SUMS.txt`.
