# Sensor-Driven Native Sample Contract

This extension is an explicit execution path for the VTOL instance. TDOC still owns the orchestration. This path does not issue a certificate of full envelope, fixed-wing transition, or hardware flight. The actual acceptance status of each execution is known only in `MISSION_RESULT.json` and independent evaluation of the same session.

## Calculation and execution path

| Layer | Implementing the profile | Role |
| --- | --- | --- |
| 2 | `twins_fmi/realtime.py` | Main propagation MESA with FMU, Correction with Licensed Sensors, Run WingMPET and MicroMet Original |
| 3 | `layer3/realtime.py` | Freestanding snapshot with hash of three twins and couplings |
| 4 | `layer4/realtime.py` | 9 rollout Based on FMU current acceleration and inner loop response model; Horizon 2 seconds |
| 5 | `layer5/realtime.py` | MPC selection, speed/lean/rate limits, acceleration conversion to lean and climb with real FCU parameters |
| 6 | `Layer6Client`, GUI and `layer6/realtime.py` | intake, command hold, real MAVLink, receipt has raw proof and send time |
| 7 | `tddt_layer7/realtime.py` | Matching actual command with prediction at the original time; sensor-driven residual and updating the model for the 2 layer next cycle |

TDOC in `tddt_tdoc/realtime.py` It provides these functions in package Real Each Layer Calls. cadence Decision 10 Hz, cadence Virtual Pilot Execution 30 Hz and lease Command 0.5 It is a second. This is a fresh and limited contract; The old contract segment One hundred milliseconds untagged. snapshot, candidate, transaction, instance, raw MAVLink and clock bounds They are registered in the log. Delay execution It causes a time shift prediction It will not.

## Sensor boundary and navigation

MESA's operational input is only IMU, magnetometer, barometer, and scaler airspeed. `ULTRASONIC_WIND` is left without the actual missing sample. No odometry, vision, POSITION, VELOCITY, ATTITUDE, GPS or SIM_STATE is inserted into MESA's measurement interface. Status, speed and quaternion navigation come from the propagation of MESA sensors.

Initialization is done by aligning two vectors of gravity and magnetic field; in the tailing vertical position, the single Euler roll/yaw combination is not used. The initial stasis constraint is released before the first powered acceleration. In flight, the transitional acceleration is not assumed to be gravity. The scalar pitot only modifies the wind size model in the absence of independent wind and does not anchor ground velocity.

This estimator profile complements quaternion and the nine-dimensional position/velocity/wind covariance alongside the FMU propagator; it does not claim to implement the full covariance and all MESA's twenty-nine-dimensional formalism anchors.

Current Configuration FCU, EKF3 with IMU/magnetometer/barometer is. startup in QHOVER Without ARM It is done and FLTMODE_CH=0 Barrier to Rewriting Fashion by Key RC It becomes useless; the Gate estimator and ARM They are active. GPS1/2 And all four SIM_GPS They are inactive; POSXY/VELXY and external navigation aiding They are inactive. Origin of the map EKF with `SET_GPS_GLOBAL_ORIGIN` From a predetermined starting point set and readback It will be; Name this message meaning injection GPS fix is not. None at all GPS_INPUT/HIL_GPS It will not be sent.

`SIM_STATE` is used only for independent evaluation, physical path representation and environmental force calculation of the simulator. The physical meteorological path is bounded by adjacent clock times and does not generate an artificial wind sample for MESA. This data is not entered into the control snapshot or residual navigation Layer7. Images and the map panel show the telemetry of the same FCU session.

## Model and End of Mission

The `scripts/apply_native_realtime_model.py` standard generator reproduces XML Native from `configs/phoenix_native_base.xml`. The contact geometry, mass, and inertia of the base version are preserved; propwash is imported from the existing WingMPET coefficients. In the full physics of 27/35 WingMPET operations and the Native model, the wing transition is in terms of positive current along the body chord; transverse velocity alone does not create transitions.

The servos mark, internal control gain, GPS and backend are installed from `configs/native_realtime_vtol.parm`. The standard installer re-applies the overlay after validating the base version and build. C++ change is not accepted without build: the sources inside the FMU must be identical to the current source package.

The mission passes through the normal ARM and QHOVER. Near the end of the descent, a low-altitude descent stop with the barometer and IMU is required to allow the ground contact candidate. Then Layer5 gives QSTABILIZE command with zero gas, and grounding and normal DISARM are checked. abort or window closure is not considered touchdown.

## Previous knowledge and scope of claim

Prior does not take the place of the new state. The artifact does not cover all phases, the certificate of control of all phases, and should not be introduced. Short offline execution of troubleshooting produces only partial prior to the model identity check; it is not the same as full mission training.

PASS complete route requires independent evaluation of physical location, destination, ground contact, DISARM, feedback loop, and valid presence of all six windows in the same session. PASS hover test or package preflight means PASS is not complete route.

## Modification of long path navigation model and ground contact

The magnetic field reference from the fixed offline table is evaluated in MESA's own *estimate* coordinates; the source field vector is not kept constant for the whole path. The local-NED framework transition rate and Coriolis acceleration are calculated with WGS84 and the estimated state. JSBSim's native gyro is `FGPropagate::GetPQR` relative to Earth-fixed; in its conversion to the local attitude rate only the transport rate is subtracted. This is a physical model correction, neither the position sensor nor the entry of SIM_STATE into MESA. position In this profile, the local approximation of the mission is short; attitude and velocity are expressed in the current local-NED. The native IMU noise model has not changed.

MicroMet The current snapshot, wind/density input becomes the WingMPET call; the Wing input timestamp and forcing hash is matched to the 3 layer snapshot. The initial MESA wind is prior and is not replaced by an artificial anemometer.

Below the estimated height of 1.5 m, the `landing_flare` step negates the lean/yaw command and limits the descent to 0.25 m/s. Slow descent is not considered a ground stop. Contact with barometric height below 20 cm and vertical stillness below 8 cm/s and elevation change below 4 cm/s are confirmed in the window of at least 0.3 seconds; or IMU impact after descent, below 15 cm confirms it.

The call witness is latched for a maximum of 12 seconds. Only the engine cut-off candidate in QSTABILIZE is allowed to pass the rate/lean transient jump when calling; no flight command has such an exception. Observation accuracy, low altitude and witness age continue to be controlled. Then actual telemetry ON_GROUND and DISARM and independent physical contact is necessary; issuing the engine cut-off command alone is not PASS.
