## Layer-6 Unified Formalism and Strategy in TDDT Architecture

### 1. Strategic Definition of Layer-6

By merging the two previous analyses and the actual `Layer5_output_v1.md` and `Layer7_input_v1.md` conventions, the proper definition of Layer-6 is:

\[
\boxed{
\text{Layer 6 = Stateful Temporal Digital-Pilot Translation \& Execution Gateway}
}
\]

Layer-6 is the operating boundary of two heterogeneous worlds:

\[
\text{TDDT World}
\;\Longleftrightarrow\;
\boxed{L6}
\;\Longleftrightarrow\;
\text{ArduPilot / Physical World}
\]

The two worlds are different in four ways:

| TDDT | ArduPilot |
|---|---|
| Semantic Decision and Trans-Domain | Pilot and flight control |
| Cycle rate about 1 Hz or slower | Control loops of tens to hundreds of Hz |
| Knowledge of Twins and Optimization | mode, pilot input and actor execution |
| state/uncertainty/energy/terrain/wind | roll/pitch/yaw/throttle/mode/telemetry |

So the fundamental task of Layer-6 is a two-way semantic + temporal + execution:

\[
D_{L5}
\xrightarrow{\mathcal T_6}
P_{\mathrm{pilot}}
\xrightarrow{\mathcal M_6}
MAVLink
\]

And in the direction of the return:

\[
MAVLink\ Telemetry
\xrightarrow{\mathcal R_6}
S_{\mathrm{current}}
\xrightarrow{\mathcal E_6}
ExecutionEvidence
\rightarrow L7
\]

This definition is the core of the entire Layer-6.

---

# 2. Layer-6 official input from Layer-5

The current output of Layer-5 is a final decision after integrity, admissibility, qLPV, PSF, RTA, governance, and `FINAL=true` and only commits **first receding-horizon** move. Layer5_output_v1

The main vector is:

\[
u_k^{L5}
=
\begin{bmatrix}
a_k & e_k & t_k & r_k
\end{bmatrix}^{T}
\]

With:

\[
a,e,r\in[-1,1], \qquad t\in[0,1]
\]

Which is in order:

```text
aileron_domain
elevator_domain
throttle_domain
rudder_domain
```

These values are **pilot-domain logical commands**, not PWM or direct motor/elevon value. Layer5_output_v1

The official decision package is also:

\[
D_k^{exec}
=
\{
u_k,\,
A_{target},\,
C_{exec},\,
S_{safe},\,
\tau_{apply},\,
\tau_{deadline},\,
\rho,\,
\pi,\,
\nu
\}
\]

Layer5_output_v1

So Layer-6 doesn’t just get a four-digit vector; it also gets an executable *transaction with time, limitation, confidence, proof, and safety evidence*.

---

# 3. Why is this decision still not directly command ArduPilot?

Although `u_cmd` is in pilot-domain, its meaning still belongs to the TDDT space.

Layer-5 makes this decision from a chain like:

```text
Layer-2 twins
      ↓
Layer-3 fused trans-domain state
      ↓
Layer-4 prediction/optimization
      ↓
Layer-5 decision
```

He has earned.

For example, the amount of:

\[
e=-0.25
\]

Possible result of the combination:

- the aerodynamic model;
- the wind;
- Energy;
- DEM;
- state estimator;
- trajectory;
- flight phase;
- constraints;
- prediction;

It will be.

Flight controller doesn’t get any of this reasoning.

Layer-6 should convert this **Abstract Decision** to a **Pilot Execution State** that ArduPilot can execute just like a pilot command:

\[
\boxed{
P_k =
\{
mode_k,\,
roll_k,\,
pitch_k,\,
yaw_k,\,
throttle_k,\,
discrete_k
\}
}
\]

We define this conversion:

\[
P_k =
\mathcal T_6
\left(
D_k^{exec},
S_6(t_k),
Q_k,
\Theta_{AP}
\right)
\]

In which case:

- \(D_k^{exec}\): The decision of Layer-5;
- \(S_6(t_k)\): the current state observed;
- \(Q_k\): flight phase/mode context;
- \(\Theta_{AP}\): ArduPilot/Phoenix executive contract.

So \(\mathcal T_6\) **semantic interpreter of decision to pilot behavior**.

---

# 4. F310 as pilot command reference language

The `phoenix_f310_controller_v6` package is a very convenient practical reference for defining this language.

In it:

