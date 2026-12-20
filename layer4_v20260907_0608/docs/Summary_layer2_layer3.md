In the current summary view, the 2 layer is responsible for **generating specialized knowledge of each domain by twins** and the 3 layer is responsible for **alignment, connectivity, compatibility, multi-linear aggregation and coordination of the twins** network. To unify symbols, we show input with \(\mathcal I\), output with \(\mathcal O\), twin with \(DT_i\), packet with \(\mathcal P_i\), and data/knowledge transfer direction with \(\rightarrow\).

---

## Layer 2 — Domain Digital Twins

The 2 layer consists of specialized independent twins; each twin receives its own domain inputs, runs its own physical/egg model, and delivers state, uncertainty, and quality to the 3 layer as standard packet.

$$
\boxed{
\mathcal I_i
\rightarrow
DT_i
\rightarrow
\mathcal O_i
\rightarrow
\mathcal P_i
\rightarrow
Layer~3
}
$$

In the current implementation:

$$
\boxed{
DT_N=MESA\!-\!NAV
\qquad
DT_W=WingMPET
\qquad
DT_C=MicroMetTwin
}
$$

### Twin of the MESA-NAV

$$
\mathcal I_N
\rightarrow
DT_N
\rightarrow
\mathcal O_N
$$

$$
\mathcal I_N=
\{IMU,Mag,Baro,Airspeed,DEM,W,\Delta t,\text{anchors}\}
$$

$$
\mathcal O_N=
\{\hat{\mathbf r},\hat{\mathbf v},\hat\psi,\Sigma_N,Q_N,V_N,R_N\}
$$

The purpose of twin:

$$
\boxed{
J_N:\;
\min
\left(
e_{nav}+e_{drift}+U_N
\right)
}
$$

**\(DT_N\)**: Twin navigation estimator to estimate position, speed and heading without direct dependence on GNSS.
**\(\hat{\mathbf r}\)**: Estimate the position of the means in frame navigation.
**\(\hat{\mathbf v}\)**: Estimated ground speed of the means.
**\(\hat\psi\)**: Estimating the heading of the means.
**\(\Sigma_N\)**: covariance uncertainty estimate navigation.
**\(e_{nav}\)**: Estimated navigation error.
**\(e_{drift}\)**: Cumulative drift estimates position.

---

### Twini WingMPET

$$
\mathcal I_W
\rightarrow
DT_W
\rightarrow
\mathcal O_W
$$

$$
\mathcal I_W=
\{\mathbf r,\mathbf V_a,\mathbf W,DEM,Obstacle,
Aircraft,Energy,Target\}
$$

$$
\mathcal O_W=
\{
\mathbf r^+,
\mathbf V_g,
T_f,
E_f,
C_f,
F_f,
J_W
\}
$$

The purpose of twin:

$$
\boxed{
J_W:
\min
\left(
w_EE_f+
w_TT_f+
w_RRisk_f+
w_PPath_f
\right)
}
$$

Under:

$$
Feasible=1
$$

**\(DT_W\)**: Mechanical twini flies for route prediction, time, energy and feasibility.
**\(\mathbf r^+\)**: The predicted location state in the next step.
**\(\mathbf V_a\)**: Air velocity vector.
**\(\mathbf V_g\)**: Grounded velocity vector.
**\(T_f\)**: Time required for the path or segment.
*\(E_f\)*: The energy required for flight.
**\(C_f\)**: Clearance relative to terrain/obstacle.
**\(F_f\)**: Index of flight feasibility.
**\(J_W\)**: Mechanical cost/time/energy function of the path.

---

### Twin MicroMetTwin

$$
\mathcal I_C
\rightarrow
DT_C
\rightarrow
\mathcal O_C
$$

$$
\mathcal I_C=
\{
Lat,Lon,h,t,DEM,Forecast
\}
$$

$$
\mathcal O_C=
\{
T,RH,p,\rho,
\mathbf W_{ENU},
\nabla\mathbf W,
\dot{\mathbf W}
\}
$$

The purpose of twin:

$$
\boxed{
J_C^{climate}:
\min e_{microclimate}
}
$$

*\(DT_C\)*: Climatic twini to estimate local environmental conditions at the desired location and time.
**\(T\)**: Local air temperature.
**\(RH\)**: Local relative humidity.
**\(p\)**: Local air pressure.
**\(\rho\)**: Local air density.
**\(\mathbf W\)**: Local 3D wind vector.
**\(\nabla\mathbf W\)**: Spatial gradient of the wind field.
**\(\dot{\mathbf W}\)**: Temporal change of wind field.

