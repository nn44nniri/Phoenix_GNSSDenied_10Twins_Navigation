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


# Layer 4 — Prediction + What-if Simulation + Optimization

The 4 layer receives an atomic, co-copy and valid snapshot of the 3 layer and, without directly changing the actual state of the network, creates a limited set of possible futures, evaluates them in terms of dynamics, uncertainty, consistency, capability, risk, and multiple targets, and finally produces a traceable set of Pareto candidates and, if possible, full-fidelity-verified candidates for the higher decision layer.

$$
\boxed{
\mathcal I_{4,k}^{E}
\rightarrow
Prediction
\rightarrow
What\!-
if
\rightarrow
Robust/UQ/CoC
\rightarrow
Feasibility
\rightarrow
MultiObjective/Pareto
\rightarrow
Verification
\rightarrow
\mathcal Y_{4,k}^{E}
}
$$

The general purpose of the 4 layer:

$$
\boxed{
J_{L4}:
\text{Production of the Future feasible, robust, uncertainty-aware and network-consistent}
}
$$

With the fundamental adverb:

$$
\boxed{
Layer~4
=
Predict/Evaluate/Optimize/Verify
\neq
Actuate/Commit
}
$$

---

## Atomic Input Contract Layer 3 → Layer 4

Layer 4 does not create a network from scratch; it consumes state, trust, topology, coupling, CoC, uncertainty, guidance, and constraints established in Layer 3 as the initial prediction conditions.

$$
\boxed{
\mathcal I_{4,k}^{E}
=
\{
STD_k,
C_k^*,
J_{C,k},
W_k,
K_k,
G_k,
\mu_k,
\Sigma_k^{TD},
\Gamma_k,
\mathcal B_k,
\chi_k,
\mathcal S_{dyn,k},
v_k,
t_k,
h_k
\}
}
$$

**\(STD_k\)**: Shared Trans-Domain State stabilized invocation number \(k\).
**\(C_k^*\)**: Center of current network consistency at the beginning of the prediction.
**\(J_{C,k}\)**: Mismatch or current network incompatibility cost.
**\(W_k\)**: Epistemic/trust twins weights of Layer 2.
**\(K_k\)**: Active couplings between twins.
**\(G_k\)**: Active N-Twin network topology.
**\(\mu_k\)**: current consistency/admissibility margin.
**\(\Sigma_k^{TD}\)**: Uncertainty common trans-domain input Layer 4.
**\(\Gamma_k\)**: Valid guidance generated in Layer 3.3.
**\(\mathcal B_k\)**: Envelope the current constraint.
**\(\chi_k\)**: Current network/mission context.
**\(\mathcal S_{dyn,k}\)**: Dynamic stability status declared by Layer 3.
**\(v_k\)**: Immutable version of snapshot.
**\(t_k\)**: timestamp basis of invocation.
**\(h_k\)**: Hash snapshot content for integrity and provenance.

All scenarios in an invocation should start from the same version/time boundary:

$$
\boxed{
v(s)=v_k,
\qquad
t_0(s)=t_k,
\qquad
\forall s\in\mathfrak S_{4,k}
}
$$

If the hash/version/time boundary is not valid, the prediction should not be implemented.

---

# Layer 4 Main Chain of Computing

Layer 4 compact formalism is:

$$
\boxed{
\begin{aligned}
\mathcal I_{4,k}
&\rightarrow
Atomic~Snapshot\\
&\rightarrow
Reduced~What\!-
if~Scenarios\\
&\rightarrow
(\widehat W,\widehat K,\widehat G)\\
&\rightarrow
qLPV/Tube~Prediction\\
&\rightarrow
(\widehat\mu_X,\widehat\Sigma_X)\\
&\rightarrow
(\widehat C^*,\widehat J_C,\widehat\mu)\\
&\rightarrow
Feasible/Chance\!-
Safe\\
&\rightarrow
Pareto\\
&\rightarrow
ROM~Screening\\
&\rightarrow
Selective~Full\!-
Fidelity~Verification\\
&\rightarrow
Candidate~Registry.
\end{aligned}
}
$$

---

## 4.1 — Discrete Topology / What-if Scenario Generation

Layer 4 makes hypothetical limited and admissible changes in action, disturbance, degradation, and topology; these changes are for prediction only and do not commit actual network topology.

$$
\boxed{
(G_k,W_k,K_k)
\rightarrow
\mathfrak S_{4,k}
\rightarrow
\mathfrak S_{4,k}^{red}
}
$$

**\(\mathfrak S_{4,k}\)**: Raw set of what-if scenarios.
**\(\mathfrak S_{4,k}^{red}\)**: Reduced set of scenes under the Edge budget.
**DFA topology**: Limiting allowed topology transitions to prevent invalid modes.
**Scenario reduction**: Remove duplicate/underrated scenarios without removing the original uncertainty envelope and risk.

Goal:

$$
\boxed{
J_{scenario}:
\min ComputationalLoad
\quad
\text{With the preservation coverage Requirement}
}
$$

---

## 4.2 — Trust and Coupling Forecast

Layer 4 predicts the possible future of trust and coupling; the resulting values are hypothetical and do not replace \(W_k\) and \(K_k\) committed.

$$
W_k
\rightarrow
\mathcal T_W
\rightarrow
\widehat W_{k+1:k+H}
$$

$$
K_k
\rightarrow
\mathcal T_K
\rightarrow
\widehat K_{k+1:k+H}
$$

**\(\mathcal T_W\)**: trust style predictor based on Discounted Beta.
**\(\mathcal T_K\)**: Estimator/predictor coupling based on Forgetting-Factor RLS.
**\(\widehat W\)**: Predicted trust weights on horizon.
**\(\widehat K\)**: Predicted couplings in Horizon.