- A → QHOVER
- B → FBWA
- X → QSTABILIZE
- Y → QLOITER
- START → ARM
- BACK → DISARM
- Left Stick X → Roll
- Left Stick Y → Pitch
- Right Stick X → Yaw
- RT/LT and RB/LB → Throttle

Key_Drivers_Effective_Leadershi...

The mission guide also uses the same primitives, from VTOL preparation and takeoff to transition, cruise, approach and landing.

In TDDT this structure is generalized as:

```text
                  Pilot Command Contract
                         ▲
                         │
          ┌──────────────┴──────────────┐
          │                             │
      Human Pilot                   TDDT L5
          │                             │
       F310 axes                  D_exec / u_cmd
          │                             │
          └──────────────┬──────────────┘
                         ▼
                       Layer 6
                         │
                   MAVLink execution
                         ▼
                     ArduPilot
```

So F310 is a **reference implementation for Pilot Command Vocabulary**.

Layer-6 uses the same semantics, but gives the TDDT decision directly to this projection pilot space.

---

# 5. Layer-6 internal structure

The Layer-6 strategy structure is best to include seven blocks:

```text
                ┌───────────────────────────┐
L5 ────────────►│ 1. Decision Intake       │
                └────────────┬──────────────┘
                             ▼
                ┌───────────────────────────┐
                │ 2. Semantic Translator   │
                │    TDDT → Pilot          │
                └────────────┬──────────────┘
                             ▼
                ┌───────────────────────────┐
                │ 3. Execution Validator   │
                │ time/safety/state/version│
                └────────────┬──────────────┘
                             ▼
                ┌───────────────────────────┐
                │ 4. Pilot Command State   │
                │ active latched command   │
                └────────────┬──────────────┘
                             ▼
                ┌───────────────────────────┐
                │ 5. Rate Adapter          │
                │ TDDT rate → AP rate      │
                └────────────┬──────────────┘
                             ▼
                ┌───────────────────────────┐
                │ 6. MAVLink Executor      │
                └────────────┬──────────────┘
                             ▼
                         ArduPilot

ArduPilot ─► Telemetry Ingestor
                │
                ▼
         Temporal State Buffer
                │
                ▼
        Current-State Reconstructor
                │
                ▼
       ExecutionEvidence Builder
                │
                ▼
               L7
```

The two tracks are active at the same time.

---

# 6. Forward path: from TDDT decision to pilot action

## 6.1 Semantic Translation

First of all:

\[
u_k^{L5}=[a,e,t,r]
\]

It becomes the pilot command:

\[
p_k=
\Phi_{Q_k}
(u_k^{L5})
\]

\(\Phi_{Q_k}\) is flight mode/phase.

This is important, because a pilot input doesn’t necessarily have the same effect in different modes.

For example, in QHOVER, the throttle has a climb/descent nature, while in FBWA its behavior is interpreted in a fixed-wing structure. The Phoenix guide also uses QHOVER for VTOL/hover and FBWA for transition and cruise. GUIDE_USING_v1

Translation should be *mode-aware*.

---

## 6.2 Mode and discrete commands

Pilot steering is not just continuous vector.

Proper definition:

\[
P_k=
(p_k,m_k,d_k)
\]

Which:

\[
p_k=(roll,pitch,yaw,throttle)
\]

And:

\[
m_k\in
\{
QHOVER,
QSTABILIZE,
FBWA,
QLOITER,\ldots
\}
\]

And:

\[
d_k\in
\{
ARM,
DISARM,
THROTTLE\_ZERO,
NEUTRAL\_ATTITUDE,\ldots
\}
\]

It is.

Thus the flight phase decision selected in TDDT in Layer-6 becomes *executive piloting mode/action*.

For this purpose, it is suggested that the current `D_exec` contract also has an explicit semantic execution intent:

```text
execution_intent
{
    flight_phase
    requested_pilot_mode
    transition_semantics
}
```

The choice of mode is a deterministic result of the Layer-5 decision.

---

# 7. TDDT and ArduPilot rate separation

This is the most important time task of Layer-6.

The TDDT Cycle:

\[
T_{TDDT}\ge1s
\]

It is, it is almost:

\[
f_{TDDT}\le1Hz
\]

In contrast, the execution of the manual pilot command must be performed at the appropriate execution rate of ArduPilot; the current F310 package uses a continuous cycle of about 30 Hz.

So:

\[
\boxed{
f_{decision}\neq f_{execution}
}
\]

Layer-6 uses **command latching/zero-order hold**:

\[
P(t)=P_k,
\qquad
t_k\le t<t_{k+1}
\]

Conditional to:

\[
t<\tau_{deadline,k}
\]

and valid `C_exec` and execution health.

That is, Layer-5 once makes a decision:

```text
D42:
roll     = +0.10
pitch    = -0.20
throttle = 0.55
yaw      = 0.00
```

And Layer-6 sends it in the necessary executable cadence:

```text
12.000  MANUAL_CONTROL(...)
12.033  MANUAL_CONTROL(...)
12.066  MANUAL_CONTROL(...)
...
```

Until the next decision or end of credit.

Layer-6 is a temporal impedance match between two worlds.

---

# 8. Validation of transaction before execution

Each decision before activation must be reconciled to the current state:

\[
V_k=
\mathcal V_6
(D_k,S_6(t))
\]

And at least include:

\[
V_k=
V_{time}
\land
V_{version}
\land
V_{constraints}
\land
V_{safety}
\land
V_{state}
\]

It will be.

It means:

```text
tau_apply <= now <= tau_deadline
contract version valid
C_exec satisfied
S_safe valid
state/flight mode compatible
```

This arises precisely from the Layer-5 convention, since it itself explicitly states that Layer-6 should recheck execution constraints. Layer5_output_v1

---

# 9. Route Reverse: ArduPilot → TDDT

Layer-6 plays a **state reconstruction gateway** in the back direction.

ArduPilot flows asynchronously from:

- attitude;
- body rates;
- airspeed;
- altitude;
- climb rate;
- battery/energy;
- actuator output;
- mode;
- estimator health;
- sensor status;

It produces.

The existing Layer-7 structure also organizes the Physical State in groups such as attitude, speed, position, battery, actuators, and motion.

Layer-6 does not import this data directly into the TDDT as history.

---

# 10. Time buffer and current state

Between the two TDDT decisions, hundreds of messages may be received:

\[
B_k=
\{y(\tau)\mid t_{k-1}<\tau\le t_k\}
\]

This set remains within Layer-6.

Layer-6 makes it a current state:

\[
S_k^{current}
=
\mathcal R_6
(
S_{k-1},
B_k,
P_{k-1}
)
\]

So:

\[
\boxed{
B_k\neq Input_{L7}
}
\]

Rather:

\[
\boxed{
\mathcal R_6(B_k)=S_k^{current}
}
\]

It goes to TDDT.

This way, if the TDDT cycle of 1, 2 or 5 takes seconds, the semantics of the interface will not change; only the buffer will be longer.

This method both prevents loss of data between two decisions and maintains your principle that the TDDT decision is based on **current state**, not an array of past states.

---

# 11. Current State Must Be 'Enough'

Current State isn’t just MAVLink’s latest packet.

It is better:

\[
S_k=
\{
x_k,
\dot{x}_k,
q_k,
\Sigma_k,
h_k,
p_k^{active}
\}
\]

That is to say:

- the current state;
- current rates/divatives;
- quality/freshness;
- uncertainty;
- execution health;
- Active pilot command.

For a sample:

```text
CurrentFlightState
{
    timestamp
    state_id

    attitude
    body_rates

    airspeed
    altitude
    vertical_speed
    heading

    wind/disturbance
    energy

    mode
    flight_phase

    estimator_health
    sensor_health

    state_quality
    uncertainty

    active_pilot_command
    active_decision_id
    command_age
}
```

This structure is not historical summary; it is a current **state description** reconstructed from all necessary observations up to the \(t_k\) moment.

---

# 12. Official Layer-6 output to Layer-7

The existing Layer-7 contract defines the execution section as:

\[
ExecutionEvidence=
\{
y_{real},
u_{cmd},
u_{applied},
x_{obs},
d_{real},
actuator\_status,
time,\ldots
\}
\]

Layer7_input_v1

Their meaning:

- \(x_{obs}\): the current state is restored;
- \(y_{real}\): Real outputs required for comparison;
- \(u_{cmd}\): Layer-5 request decision;
- \(u_{applied}\): What really applies to the run path;
- \(d_{real}\): the current disturbance;
- `actuator_status`: execution health.

Layer-7 uses this information to separate model/state/execution error. Layer7_input_v1

As a result:

\[
L6\rightarrow L7
\]

It can be as follows:

```text
Layer6Feedback_k
{
    observed_state
    observed_output

    requested_pilot_command
    applied_pilot_command

    physical_execution_status
    disturbance_state

    timing
    quality
    provenance
}
```

