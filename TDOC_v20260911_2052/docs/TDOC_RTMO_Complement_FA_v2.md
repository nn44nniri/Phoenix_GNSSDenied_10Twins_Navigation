# TDOC-RTMO Supplemental Formalism for Online Real-Time Mission, 11-Stage and GNSS-Denied

** Document Name:** `TDOC_RTMO_Complement_FA_v2.md`  
**Version:** v2  
**Status:** Complementary Formalism / Architecture-Compatible  
** Base Document:** `TDDT_Dynamic_NTwin_TDOC_details_FA_v4.md`  
**Executive basis of review:** `TDDT_integrated_fix_v20260912_1852`  
** The basis of the problem:** `problem_list_v20260912_1852.md`  

---

## 0. Purpose, scope and principle of complementarity

This document is a **Supplemental formalism** for `TDOC` and by name `RTMO = Real-Time Mission Orchestration`, Executive duties/A Time of Time/Necessary stage for the mission Online the Core itself TDOC Makes it official, Without the TDOC to one Layer New, Digital Twin Independent, flight controller, actuator controller Or alternatively Layer 3/4/5/6/7 to become.

The purpose of architecture is precisely to preserve the following two paths:

$$
\boxed{
Offline:
L2\rightarrow L3\rightarrow L4\rightarrow L5\rightarrow TDOC\rightarrow L2
}
\tag{RTMO-1}
$$

$$
\boxed{
Online:
L2\rightarrow L3\rightarrow L4\rightarrow L5\rightarrow L6/TDOC
\rightarrow PT\_LIB\rightarrow ArduPilot+JSBSim
\rightarrow L7\rightarrow TDOC\rightarrow NextCycle
}
\tag{RTMO-2}
$$

**Definition of components:** In relationships (RTMO-1) and (RTMO-2), `L2...L7` existing layers are TDDT, `TDOC` owner orchestration and trigger, `PT_LIB` FMI master online executive, `ArduPilot` owner mixer/actuator authority and `JSBSim` simulation plant.

The purpose of online control:

$$
\boxed{
f_{ctrl}\ge 10~Hz,
\qquad
T_{ctrl}\le 100~ms
}
\tag{RTMO-3}
$$

Along with the GNSS-denied mission from origin to destination, the minimum possible drift, the exact execution of the 11 mission phase, and the feedback/adaptation is restricted.

*Definition of variables:* $f_{ctrl}$ is the frequency of the complete online control transaction and $T_{ctrl}$ is the end-to-end time of an executable transaction.

### 0.1. The principle of not changing the internals of layers

RTMO only applies to the following:

- scheduling and trigger;
- versioned routing;
- phase orchestration;
- data authority;
- freshness/deadline/health gate;
- capability gate;
- controlled reuse of valid artifacts;
- goal/terminal supervision;
- fail-stop and degraded routing;
- run/provenance coherence;
- Isolation of hot path from heavy persistence.

RTMO **should not** rewrite solver, model, qLPV-MPC, WingMPET, MESA-NAV, MicroMetTwin, CoC, L4 optimizer, L5 decision logic, L7 adaptation logic, ArduPilot mixer or JSBSim dynamics.

### 0.2. Principle of non-production of synthetic FINAL

The most important invariant of this document:

$$
\boxed{
Capability(\phi)=0
\Rightarrow
FINAL_{\phi}^{TDOC}=0
}
\tag{RTMO-4}
$$

**Definition of variables:** $\phi$ missionary phase, $Capability(\phi)$ actual capability and evidence-backed phase, and $FINAL_{\phi}^{TDOC}$ any final state routed by TDOC.

TDOC/RTMO does not have the right to build `FINAL=true` by cache, fallback, relabeling, reuse, interpolation, timeout or degraded mode for phase without valid L4/L5 validation.

---

# 1. RTMO Position in existing TDOC

The basic TDOC formalism is maintained as follows:

$$
\mathcal T_{DOC}
=
\langle
\mathcal R_T,
\mathcal X_{STD},
\mathcal G,
\mathcal W,
\mathcal K,
\mathcal C,
\mathcal S,
\mathcal E,
\mathcal H,
\mathcal D,
\mathcal F,
\mathcal V,
\mathcal P
\rangle
$$

RTMO is added as a *complementary orchestration subsystem*:

$$
\boxed{
\mathcal T_{DOC}^{RTMO}
=
\mathcal T_{DOC}
\oplus
\mathcal R_{RT}
}
\tag{RTMO-5}
$$

Which:

$$
\boxed{
\mathcal R_{RT}
=
\langle
\mathcal M,
\mathcal A,
\mathcal Q,
\mathcal H_{RT},
\mathcal C_{AP},
\mathcal G_{goal},
\mathcal G_{exec},
\mathcal K_{off},
\mathcal J_{run}
\rangle
}
\tag{RTMO-6}
$$

** Definition of Variables:**

- $\mathcal M$ is the Mission Phase Manager and eleven-stage FSM.
- $\mathcal A$ is Data Authority matrix and separation of operational state from truth simulator.
- $\mathcal Q$ is the manager of freshness, deadline, quality and validity.
- The $\mathcal H_{RT}$ is a multi-rate real-time scheduler.
- $\mathcal C_{AP}$ is the Phase/Execution Capability Gate.
- $\mathcal G_{goal}$ is Goal/Approach/Terminal Supervisor.
- $\mathcal G_{exec}$ is Execution Health and fail-stop gate.
- $\mathcal K_{off}$ is the pin/reuse manager of Offline/SETD knowledge.
- $\mathcal J_{run}$ is the run/episode/cycle/provenance coherence manager.

The principle of demarcation:

$$
\boxed{
RTMO\subset TDOC,
\qquad
RTMO\neq L_i,
\qquad
RTMO\neq FlightController
}
\tag{RTMO-7}
$$

---

# 2. 11-Stage Mission As Official TDOC Contract

Set of mission phases:

$$
\boxed{
\Phi=
\{
\phi_1,...,\phi_{11}
\}
}
\tag{RTMO-8}
$$

In an unchangeable order:

```text
1  on_ground
2  vertical_takeoff
3  hover
4  transition_forward
5  climb
6  cruise
7  turn
8  approach
9  transition_back
10 vertical_landing
11 touchdown
```

Official map:

$$
\boxed{
\begin{aligned}
\phi_1&=on\_ground,\\
\phi_2&=vertical\_takeoff,\\
\phi_3&=hover,\\
\phi_4&=transition\_forward,\\
\phi_5&=climb,\\
\phi_6&=cruise,\\
\phi_7&=turn,\\
\phi_8&=approach,\\
\phi_9&=transition\_back,\\
\phi_{10}&=vertical\_landing,\\
\phi_{11}&=touchdown.
\end{aligned}
}
\tag{RTMO-9}
$$

RTMO is not allowed to add 12th phase to mission taxonomy. Modes such as `HOLD`, `WAIT_CAPABILITY`, `FAIL_STOP` or `ABORT` are TDOC** substates, not flight phase.

$$
\boxed{
Z_k^{RTMO}
\in
\{READY,ACTIVE,HOLD,WAIT\_CAPABILITY,FAIL\_STOP,COMPLETE\}
}
\tag{RTMO-10}
$$

---

# 3. Phase Token and prevent online static on `cruise`

In each transaction, the TDOC must generate a formal phase token:

$$
\boxed{
\Pi_k^{phase}
=
\{
phase\_id,
phase\_name,
phase\_seq,
entry\_time,
entry\_state,
capability\_version,
knowledge\_version,
mission\_version
\}
}
\tag{RTMO-11}
$$

This token is versioned to layers requiring stage/phase route and replaces constant use of `req["stage"]="cruise"` throughout Online.

Invariant:

$$
\boxed{
\forall k:\quad
Stage(L2_k)=Stage(L3_k)=Stage(L4_k)=Stage(L5_k)=\phi_k
}
\tag{RTMO-12}
$$

Unless a Layer does not accept phase as metadata by convention, TDOC keeps the same phase token in provenance and does not change the Layer convention.

---

# 4. Phase Transition Manager

Phase transfer can only be done with a valid guard:

$$
\boxed{
\phi_{j+1}
\leftarrow
\phi_j
\iff
G_{j\rightarrow j+1}(S_k^{op},E_k,\Theta_j^{off})=1
}
\tag{RTMO-13}
$$

**Definition of variables:** $S_k^{op}$ operational state authoritative, $E_k$ valid evidence, $\Theta_j^{off}$ is the Offline stabilized parameter/knowledge for phase $j$ and $G_{j\rightarrow j+1}$ transmission guard.

The important principle:

$$
\boxed{
G_{j\rightarrow j+1}=1
\not\Rightarrow
Capability(\phi_{j+1})=1
}
\tag{RTMO-14}
$$

So before the actual transition, the next capacity gate phase must be PASS:

$$
\boxed{
Transition_{j\rightarrow j+1}
=
G_{j\rightarrow j+1}
\land
Capability(\phi_{j+1})
}
\tag{RTMO-15}
$$

If the guard is established but the next capability phase is invalid:

$$
\boxed{
Z^{RTMO}=WAIT\_CAPABILITY,
\quad
Trigger_{L6}=0
}
\tag{RTMO-16}
$$

RTMO does not spoof phase in this mode and does not generate `FINAL`.

---

# 5. Capability Manifest and Phase Capability Gate

For each phase, a capacity record is created from the actual evidence:

$$
\boxed{
Cap_k(\phi)
=
C_4(\phi)
\land
C_5(\phi)
\land
C_6(\phi)
\land
C_{env}(\phi)
\land
C_{ver}(\phi)
}
\tag{RTMO-17}
$$

** Definition of Variables:**

- $C_4(\phi)$ (L4) has actually verified the candidate/trajectory phase.
- $C_5(\phi)$ i.e. L5 has recognized that phase as admissible and executable.
- $C_6(\phi)$ i.e. execution profile of that phase is supported in PT_LIB/ArduPilot/JSBSim.
- $C_{env}(\phi)$ i.e. the current state/environment is in the valid artifact envelope.
- $C_{ver}(\phi)$ i.e. version/provenance/freshness is compatible.

Capability manifest:

```text
phase_capabilities[phase] = {
    l4_verified,
    l5_admissible,
    execution_supported,
    validity_envelope_id,
    evidence_type,
    evidence_version,
    valid_until,
    blockers[]
}
```

The FINAL Rule:

$$
\boxed{
FINAL_k^{route}
=
FINAL_k^{L5}
\land
Cap_k(\phi_k)
}
\tag{RTMO-18}
$$

If `tailsitter_hover_transition_validated=false` or equivalent blocker exists, RTMO keeps it 그대로 blocker.

### 5.1. Mission Readiness Eleven Step

The entire mission is `READY_11PHASE=true` only when all phases have a valid capability:

$$
\boxed{
Ready_{mission}^{11}
=
\bigwedge_{j=1}^{11}Cap(\phi_j)
}
\tag{RTMO-19}
$$

This relationship is deliberately strict. If a phase has not been validated, TDOC should not assume it to be valid using offline success or software label; only evidence compliant with the L4/L5 contract can enable capability.

---

# 6. Offline Knowledge Handoff and Single-Episode/SETD Pinning

Online only begins when the offline handoff is valid:

$$
\boxed{
K_{off}^{ready}
=
valid\_setd
\land
control\_knowledge\_valid
\land
finalization.ok
\land
finalization.committed
}
\tag{RTMO-20}
$$

RTMO should create an immutable knowledge pin at the start of Online:

$$
\boxed{
\kappa_{off}
=
\{
setd\_id,
knowledge\_version,
manifest\_hash,
climate\_epoch,
forcing\_fingerprint,
mission\_version
\}
}
\tag{RTMO-21}
$$

And:

$$
\boxed{
OnlineStart=1
\Rightarrow
K_{off}^{ready}=1
\land
ResetAfterOffline=0
}
\tag{RTMO-22}
$$

Layer 7 adaptation is kept separate overlay:

$$
\boxed{
K_k^{online}
=
K_{off}^{pinned}
\oplus
\Delta K_{7,k}^{bounded}
}
\tag{RTMO-23}
$$