Goal:

$$
\boxed{
J_{WK}:
\min
\left(
Error_{trust}+Error_{coupling}
\right)
}
$$

---

## 4.3 — Network-Augmented qLPV Predictor

The Layer 4 style dynamic core predicts the future state with the qLPV model and keeps the network state, context, action, and coupling effect inside the horizon.

$$
\boxed{
\Xi_k,
\mathcal S_s,
\widehat W,
\widehat K,
\widehat G
\rightarrow
\mathcal P_{qLPV}
\rightarrow
\widehat\Xi_{s,0:H}
}
$$

**\(\Xi_k\)**: Mixed state physical + network at the beginning of prediction.
**\(\widehat\Xi_{s,0:H}\)**: Predicted trajectory of scenario No. \(s\).
**qLPV**: Quasilinear Parameter-Varying Model for bounded-compute prediction.

---

## 4.4 — Robust Tube Prediction

To retrofit the prediction to the disturbance and the model mismatch, the nominal trajectory is kept inside the allowed tube and the terminal/admissibility conditions are checked.

$$
\boxed{
\widehat\Xi^{nom}
\rightarrow
\mathcal T_{tube}
\rightarrow
\widehat\Xi^{robust}
}
$$

**\(\mathcal T_{tube}\)**: Tube qLPV-MPC for constraint tightening and robust prediction.
**Tube**: The allowable area around the nominal trajectory that covers uncertainty/disturbance.

Goal:

$$
\boxed{
J_{tube}:
\min WorstCaseDeviation
\quad
\text{By maintaining strict restraints}
}
$$

---

## 4.5 — Uncertainty Quantification

Uncertainty The Layer 3 entry is propagated on the horizon so that each candidate has an uncertain profile in addition to the traceory.

$$
\boxed{
(\mu_k,\Sigma_k^{TD})
\rightarrow
\mathcal U_C
\rightarrow
(\widehat\mu_{s,\ell},\widehat\Sigma_{s,\ell})
}
$$

**\(\mathcal U_C\)**: Square-Root Cubature UQ.
**\(\widehat\mu_{s,\ell}\)**: Average predicted state in the \(s\) scenario and \(\ell\) step.
**\(\widehat\Sigma_{s,\ell}\)**: predicted covariance in the same stride.

Goal:

$$
\boxed{
J_{UQ}:
\min
\sum_{\ell}
\operatorname{tr}(\widehat\Sigma_{s,\ell})
}
$$

---

## 4.6 — Predicted Center of Consistency

Layer 4 does not only predict physical trajectory; the future consistency of the network is also evaluated for each scenario.

$$
\boxed{
\widehat\Xi_{s,\ell}
\rightarrow
\mathcal C_{WLS}
\rightarrow
\{
\widehat C_{s,\ell}^*,
\widehat J_{C,s,\ell},
\widehat\mu_{s,\ell}
\}
}
$$

**\(\mathcal C_{WLS}\)**: Weighted Least Squares style evaluator for Center of Consistency.
**\(\widehat C^*\)**: Center of Predicted Consistency.
**\(\widehat J_C\)**: Predicted inconsistency.
**\(\widehat\mu\)**: Predicted consistency/admissibility margin.

Goal:

$$
\boxed{
J_{cons}:
\min
\sum_{\ell=0}^{H}
\gamma^\ell
\widehat J_{C,s,\ell}
}
$$

---

## 4.7 — Feasibility and Chance Constraints

Each candidate must meet both the strict limits and the probability of violating the risk bound.

$$
\boxed{
F_s=1
\qquad
\land
\qquad
\widehat P_{viol,s}
\le
\alpha_{risk}
}
$$

**\(F_s\)**: Hard escenario \(s\) feasibility index.
**\(\widehat P_{viol,s}\)**: Estimated probability of contraint violation.
**\(\alpha_{risk}\)**: ceiling allowable violation probability.

Goal:

$$
\boxed{
J_{safe}:
\min Risk
+
\min ConstraintViolation
}
$$

---

# Multiple Purpose Vector Layer 4

Layer 4 does not have a single objective; each candidate is evaluated in a seven-objective space:

$$
\boxed{
\mathbf J_s
=
[
J_{mission},
J_{time},
J_{energy},
J_{risk},
J_{unc},
J_{cons},
J_{margin}
]^T
}
$$

**\(J_{mission}\)**: Cost of deviating the mission's purpose/requirements.
**\(J_{time}\)**: The projected time cost.
**\(J_{energy}\)**: Projected energy costs.
**\(J_{risk}\)**: The cost of physical/operational risk.
**\(J_{unc}\)**: Cumulative Uncertainty Cost.
**\(J_{cons}\)**: Cost of trans-domain/network incompatibility.
**\(J_{margin}\)**: Cost of consistency/admissibility margin drop.

The goal is multi-criteria:

$$
\boxed{
\mathcal P^*
=
ND
\left\{
\mathbf J_s:
F_s=1,
\widehat P_{viol,s}\le\alpha_{risk}
\right\}
}
$$

**\(ND\)**: Non-dominated points extraction operator.
**\(\mathcal P^*\)**: The set of Pareto candidates.

---

# POD-DEIM / ROM Screening

To keep online spending limited, candidates are first checked with the drop-order model, and only valid candidates enter the costly shortlist.

$$
\boxed{
\mathcal P^*
\rightarrow
\mathcal R_{ROM}
\rightarrow
\mathcal C_{pre}
}
$$

