# Step 2 — Fix Layer-2/WingMPET incompatibilities

**Closed:** `02_layer2_common_repaired.tar.gz`  
**Working Base:** The `layer2_common` folder of `TDDT_integrated_fix_v5.tar.gz` (internal root of `TDDT_integrated_fix_v4`).  
**Delivery Status:** `LOCAL_PASS`; `SITE_NATIVE_DYNAMICS_PENDING`; not `FINAL`, not Online License.

## Scope and Causes

`problem_v1.md` document issues at this stage: **B, E, F**. WingMPET in `op27`/`op35` is an 6-DOF model with an *actuator* input and first-order engine; **This model is not the internal loop of the QHOVER/FBWA controller in ArduPilot**. The `u_cmd` piloting Layer-5 input should never be converted to `left_motor_cmd/right_motor_cmd/left_elevon_rad/right_elevon_rad` or interpreted as an engine model input without a confirmed mapping.

## Reforms have been made.

1. `src/wingmpet/model.cpp`: For `op27` and `op35`, native control is performed on all finite inputs, `dt`, quaternion, SOC, two motor commands, elevon range, initial speed of two motors and density; the confounding input results in `vtol_feasible=0`/`quality_score=0` and no predictable state can be invoked. **The consumer is obliged to reject this output**; zeros are not true states.
2. `src/common/phoenix_v3_params.h`: High/Low engine time constant changed from 0.016/0.020 to **0.018 s**; because JSBSim Phoenix used in the site log, announces for two `LAG_FILTER C[1]=55.555556 s^-1` engines (`tau≈0.018 s`). This is simply matching the first order response of the plant **after** actuator, not rebuilding the spool and allocation in the FCU.
3. `python/twins_fmi/native_actuator_binding.py`: Optional `ActuatorReplaySample` and `replay_native_actuator()` API; consumes full `op27` or `op35` input only with explicit provenance, valid time, controller/model/forcing identity, valid motor state model (JSBSim property, engine telemetry, or dynamic estimator with explicit uncertainty). pilot stick, throttle percentage and PWM are not accepted as RPMs. `ground_supported` is activated only with ground call evidence. Output is expressly `native_controller_prediction_certified=false` and `flight_authorized=false`.
4. `scripts/verify_stage2_native_trace.py`: **only read** tool for comparing native data pairs from FlightStack with WingMPET prediction in the same transaction, snapshot, model, time, frame and quantity. Without actual trace, fail-closed returns with `BLOCKED_EXTERNAL` and exit code 2; it also does not issue verification without determining documented tolerance.
5. `fmus/WingMPET.fmu` and `fmus/MESA_NAV.fmu`: Built and repackaged from the same source as CMake. TEP resources were present in bundle but were incomplete in old FMUs; now they are embedded in both FMUs. **No TEP has been re-generated or calibrated.** The original `src/mesa/model.cpp` code has not been changed.
6. Tests incompatible with the actual package data have been modified: WingMPET operation count **22** (not 21), TEP cells count **330** (22×15), and the existence of raw trials is checked based on the current manifest rather than by changing the manifest to pass the test.

## 1. discreet installation alongside FlightStack and real data

From the root of the original **true bundle** (where `TDOC_v...` and `twins_layer2_v...` are located):

```bash
ROOT=/path/to/TDDT_integrated_fix_v4
ARCHIVE=/path/to/02_layer2_common_repaired.tar.gz

# Before the installation; Offline/Online and SITL Stop the Managed Path.
# Not at all reset, refresh-external, rebuild TEP Or clean up KStore Do not.
cp -a "$ROOT/layer2_common" \
  "$ROOT/layer2_common.backup_stage2"

tar -tzf "$ARCHIVE" | head
# The output should be layer2_common/ Let it begin.
tar -xzf "$ARCHIVE" -C "$ROOT" --no-same-owner

cd "$ROOT/layer2_common"
sha256sum -c SHA256SUMS.txt
```

