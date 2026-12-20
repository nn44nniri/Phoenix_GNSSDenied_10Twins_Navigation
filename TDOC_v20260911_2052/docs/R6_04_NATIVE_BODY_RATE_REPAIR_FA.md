# R6.04 — Fixing body rate transmission error and ground readmission

Reference: Roadmap v7; Finding `R604-PHYSICAL-01`. This modification is done with the help of AI and does not change the behavior of controller, mixer, contact or acceptance threshold. Source and tests are delivered for review.

## Cause

JSBSim in `FGAuxiliary` Rate Euler the U S p/q/r Native by dividing by cos(theta) Make. in tail-standing Close theta=pi/2, These rates are too big and bad. `FGOutputFG` See angles and derivatives in fields float32 The Standard FlightGear It sends. `SIM_JSBSim::recv_fdm` Previous Returns them to hull rate again. Accuracy difference theta and cancellation Two big derivatives, gyro He made a false.

In independent reproduction with the existing binary JSBSim, the same XML/Reset and dt native 0.000833, after 8 the actual PQR rate was at most about 7.48e-8 rad/s; numerical reconstruction of the float32 path produced an error up to about 64 rad/s. This number is a simulation of the wire equations on the actual output; the FCU's previously recorded rate was at most about 1.983 rad/s. Both witnesses are recorded separately and are not named the same.

## Source correction

For `jsbsim:phoenix_v3` only, a standard JSBSim output of SOCKET/UDP type with precision=17 is added to the production runscript:

```text
header: <LABELS> ,Time,TDDT_BODY_RATES_V1_P_RAD_S,TDDT_BODY_RATES_V1_Q_RAD_S,TDDT_BODY_RATES_V1_R_RAD_S
data:   simulation_time_s, velocities/p-rad_sec, velocities/q-rad_sec, velocities/r-rad_sec
```

The receiver on the loopback and port is `5506 + 10*instance`. These properties are the same `FGPropagate::GetPQR()`, from which Euler compute input in JSBSim comes. p/q/r are consumed directly with the rad/s unit in BODY_FRD; there is no reverse Euler, clipping, zeroing, alternative filtering or differentiation of pose in the Phoenix path.

Version header, order, and units must match exactly. Numeric instance must be finite, quadriplegic, and no trailing data. The microsecond uint32 tag is created from the same instance time and is equal to `FGNetFDM.cur_time` the same frame exactly. The old frame is drained; the forward frame, bad header, NaN or lack of data causes panic and stops Native path.

The I/O bound with a maximum 25 socket call and a true timeout of 10ms is applied to each call. The HAL clock of the simulation does not forward when waiting frame and is not the basis for the timeout of this path. This bound is not the claim of latency or p99 flight.

Other JSBSim models have the same path as the previous source. The entire Reset generation block is identical to the previous source; the stool model, geometry, forces, dt, climate forcing, JSBSim binary, FMUs, INS, AHRS and controller were not manipulated. Only the ArduPlane binary was re-built due to the SITL backend change.

## Installation and Identity

Modified sources in `layer6/resources/r6_04_body_rates_v1/` are kept with hash before/after and manifest. `apply_r6_04_body_rates.py` accepts only the known source; before each write, it controls all inputs and does not overwrite the unknown source.

In the common `install_aligned_model` canonical script `install_flightstack_rev1.sh` function, the order is:

1. accurate staging of the known R3.03 base for model installation;
2. geometry helper and real preinstall model, no middle build;
3. overlay the hull rate;
4. configure/build with Python native environment.

Therefore, R3.03 and the model archive cannot replace the rate correction with the old source at the successful end of the canonical path. Direct execution of the historical helper R3.03 or the old preinstall does not replace the canonical installation; the source/binary version guards remain in a fail-closed incompatible state. The private test runs the actual chain R3.03→preinstall→R6.04 twice and compares the final source.

`native_source_contract` is pinned to the source bridge/header/decoder and the fresh binary; `model_compatibility` also inserts the header and decoder into the identity. Geometry recognizes the exact hash of the fresh bridge with the proof of maintaining the Reset block. No cross-model certificate or offline handoff is retagged. binding/certificate dependent on the old version must be rejected; new derived preparation is made with the same knowledge and forcing.

## Physical acceptance

`scripts/audit_r6_04_native_ground_v7.py` from TDOC and Layer6Client operates three real terminals and QApplication. On QHOVER, QSTABILIZE and FBWA, without ARM and with zero throttle, it runs all three modes:

- expiration of closed deadline and rejection of resubmission;
- Stop service belonging to the same session, expire the actual TTL GUI and prevent replay after resume;
- Shorter verification timeout of segment and prevent EXECUTED claim.

The previous criteria are maintained without increment: ground speed and norm speed ≤0.2 m/s; body rate ≤0.1 rad/s; drift height ≤0.1m; drift quaternion ≤0.03rad; motor limit 1000μs; minimum four samples and source interval of at least one second.

The readback `RC_OVERRIDE_TIME=3` and RC_CHANNELS show that stopping the GUI does not mean immediate removal of the RC override. The release of the FCU input and the quietness of the plant are proven separately. The public status still gives `physical_HOLD_verified=false`; the success of a test window is not permanent certification for any future state.

The PASS domain, **HOLD/earthly observed calmness in DISARMED and tested modes**. Airborne HOLD, first valid MPC decision, GNSS-denied, ARM license and flight release do not result from it. The valid provider remains the independent condition of R7, and mission acceptance is carried out in R8/R9.
