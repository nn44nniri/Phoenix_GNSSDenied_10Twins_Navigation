In the current architecture, the physical twin output to Layer 6 is received to Layer 7 TDDT. 

### Original Layer 7 Input Pattern

The canonical structure is:

```text
Layer7Input
{
  transaction_id,
  version,

  ExecutionEvidence,   ← The Real Situation Layer 6
  PredictionEvidence,  ← The situation is predictive Layer 4
  NetworkSnapshot,     ← Network Status Layer 3
  DecisionTrace        ← Decision Layer 5
}
```

So the part you want, the physical twin output to Layer 6**, is inserted into Layer 7 under this pattern:

```text
ExecutionEvidence =
{
  y_real,
  u_cmd,
  u_applied,
  x_obs,
  d_real,
  actuator_status,
  timestamp,
  planned_timestamp,
  provenance,
  version,
  evidence_type,
  correlation_ids,
  output_semantics
}
```

The official definition of these fields in Layer 7 is: `y_real` is the actual output after execution, `x_obs` state observed, `u_cmd` requested command, `u_applied` truly applied command, `d_real` disturbance observed and `actuator_status` is the status of executable subsystems. HOW_USAGE(20260901-163021)

## Sensor/state structure found in Layer 6

In the current practical snapshot, the physical state is divided into several main groups:

```text
PhysicalState
├── attitude
│   ├── roll
│   ├── pitch
│   ├── yaw
│   ├── roll_rate
│   ├── pitch_rate
│   └── yaw_rate
│
├── speed
│   ├── airspeed
│   ├── groundspeed
│   ├── climb_rate
│   ├── heading
│   └── velocity_N / E / D
│
├── position
│   ├── latitude
│   ├── longitude
│   ├── altitude_MSL
│   └── relative_altitude
│
├── battery
│   ├── voltage
│   ├── current
│   ├── consumed_energy
│   └── remaining_percent
│
├── actuators
│   ├── left_elevon
│   ├── right_elevon
│   ├── left_motor
│   └── right_motor
│
└── motion
    ├── moving
    ├── actuator_output_active
    └── state
```

The actual bundle instance holds the same attitude, speed, position and actor state groups with `age_s` for freshness. TRAINING_WORKFLOW_SUMMARY(1) TRAINING_WORKFLOW_SUMMARY(1)

Importantly, the 7 Layer is not hard-coded to a specific type of sensor; these values must be canonical with unit/frame semantics before entering it in `y_real` and `x_obs`.

## Difference Between `y_real` and `x_obs`

To understand the pattern, this separation is important:

```text
y_real
= The outputs we want with prediction Let's make a comparison

x_obs
= state Viewed Current Mean

u_cmd
= The command that Layer 5 He asked for it

u_applied
= What Layer 6 He really did

d_real
= disturbance Real real/Estimated

actuator_status
= The situation execution/actuator
```

Then Layer 7 basically makes these comparisons:

```text
output residual:
e_y = y_real - y_hat

state residual:
e_x = x_obs - x_hat

execution residual:
e_u = u_applied - u_cmd
```

So Layer 7 requires all three categories at the same time to figure out if the error came from the model, state estimate, or execution.

---

# Simplified Example of Output Layer 6 → Layer 7

The following example is set based on the values in the actual snapshot bundle, but is simplified to represent the contract:

```json
{
  "ExecutionEvidence": {
    "y_real": {
      "airspeed_m_s": 1.206,
      "altitude_msl_m": 1961.28,
      "roll_rad": 0.0,
      "pitch_rad": 0.0,
      "yaw_rad": 0.7957
    },

    "x_obs": {
      "velocity_n_m_s": 0.0,
      "velocity_e_m_s": 0.0,
      "velocity_d_m_s": 0.0,

      "roll_rate_rad_s": 0.0000515,
      "pitch_rate_rad_s": 0.0000455,
      "yaw_rate_rad_s": 0.0000154,

      "relative_altitude_m": -0.339
    },

    "u_cmd": {
      "aileron": 0.10,
      "elevator": -0.05,
      "throttle": 0.55,
      "rudder": 0.00
    },

    "u_applied": {
      "left_elevon": 0.08,
      "right_elevon": -0.02,
      "left_motor": 0.54,
      "right_motor": 0.55
    },

    "d_real": {
      "wind_n_m_s": 1.2,
      "wind_e_m_s": -0.4
    },

    "actuator_status": {
      "left_elevon": "OK",
      "right_elevon": "OK",
      "left_motor": "OK",
      "right_motor": "OK"
    },

    "timestamp": 47.5,
    "version": "cycle-42",
    "evidence_type": "simulation",

    "output_semantics": {
      "airspeed_m_s": {
        "quantity": "airspeed",
        "unit": "m/s",
        "frame": "BODY"
      },
      "altitude_msl_m": {
        "quantity": "altitude",
        "unit": "m",
        "frame": "MSL"
      }
    }
  }
}
```

The values attitude, airspeed, N/E/D speed and altitude are examples of the same actual state structure in the bundle. TRAINING_WORKFLOW_SUMMARY(1)

## Important point about the operator feedback

In the current bundle situation, some actuator values such as the angle of the elevator or the speed of the motor are not necessarily direct measurements and can be *estimated*; this is the case in snapshot with flags such as:

```text
angle_measured = false
speed_measured = false
```

Explicit is maintained. TRAINING_WORKFLOW_SUMMARY(1)

Layer 7 should not be:

```text
estimated actuator state
```

Make it without metadata as:

```text
measured physical truth
```

Let him see it.

### Summary of the pattern you need

If the goal is to simplify MVP, the essential input of Layer 7 can be reduced to these five components:

```text
Layer6Feedback_k
{
  observed_state,       // x_obs
  observed_output,      // y_real
  requested_command,    // u_cmd
  applied_command,      // u_applied
  execution_health      // actuator_status + time
}
```

For Prototype, the heart of the relationship is Layer6 → Layer7:

```text
State Real real
+ Output Real real
+ Command Request a request
+ Command Acted
+ Health/Time
          ↓
       Layer 7
          ↓
Residuals / Error diagnosis
```

And to start with MVP, this pattern is much more appropriate than transferring all the internal details of the physical twin to Layer 7.