With extraction in the face overlay, runtime and user files that are not in the archive are not deleted. Not this package `FlightStack/` And no `internet_datasets/` It carries the. from `rm -rf` Avoid the main folder. **Binary binary FMU New hash It is different**; If handoff Previous to the hash The old is connected, reuse It is in Online It has to be rejected to identity and evidence According to the TDOC Check it out again. With manual editing hash, Rising freshness or `FINAL=true` Do not bypass this barrier.

## 2. Local Tests — No FlightStack

In Debian 13 environment with `cmake`, `g++`, `pytest` and Python:

```bash
cd "$ROOT/layer2_common"
export PYTHONPATH="$PWD/python"

# T01: syntax and import
python3 -m compileall -q python scripts tests
python3 -c 'from twins_fmi.native_actuator_binding import ActuatorReplaySample, replay_native_actuator; print("L2_STAGE2_IMPORT_PASS")'

# T02: All the tests
python3 -m pytest -q tests

# T03: Specialty Stage Exams 2
python3 -m pytest -q tests/test_stage2_native_actuator_binding.py tests/test_stage2_trace_verifier.py

# T04: Packages Native FMU and TEP
python3 - <<'PY'
import json, zipfile
from pathlib import Path
for name in ('MESA_NAV','WingMPET'):
    p=Path('fmus')/(name+'.fmu')
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        assert f'binaries/linux64/{name}.so' in z.namelist()
        assert 'resources/tddt_layer2/tep/tep.csv' in z.namelist()
        m=json.loads(z.read('resources/tddt_layer2/tep/manifest.json'))
        print(name, 'FMU_TEP_PASS', m['tep_version'], 'cells',m['cell_count'])
PY

# T05: No forgery evidence Real environment
python3 scripts/verify_stage2_native_trace.py --output /tmp/layer2_stage2_blocked.json
echo "TRACE_EXIT_CODE=$?"
```

**Acceptable output:** T01=`L2_STAGE2_IMPORT_PASS`; T02=`32 passed` (for the same package, without fail); T03 All successful specialized tests; T04=`FMU_TEP_PASS` for both FMU; T05=`BLOCKED_EXTERNAL` and `TRACE_EXIT_CODE=2` **Correct behavior** is true in the absence of trace, not package failure.

Rebuild FMU on your system is not required to install this package. If you need to rebuild consciously (in a separate test environment):

```bash
bash scripts/build_all.sh
python3 -m pytest -q tests
```

The `build_all.sh` command rebuilds the `build/` and `fmus/` folders inside the package**; do not run it on the accepted version without backup and updating the identity model. The TEP inside the `resources/` remains intact.

## 3. Independent trace test on actual FlightStack — site data requirement

This tool *does not send any commands to the GUI/FCU*; it merely reads the recorded trace. The trace generator in your environment should use the *real outputs after the controller/mixer** in ArduPilot/JSBSim. The value of `u_cmd` or `SERVO_OUTPUT_RAW` is not RPM without the confirmed channel/scale mapping. For each JSONL row:

- `sample`: All `ActuatorReplaySample` fields include `values` with **all 25 input op27**, `transaction_id`, `snapshot_id`, `controller_identity`, `model_identity`, `forcing_identity`, `mode`, `actuator_source`, `motor_state_source`, `plant_time_s`, two timestamps, `motor_state_uncertainty_rad_s` and in case of actual contact `ground_supported`/`ground_contact_evidence`.
- `observation`: `transaction_id`, `snapshot_id`, `controller_identity`, `model_identity`, `plant_time_s`, `motor_state_source` (`jsbsim_property` or `motor_rpm_telemetry`) and `vn`, `ve`, `vd` at **NED m/s**, and `omega_left`, `omega_right` at **rad/s**. The observation time should be after command and within `dt` distance of base time (tool synchronization tolerance: 5 ms).
- `sample.values` includes `dt,pn,pe,pd,vn,ve,vd,qw,qx,qy,qz,p_rate,q_rate,r_rate,omega_left,omega_right,soc,left_motor_cmd,right_motor_cmd,left_elevon_rad,right_elevon_rad,wind_n,wind_e,wind_d,air_density`. quaternion is BODY → NED, speed/wind NED, body rates FRD, elevon in rad and motor omega in rad/s.
- The time of each row should be ascending, transactions not duplicated, mode and model/forcing/param identity of the same run. For `ground_supported=True` there should be ground contact evidence from the plant; otherwise op27.