---

## Standard Packet Output Layer 2

Each twin has its output in the form of:

$$
\boxed{
\mathcal P_i(t)=
\{
X_i,U_i,Q_i,V_i,R_i,t_i,S_i
\}
}
$$

It delivers.

**\(X_i\)**: state and physical output of twin \(i\).
**\(U_i\)**: Uncertainty or covariance output.
**\(Q_i\)**: Data quality or estimate.
**\(V_i\)**: Data validity status.
**\(R_i\)**: reliability twin or observation.
**\(t_i\)**: Data timestamp.
**\(S_i\)**: provenance and semantic metadata source.

---

# Layer 3 — Fused Dynamic N-Twin Network

The 3 layer takes packets of all twins, converts them into shared space, builds network topology and couplings, evaluates multi-domain compatibility in CoC, and then coordinates network behavior with three Fast/Meso/Slow scales.

$$
\boxed{
\{\mathcal P_i\}
\rightarrow
L3.1
\rightarrow
L3.2
\rightarrow
L3.3
\rightarrow
\mathcal O_{L3}
}
$$

---

# Layer 3.1 — Alignment & Shared Trans-Domain State

In 3.1, heterogeneous twins packets are matched in terms of time, unit, frame, semantics, uncertainty and freshness and become the common state of the Trans-Domain.

$$
\boxed{
\mathcal P_i
\rightarrow
TDOC
\rightarrow
Alignment
\rightarrow
STD(t)
}
$$

$$
STD(t)=
\{
\bar X_i,
\bar U_i,
\bar Q_i,
\bar V_i,
\bar R_i
\}_{i=1}^{N}
$$

**TDOC**: Single standard converter/converter, frame, semantic and uncertainty between domains.
**Alignment**: Time, semantic and coordinate alignment of packets.
**\(STD(t)\)**: Shared Trans-Domain State or common and canonical view of the entire network.
**\(\bar X_i\)**: state twin after canonicalization.
**\(\bar U_i\)**: Uncertainty is standardized.
**\(\bar Q_i\)**: Standardized quality.
**\(\bar V_i\)**: Standardized validity.
**\(\bar R_i\)**: Standardized reliability.

The purpose of 3.1:

$$
\boxed{
J_{3.1}:
\min
E_{unit,frame,time,semantic}
}
$$

---

# Layer 3.2 — Dynamic N-Twin Network & CoC

In 3.2 twins are linked together as a weighted dynamic graph; the trust weight of each twin, active topology, typed couplings and set common limits, and the Center of Consistency calculates the network agreement.

$$
STD
\rightarrow
W
\rightarrow
G
\rightarrow
K
\rightarrow
\Phi
\rightarrow
CoC
$$

Or:

$$
\boxed{
STD
\rightarrow
\{W,G,K,\Phi\}
\rightarrow
C^*
\rightarrow
J_C
}
$$

### Weight of Twin

$$
W(t)=
\{w_1,\ldots,w_N\}
$$

**\(w_i\)**: The extent of network epistemic trust in twiny \(i\).

---

### topology

$$
G(t)=
(\mathcal V,\mathcal E,A)
$$

**\(\mathcal V\)**: The set of active twins.
**\(\mathcal E\)**: The set of active edges.
**\(A=[a_{ij}]\)**: The active/disabled coupling matrix.

---

### coupling

$$
K_{ij}=
\{
K_{ij}^{D},
K_{ij}^{M},
K_{ij}^{S},
K_{ij}^{E},
K_{ij}^{O},
K_{ij}^{C}
\}
$$

**\(K^{D}\)**: Data coupling.
**\(K^{M}\)**: Model coupling.
**\(K^{S}\)**: coupling state.
**\(K^{E}\)**: coupling error error.
**\(K^{O}\)**: Objective coupling.
**\(K^{C}\)**: Coupling Control Control.

---

### The transformation operator

$$
\Phi_{ij}:
\mathcal X_i
\rightarrow
\mathcal X_j
$$

**\(\Phi_{ij}\)**: Valid physical/semantic mapping from twin \(i\) output to twin \(j\) input.

---

# Center of Consistency

$$
\boxed{
C^*(t)
=
\arg\min_C
\sum_i
w_i
\|
P_i(X_i)-C
\|^2
}
$$

**\(C^*\)**: The common state most compatible with the evidence of all twins.
**\(P_i\)**: Projection outputs twin \(i\) to CoC common space.

The extent of inconsistency:

$$
\boxed{
J_C=
\sum_i
w_i
\|
P_i(X_i)-C^*
\|^2
}
$$