$\Delta K_{7,k}^{bounded}$ is never meant to be a new episode retraining.

---

# 7. Data Authority Matrix for GNSS-Denied Online

RTMO must separate operational state and simulation truth from each other.

$$
\boxed{
S_k^{op}
=
Authority(MESA\!\!-
NAV,STD,L3)
}
\tag{RTMO-24}
$$

$$
\boxed{
S_k^{truth}
=
Authority(JSBSim)
\quad
\text{Just for the simulation evaluation/evidence}
}
\tag{RTMO-25}
$$

The Law Against Truth Injection:

$$
\boxed{
S_k^{truth}
\not\rightarrow
Observation_{MESA,k}
}
\tag{RTMO-26}
$$

Except for variables that the official contract allows as physical sensor samples and have independent provenance.

The proposed authority table:

| Data | Authoritative source for control | Use of JSBSim Truth |
|---|---|---|
| Location/speed of navigation | MESA-NAV / STD | Only Shadow Evaluation |
| Operational attitude | sensor/estimator contract | Only validation |
| Operational wind | MicroMet/physical wind evidence as per contract | Truth Just Benchmark |
| goal distance | From $S^{op}$ + mission/map | truth Just report error |
| mission completion | From $S^{op}$ + touchdown evidence allowed | truth only certification |
| actuator feedback | ArduPilot/PT_LIB execution evidence | plant truth just diagnostic |

RTMO should label each packet with `authority_class`:

```text
OPERATIONAL
REFERENCE_PRIOR
SIMULATION_TRUTH
EXECUTION_EVIDENCE
DIAGNOSTIC_ONLY
```

---

# 8. RTMO Official Time Model

The four clocks are divided:

$$
\boxed{
\mathbb T
=
\{t_{wall},t_{mono},t_{sim},t_{tdoc}\}
}
\tag{RTMO-27}
$$

**Definition of variables:** $t_{wall}$ is wall-clock time, $t_{mono}$ is monotonic clock for deadline, $t_{sim}$ is simulation plant time and $t_{tdoc}$ is logical transaction time.

For Online, plant-time authority must come from the execution path:

$$
\boxed{
t_{tdoc,k}
:=
t_{sim,k}
}
\tag{RTMO-28}
$$

Or if lockstep implementation uses tick index:

$$
\boxed{
t_{sim,k+1}-t_{sim,k}
=
\Delta t_f
}
\tag{RTMO-29}
$$

And the drift time:

$$
\boxed{
e_t(k)
=
\left|
(t_{sim,k}-t_{sim,0})
-
k\Delta t_f
\right|
}
\tag{RTMO-30}
$$

It should stay under the configured tolerance.

RTMO should not mark `reference_time_s = initial + cycle*1s` as new state time independent of the plant clock.

---

# 9. Real-Time Multi-Rate Scheduler

TDOC_details_FA_v4 already has fast/meso/slow scheduler. RTMO hardens this scheduler for Online:

$$
\boxed{
\Delta t_f\le 0.1s,
\qquad
\Delta t_f<\Delta t_m<\Delta T_s
}
\tag{RTMO-31}
$$

Fast tick owns **control transaction**, but that doesn't mean recompute all heavy calculations per 100 ms.

### 9.1. Definition of Control Transaction

$$
\boxed{
\mathcal C_k^{RT}
=
\left
[
S_k^{op}
\rightarrow
L3_k
\rightarrow
A_{4,k}^{valid}
\rightarrow
L5_k
\rightarrow
L6_k
\rightarrow
E_{6,k}
\right]
}
\tag{RTMO-32}
$$

The $A_{4,k}^{valid}$ is a true L4 artifact that is either prepared at the same tick or reuse from the last valid L4 artifact with consistent envelope/freshness.

**Restriction:** If the user defines that "the full-fidelity L4 itself must be re-run at each tick", with the 10–17 s latency observed in the 1852 version, it is not possible to reach 10 Hz by merely changing TDOC temporally. RTMO only with multi-rate reuse **artifact valid L4** and refresh outside of the hot path can keep the layer structure intact and allow fast control.

---

# 10. L4 Validated Artifact Cache without making new prediction in TDOC

RTMO is allowed to cache the actual output of L4, but is not allowed to create prediction/optimization itself.

Each artifact is:

$$
\boxed{
A_{4}^{(r)}
=
\{
Y_4,
phase,
state\_envelope,
constraint\_set,
knowledge\_id,
climate\_fingerprint,
version,
created\_at,
valid\_until,
verification\_status
\}
}
\tag{RTMO-33}
$$

It can be used if:

$$
\boxed{
Use(A_4^{(r)},k)
=
Verified
\land
PhaseMatch
\land
EnvelopeMatch
\land
VersionMatch
\land
Fresh
}
\tag{RTMO-34}
$$

If there is no valid artifact:

$$
\boxed{
\nexists A_4^{valid}
\Rightarrow
Trigger_{L5}=0
\land
Trigger_{L6}=0
\land
Z^{RTMO}=WAIT\_CAPABILITY/HOLD
}
\tag{RTMO-35}
$$

This cache is simply **versioned reuse**; a new surrogate, extrapolation, new candidate or `FINAL` is not made by TDOC.

### 10.1. Refresh policy

L4 full-fidelity refresh is triggered in one of the following conditions:

$$
\boxed{
Refresh_4
=
PhaseEntry
\lor
NearEnvelopeBoundary
\lor
FreshnessExpiring
\lor
UncertaintyRise
\lor
RiskEvent
\lor
PolicyRequest
}
\tag{RTMO-36}
$$

Refresh takes place in meso/background lane and replaces the previous artifact only after the atomic has been completed+verified.

---

# 11. Deadline Admission and True Claim of 10 Hz

Time to control transaction:

$$
\boxed{
T_{ctrl,k}
=
t_{exec\_ack,k}-t_{snapshot,k}
}
\tag{RTMO-37}
$$

Benchmark:

$$
\boxed{
P_{99}(T_{ctrl})\le 100ms
}
\tag{RTMO-38}
$$

And freshness:

$$
\boxed{
Age(S_k^{op})\le A_{max}^{op}
}
\tag{RTMO-39}
$$

If the deadline is broken:

$$
\boxed{
DeadlineMiss_k=1
\Rightarrow
Fresh_k=0
\land
NoFalse10HzClaim
}
\tag{RTMO-40}
$$

RTMO must register two separate metrics:

```text
control_transaction_hz     # Decision/Real run
ptlib_command_stream_hz    # Rate refresh/stream Command
```

And should not report the latter as the former.

---

# 12. Hot Path Isolation from Persistence

The hot path holds only the minimum data necessary for the next cycle:

$$
\boxed{
Hot_k
=
\{
phase,
S^{op},
A_4^{valid},
D_5,
E_6,
Health,
Version
\}
}
\tag{RTMO-41}
$$

All unnecessary report, archive, and knowledge logging is moved from the hot path to the restricted queue:

$$
\boxed{
PersistQueue
\xleftarrow{nonblocking}
Event_k
}
\tag{RTMO-42}
$$

Memory complexity should be bounded:

$$
\boxed{
|PersistQueue|\le Q_{max}
}
\tag{RTMO-43}
$$

In queue pressure, low-key diagnostic events can be coalesce/drop, but the following events must be maintained:

```text
PHASE_TRANSITION
CAPABILITY_BLOCK
L5_FINAL
L6_EXECUTED/L6_FAILED
DEADLINE_MISS
GOAL_CAPTURE
OVERSHOOT
FAIL_STOP
TOUCHDOWN
L7_SAFE_COMMIT/ROLLBACK
```

---

# 13. Command Lease instead of TTL independent of cadence

The L5 command has a limited lease:

$$
\boxed{
Lease_k
=
\{decision\_id,t_{issue},N_{hold},phase,version\}
}
\tag{RTMO-44}
$$

TTL derives from the actual cadence:

$$
\boxed{
T_{lease}
=
N_{hold}\Delta t_f
}
\tag{RTMO-45}
$$

That $N_{hold}$ is a small number tick and configurable.

The law of stale:

$$
\boxed{
Age(D_5)>T_{lease}
\Rightarrow
CommandValid=0
\land
Release/HoldSafe
}
\tag{RTMO-46}
$$

RTMO should not hide the slowness of TDDT by increasing TTL to several seconds. The main way is to close the transaction below the deadline.

---

# 14. Plant-Time Grant and Prevent JSBSim

To prevent 30–32 seconds difference between decisions, the TDOC must grant the execution gateway a time grant and PT_LIB as the FMI master enforces it:

$$
\boxed{
Grant_k^{sim}
=
[t_{sim,k},t_{sim,k}+\Delta t_f]
}
\tag{RTMO-47}
$$

$$
\boxed{
Advance(JSBSim)
\le
Grant_k^{sim}
}
\tag{RTMO-48}
$$

The next transaction is only created on the state after the same grant.

This mechanism is not actuation; TDOC only manages clock ownership and scheduling, and PT_LIB remains FMI master.

If deployment uses real-time free-running simulator, RTMO must gate `state_age` and not refresh any old state.

---

# 15. Mission Geometry and Goal Supervisor

Goal supervision should use operational navigation state:

$$
\boxed{
\hat p_k^{op}
\in
S_k^{op}
}
\tag{RTMO-49}
$$

Distance of goal:

$$
\boxed{
r_k
=
\|p_g-\hat p_k^{op}\|
}
\tag{RTMO-50}
$$

**Definition of Variables:** $p_g$ is the mission destination position and $\hat p_k^{op}$ is the estimated GNSS-denied position.

For multipart trajectory, TDOC uses the progress metadata of the same valid L4 trajectory:

$$
\boxed{
\sigma_k
=
Progress(\hat p_k^{op},\mathcal T_4^{valid})
}
\tag{RTMO-51}
$$

RTMO does not create a new tractor itself.

---

# 16. Early Approach Arming and Prevent Overshoot

Approach should not be detected after crossing the destination. RTMO makes an early guard:

$$
\boxed{
ApproachArmed_k
=
\mathbf 1
[r_k\le R_{arm,k}]
}
\tag{RTMO-52}
$$

Which:

$$
\boxed{
R_{arm,k}
\ge
\hat V_{g,k}
\left(
T_{ctrl}^{bound}+T_{transition}^{bound}
\right)
+
R_{margin}
}
\tag{RTMO-53}
$$

**Definition of variables:** $\hat V_{g,k}$ ground-speed estimated operational, $T_{ctrl}^{bound}$ bound latency, $T_{transition}^{bound}$ required phase transition time based on valid knowledge/policy and $R_{margin}$ mission margin.

RTMO uses this relationship only for trigger phase, not control action generation.

---

# 17. Overshoot Detector

After arming approach, an overshoot is declared when the distance grows after the nearest point and the progress has passed the terminal plane:

$$
\boxed{
Overshoot_k
=
ApproachArmed_k
\land
(r_k>r_{k-1}+\epsilon_r)
\land
CrossedGoalPlane_k
}
\tag{RTMO-54}
$$

In case of overshoot:

$$
\boxed{
Overshoot_k=1
\Rightarrow
Alarm
\land
TriggerNewExecution=0
\land
Request_{L4/L5}(safe\_recovery)
}
\tag{RTMO-55}
$$

If recovery capability is not already validated, RTMO enters `FAIL_STOP/HOLD`; artificial `recovery` phase is not added to 11 mission phase.

---

# 18. Overland Destination and AGL Contract

The destination height should be taken from the map/DEM and mission profile:

$$
\boxed{
h_g^{ground}
=
DEM(p_g)
}
\tag{RTMO-56}
$$

Relative height of operation:

$$
\boxed{
AGL_k^{op}
=
\hat h_k^{op}-DEM(\hat p_k^{op})
}
\tag{RTMO-57}
$$

RTMO should not keep a fixed MSL cruise for `vertical_landing/touchdown` as target.

Phase target semantics:

$$
\boxed{
TargetAltitude(\phi_{10},\phi_{11})
\rightarrow
GroundReferenced
}
\tag{RTMO-58}
$$

