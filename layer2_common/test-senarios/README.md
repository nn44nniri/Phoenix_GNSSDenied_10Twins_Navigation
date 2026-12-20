# Independent all-formula scenarios

This directory contains two independent FMI scenario runners:

- `mesa_nav_all_formulas_scenario.py`
- `wingmpet_all_formulas_scenario.py`

Edit the `SCENARIO` dictionary at the top of the corresponding file. Each runner discovers all formula operations from the FMU catalog, creates a complete per-operation input dictionary, executes the FMU only through FMI, and builds a result dictionary with `inputs`, `outputs`, and the TDDT Layer-2 packet.

Run from the package root:

```bash
PYTHONPATH=python python3 test-senarios/mesa_nav_all_formulas_scenario.py
PYTHONPATH=python python3 test-senarios/wingmpet_all_formulas_scenario.py
```

Generated dictionary snapshots:

- `MESA_NAV_all_formulas_scenario_output.json`
- `WingMPET_all_formulas_scenario_output.json`

The scripts do not introduce fast/slow loops and do not couple the two twins.


Updated. In the new `test-senarios` folder, two completely independent scripts have been added; each handles only its own FMU and does not create any coupling or spiking/slow loops.

### New scripts

For the `MESA_NAV.fmu`:

```text
test-senarios/mesa_nav_all_formulas_scenario.py
```

For the `WingMPET.fmu`:

```text
test-senarios/wingmpet_all_formulas_scenario.py
```

At the beginning of each script there is an editable dictionary called:

```python
SCENARIO = {
    "name": "...",
    "context_id": "...",
    "stage_id": "...",
    "communication_step": ...,
    "common_inputs": {...},
    "operation_inputs": {...},
}
```

For the future, you can change the public input or the specific input of an `operation_code` directly in this dictionary.

```python
"operation_inputs": {
    5: {
        "altitude": 1500.0,
        "airspeed": 15.0,
    },
    6: {
        "wind_x": 6.0,
        "wind_y": -2.0,
        "wind_h": 0.5,
    },
}
```

Each script reads the FMU formulaic catalog at runtime and executes **all available**. For each operation the following structure is generated:

```python
{
    "inputs": {...},
    "outputs": {...},
    "packet": {
        "state": {...},
        "uncertainty": {...},
        "quality": {...},
        "validity": {...},
        "reliability": {...},
        "context": {...},
        "timestamp": ...,
        "provenance": {...},
    },
    "all_outputs_finite": True,
}
```

So in addition to the raw output of the formulas, the full Layer 2 packet of the Dynamic N-Twin network is visible.

### The result of the test

`MESA_NAV.fmu`:

```text
operations       = 22
formula outputs  = 133
all executed     = True
all finite       = True
```

`WingMPET.fmu`:

```text
operations       = 26
formula outputs  = 266
all executed     = True
all finite       = True
```

In total:

[
22+26=48
]

Operation and

[
133+266=399
]

Formulated outputs were implemented and received via FMI.

In addition to printing the full dictionary, each script saves its snapshot into JSON:

```text
test-senarios/MESA_NAV_all_formulas_scenario_output.json
test-senarios/WingMPET_all_formulas_scenario_output.json
```

Direct implementation:

```bash
PYTHONPATH=python \
python3 test-senarios/mesa_nav_all_formulas_scenario.py
```

And:

```bash
PYTHONPATH=python \
python3 test-senarios/wingmpet_all_formulas_scenario.py
```

----
These two current scripts in `test-senarios` are more of a “view window and test all formulas of each twin”, rather than a complete time prediction of the future on their own.

The `mesa_nav_all_formulas_scenario.py` script discovers and executes all 22 operations of MESA-NAV from the FMU catalog; the `wingmpet_all_formulas_scenario.py` script also executes all 26 WingMPET operations in the same way. For each operation, the inputs, outputs and packet are recorded the full Layer 2 including `state`, `uncertainty`, `quality`, `validity`, `reliability`, `context`, `timestamp`, `provenance`.  

## What exactly do these two twins give us?

### `MESA_NAV.fmu`

The main task of this Twin is to answer:

> Where is the drone now likely, how is it moving, what are the wind and sensor bias, and how much do we trust this estimate?

Its future entries can include things like:

```text
IMU
barometer
pitot
magnetometer
airspeed
wind prior
pressure
terrain/map context
previous navigation state
dt
```

They will be.

