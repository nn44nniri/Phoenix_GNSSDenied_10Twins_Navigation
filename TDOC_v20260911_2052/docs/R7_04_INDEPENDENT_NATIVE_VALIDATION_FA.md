# R7.04 — Native Response Independent Validation

The executable reference for this step is the `TDDT_Online_Guidance_Repair_Roadmap_FA_v9.md` linked document; the v8 name in the request refers to the v9 file. Changing the version of the document is not hidden and the requirement to display the Phoenix GUI and map at the same time in Native tests is met.

`layer4.native_prediction_validation.validate_native_pair` compares the response of reference provider R7.03 to the raw trace of a fresh native execution. The second branch of UUID has ArduPlane/JSBSim processes, state file and output path separate; it receives only the initial plan, timing, and candidate hash. The `IndependentObservationRunner.observe_plan` loop does not call any `predict`, `forecast`, `select_sample`, or `output_row`. Backend preparation and initial reference stamping are common; full independence of the two FlightStack implementations or mission checkpoint restore is not claimed.

The position and quaternion must have the same source tick. PWM and RC keep their original timestamp. The origin NED, 1708 are controlled by the actual parameter, mode, model version, handoff, pressing, candidate and timing. The FCU time of two cold boots does not have to be equal. The sample is declared in the source interval and selected by definitively selecting the first common tick; interpolation, best-fit time shift and selecting the lowest residual is not allowed.

## The policy is pre-registered

`validation_policy()` Before the first performance Native in evidence Saved. the Diagnostic Range of Earth: norm Position 0.02 Meters, Speed 0.02 Meters per second, The Angle quaternion Equal 0.02 Radian, Body rate 0.02 Radian per second, Maximum difference PWM Equal 100 The microsecond and MANUAL_CONTROL Equal to zero. Budget PWM Ten percent span A thousand microseconds servo is; It is the engineering choice to detect discrepancies in ground testing and tolerance No flight or safety guarantee. The same applies to the prototype. Maximum time span width 0.101 Seconds and Difference readback Wind Parameters Max 0.002 is; Other parameters should be exactly equal.

Exiting the budget, even with unlimited uncertainty, becomes `REJECTED`. Lack of witness, duplicate trace, inconsistent reference, CRC error, policy change, relabeled time or premature qualified output is also rejected. `CONSISTENT_IN_EXPERIMENTAL_SCOPE` only states the result of the same experiment. If the actual execution is out of budget, that result is retained and the scope of validity is limited; not all predictions are declared valid when the validator tool is passed.

The internal state of the controller, mixer, spool, actuator and checkpointable engine is not in this reference. Uncertainty remains unbounded and the limited coverage or statistical distribution is not falsified. The telemetry phase difference and internal cold boot conditions may change the PWM response. Without new evidence, the result is not generalized to the arbitrary state Online, ARM, takeoff, flight or GNSS-denied. The R7.05 certificate should consume this limitation and negative results; the success of this step is not an unlimited certificate creation license.

## Panels and protection

`VisibleNativeRunner` In each branch Phoenix GUI the Real One map Real real MAVProxy It shows. wrapper Only the controls GUI Disables it for viewing; feed is one-sided and all back panel requests are discarded. source session, Real time FCU And the location, screenshot The window belongs to the same UUID and time progression of both panels during rollout They are registered. FCU position It was just evaluation the Ward MESA navigation It will not. In the state DISARMED On the ground, The path is almost constant; Fake displacement is not displayed.

Reproducible sample command from bundle root, with fresh output path and local display/sockets access:

```bash
source TDOC_v20260911_2052/configs/environment_fixed.sh
.venv/bin/python -B TDOC_v20260911_2052/scripts/audit_r7_04_independent_validation.py \
  --config TDOC_v20260911_2052/configs/tdoc.yaml \
  --output-dir /tmp/R704_new_evidence --repeats 2
```

The modules are placed in the wheel of the 4 and 6 layers; build and test installation is performed on private copy in `/tmp` without an active data environment. The code, model, and binary ArduPilot/JSBSim and FMU have not been changed. SETD/KStore, handoff, forcing, and registry The preservation and inventory mission are compared before and after the test.