However, the final control setpoint value should still come from the valid L4/L5 contract/output, not from creating a TDOC actuator command.

---

# 19. Terminal Condition Correct

The mission is completed when **operational state** is entered into the terminal envelope and the touchdown execution evidence is valid:

$$
\boxed{
Terminal_k
=
GoalEnvelope(S_k^{op})
\land
TouchdownEvidence_k
\land
\phi_k=\phi_{11}
}
\tag{RTMO-59}
$$

JSBSim truth can be reported for evaluation:

$$
\boxed{
TerminalTruth_k
\text{ It was just shadow metric is, No navigation authority}
}
\tag{RTMO-60}
$$

Therefore, direct use of `GLOBAL_POSITION_INT` simulator-derived as mission authority is prohibited unless the contract explicitly defines it as operational estimator evidence.

---

# 20. Coverage Guard Pre-Execution

To prevent trajectory withdrawal from raster/terrain coverage:

$$
\boxed{
CoverageOK(A_4^{valid})
=
\mathbf 1
[
\mathcal T_4^{valid}\oplus Margin
\subseteq
\mathcal R_{terrain}
]
}
\tag{RTMO-61}
$$

If the traceory metadata is not complete, at least the current state and terminal corridor should be within the coverage.

$$
\boxed{
CoverageOK=0
\Rightarrow
Trigger_{L6}=0
}
\tag{RTMO-62}
$$

This guard is activated before reaching `JSBSim doStep status=3` and is fail-closed.

---

# 21. L5 FINAL is not the same as FINAL Execution

Three separate gate levels are defined:

$$
\boxed{
G_k^{decision}
=
FINAL_k^{L5}
}
\tag{RTMO-63}
$$

$$
\boxed{
G_k^{release}
=
G_k^{decision}
\land
Cap_k(\phi_k)
\land
CoverageOK_k
\land
Fresh_k
}
\tag{RTMO-64}
$$

$$
\boxed{
G_k^{executed}
=
G_k^{release}
\land
(L6Status_k=EXECUTED)
\land
ActuationAck_k
}
\tag{RTMO-65}
$$

So:

$$
\boxed{
L6Status=FAILED
\Rightarrow
G^{executed}=0
}
\tag{RTMO-66}
$$

Even if L5 is on the same cycle as `FINAL=true`.

---

# 22. First-Stop Gate and Fail-Stop

RTMO has an explicit stop precision:

```text
EXECUTION_FAILED
CAPABILITY_BLOCKED
DEADLINE_MISS
STALE_STATE
COVERAGE_BLOCKED
VERSION_MISMATCH
L5_NOT_FINAL
FINAL_EXECUTED
```

The first downstream failure should override `FINAL` upstream:

$$
\boxed{
FirstStop_k
=
\min_{precedence}
\{g\mid g=FAIL\}
}
\tag{RTMO-67}
$$

Law of execution failure:

$$
\boxed{
L6Status_k=FAILED
\Rightarrow
Z_{k+1}^{RTMO}=FAIL\_STOP
\land
Trigger_{L6,k+1}=0
}
\tag{RTMO-68}
$$

As long as the valid recovery/rollback policy explicitly releases it.

---

# 23. Stall Guard Independent of `FINAL`

Stall detector should not be disabled with `stop_gate == FINAL`.

$$
\boxed{
Stall_k
=
NoMotion_k
\land
NoActuation_k
\land
MissionIncomplete_k
}
\tag{RTMO-69}
$$

And:

$$
\boxed{
Stall_k=1
\Rightarrow
Alarm
\land
Hold/FailStop
}
\tag{RTMO-70}
$$

The mere existence of the `FINAL_L5` makes no exception to the stall.

---

# 24. Execution Authority and bypass ban

RTMO only routes valid pilot-domain/decision package:

$$
\boxed{
L5
\rightarrow
TDOC/RTMO
\rightarrow
PT\_LIB
\rightarrow
ArduPilotController.fmu
\rightarrow
JSBSimPhoenix.fmu
}
\tag{RTMO-71}
$$

Invariant:

$$
\boxed{
TDOC/RTMO
\not\rightarrow
PWM/Motor/Elevon/JSBSimActuator
}
\tag{RTMO-72}
$$

ArduPilot mixer/actuator authority stays intact.

---

# 25. qLPV Readiness and Nominal-Only Capability

If Layer5 reports:

```text
nominal_control_ready = true
qlpv_nonzero_correction_ready = false
```

RTMO should convert it to capability, not promote readiness:

$$
\boxed{
Cap_{qlpv}^{nonzero}=0
\Rightarrow
Label=NominalOnly
}
\tag{RTMO-73}
$$

If phase/policy does not allow NominalOnly:

$$
\boxed{
PhaseRequiresNonzeroQLPV
\land
Cap_{qlpv}^{nonzero}=0
\Rightarrow
Capability(\phi)=0
}
\tag{RTMO-74}
$$

---

# 26. Layer 7 Bounded Feedback Route

execution evidence:

$$
\boxed{
E_{6,k}
\rightarrow
TDOC
\rightarrow
L7
}
\tag{RTMO-75}
$$

The L7 output is safe-commit routed only in the event of an existing gate:

$$
\boxed{
Commit(\Delta_7)
=
Bounded
\land
Validated
\land
VersionConsistent
\land
EvidencePolicyOK
}
\tag{RTMO-76}
$$

In the simulation:

$$
\boxed{
EvidenceType=SIMULATION
\neq
FIELD
}
\tag{RTMO-77}
$$

And the truth simulator is never injected from the L7 pathway into the form of fake MESA observation.

---

# 27. Run/Episode/Cycle Coherence

Each artifact must have a common context:

$$
\boxed{
J_k
=
\{
run\_id,
episode\_id,
cycle\_id,
phase\_id,
mission\_version,
knowledge\_version,
config\_version,
artifact\_version
\}
}
\tag{RTMO-78}
$$

Law:

$$
\boxed{
Mismatch(J_a,J_b)=1
\Rightarrow
NoCrossRunMerge
}
\tag{RTMO-79}
$$

So `runtime`, `reports`, `logs`, and different checkpoints merge only in the same context as evidence of a run.