---

# 13. An important correction in `u_cmd/u_applied` formalism

For the correct calculation:

\[
e_u=u_{applied}-u_{cmd}
\]

The two sides must be in **a domain and unit**.

In the current contract, `u_cmd` is pilot-domain, while some examples of `u_applied` are written at the motor/elevon level. Layer7_input_v1

Layer-6 must therefore retain both representations:

\[
u^{pilot}_{cmd}
\]

And:

\[
u^{pilot}_{applied}
\]

For execution residual:

\[
e_u=
u^{pilot}_{applied}
-
u^{pilot}_{cmd}
\]

And separate:

\[
a^{physical}_{observed}
\]

for the motor/elevon status.

So the more accurate structure is:

```text
ExecutionEvidence
├── u_cmd_pilot
├── u_applied_pilot
├── actuator_observed
├── actuator_status
└── output_semantics
```

This normalization by Layer-6 causes Layer-7 to produce meaningful and dimensionally-consistent residuals.

---

# 14. Full Closed Loop

The formalism of the whole cycle is summarized as follows:

\[
S_k
\xrightarrow{L7}
L2/L3
\xrightarrow{}
L4
\xrightarrow{}
L5
\xrightarrow{}
D_k^{exec}
\]

Then:

\[
D_k^{exec}
\xrightarrow{\mathcal T_6}
P_k
\xrightarrow{\mathcal H_6}
P_k(t)
\xrightarrow{\mathcal M_6}
MAVLink
\xrightarrow{}
ArduPilot
\]

And from the physical world:

\[
Telemetry(t)
\xrightarrow{\mathcal B_6}
B_k
\xrightarrow{\mathcal R_6}
S_{k+1}
\xrightarrow{\mathcal E_6}
ExecutionEvidence_{k+1}
\xrightarrow{}
L7
\]

As a result of the actual ring:

```text
L2 → L3 → L4 → L5
                 │
                 ▼
         semantic decision
                 │
                 ▼
         ┌───────────────┐
         │      L6       │
         │ TDDT → Pilot  │
         │ rate adapter  │
         │ MAVLink exec  │
         └───────┬───────┘
                 ▼
             ArduPilot
                 │
          fast controllers
                 │
               UAV
                 │
            telemetry
                 ▼
         ┌───────────────┐
         │      L6       │
         │ buffer        │
         │ reconstruct   │
         │ evidence      │
         └───────┬───────┘
                 ▼
                L7
             ┌───┴───┐
             ▼       ▼
             L2      L3
```

---

## Final Definition of Layer-6

Layer-6 can be formalized as follows:

\[
\boxed{
L6=
\mathcal T_6
+
\mathcal V_6
+
\mathcal H_6
+
\mathcal M_6
+
\mathcal B_6
+
\mathcal R_6
+
\mathcal E_6
}
\]

Which:

\[
\begin{aligned}
\mathcal T_6 &: \text{TDDT decision}\rightarrow\text{Pilot command}\\
\mathcal V_6 &: \text{execution validation}\\
\mathcal H_6 &: \text{command latching/rate adaptation}\\
\mathcal M_6 &: \text{Pilot command}\rightarrow\text{MAVLink}\\
\mathcal B_6 &: \text{continuous telemetry buffering}\\
\mathcal R_6 &: \text{telemetry}\rightarrow\text{current state}\\
\mathcal E_6 &: \text{current execution}\rightarrow\text{Layer7 evidence}
\end{aligned}
\]

So the best conceptual definition is:

> Layer-6 is TDDT's "digital pilot execution port"; a stateful and time-aware layer that transforms the trans-domain knowledge and decision generated from Layer-2 to Layer-5 into an ArduPilot-executable pilot command, applies and tracks that command in the appropriate flight controller cadence, and simultaneously recreates the fast and heterogeneous flow of the actual state into a current state and execution evidence canonical for Layer-7.**

In this definition, the relationship of the two worlds is symmetric:

\[
\boxed{
\text{TDDT semantics}
\xrightarrow{L6}
\text{Pilot/ArduPilot semantics}
}
\]

And:

\[
\boxed{
\text{ArduPilot physical evidence}
\xrightarrow{L6}
\text{TDDT state/evidence semantics}
}
\]

This is the same point that converts Layer-6 from a simple "MAVLink library" to a **semantic-temporal execution bridge** in the closed loop TDDT.