**POD**: Reduce dimension state with valid offline basis.
**DEIM**: Reduce the cost of nonlinear terms.
**\(\mathcal R_{ROM}\)**: surrogate decreasing the order of Layer 4.
**\(\mathcal C_{pre}\)**: Shortlist of candidates passed through screening.

---

# Selective Full-Fidelity Verification

Only a limited number of top candidates, if there is a valid budget and runtime, are checked with the full-fidelity model.

$$
\boxed{
\mathcal C_{pre}
\rightarrow
Select_{k_{FF}}
\rightarrow
\mathcal V_{FF}
\rightarrow
\mathcal C_{verified}
}
$$

Candidates are only verified when the capability, risk, consistency, and difference of full-fidelity objectives with surrogate within the bounds are allowed.

$$
\boxed{
V_s^{FF}=1
\Rightarrow
F_s^{FF}=1,
\quad
P_{viol,s}^{FF}\le\alpha_{risk},
\quad
\Delta J_s\le\epsilon_J
}
$$

**\(k_{FF}\)**: Maximum number of full-fidelity candidates under a runtime budget.
**\(V_s^{FF}\)**: The actual verification indicator of candidate.
**\(\mathcal C_{verified}\)**: The set of full-fidelity-verified candidates.

If full-fidelity is not implemented:

$$
\boxed{
candidate\_verified=false
}
$$

And ROM or qLPV prediction should not be introduced as actual verification.

---

# Candidate Registry and Provenance

For each candidate, its relationship must be traceable to snapshot, scenario, model, solver, objective, capability, and verification.

$$
\boxed{
Candidate_s
\rightarrow
\pi_s
\rightarrow
Registry
}
$$

**\(\pi_s\)**: Provenance full candidate number \(s\).
**Registry**: Versioned and traceable record of all Layer 4 candidates.

---

# Official Layer 4 output

$$
\boxed{
\mathcal Y_{4,k}^{E}
=
\left\{
\mathcal P_k^*,
\mathcal C_k^{verified},
\mathcal T_k^{pred},
\mathcal R_k^{risk},
\mathcal U_k^{pred},
\mathcal N_k^{pred},
\Pi_k,
v_k,
h_k
\right\}
}
$$

The projected network state also includes:

$$
\boxed{
\mathcal N_k^{pred}
=
\{
\widehat W,
\widehat K,
\widehat G,
\widehat C^*,
\widehat J_C,
\widehat\mu
\}_{0:H}
}
$$

It is.

**\(\mathcal P_k^*\)**: Pareto candidates invoking \(k\).
**\(\mathcal C_k^{verified}\)**: Candidates with full-fidelity verification are valid.
**\(\mathcal T_k^{pred}\)**: Predicted trajectories.
**\(\mathcal R_k^{risk}\)**: risk profiles of prediction.
**\(\mathcal U_k^{pred}\)**: Uncertainty of prediction profiles.
**\(\mathcal N_k^{pred}\)**: The future of network-level variables.
**\(\Pi_k\)**: The set of provenance records.

---

# Non-commitment and non-actuation principle

All predicted network state changes must remain hypothetical:

$$
\boxed{
(\widehat W,\widehat K,\widehat G)
\neq
(W^{commit},K^{commit},G^{commit})
}
$$

And:

$$
\boxed{
Layer~4
\not\rightarrow
Actuator
}
$$

Thus Layer 4 does not produce a final executable decision, actuator command, or stable change topology/weight/coupling**; its output is predictive and candidate evidence for Layer 5/Decision.

---

# Bound-Compute Policy

Layer 4 to run Edge, cardinality limits online computing:

$$
\boxed{
H\le H_{max},
\quad
N_R\le N_R^{max},
\quad
|\mathcal G^{reach}|\le N_G^{max},
\quad
k_{FF}\le k_{FF}^{max}
}
$$

In a CPU shortage, only the complexity is reduced; constraints of safety, validity, and risk should not be weakened.

$$
\boxed{
Budget_{CPU}\downarrow
\Rightarrow
Complexity\downarrow
\quad
\not\Rightarrow
SafetyBounds\downarrow
}
$$

---

# Compact overview of 2, 3 and 4 layers

$$
\boxed{
\begin{aligned}
&\mathcal I_i
\rightarrow
DT_i
\rightarrow
\mathcal P_i
\qquad i\in\{N,W,C\}
\\[1mm]
&\{\mathcal P_i\}
\rightarrow
L3.1
\rightarrow
STD
\rightarrow
L3.2
\rightarrow
\{W,G,K,C^*,J_C\}
\\
&\hspace{31mm}\downarrow
\\
&L3.3:
Fast
\rightarrow
Meso
\rightarrow
Slow
\rightarrow
Atomic~Network~Snapshot
\\
&\hspace{31mm}\downarrow
\\
&Layer~4:
Snapshot
\rightarrow
What\!-
if
\rightarrow
Prediction
\rightarrow
UQ/CoC
\rightarrow
Feasibility
\rightarrow
Pareto
\rightarrow
Verification
\\
&\hspace{31mm}\downarrow
\\
&\mathcal Y_4
\rightarrow
Layer~5/Decision
\end{aligned}
}
$$

In this chain:

$$
\boxed{
Layer~2=Domain~Knowledge
}
$$

$$
\boxed{
Layer~3=Cross\!-
Domain~Fusion+Consistency+Coordination
}
$$

$$
\boxed{
Layer~4=Prediction+What\!-
if+Optimization+Verification
}
$$

---

## Define one-line Core Objectives and Tasks Layer 4

