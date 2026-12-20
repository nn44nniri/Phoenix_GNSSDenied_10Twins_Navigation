In the latest bundle update, Layer 5 Online output after selecting candidate, modifying qLPV, passing PSF/RTA/Governance, and establishing `FINAL=true`, just inserts the first receiving-horizon* control movement into a four-dimensional pilot-domain command into an official Layer5→Layer6 package.

### 1. What is the basic command of Layer 5?

The order of the four components of the command in the current version is as follows:

```text
u_cmd =
[
  aileron_domain,
  elevator_domain,
  throttle_domain,
  rudder_domain
]
```

It means:

```text
u_cmd[0] = aileron_domain   ∈ [-1,+1]
u_cmd[1] = elevator_domain  ∈ [-1,+1]
u_cmd[2] = throttle_domain  ∈ [ 0,+1]
u_cmd[3] = rudder_domain    ∈ [-1,+1]
```

This arrangement is recorded in the closed evidence also titled `logical_command_order`. diag_model_cert_cycle

Importantly, these four values are *logical command/pilot-domain*; so for example, `0.55` in the third component, the normalized throttle request, neither a direct value of a motor nor a PWM value.

---

## 2. When does Layer 5 allow sending this command?

The current chain is almost as follows:

```text
Layer4 candidate
      ↓
Integrity / Freshness
      ↓
Admissibility
      ↓
Phoenix logical binding
      ↓
qLPV correction
      ↓
Candidate selection
      ↓
PSF
      ↓
RTA
      ↓
Governance
      ↓
FINAL
```

Only if:

```text
FINAL = true
```

`ControlAction` is built and the Layer5 → Layer6 package is also produced in the Online Layer5 package; the Layer5 documentation introduces the same gateways, including integrity, admissibility, binding, solver, PSF, RTA, governance, and `FINAL`. HOW_USAGE(20260901-160916)

In practice, Layer5 is only:

```text
corrected_actions[0]
```

That is, **the first command commits the MPC** horizon, not the entire control trajectory.

---

# 3. Full Package Pattern Layer5 → Layer6

The canonical convention in the current version is:

```text
D_exec =
{
  u_cmd,
  A_target,
  C_exec,
  S_safe,
  tau_apply,
  tau_deadline,
  rho_decision,
  pi_decision,
  nu
}
```

How_USAGE(20260901-160916)

Meaning of the components:

| Field | Meaning |
|---|---|
| `u_cmd` | The 4D Pilot-Domain Command |
| `A_target` | Actuators on which this command will eventually affect |
| `C_exec` | Command execution condition that Layer6 must revalidate |
| `S_safe` | Evidence related to PSF/RTA/fallback |
| `tau_apply` | Valid time to start applying command |
| `tau_deadline` | Last valid time to execute command. |
| `rho_decision` | confidence of the Layer5 decision |
| `pi_decision` | decision proof; candidate, snapshot, policy and authorization |
| `nu` | Version of contract/layer5 |

This is the important distinction between **decision** and **execute**: Layer5 says "what command, with what limits and under what evidence is allowed", but Layer6 still has to check the execution independently. HOW_USAGE(20260901-160916)

---

# 4. What is `A_target`?

In Phoenix, the registered targets are:

```text
A_target =
[
  left_elevon,
  right_elevon,
  left_motor,
  right_motor
]
```

But this does not mean that the four components of `u_cmd` are the same as the four actuators.

In fact:

```text
u_cmd
= pilot-domain command

A_target
= physical devices affected by that command
```

and converting the logical command to the appropriate effect on the actuators remains in the domain of Layer6. The package evidence also keeps `logical_order` and `physical_order` separate at the same time. diag_model_cert_cycle

---

# 5. A real example of the 5 layer output pattern

The following example is taken from the same test pattern found in the last Layer5; **its numbers are test fixture and are not flight evidence**, but show the exact structure of the packet:

```json
{
  "decision": {
    "mode": "AUTO",
    "confidence": 0.968,
    "approval": {
      "governance": true,
      "final_gate": true
    }
  },

  "control_action": {
    "first_move": [
      0.10,
      -0.05,
      0.55,
      0.00
    ],
    "actuator_targets": [
      "left_elevon",
      "right_elevon",
      "left_motor",
      "right_motor"
    ]
  },

  "layer6_package": {
    "u_cmd": [
      0.10,
      -0.05,
      0.55,
      0.00
    ],

    "A_target": [
      "left_elevon",
      "right_elevon",
      "left_motor",
      "right_motor"
    ],

    "C_exec": {
      "pilot_domain": {
        "a": [-1.0, 1.0],
        "e": [-1.0, 1.0],
        "t": [0.0, 1.0],
        "r": [-1.0, 1.0]
      },
      "direct_pwm": false,
      "layer6_revalidation_required": true
    },

    "S_safe": {
      "psf": true,
      "rta": true,
      "fallback": "baseline_safe_controller"
    },

    "rho_decision": 0.968,
    "nu": "2026.9.11.1510",
    "Source": "Layer5"
  }
}
```

The official structure of the documentary also defines the same concept with `command/u_cmd`, `actuator_targets/A_target`, `execution_constraints/C_exec`, `safety_policy/S_safe`, timing, confidence, provenance, and version. HOW_USAGE(20260901-160916)

### Interpretation of the same command.

```text
[0.10, -0.05, 0.55, 0.00]
```

It means:

```text
aileron request   = +0.10
elevator request  = -0.05
throttle request  =  0.55
rudder request    =  0.00
```

The original Layer5 pattern that needs to be maintained to simplify MVP can be summarized as follows:

```text
Layer5 Decision
      ↓
FINAL = true
      ↓
u_cmd = [a, e, t, r]
      +
constraints
      +
safety evidence
      +
timing
      +
confidence/provenance
      ↓
Layer6
```

And the important thing about the architecture is that Layer5 holds **`direct_pwm=false`**; that is, its output is the "high-level control decision", not the raw actuator command. HOW_USAGE(20260901-160916)

To design `TDDT-Online-Core/MVP`, I think `D_exec` is the most important contract to keep from the current Layer5 and the rest of the decision-making complexity should be taken off the fast track if possible.