**\(J_C\)**: mismatch or network incompatibility fee.

Common constraint of the three Twins:

$$
\boxed{
\mathbf V_g^{MESA}
-
\mathbf V_a^{Wing}
-
\mathbf W^{Climate}
=
0
}
$$

The purpose of 3.2:

$$
\boxed{
J_{3.2}:
\min J_C
+
\min Risk
+
\max Stability
}
$$

---

# Layer 3.3 — Multi-rate Coordination

The 3.3 layer manages network behavior on three timescales: Fast, Meso, and Slow; coordinates current state, multifast meso aggregation and comparison with CRP/SARG, and Slow sets long-term network behavior and policy envelopes.

$$
\boxed{
Fast
\rightarrow
Meso
\rightarrow
Slow
\rightarrow
Fast
}
$$

---

## Fast Loop

$$
\boxed{
\mathcal L_F:
STD_k
\rightarrow
W_k
\rightarrow
G_k
\rightarrow
K_k
\rightarrow
CoC_k
\rightarrow
e_k^{fast}
}
$$

Goal Fast:

$$
\boxed{
J_F:
\min
\{
J_C,
Risk,
StateError
\}
}
$$

By maintaining:

$$
Stability=1
$$

**\(e_k^{fast}\)**: Full network record in Fast tick number \(k\).
Fast Loop**: Quick reaction loop for current state, coupling, consistency, and risk.

In the current configuration:

$$
\boxed{\Delta t=1s}
$$

---

## Fast → Meso aggregation

$$
\boxed{
E_m^{agg}
=
\mathcal A_M
\left(
e_1^{fast},\ldots,e_M^{fast}
\right)
}
$$

In the current version:

$$
\boxed{M=3}
$$

So:

$$
\boxed{
3~Fast
\rightarrow
1~Meso
}
$$

*\(M\)*: The number of fast ticks required to form a Meso window.
**\(E_m^{agg}\)**: Statistical and behavioral summary of a Meso window.

Example of Aggregates:

$$
E_m^{agg}
=
\{
\bar X,\Sigma_X,
\bar W,\Sigma_W,
\bar K,
\bar J_C,
J_C^{max},
Trend,
Risk
\}
$$

**\(\bar X\)**: Average state in the window.
**\(\Sigma_X\)**: covariance change state.
**\(\bar W\)**: Average weight of twins.
**\(\bar K\)**: The average of couplings.
**\(\bar J_C\)**: Average mismatch.
**\(J_C^{max}\)**: Worst window mismatch.
**Trend**: The direction of mismatch change or network behavior.

---

# Meso Loop

$$
E_m^{agg}
\rightarrow
Context_m
\rightarrow
CRP
\rightarrow
SARG
\rightarrow
MRG
\rightarrow
g_m^{meso}
$$

**\(Context_m\)**: context extracted from aggregate Fast.
**CRP**: Context Reference Pattern to determine the current environment/condition cluster.
**SARG**: Scenario-Aware Reference Guidance to retrieve valid reference behavior.
**MRG**: Meso Reference Guidance to convert reference and deviation to temporary guidance.
**\(g_m^{meso}\)**: Short-term guidance used in later Fasts.

The choice of CRP:

$$
k_m^*
=
\arg\min_k
d_M(x_m,\mu_k,\Sigma_k)
$$

**\(k_m^*\)**: CRP cluster accepted for current context.

Selection of SARG:

$$
\boxed{
SARG^*
=
Select(r_m,s_m,k_m^*)
}
$$

**\(r_m\)**: Current regime.
**\(s_m\)**: Current phase/stage.
**\(SARG^*\)**: Valid reference same as regime/phase/CRP.

Meso's goal:

$$
\boxed{
J_M:
\min
\{
Deviation_{SARG},
Risk_m,
ConstraintViolation
\}
}
$$

---

# Meso → Slow aggregation

$$
\boxed{
E_q^{slow}
=
\mathcal A_S
(
E_{m_1}^{agg},
\dots,
E_{m_L}^{agg}
)
}
$$

In the current version:

$$
\boxed{L=2}
$$

So:

$$
\boxed{
2~Meso
\rightarrow
1~Slow
}
$$

And as a result:

$$
\boxed{
6~Fast
\rightarrow
2~Meso
\rightarrow
1~Slow
}
$$

---

# Slow Loop

$$
E_q^{slow}
\rightarrow
Knowledge_q
\rightarrow
Policy_q
\rightarrow
Envelope_q
\rightarrow
Fast
$$

