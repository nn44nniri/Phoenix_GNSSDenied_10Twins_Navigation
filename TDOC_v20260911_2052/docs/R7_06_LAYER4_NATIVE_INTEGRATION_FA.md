# R7.06 — Real Layer4 connection to native provider and certificate

`TDDT-native-provider-request-v1` explicit input in `Layer4Engine.run` goes to `FullFidelityVerifier.verify_native_reference`. The request has top-level tokens of the same domain but the corrupted schema is also rejected along the same path and does not fall into the old FMU replay. The normal Layer3 snapshot and qLPV delta actions of the model are not assumed to be the same with the quadriaxial pilot-domain.

TDOC in `Layer4Adapter.verify_native_reference(request, service)` temporarily binds the trusted Python dependency and returns after the call. The flag inside snapshot, JSON, or telemetry cannot install the provider. This path is independent of the old `_tdoc_full_fidelity`; ownership of the orchestration remains TDOC. `verification.native_reference.enabled=false` blocks this check. The old reverse-FMU being disabled in the adapter does not create a new certificate or control license.

`Layer4NativeReferenceService` calls from within the Layer4, the actual `NativeReferenceProvider.predict` call, takes independent observation from the TDOC callback, and issues a certificate from the R7.05 authority. Each service is connected to a fresh reference and a candidate/request. The re-check can read the same bytes of evidence, but the pass receipt will not cache and the authority will re-check the model/binding/parameter/trace per intake.

In addition to current receipt, Layer4 will independently match the authority, schema, and hash request/prediction, issuer pin, context/state/backend/timing, and scope of the certificate and validity time. Incomplete proof, rejected receipt, or fictitious claim will not be converted to `verified`. Lack of service and invalid input are `NOT_ATTEMPTED`; provider/certification error is after `ATTEMPTED_AND_REJECTED` check has begun. No partial prediction is published in the rejected output.

Reference result schema Separate `Layer4-native-reference-result-v1` It has a. candidate The exact match, `verified=true` and `verification_scope=NATIVE_EXACT_REFERENCE_REVIEW` He takes; The same candidate Rejected by corrupted or expired evidence. This job is Red/Always accept the **the Domain R7.05** It removes. List of lists `verified_reference_candidates` from `verified_candidates` It is a separate operation; The second is always in this schema It stays empty. The result to FF_CURRENT, bank Certificate of Certificate FMU, snapshot Current MESA Or the model qLPV It does not convert with another domain. `native_controller_certified` Operational Operation, flight authority, actuator command and network commit false There are others; These do not result from validating a reference check.

The R7.05 limit is maintained: only independent and truly observed reference pairs, DISARMED, zero throttle and fixed mode. The controller/mixer/spool/engine uncertainty is unlimited, and the actual rejection record of 109 against 100 μs remains the issuer/consumer condition. The future certificate does not cover rollout, the arbitrary state of the mission or FINAL.

Audit makes the actual `Layer4Adapter` and `Layer4Engine` private with storage; the plan goes to the provider via the new Layer4 API. The Phoenix GUI panel and the actual map are connected to the same UUID in each branch; the source time, screenshot, and telemetry progress are recorded, and the feed back is not controlled. Certificates are short-lived, and files released after the end of the TTL are merely historical evidence.

Command from bundle root with fresh output path and local GUI/sockets access:

```bash
source TDOC_v20260911_2052/configs/environment_fixed.sh
.venv/bin/python -B TDOC_v20260911_2052/scripts/audit_r7_06_layer4_native.py \
  --config TDOC_v20260911_2052/configs/tdoc.yaml \
  --output-dir /tmp/R706_new_evidence
```

build and test installation on private copies in `/tmp` And without reset/refresh Or the active data environment is done. source/binary Model Native and FMU They have not changed. Affinities model identity They have changed, So binding And the old certificate retag They will not; It was just evidence A fresh private is made with a fresh identity. Protection SETD/KStore, handoff and forcing and history Previous steps are checked before and after. rollback Possible, the three available files only from before Returns valid and leaves out five new files the same step; There is no accepted data rollback It is not a code.