---

# 28. Minimal Edge Runtime State

For edge devices, RTMO only keeps the state constant and small:

```text
RTMOState = {
  current_phase,
  phase_entry_snapshot,
  operational_snapshot,
  pinned_offline_knowledge_id,
  active_l4_artifact_id,
  last_l5_decision_id,
  command_lease,
  goal_guard_state,
  execution_health,
  bounded_event_ring,
  run_context
}
```

Complexity of tick:

$$
\boxed{
Memory_{RTMO}=O(1),
\qquad
CPU_{RTMO}=O(N_{active})
}
\tag{RTMO-80}
$$

where $N_{active}$ is the number of active components registered in the registry and is small in the current deployment.

RTMO should not scan large CSV/JSON files on fast tick, read full history, or create new full-fidelity simulations.

---

# 29. RTMO Packet Supplement Original TDOC Packet

The current TDOC packet is retained and the following metadata is added:

$$
\boxed{
P_k^{RTMO}
=
P_k^{TDOC}
\cup
\{
\Pi_k^{phase},
Cap_k,
Clock_k,
Fresh_k,
Lease_k,
Goal_k,
ExecGate_k,
J_k
\}
}
\tag{RTMO-81}
$$

**Definition of variables:** $\Pi_k^{phase}$ phase token, $Cap_k$ capacity, $Clock_k$ clock sync status, $Fresh_k$ freshness, $Lease_k$ command lease, $Goal_k$ goal supervisor state, $ExecGate_k$ gate run and $J_k$ run context.

---

# 30. Event Types Supplement

$$
\boxed{
\mathcal E_{RTMO}
=
\{
PHASE\_ENTER,
PHASE\_EXIT,
CAPABILITY\_BLOCK,
ARTIFACT\_REFRESH,
DEADLINE\_MISS,
STALE\_STATE,
GOAL\_ARM,
OVERSHOOT,
COVERAGE\_BLOCK,
L6\_FAIL,
FAIL\_STOP,
TOUCHDOWN,
MISSION\_COMPLETE
\}
}
\tag{RTMO-82}
$$

All events must have `run_id/cycle_id/phase/version/reason/time`.

---

# 31. Official RTMO Online Algorithm

```text
PREPARE:
  1. Load and pin valid Offline/SETD handoff.
  2. Pin climate epoch / forcing fingerprint / mission version.
  3. Build phase capability manifest from actual L4/L5/L6 evidence.
  4. Refuse 11-phase start if required capability policy says all phases must be ready and any phase is blocked.
  5. Initialize plant at ground start; phase = on_ground.
  6. Initialize RT clock and run context.

FOR EACH FAST CONTROL TICK k:
  A. Acquire operational evidence; do not use simulator truth as navigation observation.
  B. Synchronize t_sim, t_tdoc and freshness.
  C. Build atomic operational snapshot and phase token.
  D. Invoke/route fast L2/L3 components according to TDOC multi-rate policy.
  E. Select only a verified, phase-matching, fresh L4 artifact.
     - If none exists: CAPABILITY_BLOCK/HOLD; no synthetic FINAL.
     - Trigger L4 refresh outside hot path if policy requires.
  F. Invoke L5 with current snapshot + valid L4 artifact + pinned knowledge.
  G. Require FINAL_L5 AND phase capability AND coverage AND freshness.
  H. Route pilot-domain decision to PT_LIB; ArduPilot remains sole mixer authority.
  I. Advance JSBSim only within the granted plant-time interval.
  J. Require L6 EXECUTED/acknowledged; otherwise FAIL_STOP immediately.
  K. Route execution evidence to L7 using correct evidence type.
  L. Apply only bounded/validated/versioned L7 candidate updates.
  M. Evaluate goal/approach/overshoot/phase-transition guards from operational state.
  N. Advance to next of the exact 11 phases only if guard AND next-phase capability pass.
  O. Enqueue noncritical persistence outside hot path.
  P. Close cycle with a coherent run/cycle/phase record.

COMPLETE:
  Mission completes only at touchdown with operational goal envelope satisfied.
```

Compressed form:

$$
\boxed{
\begin{aligned}
\mathcal O_{RTMO,k}
=
&\operatorname{RunCoherence}
\circ
\operatorname{PhaseGuard}
\circ
\operatorname{L7BoundedRoute}
\circ
\operatorname{ExecutionGate}
\circ
\operatorname{L5Route}
\\
&\circ
\operatorname{L4ArtifactGate}
\circ
\operatorname{FreshnessGate}
\circ
\operatorname{ClockSync}
\circ
\operatorname{AuthorityRoute}
\left(\mathcal I_k\right)
\end{aligned}
}
\tag{RTMO-83}
$$

---

# 32. Detailed Fast/Meso/Slow policy for 1852 version

No change of layers internals, proposed policy:

| Lane | Target | Allowed in the hot path? | Sample Data / Operation |
|---|---|---:|---|
| Fast | state/decision/execution transaction | Yes | MESA/STD fresh state, phase token, L5 decision, L6 ack |
| Meso | artifact refresh and mission expand | Not if it breaks the deadline | L4 full-fidelity refresh, risk/uncertainty refresh |
| Slow | adaptation/persistence/reporting | Good | heavy reports, archive, structural adaptation commit |

Principle:

$$
\boxed{
HeavyWork
\notin
CriticalPath(\mathcal C_k^{RT})
}
\tag{RTMO-84}
$$

But HeavyWork output can only become the next active artifact after validation.

---

# 33. Mapping direct 18 fault to RTMO mechanism