| The component | Symbol | Goal/Task |
| --- | --- | --- |
| Atomic Input Gate | \(\mathcal V_{snap}\) | Prevent prediction on incompatible snapshot, multi-version, or off-boundary synchronization. |
| Topology DFA | \(\mathcal D_G\) | Limit what-if topology to accessible and authorized transitions. |
| Scenario Reduction | \(\mathcal R_S\) | Reduce the number of scenarios without removing essential uncertainty/risk coverage. |
| Trust Predictor | \(\mathcal T_W\) | Predict \(W\) on horizon without committing network weights. |
| Coupling Predictor | \(\mathcal T_K\) | Predict \(K\) on horizon with style adaptation. |
| qLPV Predictor | \(\mathcal P_{qLPV}\) | Predict future physical state and network-aware at bounded cost. |
| Tube Predictor | \(\mathcal T_{tube}\) | Robust trajectory and tightening restraints against disturbance/model error. |
| Uncertainty Engine | \(\mathcal U_C\) | Release mean/covariance and keep uncertain profile each candidate. |
| Predicted CoC | \(\mathcal C_{WLS}\) | Forecast \(C^*\), \(J_C\) and consistency margin on horizon. |
| Feasibility Engine | \(\mathcal F_C\) | Rejection of candidates in violation of hard/chance constraints. |
| Multi-Objective Engine | \(\mathcal M_O\) | Assess mission/time/energy/risk/uncertainty/consistency/margin. |
| Pareto Engine | \(\mathcal P^*\) | Extract non-dominated trade-offs between conflicting targets. |
| POD-DEIM ROM | \(\mathcal R_{ROM}\) | Fast sifting of candidates with order reduction model. |
| Full-Fidelity Verification | \(\mathcal V_{FF}\) | Limited validation of top candidates with full model if budget is present. |
| Candidate Registry | \(\mathcal P_R\) | Record traceable snapshot/scenario/model/objective/verification of each candidate. |
| Layer 4 Output | \(\mathcal Y_4\) | Deliver predicted and verified candidates to Layer 5 without actualization/commit. |

---

# Summing up the 4 layer

Layer 4 transforms the compatible and atomistic input of Layer 3 into *limited and evaluable futures*. It simultaneously predicts physical trajectory, uncertainty, trust, coupling, topology, CoC, risk, feasibility and multiple targets in Horizon; then extracts non-dominated candidates, if possible, with full fidelity, revalidation and complete proofing to Layer 5.

Thus the final role of the three layers compactly is:

$$
\boxed{
Layer~2
\rightarrow
\text{Production of expert knowledge of twins}
}
$$

$$
\boxed{
Layer~3
\rightarrow
\text{Alignment, fusion, network consistency And the harmony of the multifarious}
}
$$

$$
\boxed{
Layer~4
\rightarrow
\text{Prediction, What-if, Optimization, UQ, Pareto and Verification}
}
$$

And the architectural boundary is preserved:

$$
\boxed{
Layer~4
\not\rightarrow
Actuator,
\qquad
Layer~4
\not\rightarrow
Commit(W,K,G)
}
$$
---

# 5 layer — Decision / Recommendation / Control Action

The 5 layer receives the traceable and atomized output of the 4 layer, and selects the applicable option** from pre-generated and evaluated candidates**. It does not generate new Pareto front, does not replicate the full-fidelity simulation of the 4 layer, and does not directly commit topology, trust weight, or network coupling; its function is to convert the predicted layer 4 evidence to **Recommendation → Decision → ControlAction** under risk, uncertainty, consistency, safety, governance, and actor constraints.

$$
\boxed{
\mathcal Y_{4,k}
\rightarrow
Contract/Integrity
\rightarrow
Admissibility
\rightarrow
ERA\!-
qLPV\!-
MPC
\rightarrow
Decision
\rightarrow
Safety/RTA
\rightarrow
\mathcal O_{5,k}
}
$$

The overall goal of Layer 5:

$$
\boxed{
J_{L5}:
\text{Select and issue the safest applicable decision among the candidatethe Accredited Layer 4}
}
$$

With the basic boundary:

$$
\boxed{
Layer~5
=
Decide/Authorize/Safety\!-
Filter/Package
\neq
ParetoGeneration/NetworkCommit/ModelRetraining
}
$$

---

## Input Contract Layer 4 → Layer 5

Layer 5's main input is a combination of Pareto candidates, full-fidelity-verified candidates, trajectory, risk, uncertainty, network futures, provenance, snapshot identity, and guidance:

$$
\boxed{
\mathcal I_{5,k}
=
\left\{
\mathcal P_k^*,
\mathcal C_k^{FF},
\mathcal T_k^{pred},
\mathcal R_k^{risk},
\mathcal U_k^{pred},
\mathcal N_k^{pred},
\Pi_k,
v_k,h_k,t_k,
\Gamma_k,
\Theta_{5,k},
M_k^{op}
\right\}
}
$$

Which:

$$
\boxed{
\mathcal N_k^{pred}
=
\{
\widehat W,
\widehat K,
\widehat G,
\widehat C^*,
\widehat J_C,
\widehat\mu
\}_{0:H}
}
$$

**\(\mathcal P_k^*\)**: The set of non-dominated/Pareto candidates generated in Layer 4.

**\(\mathcal C_k^{FF}\)**: Candidates with valid full-fidelity verification.

**\(\mathcal T_k^{pred}\)**: Predicted trajectories of candidates.

**\(\mathcal R_k^{risk}\)**: Risk profile of each candidate.

**\(\mathcal U_k^{pred}\)**: profile unknown of any candidate.

*\(\mathcal N_k^{pred}\)*: The projected future of network trust, coupling, topology, and consistency.

**\(\Pi_k\)**: Provenance related to prediction/candidates.

**\(v_k,h_k,t_k\)**: version, hash and timestamp snapshot basis of decision.

