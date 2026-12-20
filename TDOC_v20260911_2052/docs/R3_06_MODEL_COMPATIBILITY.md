# R3.06 — Certified version compatibility with stool model

The `phoenix-fourfoot-certificates-r3.06-v1` policy accepts only accurate matching of registered dependencies. Old certificate without `model_dependencies`, corrupted certificate, missing file, FMU with old embedded profile and version discrepancies when qualifying cause reuse rejection. No automatic equivalence is defined between BELLY_GUARD and the stool model.

`tddt_tdoc.model_compatibility.capture_model_dependencies` builds identities from deployed files: Layer2/Layer5/FlightStack profiles, all three FMUs, XML installed and model package, fixed geometric reset, native bridge, ArduPlane and JSBSim binaries, parameters, pilot settings, and code/configuration affecting replay. Content hash is independent of absolute path and file time; change is rejected during reading. Origin variable Reset and forcing are not geometry certificates and require independent R4 control.

Layer4 checks the current dependency when issuing, positive/negative reuse and capability report. TDOC binds the pre-FF dependency to the result; the change is rejected until issuance. Layer5 checks the load, model connection and consumption, and the inconsistent tracker/cache permission is withdrawn. The cache is not only valid with the handoff constant hash. RTMO's fast cache is also checked in release and acquire. Layer5 doubles the current version before and after making the decision and Layer6 in the session binding control. These controls are in addition to the terms of phase, state, action, climate, freshness and physical evidence.

New issuance is only done after the new Layer2 qualification, and dependencies must be equal before and after. Same identity does not mean prediction quality or flight authorization; native pilot certification remains dependent on R7. Independent use of Layer4/Layer5 libraries has its own model-only historical convention; TDOC installs mandatory provider with native transport.

Accepted handoff, SETD, KStore, and forcing are not overwritten. Offline knowledge is prior; rejecting the model certificate does not mean erasing the experience. The current Layer2/Layer3 state and the new 2 loop decision remain grounded to 7; for every online decision, a peer-to-peer example is not required in offline training.

Read-only audit and isolated local qualification, no mission initiation and no active certificate changes:

```bash
source configs/environment_fixed.sh
"$PYTHON" -B scripts/audit_r3_06_model_compatibility.py \
  --output-dir reports/online/R3_06_NEW_AUDIT
```

The output folder must be new. The qualification result is stored in the same report folder and does not replace the handoff or the active bank. After changing the dependent model/code, the previous certificate cannot be used until the actual new qualification and passing through all independent gates. The report file or hash copy is never a tool to upgrade the historical certificate.