| The `problem_list_v20260912_1852.md` issue | Supplemental mechanism of TDOC/RTMO |
|---|---|
| 1. No Eleven-Step FSM | `Mission Phase Manager` + `PhaseToken` + Hard Arrangement 11 phase |
| 2. Start airborne/cruise | `GroundStart Gate`; start with just `phase=on_ground` and ground-referenced initialization |
| 3. L4/L5 Not validating some phases | `Phase Capability Gate`; fail-closed, no artificial FINAL |
| 4. cadence current 1 Hz | `Real-Time Scheduler` with $\Delta t_f\le100ms$ and true metric Hz control |
| 5. L4 full-fidelity 10–17 s | `Validated L4 Artifact Cache` + meso refresh out hot path |
| 6. mistaking PT_LIB 10 Hz with TDDT 10 Hz | Two independent metric `control_transaction_hz` and `command_stream_hz` |
| 7. TTL=15 s | `Command Lease = N_hold × fast_tick`, not independent and very large TTL |
| 8. TDOC/JSBSim time separation | `Plant-Time Authority + Time Grant + ClockSync` |
| 9. Was not overshoot detection | `Goal Supervisor + Approach Arm + Overshoot Guard` |
| 10. destination with altitude airborne | `GroundReferenced Terminal Contract` and phase-specific target semantics |
| 11. Exit terrain coverage | `Coverage Guard` before execution |
| 12. L6 FAILED but first-stop FINAL | Separation of `FINAL_L5`, `RELEASED`, `EXECUTED_FINAL` and precision gate |
| 13. stall guard disabled in FINAL | `Stall` independent of L5 FINAL and fail-stop |
| 14. simulator truth to MESA | `Data Authority Matrix` and the prohibition of truth injection |
| 15. terminal from GLOBAL_POSITION_INT | terminal of `S^op/MESA/STD`; truth only shadow validation |
| 16. qLPV non-zero not ready | `Capability label = NominalOnly` and lack of artificial readiness |
| 17. persistence synchronous | bounded async persistence out hot path |
| 18. log/runtime/report of different runs | immutable `RunContext` and `NoCrossRunMerge` |

---

# 34. Ground-Start Gate

Start of mission:

$$
\boxed{
StartMission
=
K_{off}^{ready}
\land
Phase=on\_ground
\land
GroundAligned
\land
ClockReady
\land
RunContextReady
}
\tag{RTMO-85}
$$

`GroundAligned` must verify compatibility of mission origin, DEM ground elevation, and initial operational state.

Starting direct from airborne can only be a **test profile detached** and should not be reported as a full implementation of the 11-phase mission.

---

# 35. Phase Capability Fail-Closed Explicit Example

If in the current version:

```text
hover:                 L4/L5 capability = false
transition_back:       L4/L5 capability = false
vertical_landing:      L4/L5 capability = false
```

Then:

$$
\boxed{
Ready_{mission}^{11}=0
}
\tag{RTMO-86}
$$

And the TDOC must report:

```text
MISSION_NOT_READY_11PHASE
blocked_phases = [...]
reason = capability_not_verified
```

Not that it skips those phases or makes `FINAL=true`.

If there is actual Offline/L4/L5 evidence validating those phases in accordance with the necessary contract, the capability manifest can pin the same evidence; the decision about validity comes from the actual metadata/evidence, not from the RTMO assumption.

---

# 36. Acceptance Criteria Supplement RTMO

RTMO is only compliant when all of the following conditions are PASSed:

$$
\boxed{
A_{RTMO}
=
A_{route}
A_{11phase}
A_{cap}
A_{clock}
A_{10Hz}
A_{authority}
A_{goal}
A_{exec}
A_{l7}
A_{run}
}
\tag{RTMO-87}
$$

** Definition of factors:**

- The $A_{route}$ Offline/Online route is architecturally compliant and without bypass.
- $A_{11phase}$ The order of 11 phase is strictly observed.
- $A_{cap}$ No phase has been executed/FINAL without valid validation.
- $A_{clock}$ plant time and TDOC time are aligned.
- $A_{10Hz}$ real transaction control is at least 10 Hz, not simply stream output.
- $A_{authority}$ navigation authority from MESA/STD and truth is just diagnostic.
- $A_{goal}$ approach/terminal/overshoot is correct.
- The $A_{exec}$ L6 failure gives instant fail-stop.
- $A_{l7}$ adaptation bound/validated/versioned.
- $A_{run}$ All artifacts belong to the same run context.

### 36.1. Benchmark 10 Hz

At least acceptance:

```text
control_transaction_hz >= 10
P99(control_transaction_latency_ms) <= 100
simulation_time_jump_per_control_tick <= configured bound
stale_state_used_for_execution == false
deadline_miss_used_as_fresh == false
```

### 36.2. benchmark 11 phase

```text
phase_history == [
  on_ground,
  vertical_takeoff,
  hover,
  transition_forward,
  climb,
  cruise,
  turn,
  approach,
  transition_back,
  vertical_landing,
  touchdown
]
```

No phase skip/reorder is allowed except mission abort/fail-stop where the mission is not considered successful.

### 36.3. Destination criterion

```text
mission_complete == true
touchdown_seen == true
final_phase == touchdown
goal_envelope_operational == true
navigation_authority == MESA/STD
simulator_truth_used_as_navigation_observation == false
```

---

# 37. Minimal Configuration Contract Proposed

This schema is simply orchestration policy, and internals do not change layers:

```yaml
tdoc:
  rtmo:
    enabled: true

    mission:
      phase_order:
        - on_ground
        - vertical_takeoff
        - hover
        - transition_forward
        - climb
        - cruise
        - turn
        - approach
        - transition_back
        - vertical_landing
        - touchdown
      require_all_phase_capabilities: true
      start_phase: on_ground
      completion_phase: touchdown

    realtime:
      min_control_hz: 10.0
      max_control_period_s: 0.1
      use_monotonic_deadlines: true
      plant_clock_authority: ptlib_jsbsim
      lockstep_or_bounded_time_grant: true

    l4_artifacts:
      reuse_only_if_verified: true
      require_phase_match: true
      require_envelope_match: true
      require_version_match: true
      require_freshness: true
      refresh_lane: meso
      synthetic_final_forbidden: true

    authority:
      navigation: mesa_std
      simulator_truth: diagnostic_only
      terminal_state: mesa_std

    execution:
      mixer_authority: ArduPilotController.fmu
      direct_pwm: false
      direct_motor_injection: false
      direct_elevon_injection: false
      direct_jsbsim_actuator_injection: false
      l6_failure_policy: fail_stop

    command_lease:
      derive_from_fast_tick: true
      release_on_stale: true

    persistence:
      hot_path_sync_heavy_writes: false
      bounded_queue: true

    run_coherence:
      immutable_run_context: true
      reject_cross_run_merge: true
```