$$
Knowledge_q=
\{
\bar W,
\bar K,
G,
\bar J_C,
J_C^{worst},
Risk,
Cost,
LCI,
CRPHist,
SARGDev
\}
$$

**\(Knowledge_q\)**: Long-term summary of network behavior in Slow window.
**\(LCI\)**: Dependency indicator/effect of hidden loops between multiple twins.
**\(CRPHist\)**: Distribution of observed CRPs.
**\(SARGDev\)**: Distance of actual behavior from SARG references.

policy:

$$
\Theta_q=
\{
G_q,
W_q^{bounds},
K_q^{bounds},
\epsilon_q,
Risk_q^{max},
Objective_q
\}
$$

**\(\Theta_q\)**: policy envelope network for future windows.
**\(G_q\)**: Authorized topology at Slow horizon.
**\(W_q^{bounds}\)**: Allowable weight range of Twins.
**\(K_q^{bounds}\)**: Allowed range of couplings.
**\(\epsilon_q\)**: consistency tolerance.
**\(Risk_q^{max}\)**: Authorized risk ceiling.
**\(Objective_q\)**: envelope network targets.

The goal of Slow:

$$
\boxed{
J_S:
\min
\{
LongTermRisk,
LongTermCost,
PersistentMismatch
\}
}
$$

With:

$$
\boxed{
\max Robustness
}
$$

---

# Path of Sustainable Change

Short term change:

$$
Meso
\rightarrow
Fast
$$

Sustainable change:

$$
\boxed{
Slow
\rightarrow
Layer~7
\rightarrow
Validation
\rightarrow
Commit_{safe}
\rightarrow
Fast
}
$$

**\(Commit_{safe}\)**: Permanently apply policy only after validation and authorization.

---

# Compact overview of 2 and 3 layer

$$
\boxed{
\begin{aligned}
&
\mathcal I_N
\rightarrow
MESA
\rightarrow
\mathcal P_N
\\
&
\mathcal I_W
\rightarrow
WingMPET
\rightarrow
\mathcal P_W
\\
&
\mathcal I_C
\rightarrow
MicroMet
\rightarrow
\mathcal P_C
\\[2mm]
&
\{\mathcal P_N,\mathcal P_W,\mathcal P_C\}
\\
&\downarrow
\\
&
TDOC
\rightarrow
STD
\rightarrow
W
\rightarrow
G
\rightarrow
K
\rightarrow
\Phi
\rightarrow
CoC
\\
&\downarrow
\\
&
Fast
\xrightarrow[\times3]{\mathcal A_M}
Meso
\xrightarrow[\times2]{\mathcal A_S}
Slow
\\
&\qquad\uparrow\hspace{31mm}\downarrow
\\
&\qquad
\text{next Fast guidance/policy}
\end{aligned}
}
$$

---

## Define one-line objective of each twin and each loop

| The component          | Symbol             | Target                                                                      |
| ------------ | ---------------- | ------------------------------------------------------------------------ |
| MESA-NAV     | \(DT_N\)         | Minimize navigation and drift errors with valid uncertainty.                     |
| WingMPET     | \(DT_W\)         | Find/evaluate the feasible flight state with the lowest route, time and energy costs. |
| MicroMetTwin | \(DT_C\)         | Provide the best local estimate of the environment and wind at the desired location/time.                |
| Layer 3.1    | \(L_{3.1}\)      | Remove unit/frame/time/semantic incompatibility between Twins.                       |
| Layer 3.2    | \(L_{3.2}\)      | Minimize network inconsistency and maintain valid topology/coupling.                 |
| Fast         | \(\mathcal L_F\) | Maintain consistency, risk and state coherence in real time.                         |
| Meso         | \(\mathcal L_M\) | Short-term deviation detection and temporary guidance generation with CRP/SARG.             |
| Slow         | \(\mathcal L_S\) | Set long-term network policy, boundaries, risk and topology.                      |
| CoC          | \(C^*\)          | Find the nearest common state compatible with the evidence of all Twins.             |
| TDOC         | \(\mathcal T\)   | Convert any signal cross-domain to single, comparable contract.              |
| CRP          | \(\mathcal C_k\) | Determine the current context cluster.                                              |
| SARG         | \(\mathcal S^*\) | Provide valid reference behavior for the current context/regime/stage.                  |
| MRG          | \(\mathcal G_M\) | Convert reference/deviation to short-term guidance.                         |

In this view, Layer 2 is the domain knowledge generator and Layer 3 does not make an actor decision**; Layer 3 adapts, combines, and coordinates multitwin knowledge across three time scales to make prediction/decision at higher layers based on reliable state.