**\(\Gamma_k\)**: Valid guidance generated in Layer 3.3/MRG.

**\(\Theta_{5,k}\)**: Current policy Decision Layer 5.

**\(M_k^{op}\)**: Layer 5 current operating mode.

In the current implementation, lifecycle and knowledge state are also added to this entry, including `OFFLINE_SE/ONLINE_JSBSIM`, episode ID, SETD-KStore, environment status, CRP/SARG/TEP references, and Phoenix validation status.

---

# 5.1 — Contract / Integrity / Freshness Gate

Layer 5 will only enter the candidate when the Layer 4 convention, version, hash, timestamp, and freshness are valid.

$$
\boxed{
\mathcal I_{5,k}
\rightarrow
ContractCheck
\rightarrow
IntegrityCheck
\rightarrow
FreshnessCheck
\rightarrow
\mathcal C_k^{CI}
}
$$

**\(\mathcal C_k^{CI}\)**: Candidates that have passed contract/integrity/freshness.

Goal:

$$
\boxed{
J_{CI}:
\min
\{VersionMismatch,HashMismatch,Staleness\}
}
$$

If the snapshot expires, multiversion or hash is invalid, normal execution is stopped and fallback is enabled.

---

# 5.2 — Candidate Registry and Admissibility

Candidate Registry maintains each candidate's relationship with snapshot, prediction, objectives, verification, risk, uncertainty and proof. Admissibility Engine then passes only candidates that pass all the necessary gates.

$$
\boxed{
A_c^{adm}
=
A_c^{CI}
A_c^{base}
A_c^{net}
A_c^{risk}
A_c^{unc}
A_c^{tail}
}
$$

And:

$$
\boxed{
\mathcal C_{5,k}^{adm}
=
\{c:A_c^{adm}=1\}
}
$$

### Verification and feasibility

$$
\boxed{
A_c^{base}
=
\mathbf 1[F_c=1\land V_c^{FF}=1]
}
$$

**\(F_c\)**: Feasibility hard candidate.

**\(V_c^{FF}\)**: True full-fidelity verification; ROM/qLPV is purely prediction and does not replace this verification.

### Network consistency

$$
\boxed{
J_{C,c}^{peak}
=
\max_{\ell}\widehat J_{C,c,\ell},
\qquad
\mu_c^{min}
=
\min_{\ell}\widehat\mu_{c,\ell}
}
$$

The candidate is network-admissible only if the inconsistency is lower than the allowable ceiling and the consistency/stability margin is higher than the allowable minimum.

### Risk and uncertainty

$$
\boxed{
P_{viol,c}\le\alpha_{risk}
}
$$

$$
\boxed{
U_c^{agg}
=
\frac{1}{H+1}
\sum_{\ell=0}^{H}
tr(\Sigma_{c,\ell})
\le
U_{max}^{decision}
}
$$

**\(P_{viol,c}\)**: Probability of contraint violation.

**\(U_c^{agg}\)**: Uncertainty cumulative candidate on horizon.

In profiles where tail-risk is active, CVaR must also remain below the policy bound.

The purpose of Admissibility:

$$
\boxed{
J_{adm}:
\text{Delete candidateInvalid before optimization/selection Expensive}
}
$$

---

# 5.3 — Trust Weight, Decision Weight and Guidance

The weight of epistemic twins is not the same as the weight of the decision objectives:

$$
\boxed{
W^{epi}
\neq
\beta^{dec}
}
$$

**\(W^{epi}\)**: The degree of network trust in evidence twins, mainly comes from Layer 2/3.

**\(\beta^{dec}\)**: Weight of Layer 5 decision targets.

Meso/Slow loops Guidance only set policy and decision weights within the allowable range and does not have the right to directly commit \(G,W,K\):

$$
\boxed{
\beta_{k}^{dec,+}
=
\Pi_{\mathcal B_\beta}
\left(
\beta_k^{dec}
+
B_Mg_k^{meso}
+
B_Sg_k^{slow}
\right)
}
$$

Knowledge/guidance:

$$
\boxed{
CRP+SARG
\rightarrow
MRG
\rightarrow
\Gamma_k
\rightarrow
\{\beta_k^{dec},Constraints,\Theta_{5,k}\}
}
$$

In online, any stable policy modification is accepted only as bounded, versioned and after authorization of Layer 7; Layer 5 itself does not perform model retraining.

---

# 5.4 — ERA-qLPV-MPC and Phoenix Actuator-Aware Correction

The Layer 5 kernel uses trajectory verified Layer 4 as the nominal reference and applies the limited correction qLPV-MPC to the candidate if the calibrated model exists; this kernel does not generate a new Pareto candidate.

$$
\boxed{
\widehat x_c
\rightarrow
qLPV/Tube~Correction
\rightarrow
u_c^{qLPV}
}
$$

For Phoenix, the executable command is defined at the pilot-domain level:

$$
\boxed{
\nu_{PHX}
=
[a,e,t,r]^T
}
$$

But real physical actuators are only:

$$
\boxed{
Actuators_{PHX}
=
\{
\delta_L,
\delta_R,
\eta_L,
\eta_R
\}
}
$$

**\(a\)**: aileron logical command in pilot-domain.

**\(e\)**: logical elevator command in pilot-domain.

**\(t\)**: Throttle command.

**\(r\)**: rudder/yaw command in pilot-domain.

**\(\delta_L,\delta_R\)**: Two physical elevon left and right.

**\(\eta_L,\eta_R\)**: Two physical motor/propulsion channels.

The route to Phoenix implementation:

$$
\boxed{
\nu_{PHX}
\rightarrow
PT\_LIB
\rightarrow
ArduPlane~Mixer
\rightarrow
Servo/ESC
}
$$

