# README_v1 — twins_layer2 formalism-1141 cleanup

This package only keeps implementations associated with the two formalisms `v20260820_1141` and `phoenix_drone_v3.yaml` configuration as API enabled; deleted historical slots are reserved to prevent internal ABI displacement but are not published in active formula catalog/FMI aliases.

## Method of use — each step one line

1. `tar -xzf twins_layer2_v20260820_1232.tar.gz && cd twins_layer2_v20260820_1232` — Open the package and enter the project folder.
2. `./scripts/build_all.sh` — Compile two native C++ libraries with CMake and package `MESA_NAV.fmu` and `WingMPET.fmu`.
3. `python3 tests/test_fmus.py` — Check the health of the FMI 2.0 and the basic implementation of both FMUs.
4. `python3 tests/test_vtol_phoenix_v3.py` — Check out the six-step Phoenix VTOL scenario and the new restrictions.
5. `python3 test-senarios/mesa_nav_all_formulas_scenario.py` — Run all active MESA-NAV operations through FMI.
6. `python3 test-senarios/wingmpet_all_formulas_scenario.py` — Run all active WingMPET operations through FMI.
7. `python3 python/run_fast_slow_external.py` — Run the outer orchestration instance; the scheduler is not located inside the FMU.
8. `python3 python/build_tddt_layer2_tep.py` — If necessary, rebuild the simulated TEP offline and do not consider it field evidence.

## MESA-NAV operation — each operation is a line

- `MESA op01` — The formalism version reports the number of active operations and maximum ABI code.
- `MESA op03` — Checks the validity of the timestamp and the late/future window.
- `MESA op04` — Releases the 29D error-state/covariance diagnostic vector.
- `MESA op05` — IMU releases mechanization one step into the NED.
- `MESA op06` — Propagates covariance diameter with input process-noise.
- `MESA op07` — Calculates the resulting airspeed from pitot, residual and NIS.
- `MESA op09` — Evaluates the compatibility of the magnetic field with the map and NIS of the magnetic anchor.
- `MESA op10` — Residual and calculates log-pressure anchor validity.
- `MESA op11` — Updating does the resistant scalar terrain-flow/wind-map anchor.
- `MESA op12` — update does magnetic anchor resistant scalar.
- `MESA op13` — update does pressure anchor resistant scalar.
- `MESA op14` — calculates NIS and the student-t/Huber resistant weight.
- `MESA op15` — Computes two-dimensional observability certificate from the information matrix.
- `MESA op16` — Runs a bound RLS step for the active parameter.
- `MESA op17` — Gain calculates the first-order background filter.
- `MESA op18` — Calculates the accepted revision and pseudo-displacement score.
- `MESA op19` — Selects the best mechanical stimulation by maximizing the smallest eigenvalue.
- `MESA op21` — Releases the 29-dimensional covariance diameter of the estimator.
- `MESA op22` — Runs full runtime MESA-NAV step on canonical inputs.
- `MESA op23` — Physical measurement Updates ULTRASONIC_WIND with age/NIS gate.
- `MESA op24` — Evaluates the hover/transition/wing-borne constraint with the soft gate λ_W.
- `MESA op25` — interference base makes four real Phoenix actuators.
- `MESA op26` — combines U/Q/V/R and novelty with a fixed cost of prior TEP.
- `MESA op27` — Reports Phoenix/Layer-2/edge formalism completion flags.

**MESA reserved codes:** `02, 08, 20` — These slots remain for internal ABI stability but have no active/alias formula operating in version 1141.

## WingMPET operation — each operation is a line

- `WingMPET op01` — The formalism version reports the number of active operations and maximum ABI code.
- `WingMPET op02` — Performs MSL/terrain to AGL conversion.
- `WingMPET op04` — Calculates the airspeed size and the aerial path/heading angles for the valid regime.
- `WingMPET op05` — Calculates temperature, pressure, density, virtual temperature and dynamic atmospheric pressure.
- `WingMPET op06` — Wind, Jacobian and material derivative calculates wind.
- `WingMPET op07` — wind triangle and kinematics make the path/goal a propagate step.
- `WingMPET op09` — Calculates wing-borne aerodynamics including q∞, CL/CD, lift/drag and stall indicator.
- `WingMPET op13` — evaluates terrain/obstacle clarity with inflation uncertainty.
- `WingMPET op14` — Calculates the length, time and electrical energy of the segment and the cumulative sums without fuel.
- `WingMPET op15` — Calculates distance/advance/goal angle and goal-reached.
- `WingMPET op16` — Calculates the normalized target function of length/time/energy/safety.
- `WingMPET op17` — The second stage of the ε-constraint evaluates the length–time–energy.
- `WingMPET op20` — Calculates the minimum margin segment and trigger reprogramming.
- `WingMPET op27` — Runs a nonlinear 6-DOF Phoenix reference step in NED/FRD.
- `WingMPET op28` — Calculates the exact first order response of the two engines and the thrust/reaction torque.
- `WingMPET op29` — Computes the force/restor of propwash two elevon from the Phoenix model.
- `WingMPET op30` — Envelope mode-aware hover/transition/wing-borne and bounds check the actuator/rate.
- `WingMPET op31` — Calculates hover/wing-borne power, energy and SoC with optional V×I telemetry.
- `WingMPET op32` — Propagates the longitudinal transition to reference generation on edge.
- `WingMPET op33` — Combines U/Q/V/R and novelty with prior TEP and runtime checks.
- `WingMPET op34` — Reports 6-DOF/Layer-2/edge formalism 1141 completion flags.

**WingMPET reserved codes:** `03, 08, 10, 11, 12, 18, 19, 21–26` — These slots are reserved for internal ABI register only and have been removed from active formula catalog/API.

## Limit and Contract

- FMUs are `FMI 2.0 Co-Simulation` and binary native C++, and Python is not required for binary runtime.
- `phoenix_drone_v3.yaml` is the only active aircraft configuration, and combustion engine, fuel state, airflow-relative pseudo-sensor and non-Phoenix actuators are not available in the active API.
- Wing-borne operations are only used in the valid regime with gate `λ_W`; reference is full-envelope, operation 27 WingMPET and operation 24 MESA.
- The existing/built TEP is `simulation_prior` and without field evidence should not be called operational/field reliability.
