# R3.03 native four-foot deployment

The active `layer6_v20261007_1032/FlightStack/data/phoenix_drone_v3.yaml` is now
byte-identical to the canonical Layer2 profile. Its derived ground vehicle YAML
was rebuilt with the R3.02 geometry. The environment example retains its original
climate/time/terrain; it is not a verified Online forcing binding.

The package aircraft and the installed ArduPilot aircraft are byte-identical to
the pinned four-foot XML. The source generating Reset now emits explicit CG AGL
`0.141025821708132 m` at pitch 89 degrees. ArduPlane was rebuilt using the local
ArduPilot venv. JSBSim source/binary did not need modification or recompilation.

## Repeat installation without downloads

From the bundle root:

```bash
TMPDIR=/tmp PYTHONDONTWRITEBYTECODE=1 CCACHE_DIR=/tmp/tddt_native_ccache \
  bash layer6_v20261007_1032/scripts/install_flightstack_rev1.sh \
  --base-dir layer6_v20261007_1032 --repair-model-only
```

This uses the existing stack and its dependencies. It repairs the missing local
venv `lib` aliases and stale activation prefixes, selects its own Python for Waf,
aligns model tools and data, runs the real model preinstaller, and rebuilds
ArduPlane. It does not reset TDOC, refresh forcing, train, start GUI, or ARM.

Full installation invokes the same `install_aligned_model` function after model
archive extraction. The R3.02 environment hook still runs after its archive is
extracted. Unknown source identities are rejected. Full prerequisite/download
installation was not rerun during repair; the external archives are not present
in this bundle. Persistence was tested using extracted source fixtures and the
actual model preinstaller. The active native build used the repair mode above.

## Template versus generated Reset

The pinned R3.02 Reset template has yaw 53 degrees. ArduPilot regenerates location
and yaw from the startup home argument. The R3.03 load probe uses yaw zero and
compares the generated Reset byte-for-byte with a reference prepared before
startup by changing only that yaw in the pinned template. Both hashes and paths
are recorded. JSBSim `openat(..., O_RDONLY)` traces establish actual reads, not
just file presence. The live ArduPlane and JSBSim executable paths and hashes,
plus a disarmed heartbeat, are recorded. The probe sends no ARM/control command.

The geometry gate accepts valid dynamic Reset location/yaw while rejecting
changed geometry, units, speed, schema or non-finite fields. It explicitly does
not certify that location/yaw match the Online mission; R4 owns that binding.
Neither source hashes nor successful startup grant flight readiness.

## Remaining stage gates

R3.04 must measure ground force, settling, penetration and stability. Startup
contact messages alone are not that acceptance. R3.05 resolves the launch
fixture and R3.06 validates model-dependent certificates. The accepted Offline
handoff/KStore/forcing were preserved and do not become controller authority.