Layer 5 does not write PWM/RPM directly. In the current profile, full-envelope transition, differential-thrust yaw, and non-zero correction qLPV are activated only when the corresponding calibration/validation evidence is available; otherwise the behavior is **fail-closed**.

The purpose of this section:

$$
\boxed{
J_{PHX}:
\text{Converting rational decision to command actuator-aware Without bypass They did autopilot/safety boundary}
}
$$

---

# 5.5 — Multi-Criteria Decision, Lexicographic, Sensitivity and Tie-Break

Layer 5 leverages existing Layer 4 objectives for the final decision and adds decision-specific costs such as control effort/sensitivity as needed:

$$
\boxed{
\mathbf J_c
=
[
J_{mission},
J_{time},
J_{energy},
J_{risk},
J_{unc},
J_{cons},
J_{margin},
J_{\Delta u},
J_{sens}
]^T
}
$$

Objectives are normalized before comparison:

$$
\boxed{
\widetilde J_{m,c}
=
\frac{J_{m,c}-J_m^{best}}
{J_m^{worst}-J_m^{best}+\varepsilon_J}
}
$$

Candidates are then ranked with lexicographic priorities and current policy; sensitivity is only implemented on Top-\(K\) to keep Edge costs limited.

$$
\boxed{
\mathcal C_{5,k}^{adm}
\rightarrow
Lexicographic~Rank
\rightarrow
Top\!-
K~Sensitivity
\rightarrow
TieBreak
\rightarrow
c^*
}
$$

**\(c^*\)**: Final choice candidate before safety/governance.

Goal:

$$
\boxed{
J_{decision}:
\min
\text{Mission/Time/Energy/Risk/Uncertainty/Consistency cost}
}
$$

No weakening of safety-critical constraints.

---

# 5.6 — Decision Confidence and Operational Mode

Decision confidence is separate from trust twins and states the degree of confidence in **current selection**:

$$
\boxed{
\rho_k^{dec}
=
\mathcal C_\rho
(Separation,Margin,Risk,Uncertainty,FF,Freshness,Sensitivity)
}
$$

With the invariant:

$$
\boxed{
\rho^{dec}
\neq
W^{epi}
\neq
R^{operational}
}
$$

Operation mode:

$$
\boxed{
M_k^{op}
\in
\{AUTO,SUPERVISED,ADVISORY,HOLD\}
}
$$

*AUTO*: Confidence, risk, authorization and safety are sufficient for automatic operation.

**SUPERVISED**: A decision requires human approval.

**ADVISORY**: Only recommendation is issued and commit actor is not allowed.

**HOLD**: There is no normal reliable/safety decision and the fallback path is activated.

---

# 5.7 — Breakdown of Recommendation, Decision and ControlAction

The three architectural objects are independent:

$$
\boxed{
\mathcal R_k^{rec}
\neq
\mathcal D_k
\neq
\mathcal A_k^{ctrl}
}
$$

$$
\mathcal R_k^{rec}
=
\{Rank,Scores,Tradeoff,Evidence\}
$$

$$
\mathcal D_k
=
\{decisionID,candidateID,M_k^{op},\rho_k^{dec},approval\}
$$

$$
\mathcal A_k^{ctrl}
=
\{u_{k|k},Targets,Constraints,\tau^{apply},\tau^{deadline}\}
$$

**\(\mathcal R_k^{rec}\)**: Explainable advice and no actuation requirement.

**\(\mathcal D_k\)**: Reasonable decision allowed.

**\(\mathcal A_k^{ctrl}\)**: Command object deliverable to execution boundary.

This separation makes the `ADVISORY` mode truly usable without the commit actor.

---

# 5.8 — Predictive Safety Filter, Runtime Assurance and Fallback

The qLPV output must pass through the independent Predictive Safety Filter before it runs:

$$
\boxed{
 u_k^{qLPV}
\rightarrow
PSF
\rightarrow
u_k^{PSF}
}
$$

So that state and input remain in secure sets:

$$
\boxed{
x_\ell\in\mathcal X_{safe},
\qquad
u_\ell\in\mathcal U_{safe}
}
$$

Runtime Assurance then selects between the advanced controller and the baseline safe controller:

$$
\boxed{
u_k^{exec}
=
\begin{cases}
u_k^{PSF},&Gate_k^{RTA}=1\\
u_k^B,&Gate_k^{RTA}=0
\end{cases}
}
$$

Fallback ladder:

$$
\boxed{
lastSafe
\succ
conservative
\succ
hold
\succ
emergency
}
$$

Goal:

$$
\boxed{
SolverFailure\lor Infeasible\lor DeadlineMiss
\Rightarrow
SafeFallback
}
$$

Safety bounds are not weakened by a reduced CPU budget.

---

# 5.9 — Governance, Authorization and Provenance

Each decision must be reconstituted and auditable:

$$
\boxed{
\pi_k^{dec}
=
\{
decisionID,
candidateID,
v_k,h_k,
policyVersion,
modelSetID,
\beta_k^{dec},
\rho_k^{dec},
EvidenceType,
humanApprover,
t_k^{decision}
\}
}
$$

$$
\boxed{
EvidenceType
\in
\{simulation,reference,HIL,field\}
}
$$

**\(\pi_k^{dec}\)**: perfect provenance of decision.

**\(EvidenceType\)**: Type evidence basis decision; simulation confidence is not assumed to be identical with operational confidence.

The final authority must verify identity, policy, and authority at the same time.

---

# 5.10 — Read-Only Network, Receiving Horizon and Layer 5 contract → Layer 6

Layer 5 does not have the right to directly commit network variables:

$$
\boxed{
Commit_5(W)=Commit_5(K)=Commit_5(G)=0
}
$$

If MPC creates the following control sequence:

$$
\boxed{
\mathbf U_k^*
=
[u_{k|k}^*,u_{k+1|k}^*,\ldots,u_{k+H-1|k}^*]
}
$$

Only the first move is allowed to commit:

$$
\boxed{
u_k^{cmd}=u_{k|k}^*
}
$$

Official output for Layer 6:

$$
\boxed{
\mathcal O_{5,k}
=
\left\{
u_k^{cmd},
\mathcal A_k^{target},
\mathcal C_k^{exec},
\mathcal S_k^{safe},
\tau_k^{apply},
\tau_k^{deadline},
\rho_k^{dec},
\pi_k^{dec},
\nu_k
\right\}
}
$$

Normal Execution Condition:

$$
\boxed{
Gate_k^{FINAL}
=
A_k^{CI}
A_k^{ADM}
A_k^{VP}
Gate_k^{PSF}
Gate_k^{RTA}
A_k^{GOV}
=1
}
$$

Only in this case:

$$
\boxed{
\mathcal O_{5,k}
\rightarrow
Layer~6
}
$$

**\(\mathcal A_k^{target}\)**: Actuator targets logically/physically allowed.

**\(\mathcal C_k^{exec}\)**: Restriction of execution.

**\(\mathcal S_k^{safe}\)**: Safety/fallback policy bundled steering.

**\(\tau_k^{apply}\)**: Command validation start time.

**\(\tau_k^{deadline}\)**: command deadline/expiration.

Layer 6 continues to independently check device level safety, actor range, health, timing and acknowledgedgment; Safety Layer 5 does not replace execution safety Layer 6.

---

# 5.11 — Single-Episode Learning, KStore and Offline/Online Disaggregation

Layer 5 has two distinct lifecycle paths:

## OFFLINE_SE

$$
\boxed{
\{MESA\!-
NAV,WingMPET,Climate\}_{L2}
\rightarrow
L3
\rightarrow
L4
\rightarrow
L5
\rightarrow
\mathcal A_2^{virt}
\rightarrow
L2
}
$$

In offline, only a resumeable episode* is allowed; Layer 6/JSBSim is not invoked and fast experiences are entered into SS-KStore.

$$
\boxed{
e_k^{fast}
\rightarrow
SS\!-
KStore
\rightarrow
SETD\!-
KStore
}
$$

Fast records are aggregated in Meso/Slow, and the resulting MRG/guidance can revert to subsequent cycles of the same episode.

## ONLINE_JSBSIM

$$
\boxed{
LoadVerify(SETD\!-
KStore)
\rightarrow
L2
\rightarrow
L3
\rightarrow
L4
\rightarrow
L5
\rightarrow
PT\_LIB
\rightarrow
JSBSim_{L6}
}
$$

In the online:

$$
\boxed{
NewTrainingEpisode=0,
\qquad
ModelRetraining_{L5}=0
}
$$

And the execution evidence for stable adaptation is sent to Layer 7:

$$
\boxed{
Evidence_{L5}
\rightarrow
Layer~7
\rightarrow
Validate/Commit_{safe}
}
$$

### KStore

**SS-KStore**: Streaming and bounded memory of fast/meso/slow experiences in single episode.

**SETD-KStore**: Compact, versioned, hash-verifiable and loadable package to start online from offline knowledge.

In the FILE backend of the current implementation:

$$
\boxed{
SS\!-
KStore^{FILE}
=
\{Segment_0,Segment_1,\ldots,Manifest_{SS}\}
}
$$

Segments are append-only and bounded and prevent a single file from growing. SETD is also stored as staging → verify → atomic publish and multi-file/sharded package.

The original location of persistence is by:

```text
TDDT_KSTORE_ROOT
```

It is determined.

---

# 5.12 — Bounded Compute for Edge

Layer 5 for Edge should keep horizon, number of QP, number of tail-risk scenarios and number of sensitivity candidates bound:

$$
\boxed{
H_5\le H_5^{max},
\qquad
N_{solve}\le N_{solve}^{max},
\qquad
K_S\le K_S^{max}
}
$$

In reducing the CPU budget:

$$
\boxed{
CPU_{avail}\downarrow
\Rightarrow
Complexity\downarrow
\quad
\not\Rightarrow
SafetyBounds\downarrow
}
$$

Current executive profiles:

- **EDGE-LIGHT**: Fewer unnecessary calculations and more limited horizon/sensitivity.
- **EDGE-ROBUST**: Balance between Robustness and Processing Cost.
- **EDGE-SAFETY**: The highest risk/safety survey capacity in the Edge range.

KStore's heavy I/O, compaction, and checkpoint are kept off the following hard-real-time path:

$$
\boxed{
Admissibility
\rightarrow
qLPV
\rightarrow
PSF
\rightarrow
RTA
}
$$

---

# Compact overview of 2, 3, 4 and 5 layers

$$
\boxed{
\begin{aligned}
&\mathcal I_i
\rightarrow
DT_i
\rightarrow
\mathcal P_i,
\qquad i\in\{N,W,C\}
\\[1mm]
&\{\mathcal P_i\}
\rightarrow
TDOC
\rightarrow
STD
\rightarrow
\{W,G,K,C^*,J_C\}
\\
&\hspace{22mm}\downarrow
\\
&Fast
\rightarrow
Meso
\rightarrow
Slow
\rightarrow
Atomic~Snapshot
\\
&\hspace{22mm}\downarrow
\\
&Layer~4:
Prediction
\rightarrow
What\!-
if
\rightarrow
UQ/CoC
\rightarrow
Feasibility
\rightarrow
Pareto/Verification
\\
&\hspace{22mm}\downarrow
\\
&\mathcal Y_4
\rightarrow
Layer~5:
Integrity
\rightarrow
Admissibility
\rightarrow
qLPV/Decision
\rightarrow
Confidence
\rightarrow
PSF/RTA
\rightarrow
Governance
\\
&\hspace{22mm}\downarrow
\\
&\mathcal O_5
\rightarrow
Layer~6/Execution.
\end{aligned}
}
$$

