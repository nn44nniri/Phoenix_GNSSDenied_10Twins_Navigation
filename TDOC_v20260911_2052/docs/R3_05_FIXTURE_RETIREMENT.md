# R3.05 — retire the ideal launch fixture

Decision revision: `phoenix-fourfoot-no-fixture-r3.05-v1`.

R3.04 measured stable support on the installed four-foot aircraft without FCU,
ARM, fixture, trim or state clamping. The artificial launch stand is therefore
retired from the native execution architecture. The decision's packaged policy
pins the R3.04 report, suite summary and simulator/model identities. Its scope is
flat zero-wind ground at the tested mass, not flight or arbitrary terrain.

The canonical configuration selects `ground_contact_policy` and no longer
enables `ideal_launch_fixture`. Old true/string/integer options are rejected
before binding writes or client/stack operations. The missing native fixture
module is never imported or replaced with a stub.

## Removed behavior

* Binding preparation no longer modifies an aircraft or prepares a fixture.
* Layer6 no longer restarts a stack to load an artificial stand.
* Layer3 no longer freezes position, attitude or velocity after WingMPET output.
* Layer4 no longer accepts fixture-derived physical verdicts/certificates.
* Native verification identity includes the retirement policy, preventing a
  silent return to the former base/fixture identity. Full model compatibility
  remains R3.06's responsibility.

The internal TDOC `launch_fixture.py` was removed. The public native
`restart_stack` and `wait_for_status` APIs remain available; they are no longer
direct TDOC consumers for fixture reload. The current API matrix and diagnostic
call declarations reflect that change. Required cancellation, telemetry,
signature, freshness and safety checks remain active.

## Physical model boundary

Native JSBSim owns the four-contact force calculation. WingMPET op35 remains a
feasibility assertion, not a contact solver. Its raw zero-motor replay can fall;
the deleted stand must not hide that limitation. Records explicitly state that
ground-contact dynamics are not modeled. A native controller/contact prediction
provider is still required by R7; a raw FMU replay cannot authorize native pilot
execution. This change does not provide that provider or a ground certificate.

Stale fixture settings, ingress/live environment contracts and replay evidence
are rejected. Existing fixture certificates are skipped without rewriting their
bank. New fixture certificates are refused even if their old validity flags and
contract hashes claim success. Offline handoff/KStore/forcing remain unchanged.

## Reproduce the non-actuating integration proof

From TDOC, use a new output directory:

```bash
source configs/environment_fixed.sh
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B scripts/audit_r3_05_fixture_retirement.py \
  --output-dir reports/online/R3_05_recheck_NEW
```

The runner reanalyzes the measured R3.04 traces, creates a binding using actual
roots/data in the new report directory, rejects a legacy setting, compares raw
WingMPET outputs, and inspects package/API preflight. It does not start GUI/FCU,
ARM, write the active binding, compile a learned policy or reset active state.

`prepare_binding(..., output_path=...)` isolates the destination while retaining
the real source roots and integrity/geometry checks. Its default destination is
unchanged. Successful preparation remains environment-binding readiness only;
R4 must establish actual forcing, origin and epoch readback.

TDOC and Layer4 wheel builds, installed-package tests, bytecode tests and an
actual reset of a temporary TDOC copy preserve this retirement. Native model,
Reset, FMUs and binaries were unchanged, so native recompilation is unnecessary.
The remaining API and native-provider blockers are reported honestly.