Its output should consist mainly of these categories:

* Estimated position;
* the estimated speed;
* the state of orientation or its errors;
* Estimated wind;
* sensor bias;
* the remaining ones;
* NIS and consistency of measurement;
* covariance/uncertainty;
* the state of viewability;
* Validity of peripheral anchors;
* reliability and validity of estimates.

For example, the current MESA-NAV scenario gives common inputs such as `air_density=1.10`, `airspeed=13`, `90000 Pa` pressure, and prior wind NED to the proper operation. 

So MESA-NAV is essentially a *estimator*, not a future path simulator.

---

### `WingMPET.fmu`

The task of this Twin is different. It must answer:

> “If the drone continues from this situation at this speed, wind, altitude, mass, limits and commands, what will be its movement, trajectory, time, energy and safety?”

Current sample entries include:

```text
altitude
terrain_height
air_density
pressure
temperature
humidity
airspeed
wind_x
wind_y
wind_h
dt
```

It is. 

In actual execution, there are other things that are supplied from Phoenix configurations and specific operations, such as:

* crime;
* the area and mouth of the wing;
* aerodynamic coefficients;
* the Bank and the Bank;
* RPM;
* profile of grasshopper;
* the engine;
* battery;
* SoC;
* Ground distance and obstacles.

WingMPET output includes things like:

* the next position and speed;
* the speed of the earth;
* lift and drag;
* dynamic pressure;
* stall margin;
* turn radius;
* thrust;
* propeller power;
* motor current;
* battery current/voltage;
* SoC;
* cumulative energy;
* the time of flight;
* the length of the path;
* clearance;
* feasibility;
* objective/cost

It is.

That is, WingMPET is the Twin that is better suited for future **what-if simulation**.

---

# So how is the future estimated?

Here's the main point: the current implementation of all formulas says only:

```text
For this entry series
→ What output does each formula give?
```

But the future requires a time chain.

For example, suppose we now have:

[
t_0=0
]

And the current state of the drone:

[
X(t_0)
]

It will be.

WingMPET calculates a future step:

[
X(t_1)
======

F_{\rm Wing}
\left(
X(t_0),
U(t_0),
E(t_0),
\Delta t
\right)
]

In which case:

* (X): The state of the drone;
* (U): the input/command;
* (e) environment such as wind and atmosphere;
* (\Delta t): The time step.

The output of the previous step should then be the input of the next step:

[
X(t_2)
======

F_{\rm Wing}
\left(
X(t_1),
U(t_1),
E(t_1),
\Delta t
\right).
]

And in the same way:

[
X(t_{k+1})
==========

F_{\rm Wing}
\left(
X(t_k),
U(t_k),
E(t_k),
\Delta t
\right).
]

This is the time rollout.

## A simple example

Let’s say we want 60 next second with:

```text
dt = 1 s
```

Let's make a simulation.

At the moment of zero:

```python
state = {
    "x": 0.0,
    "y": 0.0,
    "h": 1000.0,
    "va_x": 13.0,
    "va_y": 0.0,
    "va_h": 0.0,
}
```

Wind:

```python
wind = {
    "wind_x": 3.0,
    "wind_y": 1.0,
    "wind_h": 0.0,
}
```

WingMPET gives for the first step:

```text
state(t=1)
energy(t=1)
SoC(t=1)
clearance(t=1)
...
```

This output becomes the next step input:

```text
state(t=1)
      ↓
WingMPET
      ↓
state(t=2)
      ↓
WingMPET
      ↓
state(t=3)
...
```

Up to:

[
t=60s.
]

The result is no longer a single output; it is a complete trajectory:

[
{
X(t_0),X(t_1),...,X(t_{60})
}.
]

---

# How does MESA-NAV estimate the future?

MESA-NAV works a little differently.

This Twin usually makes a **short-term state prediction**:

[
\hat X^{-}_{k+1}
================

f
\left(
\hat X^{+}_k,
IMU_k,
\Delta t
\right)
]

That is, based on:

* the current state;
* IMU;
* airspeed;
* the wind model;
* the mechanical model;

Tell me where the situation will be next.

Then when the new measurement arrives:

[
z_{k+1},
]

The prediction is corrected:

[
\hat X^{+}_{k+1}
================

\hat X^{-}_{k+1}
+
K r.
]

So MESA-NAV has two future concepts:

```text
Prediction
    ↓
predicted navigation state

Measurement arrives
    ↓
Correction
    ↓
estimated actual state
```

As a result:

* **MESA-NAV predicts the future to maintain navigation estimates.**
* **WingMPET simulates the future to investigate physical behavior and trajectory.**

---

# The logical connection between the two Twins

In actual execution, the two should remain independent, but their data should be linked to each other in Layer 3:

```text
Sensors / physical UAV
        ↓
MESA-NAV
        ↓
estimated current state
        ↓
Layer 3
        ↓
WingMPET
        ↓
future simulation
```

For example, MESA-NAV says:

```python
{
    "x": 1532.1,
    "y": 847.8,
    "h": 1025.3,
    "vn": 11.8,
    "ve": 4.1,
    "vd": -0.2,
    "wind_n": 3.2,
    "wind_e": 0.8,
    "position_uncertainty_m": 8.3
}
```

This can be the starting point of WingMPET.

WingMPET then says:

```python
{
    "after_30_s": {
        "x": ...,
        "y": ...,
        "h": ...,
        "energy_J": ...,
        "SoC": ...,
        "terrain_clearance_m": ...,
        "feasible": ...
    }
}
```

So the conceptual relationship is:

[
\boxed{
\text{MESA-NAV}
===============

\text{Where am I?}
}
]

And:

[
\boxed{
\text{WingMPET}
===============

\text{What happens if I continue this way?}
}
]

---

# Role of two current scripts

Current scripts do not yet create this time chain.

They deliberately run all operations once:

```text
Operation 1
Operation 2
Operation 3
...
Operation 22 / 26
```

And for each one:

```python
{
    "inputs": {...},
    "outputs": {...},
    "packet": {...}
}
```

This behavior is explicit in the code: FMU operations are discovered, and for each operation an independent `evaluate_packet()` is executed. 

So these two scripts are very suitable for these:

* Knowledge of the API;
* See all Twin entries;
* See all the exits;
* Test each formula;
* Build a tentative scene;
* Check for uncertainty/quality/validity/reliability;
* Check how changing an input will affect a formula.

But they are not yet built for this purpose:

> "From the current state, 240 simulate the next second of the flight step by step."

---

## A very important difference.

In the current outputs you see:

```text
quality = 1.0
reliability = 0.9
```

This does not mean “90% probability of future being correct”.

For example, the current packet explicitly defines reliability by type:

```text
verification_prior_no_field_evidence
```

It registers. 

That means this reliability currently comes from artificial verification and perturbation, not from actual flight data. The same limitation is explicitly mentioned in the design of Layer 2. 

---

# The right architecture to ‘see the future’

In the next step, two Twins, without changing FMUs, three types of runners should be built in Python:

```text
1. MESA_NAV State Estimation Runner
       ↓
current best state

2. WingMPET Forward Simulation Runner
       ↓
t+1 ... t+N

3. Scenario/What-if Runner
       ↓
Scenario A
Scenario B
Scenario C
```

For a sample:

```text
Current state
      ↓
 ┌────┼────────────┐
 ↓    ↓            ↓
No wind       Tailwind       Crosswind
 ↓               ↓              ↓
WingMPET      WingMPET       WingMPET
 ↓               ↓              ↓
future A       future B       future C
```

And then we compare:

```text
arrival time
energy
path length
minimum clearance
SoC
stall margin
risk
validity
uncertainty
```

This is exactly where WingMPET goes from “calculating formulas” to a “digital-twin forward simulator.”

### Summing up

| Twin                 | The main question                                        | The main entrance                                | Main output                    |
| -------------------- | ------------------------------------------------ | ----------------------------------------- | ----------------------------- |
| MESA-NAV             | Where and where am I really now?            | Sensor + Prior + Map                     | state estimate + uncertainty  |
| MESA-NAV propagation | One step later, where am I likely to be?                    | state + IMU + dt                          | predicted state               |
| WingMPET             | What if this situation continues?              | state + environment + aircraft + controls | future physical state         |
| WingMPET rollout     | What happens in the (N) future step?              | Output Each Step → Input Next Step              | trajectory/time/energy/safety |
| Two current scripts      | Are all formulas accessible and visible? | `SCENARIO`                                | Dictionary of all operations   |

The next logical step is to put these independent FMUs from Python in a time chain, without tampering with `MESA_NAV` estimating the current state, and `WingMPET` simulating the next few seconds or minutes in a few different scenarios.