Example command with purely sample thresholds** (the limits of scientific acceptance must be determined later by independent data; the numbers in this example cannot be used to claim validity):

```bash
python3 scripts/verify_stage2_native_trace.py \
  --trace /path/to/real_native_pairs.jsonl \
  --velocity-tol-m-s 0.2 \
  --omega-tol-rad-s 20 \
  --min-pairs 3 \
  --output stage2_native_trace_report.json
```

| Status | Meaning | exit code |
|---|---|---|
| `SITE_TRACE_COMPARISON_PASS` | The data pair were accepted in terms of schema/timing and the error was in the tolerance **declared by the examiner**; not the total proof of the envelope or the controller | 0 |
| `SITE_TRACE_COMPARISON_FAIL` | At least one residual violated the teleportation. | 1 |
| `BLOCKED_EXTERNAL` | trace Missing, incomplete, invalid, no motor state or provenance | 2 |

JSON output in all modes has `native_controller_prediction_certified=false` and `flight_authorized=false`. If PASS is issued, only the *same test points* are checked; validation of the entire envelope requires multiple modes/phase, spool up/down, perturbation, and independently justified uncertainty.

## 4. Minimum Site Tests and Acceptance Criteria

| ID | State of the state | The necessary output | Something that does not prove |
|---|---|---|---|
| S01 | Matching the originals of the files | `sha256sum -c` All OK, FMU ZIP/ELF Valid | Flight dynamics |
| S02 | import and unit tests | 32 passed | controller-native fidelity |
| S03 | spool increases in trace recorded from authorized and independent SITL enforcement; not new stimulation by Layer-2 | Omega measurement/simulator and FCU actuator output with valid timestamp | QHOVER mode without mapping |
| S04 | Spool Reduce/Disconnect Command | Transient motor and valid source | TDOC Continuous Control |
| S05 | hover/transition/cruise representative traces in SITL licensed independently | Compare state, force/motor and error with documented envelope | Validity of all unknown conditions |
| S06 | negative, change transaction/model/mode, turn off telemetry or PWM instead of RPM | `BLOCKED_EXTERNAL` or exception; NEVER READY/FINAL | Flight success |

Since `S03`, no new stimulus or ARM tests have been defined in this package. **Only isolated and secure SITL traces can be analyzed**; Layer-2 does not have the right to issue commands. `FlightStack` accepted version of Layer-6 stage 1 should remain unchanged.

## 5. Open barriers and integration rules

- **B:** The native ArduPilot model (PID/controller allocation, mode-specific throttle semantics, spool) is not built into this folder and cannot be verified from existing data. For real FF we need native producer/predictor in Layer4/TDOC with parameter identity and state FCU.
- **E:** Although the interface now rejects PWM as RPM, receiving or valid engine state estimation from FlightStack must be done in TDOC/Layer3/native binding.
- **F:** `tau=0.018 s` only shows the coefficient homology of a filter with the current model log. thrust/propwash/aero/ground contact still requires multi-state testing; previous TEPs are **simulation prior**, not native verification.
- **Handoff:** Because binary/model hash has been changed, preflight may reject fail-closed reuse of old knowledge. `reset --refresh-external`, KStore erasure, forwarding, and manual change of hash are prohibited**; first, the contract and prescription evidence are checked by the orchestration owner, TDOC.
- **MESA:** MESA model source intact; do not use GPS validation data as state navigation.

**Local Result:** This package is ready for test installation and evidence collection on site (`LOCAL_PASS`). This step is not yet `SITE_NATIVE_DYNAMICS_PASS` or `ONLINE_READY`. Flight authorization remains fail-closed.
