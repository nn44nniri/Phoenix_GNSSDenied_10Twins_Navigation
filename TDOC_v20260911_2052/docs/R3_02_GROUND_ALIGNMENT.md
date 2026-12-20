# R3.02 — Phoenix frame, CG and altitude contract

Roadmap: `TDDT_Online_Guidance_Repair_Roadmap_FA_v4.md`, Drive ID
`1Pv8TWPhMyxrdHl1I8pA2XH_8_z8rdBm1`. This step aligns source contracts;
native installation and rebuilding belong to R3.03, and ground load testing to R3.04.

## Frames and origin

The R3.01 reference pair remains immutable. JSBSim structural coordinates use
aft/right/up axes. For a structural contact `s` and structural CG `c`, the body
FRD lever arm about CG is `[c.x-s.x, s.y-c.y, c.z-s.z]`. Reference CG is `[0,0,0] m`.
The four feet therefore have FRD positions `[-0.14, +/-0.28, +/-0.06] m`.
`GroundGeometry` validates both representations and rotates FRD into NED with
the launch quaternion. Invalid quaternions and inconsistent geometry are rejected.

Positions describe CG. Inertia numbers and airborne dynamics were retained from
the existing engineering model and reference XML; no newly identified inertia
tensor or physical rotation of the source SDF tensor is claimed. The SDF inertial
offset is retained separately as provenance, rather than used as canonical CG.

## Height and datum

On a flat local plane, the non-penetrating geometric CG height is the largest
downward component of the rotated foot lever arms. At roll zero and pitch 89 deg:

`CG_AGL = 0.14*sin(89 deg) + 0.06*cos(89 deg) = 0.1410258217081318 m`.

Two feet touch that ideal plane; the other two have 0.002094288772474 m clearance.
At pitch 90 deg, all four share a plane and CG height is 0.14 m. This is geometry,
not a claim that springs have settled under weight or that the vehicle is stable.
The original 0.08 m Reset penetrates the plane by 0.061025821708132 m; the old
TDOC 0.24 m default floats above it by 0.098974178291868 m at pitch 89 deg.

The shared altitude equations are:

* `CG_MSL = terrain_MSL + CG_AGL`
* `pd = -CG_MSL` in the existing projected navigation coordinates
* ArduPilot's current JSBSim export: `altitude_MSL = home_terrain_MSL + JSBSim_AGL`

Home/terrain elevation stays the terrain floor, not the CG altitude. The aligned
Reset uses the explicit `altitudeAGL` tag. This reconciles software origins and
units; it does not establish an external geoid/DEM datum certificate or prove
correct terrain evolution over the route. Environment readback is a later gate.

## Source and derived artifacts

Layer2 and Layer5 profiles share the revision `phoenix-fourfoot-r3.02-v1` and four
named contacts. Both native Layer2 FMUs were rebuilt from source in isolation,
checked, and published with the exact current YAML embedded. The existing
WingMPET ground-supported feasibility operation is not a four-contact force
solver. An old/new native free-flight calculation was unchanged in the recorded
smoke comparison; this is not a full dynamics validation.

TDOC launch initialization derives CG height from the profile and known launch
attitude once. It does not overwrite subsequent MESA observations or decisions.
The environment adapter derives the same height and distinguishes home terrain
from initial CG MSL. Existing handoff/KStore/forcing bytes remain unchanged;
model compatibility must be reviewed in R3.06 before their subsequent use.

Aligned XML/Reset and two patches are packaged under
`src/tddt_tdoc/resources/phoenix_fourfoot/r3_02_v1/`, with a pinned
`ALIGNMENT_MANIFEST.json`. A geometry gate deliberately rejects the current old
native deployment. Passing that gate never grants flight or control authority.

## R3.03 deployment handoff

R3.03 must integrate the aligned XML/Reset, apply `native_reset_alignment.patch`
to the pinned `SIM_JSBSim.cpp`, and rebuild the native stack. Replacing the Reset
file alone is insufficient: ArduPilot regenerates it with its own altitude.

The environment adapter source was aligned locally. The FlightStack installer
now invokes `scripts/apply_r3_02_environment_alignment.py` after extracting the
environment archive and before installing it. That helper applies the pinned
patch only to recognized original files, accepts already-aligned files, and
rejects unknown versions. The installer selects the pinned canonical Layer2
profile instead of a stale asset copy. The hook was tested with an archive
fixture reconstructed from the exact two original source files, including a
second application and rejection of tampering. The external full archive and
full native installer were not executed; R3.03 must verify their integration.

Before enabling execution, R3.03 must also bind runtime-generated Reset fields to
the actual mission and verify the rebuilt binary; source and template hashes
alone are insufficient. R3.04 then tests physical load-bearing, R3.05 addresses
the launch fixture, and R3.06 binds model identity and compatibility certificates.

## Reproduce the isolated proof

From TDOC after `source configs/environment_fixed.sh`:

```bash
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B scripts/audit_r3_02_geometry.py \
  --output-dir reports/online/R3_02_recheck_NEW
```

Use a new output directory. This resets only a temporary copy, rebuilds Layer2,
builds/installs a TDOC wheel, and runs geometry tests from the wheel and compiled
Python modules. It does not reset the active bundle or execute Layer6. The
one-time `--publish-fmus` path guards against overwriting an unrecognized FMU;
routine rechecks should omit it. Evidence includes before/after hashes and an
explicit four-file transition from the original protection baseline.