As a result:

$$
\boxed{
Layer~2
=
Domain~Knowledge
}
$$

$$
\boxed{
Layer~3
=
Cross\!-
Domain~Fusion+Consistency+MultiRate~Coordination
}
$$

$$
\boxed{
Layer~4
=
Prediction+What\!-
if+Optimization+Verification
}
$$

$$
\boxed{
Layer~5
=
Verified~Decision+Safety+Governance+Execution~Packaging
}
$$

---

## Define one-line Core Objectives and Tasks Layer 5

| The component | Symbol | Goal/Task |
| --- | --- | --- |
| Layer 4 Input Contract | \(\mathcal I_{5,k}\) | Get atomic candidates, tractory, risk, uncertainty, network prediction, provenance, and guidance. |
| Contract/Integrity/Freshness | \(A^{CI}\) | Reject incompatible snapshot or candidate, expired or has invalid version/hash. |
| Candidate Registry | \(\mathcal R_C\) | Maintain traceable relationships between candidate, snapshot, model, objective and verification. |
| Admissibility | \(A_c^{adm}\) | Pass only candidates capable, full-fidelity-verified, risk/uncertainty/network-safe. |
| Policy Adapter | \(\Theta_5,\beta^{dec}\) | Convert Meso/Slow guidance to weight and policy decision without committing the network. |
| ERA-qLPV-MPC | \(\mathcal K_A\) | correction/optimization bounded on valid candidate, without generating new Pareto. |
| Phoenix Specialization | \(\mathcal S_{PHX}\) | Apply limits, motor/elevon dynamics and validation gates specific to Phoenix to the decision. |
| Lexicographic Decision | \(\mathcal M_5\) | Select candidate with multiple criteria priorities and safety-critical hierarchy. |
| Sensitivity/Tie-Break | \(\mathcal S_5\) | Robustness measurement of choice between close candidates with limited Top-K cost. |
| Decision Confidence | \(\rho^{dec}\) | Measure confidence to the current selection independent of Twin trust. |
| Operational Mode | \(M^{op}\) | Designate AUTO/SUPERVISED/ADVISORY/HOLD based on confidence, risk and authority. |
| Recommendation | \(\mathcal R^{rec}\) | Provide ranking, score, trade-off, and evidence without the requirement of actualization. |
| Decision | \(\mathcal D\) | Select candidate, mode, confidence and approval. |
| ControlAction | \(\mathcal A^{ctrl}\) | Convert decision to first-move, targets, constraints and valid timing. |
| Predictive Safety Filter | \(PSF\) | block/modify a command that does not have a verifiable safe trajectory. |
| Runtime Assurance | \(RTA\) | Choose between advanced action and baseline safe action in runtime. |
| Fallback | \(\mathcal K_B\) | Maintain safety with lastSafe → conservative → hold → emergency. |
| Governance | \(A^{GOV}\) | Control identity, policy, authority and human approval. |
| Provenance | \(\pi^{dec}\) | Record cause, evidence, model/policy version, confidence and approver decision. |
| Receding-Horizon Commit | \(u_{k|k}\) | commit just the first MPC move and prevent the open-loop execution of the entire horizon. |
| Layer 5 Output | \(\mathcal O_5\) | Create the execution package for Layer 6 only after all the final gates have been passed. |
| SS-KStore | \(\mathcal K_{SS}\) | Save streaming/bounded offline episode only experience. |
| SETD-KStore | \(\mathcal K_{SETD}\) | Transfer knowledge intensive and verified offline to online without starting training from zero. |
| PT_LIB Adapter | \(\mathcal A_6^{JSB}\) | External connection of Layer 5 to ArduPilot/JSBSim on the online path without PT_LIB interworking. |

---

# Summing up the 5 layer

Layer 5 is the boundary of converting **prediction and option** to **applicable decision and command**. Its input is Layer 4 candidates; it first controls integrity, verification, capability, network consistency, risk and uncertainty, then selects the appropriate option with policy/guidance, qLPV-MPC, ranking lexicographic, sensitivity, and decision confidence. After that, operational mode, human authority, Predictive Safety Filter, Runtime Assurance, fallback, and governance determine whether the first control move is allowed.

In the current Phoenix implementation, Layer 5 only exports the pilot-domain command, and the physical path of the actor passes through `PT_LIB → ArduPlane mixer → servo/ESC`; PT_LIB is an external dependency and is accessible from `TDDT_PTLIB_ROOT`. Knowledge plane also in offline only converts an episode to SS-KStore streaming and then SETD-KStore loadable; persistence of the file uses `TDDT_KSTORE_ROOT` and is kept segmented/sharded to remain bound for Edge.

Thus the final boundary of the layers is maintained as follows:

$$
\boxed{
Layer~4
\rightarrow
Candidates/Predictions
\rightarrow
Layer~5
\rightarrow
Decision/Safety/Governance
\rightarrow
Layer~6
}
$$

And:

$$
\boxed{
Layer~5
\not\rightarrow
Commit(W,K,G),
\qquad
Layer~5
\not\rightarrow
ModelRetraining,
\qquad
Layer~5
\not\rightarrow
DirectPWM
}
$$