Aerodynamic/phase transition threshold values should not be invented in TDOC; they should come from mission config, offline knowledge, or valid output/contract Layers.

---

# 38. Minimal suggestion for implementation footprint only in TDOC

Without changing the internals of the layers, functionality can be divided into several very small TDOC components:

```text
tddt_tdoc/
  rtmo/
    phase_manager.py          # 11-phase token + guards
    capability_gate.py        # per-phase L4/L5/L6 capability
    realtime_scheduler.py     # deadlines + clock/time grants
    authority_router.py       # operational vs truth routing
    artifact_gate.py          # validated L4 artifact reuse/refresh
    goal_supervisor.py        # approach/terminal/overshoot/coverage
    execution_gate.py         # L6 ack/fail-stop/stall
    run_context.py            # run/episode/cycle coherence
```

This division is an implementation-level proposal, not an architectural requirement; they can all be implemented in the existing orchestrator.

---

# 39. Things that RTMO intentionally won't solve

RTMO should not pretend with orchestration that the following issues have been resolved:

1. phase where L4/L5 did not actually validate;
2. Actuator dynamics or qLPV correction is not detected;
3. FMU or flight model;
4. No real sensor data required by MESA;
5. expand outside of terrain/map/climate coverage;
6. The internal latency of a layer that even after multi-rate routing still keeps the transaction above 100 ms.

For the 6 case, RTMO must report deadline miss honestly. **If the sum of mandatory fastpath components without valid reuse still exceeds 100 ms, TDOC-only cannot physically/compute 10 Hz.**

---

# 40. Complementary relationship with key parts of `TDOC_details_FA_v4`

This document is not a substitute for the base document and completes it as follows:

| Basic Document Section | Complete RTMO |
|---|---|
| Fast/Meso/Slow Scheduler | hard real-time control transaction + heavy-work exclusion |
| Fast Loop Orchestration | phase token + freshness + capability + execution gate |
| Decision Coordination | Isolation FINAL_L5 from EXECUTED_FINAL |
| Interface with Layer 6 | PT_LIB time grant + execution ack + fail-stop |
| Feedback Router | authority-tagged evidence + bounded L7 overlay |
| Degraded Mode | Capability-aware HOLD/WAIT/FAIL_STOP without FAKE FINAL |
| Ready/Trigger/VersionedRoute | per-phase readiness and strict L6 accuracy |
| Deadline/Latency | P99 ≤100 ms and no-false-10Hz claim |
| Failure Containment | immediate L6 fail-stop + stall independent of FINAL |
| Provenance/Version | immutable run context and no cross-run merge |

---

# 41. Invariants Ultimate RTMO

### I-1 — Order of Mission

$$
\boxed{
\phi_1\prec\phi_2\prec...\prec\phi_{11}
}
\tag{RTMO-I1}
$$

### I-2 — no synthetic FINAL

$$
\boxed{
\neg Cap(\phi)
\Rightarrow
\neg FINAL^{route}(\phi)
}
\tag{RTMO-I2}
$$

### I-3 — no direct actuation

$$
\boxed{
TDOC/RTMO\not\rightarrow Actuator
}
\tag{RTMO-I3}
$$

### I-4 — navigation truth separation

$$
\boxed{
JSBSimTruth\not\rightarrow MESAObservation
}
\tag{RTMO-I4}
$$

### I-5 — L6 failure dominates

$$
\boxed{
L6=FAILED
\Rightarrow
EXECUTED\_FINAL=0
}
\tag{RTMO-I5}
$$

### I-6 — stale data cannot be fresh

$$
\boxed{
Age>A_{max}
\Rightarrow
Fresh=0
}
\tag{RTMO-I6}
$$

### I-7 — 10 Hz claim requires actual transaction

$$
\boxed{
Claim(10Hz)
\Rightarrow
P_{99}(T_{ctrl})\le100ms
}
\tag{RTMO-I7}
$$

### I-8 — Offline knowledge is pinned

$$
\boxed{
Online\Rightarrow K_{off}^{pinned}
}
\tag{RTMO-I8}
$$

### I-9 — Layer7 adaptation is bounded

$$
\boxed{
\Delta_7^{online}
\Rightarrow
Bounded\land Validated\land Versioned
}
\tag{RTMO-I9}
$$

### I-10 — run evidence is coherent

$$
\boxed{
EvidenceMerge
\Rightarrow
SameRunContext
}
\tag{RTMO-I10}
$$

---

# 42. The result of architecture

RTMO doesn’t make TDOC a “flight controller” or “super-twin”; rather, it makes the same architectural heart-throb role as `TDDT_Dynamic_NTwin_TDOC_details_FA_v4.md` for real-time mission runtime.

Final Goal Form:

$$
\boxed{
OfflineKnowledge
\xrightarrow{Pin}
TDOC/RTMO
\xrightarrow[
11\ Phase,
\ge10Hz,
GNSS\!-
Denied,
FailClosed
]{Versioned~Orchestration}
L2\rightarrow L3\rightarrow L4^{validated}\rightarrow L5
\rightarrow PT\_LIB/ArduPilot/JSBSim
\rightarrow L7
\rightarrow NextCycle
}
\tag{RTMO-88}
$$

The condition for success is that:

1. Knowledge is Offline valid and committed;
2. Each 11 has actual and evidence-backed phase capability;
3. fast control transaction really close at ≤100 ms;
4. heavy verification/persistence is outside the critical path;
5. The navigation authority is MESA/STD, and the true simulator remains only validation;
6. approach/goal/touchdown is managed according to the operational state;
7. `L6=FAILED` immediately causes a fail-stop;
8. Layer7 only does bounded adaptation;
9. No bypass actuator and no artificial `FINAL`.

In this structure, TDOC with time management, phase, version, freshness, capability, authority and execution health* can connect layers to a coherent and edge-suitable Online mission without manipulating the internal logic of layers. Where there is no actual capacity of a Layer, RTMO keeps that deficiency obvious and fail-closed, not hiding or simulating it.
