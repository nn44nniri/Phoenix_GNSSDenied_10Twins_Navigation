# R7.07 — evidence-based readiness and D_exec issuance barrier

**Step acceptance status: FAIL; Valid FINAL condition has not been fulfilled.** Success of rejection tests and completion of readiness code does not take the place of R7.07 acceptance. R7.05 certificate is `EXPERIMENTAL_REFERENCE_REVIEW` only and has `FINAL_authorized=false`, `operational_prediction_qualified=false` and `future_rollouts_covered=false`. R7.06 also only verified the reference candidate and kept the operational candidate list empty. This evidence cannot be upgraded to FINAL or future execution license.

`Layer5Adapter.evaluate_native_readiness` calls `Layer5Engine.run` itself with an explicit checker belonging to TDOC. The R7.06 reference schema input is evaluated before accepting the episode or loading the SETD in a separate read-only path. `Layer5NativeReadinessChecker` rechecks the result of Layer4 and its certificate with the actual Layer4 API; changed input, old receipt, corrupted parameter, expired certificate or absent checker are not declared valid.

The result of `Layer5-native-readiness-result-v1` differs between `VALID_REFERENCE_ONLY` and `REJECTED`; in either case the executive control is not ready. For CI/ADM, PSF/RTA and governance without candidate and atomic snapshot operational, `NOT_ASSESSED` and `ok=null` value are recorded; probability, confidence, covariance or safety pass are not made with zero/true. `Layer6_contract` is also not evaluable without D_exec allowed. `FINAL=false`, `D_exec=null` and `layer6_package=null` are retained. `human_approval` or `execute_environment=true` cannot extend the certificate range.

The legacy FF consumer in Layer5, scope/origin rejects the reference ahead of the `executed` flag; the addition of `executed=true` no longer converts the review to the executable FF. The assembler also rejects the explicit proof of the review with clear cause. The public path of the assembly does not yet have the executable competent provider and full implementation has not been claimed for it.

For audit, `Layer5Adapter(...,kstore_root=private_path)` can take explicit private storage; the default generated path has not been changed. Native audit uses real L4 and L5 and six new ArduPilot/JSBSim sessions with GUI and real map and no ARM/apply command to the mission. All files accepted SETD/KStore, handoff and forcing are off-track changes; reset/refresh and retraining are not performed.

To truly accept R7.07 it is necessary:

1. R7.03–R7.06 to be validated for a given executable domain and the certificate actually allows the same future prediction/commit; the observed reference alone is not sufficient.
2. The current and valid MESA/L3 snapshot and operational candidate both identity, uncertainty and corresponding functionality and valid timing/phase reach Layer5; the true simulator does not take the place of this state.
3. CI/ADM, PSF/RTA, and governance are really evaluated and passed from current inputs; then the assembler builds with the valid D_exec provider matching Layer6.
4. The positive FINAL sample and stale/mismatch/out-of-scope rejections are accepted with the true Native. Until then R8 and stage R7 acceptance are not allowed.

Audit command from bundle root with new path:

```bash
source TDOC_v20260911_2052/configs/environment_fixed.sh
.venv/bin/python -B TDOC_v20260911_2052/scripts/audit_r7_07_layer5_readiness.py \
  --config TDOC_v20260911_2052/configs/tdoc.yaml \
  --output-dir /tmp/R707_new_evidence
```

Zero exit code This audit only shows the end of diagnostic checks and correct rejection; the final file explicitly has `R7_07_acceptance=FAIL`. Building the wheel and bytecode on the private copy checks for the persistence of the corrections. Native/FMU source/binary has not changed and their rebuild is not a dependency of this modification; the full installer acceptance remains in R9.05. No previous history is rewritten to green this step.
