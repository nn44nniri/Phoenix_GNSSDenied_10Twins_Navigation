# R3.04 native ground-contact acceptance

The installed four-foot aircraft and native JSBSim binary passed isolated,
zero-wind, flat-ground tests with zero motor commands and positions. No FCU,
GUI, MAVLink command, ARM, launch fixture, trim or state clamp was used. The
installed model, Reset files, binaries, handoff/KStore and forcing were unchanged.

## Scope and measurements

Three 30-second cases cover the current native Reset, a timestep refined from
1/1200 to 1/2400 second, and the pinned template Reset at yaw 53 degrees. Native
CSV logging at 200 Hz provides per-foot WOW, compression and force, total body
ground force, CG AGL, attitude, velocity, rates, gravity and motor inputs/states.
Each case contains 6001 samples; the settled window is 20–30 seconds.

Nominal results: CG AGL 0.130905 m, support about 6.371 N, every foot continuously
loaded in the settled window, and about 9.095 mm contact compression. The
comparison against the measured mass times gravitational magnitude differs by
0.203%, within the predeclared 2% limit. Numerical timestep refinement changes
final CG height by approximately 1e-9 m; this is numerical agreement, not a claim
about physical measurement accuracy.

STRUCTURE contacts are compliant springs. The undeformed reference foot point
can lie below the terrain by the modeled deflection; rigid zero-deflection
contact is not claimed. Acceptance separately checks geometric foot clearance
plus measured compression. The observed residual is below 1.1 micrometers,
against a 20-micrometer tolerance, and CG never collapses below 0.10 m.
Compression limits are 25 mm transient and 15 mm settled. These are simulation
acceptance bounds, not identified hardware strut travel.

Initial criteria were saved before the first ground run. The final pinned
policy adds explicit deformation consistency and sampling checks; it does not
relax the original acceptance limits. Criteria and their hash are recorded
before the final suite starts.

## Negative and data integrity checks

An isolated copy with zero spring and damping coefficients loses support and
falls. It is correctly rejected even though WOW remains true. That copy is
marked as a negative control and is never installed. Native data, rather than
the existence of four contact names or WOW alone, determine acceptance.

Adversarial replays reject missing/duplicate/non-finite channels, empty input,
time reversal/gaps, lost force, nonzero motors, CG collapse, missing contact and
compression inconsistent with geometry. Final analyzer reanalysis exactly
matches the measured case results. Reset/wheel/bytecode persistence is tested.

## Reproduce

From TDOC, use a new output directory:

```bash
source configs/environment_fixed.sh
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B scripts/audit_r3_04_ground.py \
  --output-dir reports/online/R3_04_recheck_NEW
```

Only the new report directory and its independent simulation states are written.
The runner rejects unrecognized aircraft/simulator hashes and validates the
installed Reset contract. Positive cases use byte-identical copies of the
installed aircraft; hashes are checked before and after each simulation.

Ground evidence is scoped to this model, binary and environment. It does not
certify sloped/rough terrain, wind, payload variation, Online forcing binding or
flight/control readiness. R3.05 decides the fixture, R3.06 binds compatibility
and certificates, and R4 validates the actual Online environment. Existing
global readiness flags are not promoted by this audit.
