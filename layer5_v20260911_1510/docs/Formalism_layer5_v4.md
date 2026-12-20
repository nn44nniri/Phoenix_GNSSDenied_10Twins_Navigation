# Proposed formalism of Layer 5

## ERA-qLPV-MPC

### Edge Runtime-Assured Risk-Aware Lexicographic Tube qLPV-MPC

**Formalism Version:** `v4` — This version retains all components of ERA-qLPV-MPC, single-episode lifecycle, and Knowledge Reference & Persistence Plane version `v3`, and without creating solver or parallel decision path, adds an explicit **PhoenixDrone Airframe/Actuator Specialization** to the existing qLPV core. This specialization formalizes the actual actuator vector of two elevon/two motors, mixer and control-allocation, motor/servo dynamics, actor/airframe limits, transition scheduling, ArduPilot/PWM contract and validation gates; yet because `phoenix_drone_v3.yaml` declares the current profile `forward_flight_only` and transition `not validated`, the full-envelope/VTOL transition remains fail-closed until the valid evidence.

---

# 0. Architecture Principle and Layer 5 boundary

We define Layer 5 as a composite system:

$$
\boxed{
\mathcal L_5^{ERA}
=
\left\langle
\mathcal G_{CI},
\mathcal R_C,
\mathcal G_{ADM},
\mathcal K_{qLPV},
\mathcal E_{DC},
\mathcal M_{OP},
\mathcal G_{PSF},
\mathcal G_{RTA},
\mathcal G_{GOV},
\mathcal A_6
\right\rangle
}
\tag{L5-1}
$$

And the chain of calculations:

$$
\boxed{
\mathcal Y_{4,k}
\rightarrow
\mathcal G_{CI}
\rightarrow
\mathcal R_C
\rightarrow
\mathcal G_{ADM}
\rightarrow
\mathcal K_{qLPV}
\rightarrow
\mathcal E_{DC}
\rightarrow
\mathcal M_{OP}
\rightarrow
\mathcal G_{PSF}
\rightarrow
\mathcal G_{RTA}
\rightarrow
\mathcal G_{GOV}
\rightarrow
\mathcal A_6
\rightarrow
\mathcal O_{5,k}
}
\tag{L5-2}
$$

## 0.1. Development v4: single-episode lifecycle, Environment Router, Knowledge Plane and Phoenix specialization

To maintain the original structure, the L5-2 chain continues to be the Layer 5 decision chain; v4 maintains the lifecycle and Knowledge Plane stabilized in v3, and Phoenix specialization as an outer binding and fail-closed to the same core:

$$
\boxed{
\mathcal L_{5,v4}^{ERA}
=
\left\langle
\mathcal L_{5}^{ERA},
\mathcal M_{LEARN},
\mathcal R_{ENV},
\mathcal K_{SS},
\mathcal K_{SETD},
\mathcal R_{KREF},
\mathcal P_{KSTORE},
\mathcal S_{PHX},
\mathcal A_{2}^{virt},
\mathcal A_{6}^{JSB}
\right\rangle
}
\tag{L5-SE-0}
$$

The learning/executing mode is explicitly defined:

$$
\boxed{
M_k^{learn}
\in
\left\{
OFFLINE\_SE,
ONLINE\_JSBSIM
\right\}.
}
\tag{L5-SE-1}
$$

The Single Episode Principle:

$$
\boxed{
N_{episode}^{offline}=1,
\qquad
N_{episode}^{online\_retrain}=0.
}
\tag{L5-SE-2}
$$

So `ONLINE_JSBSIM` in this formalism is a **bounded online adaptation/training continuation** on offline knowledge and does not create a new training episode or free retraining of models.

Environment Router:

$$
\boxed{
\mathcal R_{ENV}(M_k^{learn})
=
\begin{cases}
\mathcal E_{L2}^{off},
& M_k^{learn}=OFFLINE\_SE,
\\[1mm]
\mathcal E_{L6}^{JSB},
& M_k^{learn}=ONLINE\_JSBSIM.
\end{cases}
}
\tag{L5-SE-3}
$$

The offline environment is made up of only three 2 Twin layers:

$$
\boxed{
\mathcal E_{L2}^{off}
=
\left\{
DT_{WingMPET},
DT_{MESA\!-
NAV},
DT_{Climate}
\right\}.
}
\tag{L5-SE-4}
$$

And in the online/SITL path, JSBSim is the execution environment of Layer 6 and accesses it from the `pt_lib_v20260820_0925` packet adapter:

$$
\boxed{
\mathcal E_{L6}^{JSB}
=
PTLIB\_Adapter
\circ
JSBSim_{L6}.
}
\tag{L5-SE-5}
$$

### Definition of extension variables

**\(\mathcal M_{LEARN}\)**: Lifecycle mode machine to separate `OFFLINE_SE` from `ONLINE_JSBSIM`.

**\(\mathcal R_{ENV}\)**: Definitive router selects environment backend based on learning mode.

**\(\mathcal K_{SS}\)**: SS-KStore, memory streaming fast-step experiences in offline episode only.

**\(\mathcal K_{SETD}\)**: SETD-KStore, compact and loadable packet of trans-domain knowledge after episode termination.

**\(\mathcal R_{KREF}\)**: Knowledge Reference Resolver; style resolver, version-aware and read-only for CRP/SARG/TEP or their valid derivatives; its lookup in fast path must be bounded.

**\(\mathcal P_{KSTORE}\)**: Knowledge Persistence Provider; common abstraction for storing `SS-KStore/SETD-KStore` on the backend of a file or embedded database with atomic commit, verification and recovery.

**\(\mathcal S_{PHX}\)**: PhoenixDrone Airframe/Actuator Specialization; small, versioned binding that connects existing qLPV to state, two elevon, two motor, mixer, actor dynamics, limits and validation profile actual Phoenix; this component is not independent solver.

**\(\mathcal A_{2}^{virt}\)**: Virtual command assembler to apply action on Layer 2 Twins in offline training without Layer 6.

**\(\mathcal A_{6}^{JSB}\)**: Adapter Contract Layer 5→6 to run SITL on JSBSim from PT_LIB path.

**\(M_k^{learn}\)**: The learning/executing mode of the \(k\) cycle.

**\(N_{episode}^{offline}\)**: The number of complete offline training episodes; in v4 is also exactly one.

**\(N_{episode}^{online\_retrain}\)**: The number of retraining episodes online should remain zero.

**\(\mathcal E_{L2}^{off}\)**: Virtual training environment consisting of WingMPET, MESA-NAV and Climate in Layer 2.

**\(\mathcal E_{L6}^{JSB}\)**: JSBSim-based online/SITL execution environment in Layer 6.

### The purpose of extension

Maintain the ERA-qLPV-MPC decision core while guaranteeing two architectural invariants: **a continuous offline episode** and **not mixing the Layer 2 offline backend with the JSBSim/Layer 6 online backend**.

### The documented basis of this extension

- `2607.15908v1.pdf`, Figure 3 and §4.9–§4.9.2: Offline/Online path separation, single-episode offline training, fast/meso/slow experience, and SS-KStore →SETD-KStore.
- `Arxiv_Article__SE_TDDT__Cattle_fattening_v12.pdf`, §5.5–§5.6 and Figure 6: A long episode, streaming memory, SETD-KStore compression and knowledge loading on Edge for online style adaptation.
- `TDDT_Dynamic_NTwin_Layer5_details_FA_v2.md`, §33–§38: Lack of direct retraining in Layer 5, feedback versioned from Layer 7, evidence offline, and three-Twin MESA-NAV/WingMPET/Climate network.

### Definition of variables

**\(\mathcal L_5^{ERA}\)**: Entire Layer 5 decision system based on ERA-qLPV-MPC.

**\(\mathcal Y_{4,k}\)**: Output packet \(k\) number invocation from Layer 4.

**\(\mathcal G_{CI}\)**: Contract/Integrity/Freshness Guard.

**\(\mathcal R_C\)**: Candidate Registry.

**\(\mathcal G_{ADM}\)**: Admissibility Supervisor.

**\(\mathcal K_{qLPV}\)**: Core Risk-Aware Lexigraphic Tube qLPV-MPC.

**\(\mathcal E_{DC}\)**: Decision Confidence, sensitivity and tie-break engine.

**\(\mathcal M_{OP}\)**: Operational-mode and human-authority manager.

**\(\mathcal G_{PSF}\)**: Predictive Safety Filter Standalone.

**\(\mathcal G_{RTA}\)**: Runtime Assurance/Simplex supervisor.

**\(\mathcal G_{GOV}\)**: Governance, Authorization and Provenance Manager.

**\(\mathcal A_6\)**: Layer 5→6 executable contract builder.

**\(\mathcal O_{5,k}\)**: Final output of Layer 5.

### Target

Layer 5 should be:

$$
\boxed{
Prediction/Optimization
\rightarrow
Admissible~Decision
\rightarrow
Safe~Executable~Action
}
\tag{L5-3}
$$

It does not re-enforce the functionality of Layer 4.

### The entrance

\(\mathcal Y_{4,k}\), guidance and policy.

### Output

A secure, versioned, traceable and executable Layer 6 decision/action.

### Journalist Backing

The architecture of separating the controller from the supervisory safety aligns with the work of Nezami et al. in *IEEE Transactions on Control Systems Technology* and Runtime Assurance/Simplex with Sheikhi et al. in *Innovations in Systems and Software Engineering*. ([University of Luebeck][1])

**Nezami et al.**, “Safe Control Architecture via Model Predictive Control,” *IEEE Transactions on Control Systems Technology*, DOI: 10.1109/TCST.2024.3461173. ([University of Luebeck][1])

**Sheikhi et al.**, “The black-box simplex architecture for runtime assurance of multi-agent CPS,” *Innovations in Systems and Software Engineering*, 21(2), 619–634, 2025, DOI: 10.1007/s11334-024-00553-6. ([Stony Brook University][2])

---

# 1. Layer 4 Official Contract → Layer 5

Official Extended Entry:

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
v_k,
h_k,
t_k,
\Gamma_k,
\Theta_{5,k},
M_k^{op}
\right\}
}
\tag{L5-4}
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
\tag{L5-5}
$$

In v4, the existing contract is developed without removing any fields with context lifecycle and knowledge-reference state:

$$
\boxed{
\mathcal I_{5,k}^{v4}
=
\mathcal I_{5,k}
\cup
\left\{
M_k^{learn},
id_E,
K_{SETD,k}^{load},
S_k^{env},
\mathcal K_{5,k}^{ref},
S_{K,k}^{store},
\Theta_{PHX,k}^{airframe},
S_{PHX,k}^{val}
\right\}.
}
\tag{L5-SE-6}
$$

In which case:

**\(id_E\)**: The unique identifier of the only offline episode and its associated provenance string.

**\(K_{SETD,k}^{load}\)**: Valid and versioned snapshot of SETD-KStore; required input in `ONLINE_JSBSIM` and depleted/under construction in `OFFLINE_SE`.

**\(S_k^{env}\)**: Environment backend status includes mode, readiness, timestamp, version, and health.

**\(\mathcal K_{5,k}^{ref}\)**: The reference bundle includes CRP/SARG/TEP ids, versions, hashes, provenance and valid TEP derivatives of Layer 2/3/4.

**\(S_{K,k}^{store}\)**: Persistence status includes active backend, health, schema version, last committed sequence/checkpoint and recovery status.

**\(\Theta_{PHX,k}^{airframe}\)**: snapshot versioned Phoenix's airframe/actuator parameters include geometry, inertia, motor law, elevon bounds and propulsion limits.

**\(S_{PHX,k}^{val}\)**: Validation specialization status includes forward/full-envelope scope, mixer/differential-thrust validation, servo-dynamics identification and transition evidence.

Entry requirements for online:

$$
\boxed{
M_k^{learn}=ONLINE\_JSBSIM
\Rightarrow
Valid(K_{SETD,k}^{load})=1.
}
\tag{L5-SE-7}
$$

This section is directly compatible with the current Layer 4 convention. 

### Definition of variables

**\(\mathcal I_{5,k}\)**: The input of the Layer 5 atom in cycle number \(k\).

**\(\mathcal P_k^*\)**: The set of Pareto candidates generated in Layer 4.

**\(\mathcal C_k^{FF}\)**: The set of full-fidelity verified candidates.

**\(\mathcal T_k^{pred}\)**: Predicted trajectories.

**\(\mathcal R_k^{risk}\)**: Risk profiles of candidates.

**\(\mathcal U_k^{pred}\)**: Uncertainty profiles.

**\(\mathcal N_k^{pred}\)**: Predicted state of the N-Twin network.

**\(\Pi_k\)**: set of provenance records.

**\(v_k\)**: version of the snapshot.

**\(h_k\)**: Hash content snapshot.

**\(t_k\)**: timestamp snapshot.

**\(\Gamma_k\)**: Valid Layer 3.3 guidance.

**\(\Theta_{5,k}\)**: Current policy of Layer 5.

**\(M_k^{op}\)**: Current operating mode.

**\(\widehat W\)**: Predicted trust weights.

**\(\widehat K\)**: Predicted couplings.

**\(\widehat G\)**: Predicted topology.

**\(\widehat C^*\)**: Center of Predicted Consistency.

**\(\widehat J_C\)**: Predicted inconsistency.

**\(\widehat\mu\)**: Predicted consistency/stability margin.

### Target

Maintain atomicity, traceability, and prevent decisions based on data belonging to different prediction cycles.

### Journalist Backing

For integrity, traceability, and hash use in the Digital Twin environment, Zhou’s work provides a DT data architecture with traceability, immutable records, and SHA-256 for data validation. ([Frontiers][3])

**Zhou, L.**, “Trustworthy digital twinning data platform for power infrastructure construction projects using blockchain and semantic web,” *Frontiers in Built Environment*, 10:1440513, 2024, DOI: 10.3389/fbuil.2024.1440513. ([Frontiers][3])

> The precise use of \(v_k,h_k\) in ERA-qLPV-MPC is an extension of the TDDT architecture; the above article merely supports the principle of integrity/tracability.

---

# 2. Contract/Integrity/Freshness Gate

First of all:

$$
\boxed{
A_c^{ver}
=
\mathbf 1[v_c=v_k]
}
\tag{L5-6}
$$

Then:

$$
\boxed{
A_c^{hash}
=
\mathbf 1[h_c=h_k]
}
\tag{L5-7}
$$

And freshness:

$$
\boxed{
\Delta t_c^{age}
=
t_k^{decision}-t_k^{snapshot}
}
\tag{L5-8}
$$

$$
\boxed{
A_c^{fresh}
=
\mathbf 1[
0\le\Delta t_c^{age}\le\tau_{max}^{decision}
]
}
\tag{L5-9}
$$

As a result:

$$
\boxed{
A_c^{CI}
=
A_c^{ver}A_c^{hash}A_c^{fresh}
}
\tag{L5-10}
$$

### Definition of variables

**\(A_c^{ver}\)**: Version compatibility indicator for candidate \(c\).

**\(v_c\)**: Snapshot version registered in candidate.

**\(v_k\)**: Version of the current snapshot.

**\(A_c^{hash}\)**: hash matching indicator.

**\(h_c\)**: Hash registered for candidate.

**\(h_k\)**: incoming hash snapshot.

**\(\Delta t_c^{age}\)**: Snapshot life when making a decision.

**\(t_k^{decision}\)**: Time to perform Layer 5 decision.

**\(t_k^{snapshot}\)**: Time to create incoming snapshot.

**\(\tau_{max}^{decision}\)**: The longest allowable lifetime of the snapshot.

**\(A_c^{fresh}\)**: indicator freshness.

**\(A_c^{CI}\)**: The final result of integrity/freshness gate.

### Target

Very fast rejection invalid candidate **before calling solver**.

### Edge

This gate includes comparison, timestamp, and hash verification, and computationally must be \(O(1)\) per candidate.

### Reference of this section

Zhou 2024, for integrity, verifiability, hash and traceability in Digital Twin. ([Frontiers][3])

---

# 3. Candidate Registry

Each candidate is:

$$
\boxed{
\mathcal C_{k,c}
=
\{
id_c,
\mathbf u_{c,0:H-1},
\widehat\Xi_{c,0:H},
\Sigma_{c,0:H},
\mathbf J_c,
F_c,
P_{viol,c},
V_c^{FF},
\widehat J_{C,c,0:H},
\widehat\mu_{c,0:H},
\pi_c,
v_c,
h_c
\}
}
\tag{L5-11}
$$

and registry:

$$
\boxed{
\mathcal R_{C,k}
=
\{
\mathcal C_{k,c}
:
1\le c\le N_C
\},
\qquad
N_C\le N_C^{max}
}
\tag{L5-12}
$$

### Definition of variables

**\(\mathcal C_{k,c}\)**: candidate number \(c\) on the \(k\) cycle.

**\(id_c\)**: The unique identifier of the candidate.

**\(\mathbf u_{c,0:H-1}\)**: control sequence candidate.

**\(\widehat\Xi_{c,0:H}\)**: Predicted trajectory of physical+network state.

**\(\Sigma_{c,0:H}\)**: covariance trajectory.

**\(\mathbf J_c\)**: objective vector.

**\(F_c\)**: feasibility indicator.

**\(P_{viol,c}\)**: probability of constraint violation.

**\(V_c^{FF}\)**: Full-fidelity verification status.

**\(\widehat J_{C,c,0:H}\)**: predicted inconsistency trajectory.

**\(\widehat\mu_{c,0:H}\)**: predicted consistency margin.

**\(\pi_c\)**: candidate provenance.

**\(N_C\)**: The number of candidates entered into Layer 5.

**\(N_C^{max}\)**: Fixed ceiling of candidates for bounded compute.

### Target

Register candidate as **immutable and bounded** without reproducing the scenerio/Pareto in Layer 5.

### Edge

Registry must be fixed-capacity and prealllocated; dynamic allocation in real-time path is not recommended.

### References

The traceable metadata/lineage principle in Digital Twin is supported by Zhou 2024 and Meta-Twins; Meta-Twins introduces auditability as property in the metadata layer. ([Frontiers][3])

---

# 4. Admissibility Engine

## 4.1 Verification and Feasibility

$$
\boxed{
A_c^{base}
=
\mathbf1[
F_c=1
\land
V_c^{FF}=1
]
}
\tag{L5-13}
$$

ROM or qLPV prediction should not replace full-fidelity verification; this principle is also compatible with the current output of Layer 4. 

## 4.2 Network consistency

$$
\boxed{
J_{C,c}^{peak}
=
\max_{\ell=0,\ldots,H}
\widehat J_{C,c,\ell}
}
\tag{L5-14}
$$

$$
\boxed{
\mu_c^{min}
=
\min_{\ell=0,\ldots,H}
\widehat\mu_{c,\ell}
}
\tag{L5-15}
$$

$$
\boxed{
A_c^{net}
=
\mathbf1[
J_{C,c}^{peak}\le J_C^{max}
\land
\mu_c^{min}\ge\mu_{min}
]
}
\tag{L5-16}
$$

## 4.3 Risk gate

$$
\boxed{
A_c^{risk}
=
\mathbf1[
P_{viol,c}\le\alpha_{risk}
]
}
\tag{L5-17}
$$

## 4.4 Uncertainty gate

$$
\boxed{
U_c^{agg}
=
\frac{1}{H+1}
\sum_{\ell=0}^{H}
\operatorname{tr}
(\Sigma_{c,\ell})
}
\tag{L5-18}
$$

$$
\boxed{
A_c^{unc}
=
\mathbf1[
U_c^{agg}\le U_{max}^{decision}
]
}
\tag{L5-19}
$$

## 4.5 Tail-risk gate

$$
\boxed{
CVaR_{\alpha}(L_c)
=
\min_{\eta}
\left[
\eta+
\frac{1}{1-\alpha}
\mathbb E(L_c-\eta)_+
\right]
}
\tag{L5-20}
$$

$$
\boxed{
A_c^{tail}
=
\mathbf1[
CVaR_{\alpha}(L_c)
\le R_{tail}^{max}
]
}
\tag{L5-21}
$$

## 4.6 Hybrid Gate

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
\tag{L5-22}
$$

$$
\boxed{
\mathcal C_{5,k}^{adm}
=
\{
c\in\mathcal R_{C,k}
:
A_c^{adm}=1
\}
}
\tag{L5-23}
$$

### Definition of variables

**\(A_c^{base}\)**: gate capability and full-fidelity verification.

**\(F_c\)**: Feasibility hard candidate.

**\(V_c^{FF}\)**: indicator full-fidelity verification.

**\(J_{C,c}^{peak}\)**: Worst inconsistency on horizon.

**\(\widehat J_{C,c,\ell}\)**: inconsistency in prediction step number \(\ell\).

**\(J_C^{max}\)**: The most inconsistency allowed.

**\(\mu_c^{min}\)**: Lowest consistency/stability margin.

**\(\widehat\mu_{c,\ell}\)**: Predicted margin on step \(\ell\).

**\(\mu_{min}\)**: Minimum margin allowed.

**\(A_c^{net}\)**: network admissibility indicator.

**\(A_c^{risk}\)**: risk admissibility indicator.

**\(P_{viol,c}\)**: Probability of contraint violation.

**\(\alpha_{risk}\)**: The highest possible violation.

**\(U_c^{agg}\)**: cumulative uncertainty.

**\(\Sigma_{c,\ell}\)**: covariance candidate on step \(\ell\).

**\(\operatorname{tr}\)**: trace covariance matrix.

**\(U_{max}^{decision}\)**: Uncertainty ceiling of executive decision.

**\(CVaR_\alpha(L_c)\)**: Conditional Value-at-Risk loss candidate.

**\(L_c\)**: Random loss related to candidate.

**\(\eta\)**: auxiliary VaR threshold.

**\(\alpha\)**: confidence level related to CVaR.

**\(R_{tail}^{max}\)**: tail-risk bound.

**\(A_c^{adm}\)**: The ultimate admissibility.

**\(\mathcal C_{5,k}^{adm}\)**: Allowed candidates for optimization.

### Target

Reduce the optimization space and ensure that the solver sees only valid candidates.

### Edge

The order of gates should be *cheap-to-expensive*:

$$
CI
\rightarrow
Verification
\rightarrow
Consistency
\rightarrow
Risk
\rightarrow
Uncertainty
\rightarrow
CVaR.
$$

In the style profile, CVaR can be disabled and \(A_c^{tail}=1\).

### References to this section

Chance constraints in SMPC have been comprehensively reviewed by Farina et al. ([ScienceDirect][4])

**Farina, Giulioni & Scattolini**, “Stochastic linear Model Predictive Control with chance constraints – A review,” *Journal of Process Control*, 44, 53–67, 2016, DOI: 10.1016/j.jprocont.2016.03.005. ([ScienceDirect][4])

CVaR-based risk constraints in Ning & You have gone straight into the MPC stochastic. ([ScienceDirect][5])

**Ning & You**, “Online learning based risk-averse stochastic MPC of constrained linear uncertain systems,” *Automatica*, 125, 109402, 2021, DOI: 10.1016/j.automatica.2020.109402. ([ScienceDirect][5])

Risk-averse MPC has also been formalized by Sopasakis et al. ([ScienceDirect][6])

---

# 5. Separation of Trust Weight and Decision Weight

$$
\boxed{
W_k^{epi}
=
[
w_{1,k}^{epi},\ldots,w_{N,k}^{epi}
]
}
\tag{L5-24}
$$

In contrast:

$$
\boxed{
\beta_k^{dec}
=
[
\beta_{1,k},\ldots,\beta_{M,k}
],
\quad
\beta_{m,k}\ge0,
\quad
\sum_{m=1}^{M}\beta_{m,k}=1
}
\tag{L5-25}
$$

and invariant:

$$
\boxed{
W^{epi}\neq\beta^{dec}.
}
\tag{L5-26}
$$

### Definition of variables

**\(W_k^{epi}\)**: Epistemic/trust weights of Twins.

**\(w_{i,k}^{epi}\)**: trust twin \(i\).

**\(N\)**: Number of Twins.

**\(\beta_k^{dec}\)**: Weight of decision objectives.

**\(\beta_{m,k}\)**: The significance of the objective number \(m\).

*\(M\)*: The number of objectives of the decision.

### Target

Preventing the concept of “trusting source/model” with “objective significance.”

### Reference

This separation is specific to TDDT; the MPC literature defines objective weights for optimization, but \(W^{epi}\) comes from the 3 twins network. Lexigraphic/Multi-objective MPC provides the basis for \(\beta^{dec}\). ([ScienceDirect][7])

---

# 6. Policy Adapter and Guidance

Guidance cannot directly commit \(G,W,K\); it only sets the policy parameters Layer 5:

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
\tag{L5-27}
$$

Also:

$$
\boxed{
\Theta_{5,k}^{+}
=
\mathcal U_\Theta
(
\Theta_{5,k},
\Gamma_k
)
}
\tag{L5-28}
$$

For online bounded adaptation, Layer 5 accepts only the versioned and verified modification of Layer 7:

$$
\boxed{
\Theta_{5,k+1}^{on}
=
\Pi_{\Theta_{safe}}
\left(
\Theta_{5,k}^{on}
+
\Delta\Theta_{5,k}^{(7)}
\right),
\qquad
\left\|\Delta\Theta_{5,k}^{(7)}\right\|
\le
\delta_{\Theta}^{max}.
}
\tag{L5-SE-8}
$$

And:

$$
\boxed{
M_k^{learn}=ONLINE\_JSBSIM
\Rightarrow
Layer5\not\rightarrow ModelRetraining.
}
\tag{L5-SE-9}
$$

**\(\Delta\Theta_{5,k}^{(7)}\)**: Modification of bounded and versioned policy that comes from Layer 7 based on the feedback of the execution environment.

**\(\Pi_{\Theta_{safe}}\)**: projection on a set of pre-approved and secure policies.

**\(\delta_{\Theta}^{max}\)**: The maximum amount of online correction allowed per cycle.

### Definition of variables

**\(\beta_k^{dec,+}\)**: Decision weights after applying guidance.

**\(\Pi_{\mathcal B_\beta}\)**: Projection on the allowable weight range.

**\(B_M\)**: gain related to guidance Meso.

**\(g_k^{meso}\)**: Short/medium term guidance of Layer 3.3.

**\(B_S\)**: gain related to Slow guidance.

**\(g_k^{slow}\)**: Long term guidance.

**\(\Theta_{5,k}^{+}\)**: Updated policy for current cycle.

**\(\mathcal U_\Theta\)**: bounded policy adaptation function.

**\(\Gamma_k\)**: input aggregate guidance.

### Target

Use CRP/SARG/MRG indirectly, without raw lookup in the decision loop.

### Reference

Change online priority in Lexicographic MoMPC In terms of the possibility of change prioritization Backed up formal is. ([ScienceDirect][8])

**He, Li & Du**, “Lexicographic multi-objective MPC for constrained nonlinear systems with changing objective prioritization,” *Automatica*, 125, 109433, 2021, DOI: 10.1016/j.automatica.2020.109433. ([ScienceDirect][8])

---

# 7. The qLPV-MPC kernel

For each candidate admissible, trajectory Layer 4 is considered as nominal trajectory:

$$
\boxed{
x_{c,\ell}
=
\widehat x_{c,\ell}
+
e_{c,\ell}
}
\tag{L5-29}
$$

$$
\boxed{
u_{c,\ell}
=
\widehat u_{c,\ell}
+
\Delta u_{c,\ell}
}
\tag{L5-30}
$$

The qLPV correction model:

$$
\boxed{
e_{c,\ell+1}
=
A(\theta_{c,\ell})e_{c,\ell}
+
B(\theta_{c,\ell})\Delta u_{c,\ell}
+
E(\theta_{c,\ell})d_{c,\ell}
}
\tag{L5-31}
$$

Scheduling:

$$
\boxed{
\theta_{c,\ell}
=
\phi_\theta
(
\widehat x_{c,\ell},
\widehat u_{c,\ell},
\chi_k,
\Gamma_k,
\widehat W_{c,\ell},
\widehat K_{c,\ell},
\widehat G_{c,\ell}
)
}
\tag{L5-32}
$$

### Definition of variables

**\(x_{c,\ell}\)**: The final state calculated by Layer 5.

**\(\widehat x_{c,\ell}\)**: Nominal state generated in Layer 4.

**\(e_{c,\ell}\)**: correction/error state.

**\(u_{c,\ell}\)**: The proposed control has been corrected.

**\(\widehat u_{c,\ell}\)**: nominal control candidate.

**\(\Delta u_{c,\ell}\)**: correction to control.

**\(A(\theta)\)**: state-transition matrix qLPV.

**\(B(\theta)\)**: control-input matrix qLPV.

**\(E(\theta)\)**: disturbance matrix.

**\(d_{c,\ell}\)**: disturbance/model-error bounded.

**\(\theta_{c,\ell}\)**: scheduling vector.

**\(\phi_\theta\)**: scheduling map.

**\(\chi_k\)**: Current context.

**\(\widehat W,\widehat K,\widehat G\)**: Predicted and read-only network variables.

### Target

Create limited predictive correction surrounding candidate instead of running full NMPC from zero.

### The main reference

González Cisneros and Werner display the nonlinear model in quasi-LPV form and convert MPC resolution into a set of efficient QPs; they also establish stability with offline LMI and terminal constraint. ([Wiley Online Library][9])

**González Cisneros & Werner**, *International Journal of Robust and Nonlinear Control*, 30, 3945–3959, 2020, DOI: 10.1002/rnc.4973. ([Wiley Online Library][9])

Chen et al. have also converted qLPV-SMPC to tube-based MPCs with efficient QPs. ([DOI][10])

---

# 7A. Specialization of qLPV-MPC for PhoenixDrone dual-rotor tail-sitter — added v4

This section does not *replace or redefine the general kernel of relations (L5-29) to L5-32*; rather, it binds the same kernel to the actual PhoenixDrone airframe and actuators. Thus, no second and parallel qLPV/MPC is created, and only a layered specialization called \(\mathcal S_{PHX}\) is attached to the existing solver. The numerical values of this section are derived from `phoenix_drone_v3.yaml`; the support for qLPV/MPC, tail-sitter MPC, control allocation, actuator dynamics, and PWM/propulsion are from the journal articles [20]–[30].


### 7A.0. matrix fix v3 gaps for Phoenix

| The section under review | Status of v4 | How to adapt in v4 | Journalist Backing |
| --- | --- | --- | --- |
| General method qLPV-MPC | The General Core was preserved. | Relationships (L5-29)–(L5-32) remain only once and are bound to airframe with `\mathcal S_{PHX}` | [20], [30] |
| ERA-qLPV-MPC in Layer 5 | Maintained and specialized | Previous solver/PSF without parallel path, Phoenix-aware | [20], [21] |
| Connect to MESA-NAV | It was preserved | state/uncertainty navigation enters candidate and qLPV from L2 → L3 → L4 | [20], [21] |
| Connect to WingMPET | It was preserved | flight capability/energy/trajectory candidate entry nominal qLPV remains | [21], [30] |
| Connect to Climate Twin | It was preserved | Wind/density/difference enter into air-relative state and disturbance model | [21], [24] |
| Offline with Three Twins | It was preserved | Phoenix virtual action is applied to WingMPET/MESA-NAV/Climate in the same single episode | [20], [21] |
| Online/SITL with JSBSim | It was preserved | Phoenix specialization comes ahead of Safety/RTA and PT_LIB/JSBSim | [21], [30] |
| Select the flight/control candidates | Maintained and became more accurate | Each candidate passes in addition to qLPV, mixer/actuator dynamics and physical environment | [25], [26] |
| risk/energy/navigation uncertainty | It was preserved | uncertainty Phoenix's low-trust parameters enter existing tightening/chance/CVaR | [20], [21] |
| Actuator vector real PhoenixDrone | ♪ It was fixed ♪ | Only two elevators and two motors are defined as physical actuators; elevator/aileron/rudder are logical commands only. | [24], [25] |
| motor/servo mixing | ♪ It was fixed ♪ | elevon mixer versioned and twin-motor allocation defined by differential-thrust validation gate | [24]–[26] |
| thrust/servo limits for airframe | ♪ It was fixed ♪ | Some source-informed YAML are directly imported into QP/VP/PSF | [25], [26] |
| VTOL↔fixed-wing transition equations | **Formalized, current runtime fail-closed** | hover/transition/forward vertices and blending are defined; since YAML transition does not validate, the current profile is only forward allowed. | [21]–[24], [30] |
| motor dynamics | ♪ It was fixed ♪ | engine asymmetric lag and thrust law with Phoenix source parameters have entered prediction | [27]–[29] |
| servo/elevon dynamics | *Formalized with identification gate* | lag/rate model defined, but because YAML does not have a valid servo time/rate, full-envelope is not enabled until identification | [26], [29] |
| mapping `u*→PWM/servo` | It was fixed without bypass. | Official `qLPV→PT_LIB→ArduPlane mixer→SERVO outputs→PWM→ESC/servo` path defined; direct-PWM only after calibration/validation | [25], [28], [29] |

In this table, "Fixed" means **Fix formal inconsistency and create an implementable contract**, not a flight-validation claim for data that YAML itself has declared unvalidated. In particular, transition and servo bandwidth are intentionally fail-closed until valid evidence is entered.

## 7A.1. Frontier of Reality/Validation Phoenix

The source configuration defines Phoenix as an `dual_rotor_tailsitter` of the `fixed_wing_vtol` class, but the current ArduPlane/JSBSim realization has:

- `actuator_layout.flight_mode_scope = forward_fixed_wing_integration_test`;
- `autopilot_runtime.forward_flight_only = true`;
- `simulation_assumptions.tailsitter_hover_transition_validated = false`;
- Conventional forward-flight derivatives in JSBSim are marked with low confidence and as engineering estimate.

Thus v4 distinguishes between **full-envelope formal support** and **current runtime license**:

$$
\boxed{
M_{PHX}^{env}
\in
\left\{
FORWARD\_SITL,
FULL\_ENVELOPE\_CANDIDATE
\right\}.
}
\tag{L5-PHX-1}
$$

Full-envelope activation is allowed only with sufficient evidence:

$$
\boxed{
Enable_{PHX}^{full}
=
A_{aero}^{full}
A_{transition}^{val}
A_{servo}^{id}
A_{mixer}^{val}
A_{DT}^{val}.
}
\tag{L5-PHX-2}
$$

For the profile in YAML:

$$
\boxed{
A_{transition}^{val}=0
\Rightarrow
M_{PHX}^{env}=FORWARD\_SITL,
\qquad
Enable_{PHX}^{full}=0.
}
\tag{L5-PHX-3}
$$

This constraint prevents formalism from claiming flight-validation simply by having the transition equation. Tail-sitter research suggests that hover/transition must be validated with the model and controller specific to the envelope because of the extreme change in speed, attitude, coupling, and aerodynamic effectiveness.[21]–[24].

## 7A.2. Phoenix real airframe parameters package

Fixed airframe parameters enter into specialization as a versioned snapshot:

$$
\boxed{
\Theta_{PHX}^{airframe}
=
\left\{
m,S,b,\bar c,\mathbf I,
\delta_{elevon}^{max},
\omega_m^{max},
k_T,k_Q,
\tau_m^{\uparrow},\tau_m^{\downarrow},
T_m^{max}
\right\}.
}
\tag{L5-PHX-4}
$$

For the `phoenix_drone_v3.yaml`:

$$
\boxed{
\begin{aligned}
&m=0.65~kg,\qquad S=0.12~m^2,\qquad b=0.64~m,
\qquad \bar c=0.19~m,\\
&\mathbf I
=\operatorname{diag}
(0.0147563,\ 0.00638929,\ 0.0177)~kg\,m^2,\\
&\delta_{elevon}^{max}=0.53~rad,\qquad
\omega_m^{max}=800~rad/s,\\
&k_T=7.864\times10^{-6}\ \frac{N}{(rad/s)^2},
\qquad k_Q=0.023~m,\\
&\tau_m^{\uparrow}=0.016~s,
\qquad \tau_m^{\downarrow}=0.020~s,
\qquad T_m^{max}=5.03296~N~\text{per motor}.
\end{aligned}
}
\tag{L5-PHX-5}
$$

The values of inertia, motor law, elevon joint limit, and propwash coefficients in YAML are marked with provenance of the Phoenix SDF source; but the conventional forward-flight derivatives remain engineering-estimate. This distinction must be maintained in \(\pi_k^{dec}\), and their uncertainty must be entered in \(\Sigma\), chance constraints, and CVaR. The use of LPVs on flight-envelope and qLPV-MPC for UAVs is supported in terms of methodology in [20] and [30].

## 7A.3. Physical state and scheduling without hover singularity

To prevent Euler singularity in tail-sitter, specialization uses quaternion for attitude state:

$$
\boxed{
\mathbf x_{PHX}
=
\left[
\mathbf p_n^T,
\mathbf v_n^T,
q_0,q_1,q_2,q_3,
\mathbf\omega_b^T,
\omega_L,\omega_R,
\delta_L,\delta_R,
SOC
\right]^T.
}
\tag{L5-PHX-6}
$$

Climate Twin wind is inserted to form air-relative velocity:

$$
\boxed{
\mathbf v_a^b
=
R_{nb}^T(q)
\left(
\mathbf v_n-\mathbf w_{C,n}
\right),
\qquad
V_a=\|\mathbf v_a^b\|_2,
\qquad
\bar q=\tfrac12\rho_a V_a^2.
}
\tag{L5-PHX-7}
$$

Phoenix physical scheduling vector is defined as bounded:

$$
\boxed{
\rho_{PHX}
=
\left[
V_a,\bar q,
(\mathbf v_a^b)^T,
\mathbf\omega_b^T,
\omega_L,\omega_R,
\delta_L,\delta_R,
SOC,\lambda_{tr}
\right]^T.
}
\tag{L5-PHX-8}
$$

And the basic scheduling of the L5-32 relation for Phoenix is bound, not redefined:

$$
\boxed{
\theta_{c,\ell}^{PHX}
=
\Phi_{PHX}
\left(
\rho_{PHX,c,\ell},
\chi_k,\Gamma_k,
\widehat W_{c,\ell},
\widehat K_{c,\ell},
\widehat G_{c,\ell}
\right).
}
\tag{L5-PHX-9}
$$

The use of air-relative velocity vector rather than forced reliance on \(\alpha/\beta\) in hover avoids the creation of singularity near zero airspeed; full-envelope tailsitter control and the use of elevon/differential thrust across the entire envelope are investigated in [24].

## 7A.4. Logical command vector and real Phoenix actuator vector

Phoenix does not have a separate **elevator, aileron and rudder**. Its actual levels are two elevon and its actual propulsion are two motors. So the logical command compatible with PT_LIB/ArduPlane is:

$$
\boxed{
\nu_{PHX}
=
\left[
a,
e,
t,
r
\right]^T,
\qquad
a,e,r\in[-1,1],
\quad t\in[0,1],
}
\tag{L5-PHX-10}
$$

that \(a\) command roll/aileron-domain, \(e\) command pitch/elevator-domain, \(t\) throttle-domain and \(r\) yaw/rudder-domain is logical. The physical actuator vector is only:

$$
\boxed{
\mathbf u_{PHX}^{phys}
=
\left[
\delta_L,
\delta_R,
\eta_L,
\eta_R
\right]^T,
}
\tag{L5-PHX-11}
$$

\(\delta_L,\delta_R\) is the elevon angle and \(\eta_L,\eta_R\) is the normalized motor/ESC command.

This separation aligns with the three-level control allocation architecture—virtual command, allocator/mixer, and low-level actuator—in Johansen & Fossen [25] and dynamic constrained allocation in Härkegård [26].

## 7A.5. Actual mixer: elevon mixing and differential-thrust gate

For elevons, the sign/reversal should not be guessed from formalism and should be resolved from the valid ArduPlane config:

$$
\boxed{
\begin{bmatrix}
\delta_L^{cmd}\\
\delta_R^{cmd}
\end{bmatrix}
=
Sat_{[-0.53,\,0.53]^2}
\left(
M_E^{AP}
\begin{bmatrix}a\\e\end{bmatrix}
+b_E
\right).
}
\tag{L5-PHX-12}
$$

where \(M_E^{AP}\) is the versioned elevon mixer matrix and \(b_E\) trim. In YAML, the angular trim is both zero elevon and the mechanical limits of \(\pm0.53\,rad\); `SERVO1_FUNCTION=77` and `SERVO2_FUNCTION=78` are assigned to left/right elevon.

For dual motors:

$$
\boxed{
\begin{bmatrix}
\eta_L^{cmd}\\
\eta_R^{cmd}
\end{bmatrix}
=
Sat_{[0,1]^2}
\left(
\mathbf 1_2 t
+
g_{DT}
\begin{bmatrix}-1\\+1\end{bmatrix}r
\right).
}
\tag{L5-PHX-13}
$$

In the current profile:

$$
\boxed{
RUDD\_DT\_GAIN=0
\Rightarrow
g_{DT}=0
\Rightarrow
DirectYawAuthority_{DT}=0.
}
\tag{L5-PHX-14}
$$

Therefore v4 **has no right to assume differential-thrust yaw in current forward SITL as active actor**. Enabling it requires \(A_{DT}^{val}=1\), gain/sign register and HIL/flight test. Using differential thrust and elevon in flying-wing tailsitter is physically/controllably supported in [24] and the role of constrained control allocation in [25], [26].

## 7A.6. Dynamics of real Phoenix engines

The YAML source-driven engine rule goes directly into the prediction model. For \(i\in\{L,R\}\):

$$
\boxed{
\tau_{m,i}(\dot\omega_i)
\dot\omega_i
=
\omega_{i}^{cmd}-\omega_i,
\qquad
\tau_{m,i}
=
\begin{cases}
0.016~s,&\dot\omega_i\ge0,\\
0.020~s,&\dot\omega_i<0.
\end{cases}
}
\tag{L5-PHX-15}
$$

$$
\boxed{
0\le\omega_i\le800~rad/s,
\qquad
T_i=k_T\omega_i^2,
\qquad
0\le T_i\le5.03296~N.
}
\tag{L5-PHX-16}
$$

and reaction torque with rotor rotation direction:

$$
\boxed{
Q_i
=
\sigma_i k_Q T_i,
\qquad
\sigma_L=-\sigma_R,
\qquad
k_Q=0.023~m.
}
\tag{L5-PHX-17}
$$

The normalized command relation to engine speed depends on an actual ESC/motor map and should not be assumed to be linear:

$$
\boxed{
\omega_i^{cmd}
=
\mathcal F_{ESC,i}
\left(
\eta_i^{cmd},V_{bat},\Theta_{ESC,i}
\right),
\qquad
\mathcal F_{ESC,i}\ \text{monotone and identified}.
}
\tag{L5-PHX-18}
$$

The \(T\propto\omega^2\) rule and the necessity of characterization of the PWM/rotor/force map in electric propulsion UAV are set out in Piljek et al. [28]; the importance of motor dynamics for UAV control is also reported in Pounds et al. [27] and tail-sitter actor-dynamics in Wang et al. [29].

## 7A.7. Servo/elevon dynamics and the detected YAML gap

For each elevon, the prediction model must have a minimum lag and rate-limit:

$$
\boxed{
\tau_{\delta,i}
\dot\delta_i
=
\delta_i^{cmd}-\delta_i,
\qquad
|\delta_i|\le0.53~rad,
\qquad
|\dot\delta_i|\le\dot\delta_i^{max}.
}
\tag{L5-PHX-19}
$$

However, `phoenix_drone_v3.yaml` does not provide source-validated values for \(\tau_{\delta,i}\) or \(\dot\delta_i^{max}\). Therefore, v4 makes them mandatory identification parameters instead of making hypothetical numbers:

$$
\boxed{
A_{servo}^{id}
=
\mathbf1
\left[
ValidID(\tau_{\delta,L},\tau_{\delta,R},
\dot\delta_L^{max},\dot\delta_R^{max})=1
\right].
}
\tag{L5-PHX-20}
$$

As a result, the absence of this forward SITL barrier data is not simple, but for transition/high-rate/full-envelope:

$$
\boxed{
M_{PHX}^{env}=FULL\_ENVELOPE\_CANDIDATE
\Rightarrow
A_{servo}^{id}=1.
}
\tag{L5-PHX-21}
$$

The effect of actuator bandwidth/rate limits on control allocation in [26] and the necessity of actuator dynamics in tail-sitter in [29] have empirical support.

## 7A.8. airframe dynamic model and propulsive-aerodynamic coupling

The Phoenix reference nonlinear model is considered to be parsed:

$$
\boxed{
\dot{\mathbf x}_{PHX}
=
f_{RB}(\mathbf x)
+f_{aero}(\mathbf x,\delta_L,\delta_R;\Theta_a)
+f_{prop}(\mathbf x,\omega_L,\omega_R;\Theta_p)
+f_{pw}(\mathbf x,\delta,\omega;\Theta_{pw})
+E_w\mathbf w_C.
}
\tag{L5-PHX-22}
$$

In it, `official_propwash_plugin` YAML has the following source-identified parameters:

\[
k_{lift}=3.48\times10^{-6},\quad
k_{drag}=1.75\times10^{-6},\quad
k_{pitch}=-3.44\times10^{-7},
\]

with \((0,\pm0.195,0.036)\,m\) left/right effect points. These coefficients are used only in the framework of source plugin semantics and should not be mixed with conventional JSBSim derivatives that have low confidence.

Phoenix matrices are constructed in the correction equation (L5-31) of local embedding/linearization or vertex interpolation:

$$
\boxed{
\left(A_{PHX},B_{PHX},E_{PHX}\right)_{c,\ell}
=
\mathcal L_{qLPV}
\left(
f_{PHX},
\widehat x_{c,\ell},
\widehat\nu_{c,\ell},
\theta_{c,\ell}^{PHX}
\right).
}
\tag{L5-PHX-23}
$$

So the relationships (L5-29)–(L5-32) They are not repeated; It was just \(A,B,E,\theta\) They are for Phoenix instantiate They turn around. qLPV-MPC Roy UAV with QP real-time in [20] and successive-linearization MPC Roy tail-sitter with propulsion/aero disturbance in [21] It has been supported.

## 7A.9. transition: LPV vertex blending with validating gate

For the formal full-envelope, three dynamic regions are defined:

$$
\boxed{
\mathcal V_{PHX}
=
\{HOVER,TRANSITION,FORWARD\},
\qquad
\mu_H+\mu_T+\mu_F=1,
\qquad
\mu_j\in[0,1].
}
\tag{L5-PHX-24}
$$

Weights are derived from physical state, not just a mode flag:

$$
\boxed{
\begin{bmatrix}
\mu_H&\mu_T&\mu_F
\end{bmatrix}
=
\mathcal S_{tr}
\left(
V_a,\bar q,q,\mathbf v_a^b,\lambda_{tr}
\right).
}
\tag{L5-PHX-25}
$$

and vertex model for qLPV:

$$
\boxed{
\begin{aligned}
A_{PHX}(\theta)&=\mu_HA_H+\mu_TA_T+\mu_FA_F,\\
B_{PHX}(\theta)&=\mu_HB_H+\mu_TB_T+\mu_FB_F,\\
E_{PHX}(\theta)&=\mu_HE_H+\mu_TE_T+\mu_FE_F.
\end{aligned}
}
\tag{L5-PHX-26}
$$

But with the current config:

$$
\boxed{
A_{transition}^{val}=0
\Rightarrow
(\mu_H,\mu_T,\mu_F)=(0,0,1)
\quad\text{for the authorized current profile}.
}
\tag{L5-PHX-27}
$$

This formalization closes the transition gap, but does not violate the boundary evidence. The drastic change of dynamics in the transition tailsitter and the necessity of the specific controller/model are shown in [22], [23]; LPV scheduling on flight envelope is also shown in [30] flight-tested.

## 7A.10. Connecting sensors and three Twins to Phoenix qLPV

qLPV-MPC does not convert raw sensor data directly to PWM. The Phoenix contract is as follows:

$$
\boxed{
\begin{aligned}
\mathcal Y_k^{sens}
&\rightarrow DT_{MESA-NAV}
\rightarrow(\widehat x_k^{nav},\Sigma_k^{nav}),\\
DT_{Climate}
&\rightarrow(\widehat{\mathbf w}_{C,k},\Sigma_k^C),\\
DT_{WingMPET}
&\rightarrow
(\widehat\Xi_c,F_c,E_c,J_{C,c},\mu_c),\\
\{DT_M,DT_C,DT_W\}
&\rightarrow L3\rightarrow STD_k\rightarrow L4\rightarrow\mathcal C_{k,c}\rightarrow L5.
\end{aligned}
}
\tag{L5-PHX-28}
$$

Sensor contract YAML includes IMU, magnetometer, barometer, airspeed, position/velocity/attitude, battery, ArduPilot wind estimate and ultrasonic 3D wind. The three independent semantic `sensor_observation`, `ArduPilot WIND estimate` and `JSBSim environment truth` should not be lumped together.

The TEP still imports the trust/uncertainty of each Twin from the defined path §24B; the CRP/SARG/MRG also set \(\Gamma_k\), objective weights and constraints.

## 7A.11. Phoenix-specific actuator/airframe in QP

Hard adverbs given to qLPV-QP and PSF include at least:

$$
\boxed{
\begin{aligned}
&|\delta_L|,|\delta_R|\le0.53~rad,
\qquad 0\le\eta_L,\eta_R\le1,\\
&0\le\omega_L,\omega_R\le800~rad/s,
\qquad 0\le T_L,T_R\le5.03296~N,\\
&|p|\le300^\circ/s,
\quad |q|\le200^\circ/s,
\quad |r|\le150^\circ/s,\\
&|\phi|\le45^\circ,
\quad |\gamma_f|\le20^\circ,
\quad n\le2.5,
\quad |\beta|\le12^\circ.
\end{aligned}
}
\tag{L5-PHX-29}
$$

speed/aerodynamic quantities with uncertain ranges YAML are entered as uncertain parameter set:

$$
\boxed{
\Theta_{PHX}^{unc}
\in
\left\{
S\in[0.11,0.14],
C_{L,max}\in[0.9,1.2],
V_{stall}\in[7.9,10.3],
V_{cruise}\in[10,17],
V_{max}\in[15,22]
\right\}.
}
\tag{L5-PHX-30}
$$

Since the confidence of some of these values is low/medium, they should not be interpreted as a servo joint or motor law validated source bound; tightening/robustification should use the uncertainty of existing machinery §4/§9.

## 7A.12. Specialization of existing objectives without creating parallel objective

To prevent duplication, the objective vector (L5-40) does not change classification; only two components available for Phoenix are instantiated:

$$
\boxed{
J_{energy,c}^{PHX}
=
\sum_{\ell=0}^{H-1}
V_{bat,\ell}
\left(I_{L,\ell}+I_{R,\ell}\right)\Delta t,
}
\tag{L5-PHX-31}
$$

and control-effort/smoothness:

$$
\boxed{
J_{\Delta u,c}^{PHX}
=
\sum_{\ell=0}^{H-1}
\left(
\|\Delta\delta_{c,\ell}\|_{R_\delta}^2
+\|\Delta\eta_{c,\ell}\|_{R_\eta}^2
+\|u_{c,\ell}-u_{c,\ell-1}\|_{R_{rate}}^2
\right).
}
\tag{L5-PHX-32}
$$

This specialization remains below the hierarchy (L5-47); i.e. safety/risk and consistency take precedence over energy savings. Dynamic control allocation is supported by rate penalty and saturation in [26] and the actuator dynamics effect in [29].

## 7A.13. Mapping \(u^*\rightarrow PWM/servo\) without bypassing ArduPilot

According to YAML, PT_LIB sends the pilot-domain command and **ArduPilot elevator/motor mixing**. So the official v4 path:

$$
\boxed{
\nu_{PHX,k}^{*}
\xrightarrow{PT\_LIB}
ArduPlaneMixer
\xrightarrow{SERVOx\_FUNCTION}
\mathbf{PWM}_{1:4}
\xrightarrow{ESC/Servo}
\mathbf u_{PHX}^{phys}.
}
\tag{L5-PHX-33}
$$

Current anchors output:

$$
\boxed{
\begin{aligned}
&PWM_{1,2}\in[1000,2000]~\mu s,
\qquad PWM_{1,2}^{trim}=1500~\mu s,\\
&PWM_{3,4}\in[1000,2000]~\mu s,
\qquad PWM_{3,4}^{trim}=1000~\mu s,
\end{aligned}
}
\tag{L5-PHX-34}
$$

By mapping the functions:

\[
SERVO1\_FUNCTION=77,\quad
SERVO2\_FUNCTION=78,\quad
SERVO3\_FUNCTION=73,\quad
SERVO4\_FUNCTION=74.
\]

If a direct-PWM backend is created in the future, mapping should be calibration-aware:

$$
\boxed{
PWM_j
=
\mathcal P_j
\left(
u_j;
PWM_j^{min},PWM_j^{trim},PWM_j^{max},REV_j\right),
\qquad
DirectPWMAllowed
\Rightarrow
A_{PWM}^{val}=1.
}
\tag{L5-PHX-35}
$$

In the current profile, `DirectPWMAllowed=0` and ArduPilot remain the reference mixer/output. This decision is consistent with the architecture control allocation in [25]; Wang et al.'s paper [29] suggests direct-PWM with the actuator-aware allocation is technically possible, but v4 does not impose it on Phoenix without validation. Piljek et al. [28] also illustrates the importance of identifying the actual map PWM→propulsion.

## 7A.14. Specialization Adverb Verification-Preserving Tube

The existing Tube §8 for Phoenix must maintain physical-actuator envelope in addition to the state tube:

$$
\boxed{
\Delta\nu_{c,\ell}
\in
\mathcal U_{c,\ell}^{VP}
\quad\land\quad
\mathcal M_{AP}^{PHX}(\widehat\nu+\Delta\nu)
\in
\mathcal U_{PHX}^{phys}
\Rightarrow
A_{c}^{VP,PHX}=1.
}
\tag{L5-PHX-36}
$$

Which:

$$
\boxed{
\mathcal U_{PHX}^{phys}
=
[-0.53,0.53]^2
\times[0,1]^2
\cap
\mathcal U_{motor-dyn}
\cap
\mathcal U_{servo-rate}.
}
\tag{L5-PHX-37}
$$

In this way, qLPV cannot convert candidate verified to new action with correction that saturates the mixer or violates motor/servo dynamics.

## 7A.15. computational edge profile for Phoenix

To maintain Edge execution capability:

$$
\boxed{
N_{act}^{PHX}=4,
\qquad
N_{motor-state}=2,
\qquad
N_{servo-state}=2,
}
\tag{L5-PHX-38}
$$

The fast path rules are:

- Normal elevon/throttle mixing with fixed matrix/calibration and bounded saturation;
- dynamic allocation QP is only invoked in case of saturation/rate conflict or active profile;
- qLPV vertices/Jacobians are cached/precompute for valid envelope and full nonlinear re-identification is not performed in fast path;
- motor/servo state propagation is small and fixed-size;
- `EDGE-ROBUST` profile remains the default;
- CPU reduction only dims horizon/scenario/sensitivity and relaxes no physical actor bound or transition-validation gate.

The qLPV-MPC for UAV aims to reduce runtime and real-time QP in [20], dynamic QP allocation with constraint/rate penalty in [26] and LPV flight-control scheduling in flight test in [30].

## 7A.16. Phoenix v4 compliance summation

$$
\boxed{
\begin{aligned}
Sensors/Twins/Knowledge
&\rightarrow
\mathcal C_{k,c}^{flight}
\rightarrow
ERA\!-\!qLPV\!-\!MPC
\\
&\xrightarrow{\mathcal S_{PHX}}
\nu_{PHX}^{*}
\rightarrow
\mathcal M_{AP}^{PHX}
\rightarrow
\{\delta_L,\delta_R,\eta_L,\eta_R\}^{pred}
\\
&\rightarrow
Motor/ServoDynamics
\rightarrow
VP/PSF/RTA
\rightarrow
PT\_LIB/ArduPlane
\rightarrow
PWM_{1:4}.
\end{aligned}
}
\tag{L5-PHX-39}
$$

This relationship **does not create a new path independent of Layer 5**; \(\mathcal S_{PHX}\) binding between existing qLPV and actual airframe actuators.

### Journal of this Specialization

- [20] Rodriguez-Guevara, Favela-Contreras & Gonzalez-Villarreal, *Machines*, 2023 — qLPV-MPC for UAV/quadrotor, QP and real-time suitability.
- [21] Zhou et al., *Control Engineering Practice*, 2019 — MPC successful-linearization for tail-sitter VTOL with propulsion/aerodynamics and wind disturbance.
- [22] Yang et al., *Aerospace Science and Technology*, 2024 — drastic change of dynamics in transition tail-sitter and the need for transition-specific model/control.
- [23] Li et al., *Aerospace Science and Technology*, 2018 — nonlinear robot control in flight-mode transition tail-sitter.
- [24] Tal & Karaman, *Journal of Guidance, Control, and Dynamics*, 2022 — tailsitter flying-wing full-envelope, elevon in propwash and differential thrust.
- [25] Johansen & Fossen, *Automatica*, 2013 — control allocation architecture and handling saturation/rate/secondary objectives.
- [26] Härkegård, *Journal of Guidance, Control, and Dynamics*, 2004 — constrained quadratic-programming dynamic allocation with position/rate saturation.
- [27] Pounds, Mahony & Corke, *Control Engineering Practice*, 2010 — rotor-speed/motor dynamics in UAV and the importance of the actuator response.
- [28] Piljek, Kotarski & Krznar, *Applied Sciences*, 2020 — characterization propagation, \(T=k_f\omega^2\) and static maps based on PWM/rotor.
- [29] Wang et al., *Aerospace Science and Technology*, 2026 — tail-sitter actuator dynamics and direct PWM/control-allocation; basis of importance of servo/motor lag and PWM mapping.
- [30] Weiser, Ossmann & Looye, *CEAS Aeronautical Journal*, 2020 — LPV scheduling on flight envelope and flight-test validation.


---

# 8. Verification-Preserving Tube

To prevent 4 verification from being lost:

$$
\boxed{
e_{c,\ell}
\in
\mathcal Z_{c,\ell}^{VP}
}
\tag{L5-33}
$$

$$
\boxed{
\Delta u_{c,\ell}
\in
\mathcal U_{c,\ell}^{VP}
}
\tag{L5-34}
$$

As a result:

$$
\boxed{
x_{c,\ell}
\in
\widehat x_{c,\ell}
\oplus
\mathcal Z_{c,\ell}^{VP}
}
\tag{L5-35}
$$

$$
\boxed{
u_{c,\ell}
\in
\widehat u_{c,\ell}
\oplus
\mathcal U_{c,\ell}^{VP}
}
\tag{L5-36}
$$

And:

$$
\boxed{
(e,\Delta u)\notin
(\mathcal Z^{VP},\mathcal U^{VP})
\Rightarrow
A_c^{VP}=0.
}
\tag{L5-37}
$$

### Definition of variables

**\(\mathcal Z_{c,\ell}^{VP}\)**: verification-preserving state-error tube.

**\(\mathcal U_{c,\ell}^{VP}\)**: verification-preserving control-correction tube.

**\(\oplus\)**: Minkowski sum.

**\(A_c^{VP}\)**: Indicator maintains verification envelope.

### Target

Layer 5 does not have the right to modify the candidate verified to the extent that it is no longer the valid candidate Layer 4.

### Reference

Tube qLPV-MPC is provided for disturbance, constraint handling and reduced complexity in the work of Singh et al. ([ScienceDirect][11])

**Singh, Ghosh, Singh & Dworak**, “Gain-scheduled tube-based MPC for quasi-LPV systems using vertex models,” *Journal of Process Control*, 158, 103617, 2026, DOI: 10.1016/j.jprocont.2025.103617. ([ScienceDirect][11])

> The term **Verification-Preserving Tube** in this formalism is a proprietary extension of TDDT on the idea of the MPC Tube.

---

# 9. Chance-Constrained qLPV-MPC

For the constraint of \(r\):

$$
\boxed{
\Pr
\left[
g_r(x_{c,\ell},u_{c,\ell})\le0
\right]
\ge
1-\epsilon_r
}
\tag{L5-38}
$$

And:

$$
\boxed{
\sum_r\epsilon_r
\le
\alpha_{risk}.
}
\tag{L5-39}
$$

### Definition of variables

**\(g_r\)**: Constraint function number \(r\).

**\(\Pr[\cdot]\)**: probability operator.

**\(\epsilon_r\)**: Violation probability assigned to the \(r\) constraint.

**\(\alpha_{risk}\)**: Total risk budget.

### Target

Controlled use of statistical uncertainty rather than complete worst-case conservatism.

### References

Chen et al. directly solve qLPV systems with stochastic additive disturbance and chance constraints within the tube-based QP framework. ([DOI][10])

Farina et al. also reviewed formal foundations and trade-offs between chance constraints, feasibility and computational complexity. ([ScienceDirect][4])

---

# 10. Multi-Criteria Target Function and Lexicographic

First of all, the candidate objectives:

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
\tag{L5-40}
$$

Normalization:

$$
\boxed{
\widetilde J_{m,c}
=
\frac{
J_{m,c}-J_m^{best}
}{
J_m^{worst}-J_m^{best}+\varepsilon_J
}
}
\tag{L5-41}
$$

But safety-critical objectives are not weighted-sum; hierarchy:

$$
\boxed{
\mathfrak J_c
=
\operatorname{lex}
\left[
\mathcal J_c^{(1)},
\mathcal J_c^{(2)},
\mathcal J_c^{(3)},
\mathcal J_c^{(4)}
\right]
}
\tag{L5-42}
$$

Suggestion:

$$
\boxed{
\mathcal J_c^{(1)}
=
[
J_{risk},
J_{cons},
-J_{margin}
]
}
\tag{L5-43}
$$

$$
\boxed{
\mathcal J_c^{(2)}
=
J_{mission}
}
\tag{L5-44}
$$

$$
\boxed{
\mathcal J_c^{(3)}
=
\beta_TJ_{time}
+
\beta_EJ_{energy}
}
\tag{L5-45}
$$

$$
\boxed{
\mathcal J_c^{(4)}
=
\beta_{\Delta u}J_{\Delta u}
+
\beta_SJ_{sens}
}
\tag{L5-46}
$$

### Definition of variables

**\(\mathbf J_c\)**: Vector completes candidate objectives.

**\(J_{mission}\)**: mission-deviation cost.

**\(J_{time}\)**: predicted time cost.

**\(J_{energy}\)**: energy cost.

**\(J_{risk}\)**: risk cost.

**\(J_{unc}\)**: uncertainty cost.

**\(J_{cons}\)**: network inconsistency cost.

**\(J_{margin}\)**: consistency/stability margin objective.

**\(J_{\Delta u}\)**: control correction effort.

**\(J_{sens}\)**: sensitivity/fragility cost.

**\(\widetilde J_{m,c}\)**: normalized objective.

**\(J_m^{best}\)**: Best reference value.

**\(J_m^{worst}\)**: Worst reference value.

**\(\varepsilon_J\)**: small numerical regularizer.

**\(\operatorname{lex}\)**: lexicographic ordering operator.

**\(\mathcal J^{(p)}\)**: Objective priority level number \(p\).

**\(\beta_T,\beta_E,\beta_{\Delta u},\beta_S\)**: Weights inside a priority level.

### Target

Maintaining a strict priority:

$$
\boxed{
Safety/Risk
\succ
Consistency
\succ
Mission
\succ
Time/Energy
\succ
ControlEffort.
}
\tag{L5-47}
$$

### References

He, Wang & Sun have solved the multi-objective MPC problem in a lexicographic hierarchy and recursive feasibility/stability analysis; they have also proposed a low-cost suboptimal algorithm to reduce computability ([ScienceDirect][7])

**He, Wang & Sun**, “On stability of multiobjective NMPC with objective prioritization,” *Automatica*, 57, 189–198, 2015, DOI: 10.1016/j.automatica.2015.04.024. ([ScienceDirect][7])

Change online Priorities are also in He, Li & Du formalized It has been. ([ScienceDirect][8])

---

# 11. Candidate Selection No Pareto Generation Re-

Layer 5 should be:

$$
\boxed{
\mathcal P_k^*
\rightarrow
\mathcal C_{5,k}^{adm}
\rightarrow
Solve_{qLPV}
}
\tag{L5-48}
$$

Do not build Pareto again.

For each \(c\):

$$
\boxed{
Q_c
=
Solve
\left(
\mathcal K_{qLPV}
\mid
\mathcal C_{k,c}
\right)
}
\tag{L5-49}
$$

And:

$$
\boxed{
c_k^*
=
\operatorname{LexMin}_{c\in\mathcal C_{5,k}^{adm}}
Q_c.
}
\tag{L5-50}
$$

### Definition of variables

**\(Q_c\)**: Result of optimization candidate \(c\).

**\(Solve_{qLPV}\)**: solver qLPV-MPC.

**\(c_k^*\)**: Final choice candidate.

**\(\operatorname{LexMin}\)**: Selection based on lexicographic ordering.

### Target

Use Layer 4 compute capital and avoid repetitive optimization.

### Edge

$$
\boxed{
N_{solve}
=
|\mathcal C_{5,k}^{adm}|
\ll
|\mathcal P_k^*|.
}
\tag{L5-51}
$$

### Reference

Chen’s qLPV-González and qLPV-SMPC work shows QP-based realization to reduce computational burden. ([Wiley Online Library][9])

---

# 12. Sensitivity and Tie-Break

If:

$$
\boxed{
|J(c_1)-J(c_2)|
\le
\epsilon_{tie}
}
\tag{L5-52}
$$

Then the tie-break score:

$$
\boxed{
T_c
=
w_\mu q_{\mu,c}
+
w_\rho q_{\rho,c}
-
w_Rq_{R,c}
-
w_Uq_{U,c}
-
w_{\Delta u}q_{\Delta u,c}
-
w_Sq_{S,c}
}
\tag{L5-53}
$$

And:

$$
\boxed{
c^*
=
\arg\max_cT_c.
}
\tag{L5-54}
$$

Sensitivity:

$$
\boxed{
S_c
=
\max_{\delta\in\Delta_c}
\frac{
|J_c(\zeta+\delta)-J_c(\zeta)|
}{
\|\delta\|+\varepsilon_S
}
}
\tag{L5-55}
$$

### Definition of variables

**\(c_1,c_2\)**: Top two candidates.

**\(\epsilon_{tie}\)**: equality objective tolerance.

**\(T_c\)**: tie-break score.

**\(q_{\mu,c}\)**: normalized margin quality.

**\(q_{\rho,c}\)**: confidence component.

**\(q_{R,c}\)**: normalized risk.

**\(q_{U,c}\)**: normalized uncertainty.

**\(q_{\Delta u,c}\)**: normalized control effort.

**\(q_{S,c}\)**: normalized sensitivity.

**\(S_c\)**: sensitivity candidate.

**\(\zeta\)**: vector of nominal parameters.

**\(\delta\)**: perturbation.

**\(\Delta_c\)**: bounded perturbation set.

**\(\varepsilon_S\)**: numerical regularizer.

### Target

Prevent fragile candidate selection only because of very small numerical differences.

### Edge

Sensitivity only works on:

$$
\boxed{
K_S
\le
K_S^{max}
\ll N_C
}
\tag{L5-56}
$$

The top candidate is executed.

### Reference

This sensitivity formula is a custom extension of TDDT; the principle of computation reduction is supported by suboptimal hierarchical MPC in He et al. and bounded QP computation in qLPV literature. ([ScienceDirect][7])

---

# 13. Decision Confidence

Decision confidence is defined separately from Twin trust:

$$
\boxed{
\rho_k^{dec}
=
\mathcal C_\rho
(
\Delta J_{12},
q_\mu,
q_R,
q_U,
q_{FF},
q_F,
q_S
)
}
\tag{L5-57}
$$

Implementable style version (normalized form):

First, the sum of positive evidence weights is defined:

$$
\boxed{
W_+
=
\omega_\Delta+\omega_\mu+\omega_{FF}+\omega_F,
\qquad W_+>0
}
\tag{L5-58a}
$$

The confidence of the decision is then normalized to a single scale by maintaining the structure of “positive sum minus penalties”:

$$
\boxed{
\rho_k^{dec}
=
clip_{[0,1]}
\left[
\frac{
\omega_\Delta q_\Delta+
\omega_\mu q_\mu+
\omega_{FF}q_{FF}+
\omega_Fq_F
-
\omega_Rq_R
-
\omega_Uq_U
-
\omega_Sq_S
}{W_+}
\right]
}
\tag{L5-58N}
$$

This normalization maintains the original ratios of weights, maps the best positive evidence vector \((q_\Delta,q_\mu,q_{FF},q_F)=(1,1,1,1)\) to \(\rho_k^{dec}=1\) in the absence of a penalty, and keeps the penalties on the same normalized scale. The condition \(W_+>0\) is mandatory; if \(W_+\le0\) or any confidence weight is negative, implementation must act fail-closed and consider operational confidence to be zero. This change does not loosen any operational threshold, PSF, RTA, government or FINAL gate.

With:

$$
\boxed{
\Delta J_{12}
=
J(c_2)-J(c_1).
}
\tag{L5-59}
$$


For lexicographic **realizations in accordance with L5-42, the separation quantity should not be calculated with the simple addition of objectives belonging to different priority levels, since the cancellation between lower levels can hide the actual distance between the first two decisions. The first level that separates the two candidates beyond the tolerance of the same level is determined:

$$
\boxed{
p^*
=
\min\left\{
p:\left|\mathcal J_{c_2}^{(p)}-\mathcal J_{c_1}^{(p)}\right|>\epsilon_{lex}^{(p)}
\right\}.
}
\tag{L5-59a}
$$

Then the separation confidence component is:

$$
\boxed{
q_\Delta
=
clip_{[0,1]}\left[
\frac{\left|\mathcal J_{c_2}^{(p^*)}-\mathcal J_{c_1}^{(p^*)}\right|}
{\left|\mathcal J_{c_2}^{(p^*)}\right|+\left|\mathcal J_{c_1}^{(p^*)}\right|+\varepsilon_J}
\right].
}
\tag{L5-59b}
$$

If no level over lexicographic tolerance separates the two candidates, $q_\Delta=0$. If only one admissible candidate is available, it is considered $q_\Delta=1$. This definition aligns confidence with the same lexicographic decision operator and does not change any threshold, PSF, RTA, governance or FINAL gate.

### Definition of variables

**\(\rho_k^{dec}\)**: confidence of machine decision.

**\(\mathcal C_\rho\)**: confidence aggregation function.

**\(\Delta J_{12}\)**: Separation between the first and second candidate.

**\(q_\mu\)**: normalized margin score.

**\(q_R\)**: normalized risk penalty.

**\(q_U\)**: normalized uncertainty penalty.

**\(q_{FF}\)**: full-fidelity verification confidence.

**\(q_F\)**: freshness confidence.

**\(q_S\)**: sensitivity penalty.

**\(\omega_*\)**: Non-negative weights of confidence aggregation.

**\(W_+\)**: Total weights of four positive confidence components and normalization factor L5-58N.

**\(clip_{[0,1]}\)**: Limiter to the range from 0 to 1.

### invariant

$$
\boxed{
\rho^{dec}
\neq
W^{epi}
\neq
R^{operational}.
}
\tag{L5-60}
$$

### Target

Determine the amount of confidence **to current selection**, not Twin quality.

### Reference

New research human-machine shared control It shows machine decision confidence It can be based on uncertainty/risk from trust Kelly or control authority Be separated and for authority allocation to be used. ([ScienceDirect][12])

**“A dual confidence evaluation-based shared control approach for human-machine collaboration,” Neurocomputing, 677, 133104, 2026, DOI: 10.1016/j.neucom.2026.133104.** ([ScienceDirect][12])

> The exact form (L5-58) is a custom TDDT aggregation.

---

# 14. Operational Mode and Human Authority

$$
\boxed{
M_k^{op}
\in
\{
AUTO,
SUPERVISED,
ADVISORY,
HOLD
\}.
}
\tag{L5-61}
$$

Example of transition:

$$
\boxed{
M_k^{op}
=
AUTO
\iff
\rho_k^{dec}\ge\rho_{AUTO}
\land
R_k\le R_{AUTO}
\land
A_k^{auth}=1
}
\tag{L5-62}
$$

$$
\boxed{
M_k^{op}
=
SUPERVISED
\iff
\rho_{SUP}\le\rho_k^{dec}<\rho_{AUTO}.
}
\tag{L5-63}
$$

In Supervised:

$$
\boxed{
A_k^{commit}
=
A_k^{human}
A_k^{safe}.
}
\tag{L5-64}
$$

### Definition of variables

**\(M_k^{op}\)**: operating mode.

**\(\rho_{AUTO}\)**: confidence threshold for autonomous operation.

**\(\rho_{SUP}\)**: confidence threshold for supervised operation.

**\(R_k\)**: The risk of the chosen decision.

**\(R_{AUTO}\)**: The risk ceiling for AUTO.

**\(A_k^{auth}\)**: authorization indicator.

**\(A_k^{human}\)**: human approval indicator.

**\(A_k^{safe}\)**: safety approval indicator.

**\(A_k^{commit}\)**: The commit permission.

### Target

Convert confidence/risk/policy to appropriate machine authority level.

### References

Flemisch et al. formalize/conceptualize the relationship between human and machine (Springer][13]).

**Flemisch et al.**, “Joining the blunt and the pointy end of the spear...,” *Cognition, Technology & Work*, 21, 555–568, 2019, DOI: 10.1007/s10111-019-00576-1. ([Springer][13])

Human-in-the-loop MPC has also been reviewed supervisory layer in literature. ([ScienceDirect][14])

---

# 15. Recommendation, Decision and ControlAction

Three types are defined separately:

$$
\boxed{
\mathcal R_k^{rec}
=
\{
Rank_k,
Scores_k,
Tradeoff_k,
Evidence_k
\}
}
\tag{L5-65}
$$

$$
\boxed{
\mathcal D_k
=
\{
decisionID,
candidateID,
M_k^{op},
\rho_k^{dec},
approval_k
\}
}
\tag{L5-66}
$$

$$
\boxed{
\mathcal A_k^{ctrl}
=
\{
u_{k|k},
Targets_k,
Constraints_k,
\tau_k^{apply},
\tau_k^{deadline}
\}.
}
\tag{L5-67}
$$

So:

$$
\boxed{
\mathcal R_k^{rec}
\neq
\mathcal D_k
\neq
\mathcal A_k^{ctrl}.
}
\tag{L5-68}
$$

### Definition of variables

**\(\mathcal R_k^{rec}\)**: recommendation object.

**\(Rank_k\)**: The order of candidates.

**\(Scores_k\)**: objective/confidence scores.

**\(Tradeoff_k\)**: trade-off explanation.

**\(Evidence_k\)**: evidence supporting recommendation.

**\(\mathcal D_k\)**: committed logical decision.

**\(decisionID\)**: The ID of the decision.

**\(candidateID\)**: Identifier of the selected candidate.

**\(approval_k\)**: human/system authorization record.

**\(\mathcal A_k^{ctrl}\)**: control action object.

**\(u_{k|k}\)**: The first action of the current horizon.

**\(Targets_k\)**: actuator targets.

**\(Constraints_k\)**: execution constraints.

**\(\tau_k^{apply}\)**: Valid time of application.

**\(\tau_k^{deadline}\)**: Last allowed run time.

### Target

Possibility of true `ADVISORY` without converting recommendation to actualization.

### Reference

The cooperative guidance/control separation of supervisory/meta-control is consistent with the framework of Flemisch et al. ([Springer][13])

---

# 16. Predictive Safety Filter Independent

Output of the optimizer:

$$
u_k^{qLPV}
$$

First it goes into filter:

$$
\boxed{
u_k^{PSF}
=
\arg\min_{u}
\|u-u_k^{qLPV}\|_R^2
}
\tag{L5-69}
$$

Under:

$$
\boxed{
x_{\ell+1}=f_s(x_\ell,u_\ell)
}
\tag{L5-70}
$$

$$
\boxed{
x_\ell\in\mathcal X_{safe},
\qquad
u_\ell\in\mathcal U_{safe}.
}
\tag{L5-71}
$$

And:

$$
\boxed{
Gate_k^{PSF}
=
\mathbf1[
\exists~safe~trajectory
].
}
\tag{L5-72}
$$

### Definition of variables

**\(u_k^{qLPV}\)**: Action proposed by qLPV-MPC.

**\(u_k^{PSF}\)**: action verified or modified by safety filter.

**\(R\)**: penalty matrix for the deviation of the original action.

**\(f_s\)**: safety prediction model.

**\(\mathcal X_{safe}\)**: safe state set.

**\(\mathcal U_{safe}\)**: safe input set.

**\(Gate_k^{PSF}\)**: safety-filter approval.

### Target

Even the solver/policy error should not go directly to the actuator.

### Direct reference

Wabersich & Zeilinger introduce predictive safety filter to modify/accept control proposal under state/input constraints. ([ScienceDirect][15])

**Wabersich & Zeilinger**, “A predictive safety filter for learning-based control of constrained nonlinear dynamical systems,” *Automatica*, 129, 109597, 2021, DOI: 10.1016/j.automatica.2021.109597. ([ScienceDirect][15])

---

# 17. Runtime Assurance and Fallback

The two controllers:

$$
\boxed{
\mathcal K_A
=
ERA\!-\!qLPV\!-\!MPC
}
\tag{L5-73}
$$

$$
\boxed{
\mathcal K_B
=
BaselineSafeController.
}
\tag{L5-74}
$$

Decision module:

$$
\boxed{
u_k^{exec}
=
\begin{cases}
u_k^{PSF},&
Gate_k^{RTA}=1,
\\
u_k^{B},&
Gate_k^{RTA}=0.
\end{cases}
}
\tag{L5-75}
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
emergency.
}
\tag{L5-76}
$$

### Definition of variables

**\(\mathcal K_A\)**: advanced controller.

**\(\mathcal K_B\)**: certified/validated baseline controller.

**\(Gate_k^{RTA}\)**: runtime-assurance decision.

**\(u_k^{exec}\)**: Applicable action.

**\(u_k^B\)**: backup safe action.

**\(lastSafe\)**: Last valid action.

**\(conservative\)**: Conservative policy.

**\(hold\)**: Maintain a defined secure status or command.

**\(emergency\)**: domain-specific terminal safe behavior.

### Target

Safety remains even in the failure or infeasibility of the qLPV core.

### References

Black-Box Simplex formalizes precisely switching between advanced and baseline controller for Runtime Assurance. ([Stony Brook University][2])

Nezami et al. And also the architecture They provide that unsafe operating-controller input  block and backup input He does the; Version of version robust It Tube MPC and also the supervisor It adds. ([University of Luebeck][1])

---

# 18. Governance, Authorization and Provenance

$$
\boxed{
\pi_k^{dec}
=
\{
decisionID,
candidateID,
v_k,
h_k,
policyVersion,
modelSetID,
\beta_k^{dec},
\rho_k^{dec},
EvidenceType,
humanApprover,
t_k^{decision}
\}
}
\tag{L5-77}
$$

With:

$$
\boxed{
EvidenceType
\in
\{
simulation,
reference,
HIL,
field
\}.
}
\tag{L5-78}
$$

And:

$$
\boxed{
Confidence_{simulation}
\not\equiv
Confidence_{operational}.
}
\tag{L5-79}
$$

Authorization:

$$
\boxed{
A_k^{GOV}
=
A_k^{identity}
A_k^{policy}
A_k^{authority}.
}
\tag{L5-80}
$$

### Definition of variables

**\(\pi_k^{dec}\)**: perfect provenance of decision.

**\(policyVersion\)**: version of the policy.

**\(modelSetID\)**: ID of the set of models used.

**\(EvidenceType\)**: Type of evidence behind the decision.

**\(humanApprover\)**: Role/approver ID, if needed.

**\(A_k^{identity}\)**: Credit identity/source.

**\(A_k^{policy}\)**: Compliance of decision with policy.

*\(A_k^{authority}\)*: The existence of a legal/operational authority to execute.

**\(A_k^{GOV}\)**: Final governance authorization.

### Target

A complete overhaul of what decision, on what evidence, with what model and policy and by what authority was issued.

### Reference

Zhou 2024 is a good basis for immutable/tracable digital twin data and verifiable transactions. ([Frontiers][3]) Meta-Twins also introduces its layout, execution history, and quality gates as auditable metadata. ([Springer][16])

---

# 19. Read-Only Network Invariant

There is no write path from Layer 5 to the N-Twin network:

$$
\boxed{
Commit_5(W)=
Commit_5(K)=
Commit_5(G)=0.
}
\tag{L5-81}
$$

As a result:

$$
\boxed{
(\widehat W,\widehat K,\widehat G)
\rightarrow
Scheduling/Constraints
\not\rightarrow
PersistentUpdate.
}
\tag{L5-82}
$$

### Definition of variables

**\(Commit_5(\cdot)\)**: Permanent commit action by Layer 5.

**\(W\)**: Twin trust weights.

**\(K\)**: coupling state.

**\(G\)**: network topology.

**\(PersistentUpdate\)**: Stable network change.

### Target

Maintain separation of layers and prevent hidden adaptations inside the decision controller.

This principle is also true with the Layer 4 convention, which keeps the predicted \(W,K,G\) hypothetical. 

---

# 20. Receding-Horizon Commit

If the solution is:

$$
\boxed{
\mathbf U_k^*
=
[
u_{k|k}^*,
u_{k+1|k}^*,
\dots,
u_{k+H-1|k}^*
]
}
\tag{L5-83}
$$

All right, just:

$$
\boxed{
u_k^{cmd}
=
u_{k|k}^*
}
\tag{L5-84}
$$

It becomes a commit.

Then:

$$
\boxed{
x_{k+1}
\rightarrow
New~Snapshot
\rightarrow
New~Optimization.
}
\tag{L5-85}
$$

### Definition of variables

**\(\mathbf U_k^*\)**: optimal control sequence.

**\(u_{k+j|k}^*\)**: Predicted action for \(k+j\) time based on \(k\) time information.

**\(u_k^{cmd}\)**: The only action committed.

**\(x_{k+1}\)**: New state observed.

### Target

Maintain the principle of receiving horizon and prevent the execution of the open-loop entire sequence.

### References

This inherent principle MPC and in the formulationthe High qLPV-MPC, stochastic qLPV-MPC and lexicographic MPC It is used. ([Wiley Online Library][9])

---

# 21. Layer 5 Official Contract → Layer 6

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
\tag{L5-86}
$$

And the condition of issuance:

$$
\boxed{
Gate_k^{FINAL}
=
A_k^{CI}
A_k^{ADM}
A_k^{VP}
Gate_k^{PSF}
Gate_k^{RTA}
A_k^{GOV}.
}
\tag{L5-87}
$$

Only if:

$$
\boxed{
Gate_k^{FINAL}=1
}
\tag{L5-88}
$$

Then:

$$
\boxed{
\mathcal O_{5,k}
\rightarrow Layer~6.
}
\tag{L5-89}
$$

Equations (L5-86) to (L5-89) are valid in v4 for the `ONLINE_JSBSIM` path. In `OFFLINE_SE`, the decision output is not sent to Layer 6, and the Layer 2 virtual path is enabled:

$$
\boxed{
M_k^{learn}=OFFLINE\_SE
\Rightarrow
\mathcal O_{5,k}^{train}
\rightarrow
\mathcal A_{2}^{virt}
\rightarrow
\mathcal E_{L2}^{off},
\qquad
Call(Layer6)=0.
}
\tag{L5-SE-10}
$$

In the online/SITL route:

$$
\boxed{
M_k^{learn}=ONLINE\_JSBSIM
\Rightarrow
\mathcal O_{5,k}
\rightarrow
\mathcal A_{6}^{JSB}
\rightarrow
JSBSim_{L6}.
}
\tag{L5-SE-11}
$$

The `PTLIB_Adapter` must cover the minimum lifecycle and boundary I/O of the package:

$$
\boxed{
Prepare
\rightarrow
Connect
\rightarrow
SafeControlWrite
\rightarrow
IOSnapshot/EnvironmentTruth
\rightarrow
Feedback.
}
\tag{L5-SE-12}
$$

In the current realization of `pt_lib_v20260820_0925`, this mapping can be implemented with `LifecycleManager.prepare()`, `PTLibInterfaceController.connect_session()`, `controls_session()` or `persistent_controls_step_session()`, `io_snapshot_session()`, and the corresponding JSBSim status/truth stream. These are API realization names and do not replace the abstract convention Layer 5→6.

For Phoenix, PT_LIB must continue to deliver the logical command to ArduPlane; `SERVO1/2` elevon and `SERVO3/4` are twin-throttle. `RUDD_DT_GAIN=0` in the current profile means prohibitive assuming differential-thrust yaw in runtime qLPV.

### Definition of variables

**\(u_k^{cmd}\)**: Final command. For Phoenix current profile this command is the pilot-domain \(\nu_{PHX}=[a,e,t,r]^T\) vector (L5-PHX-10); Layer 5 does not write direct RPM/PWM and physical mapping is performed according to L5-PHX-12)–(L5-PHX-18) and ArduPlane/PWM path (L5-PHX-33).

**\(\mathcal A_k^{target}\)**: Actuator targets. In Phoenix the physical set is only `left_elevon`, `right_elevon`, `left_motor`, `right_motor`; independent elevator/aileron/rudder should not be assumed as physical actuators.

**\(\mathcal C_k^{exec}\)**: execution constraints.

**\(\mathcal S_k^{safe}\)**: safety/fallback policy related.

**\(\tau_k^{apply}\)**: Command validation start time.

**\(\tau_k^{deadline}\)**: expiration/deadline command.

**\(\rho_k^{dec}\)**: decision confidence.

**\(\pi_k^{dec}\)**: decision provenance.

**\(\nu_k\)**: The output version identifier.

**\(Gate_k^{FINAL}\)**: final execution gate.

### Target

Layer 6 only gets a secure and complete action package, not raw optimizer output.

### References

Supervisory safety and blocking before execution are supported by Nezami et al. and Wabersich–Zeilinger. ([University of Luebeck][1])

---

# 22. Bounded-Compute Formalism for Edge

This part is vital to Layer 5.

$$
\boxed{
H_5
\le
H_5^{max}
}
\tag{L5-90}
$$

$$
\boxed{
N_C
\le
N_C^{max}
}
\tag{L5-91}
$$

$$
\boxed{
N_{solve}
\le
N_{solve}^{max}
}
\tag{L5-92}
$$

$$
\boxed{
N_{CVaR}
\le
N_{CVaR}^{max}
}
\tag{L5-93}
$$

$$
\boxed{
K_S
\le
K_S^{max}
}
\tag{L5-94}
$$

And the deadline:

$$
\boxed{
T_{CI}
+
T_{ADM}
+
T_{qLPV}
+
T_{PSF}
+
T_{RTA}
+
T_{GOV}
\le
T_{L5}^{deadline}.
}
\tag{L5-95}
$$


The hard budget (L5-95) measures only the computational path of decision and safety:

$$
\boxed{
\mathcal P_{L5}^{hard}
=
CI\rightarrow ADM\rightarrow qLPV\rightarrow PSF\rightarrow RTA\rightarrow GOV.
}
\tag{L5-95a}
$$

Orchestration/setup operations such as loading SETD/KStore, reference materialization and policy, and preparation of the boundary prior to $CI$ are not $T_{L5}^{deadline}$; in contrast, the cost of $PSF$, $RTA$ and $GOV$ is definitely included in the deadline measurement. If any point of the hard path crosses the deadline, the path must fail-closed to baseline/HOLD and no conditional safety bound or governance is loose.

If the budget is reduced:

$$
\boxed{
CPU_{avail}\downarrow
\Rightarrow
Complexity\downarrow
}
\tag{L5-96}
$$

But:

$$
\boxed{
CPU_{avail}\downarrow
\not\Rightarrow
SafetyBounds\downarrow.
}
\tag{L5-97}
$$

In order to maintain single-episode execution on Edge, SS-KStore must be streaming and bounded-memory:

$$
\boxed{
RAM(\mathcal K_{SS})
\le
B_{SS}^{RAM},
\qquad
N_{buf}
\le
N_{buf}^{max}.
}
\tag{L5-SE-13}
$$

And persistence shouldn't stop hot path solving MPC:

$$
\boxed{
T_{qLPV}
+
T_{Safety}
+
T_{Route}
\le
T_{hard},
\qquad
T_{KStore}^{persist}
\in
Background/MesoBoundary.
}
\tag{L5-SE-14}
$$

In online/SITL, the native rate of the emulator and autopilot does not have to be the same as the qLPV resolution rate; the adapter uses a fixed last-value-hold boundary. In the current configuration of PT_LIB, this boundary is `control.io_boundary.rate_hz = 10 Hz`, and the native producers do not down-clock.

This principle is also compatible with the bounded-compute found in Layer 4. 

### Definition of variables

**\(H_5\)**: Horizon enabled Layer 5.

**\(H_5^{max}\)**: The roof of the horizon.

**\(N_{solve}\)**: Number of solved QPs.

**\(N_{CVaR}\)**: Number of tail-risk scenarios/samples.

*\(K_S\)*: Number of candidates for sensitivity analysis.

**\(T_{CI}\)**: Contract/integrity gate time.

**\(T_{ADM}\)**: time of admissibility.

**\(T_{qLPV}\)**: Time solver.

**\(T_{PSF}\)**: Predictive time safety filter.

**\(T_{RTA}\)**: Time runtime assurance.

**\(T_{GOV}\)**: Time of governance packaging.

**\(T_{L5}^{deadline}\)**: deadline computing Layer 5.

**\(CPU_{avail}\)**: The processing budget available.

**\(B_{SS}^{RAM}\)**: Allowed RAM ceiling for SS-KStore current buffer.

*\(N_{buf}^{max}\)*: The highest number of fast-records held in RAM at the same time.

**\(T_{Route}\)**: Time to select/dispatch backend environment.

**\(T_{hard}\)**: deadline path hard-real-time decision, safety and dispatch.

**\(T_{KStore}^{persist}\)**: Memory persistence time that should be done outside of the hot path or at the meso/slow boundary.

### Target

Layer 5 execution time remains predictable.

---

# 23. Realization Software Edge

Core of QP:

$$
\boxed{
\min_z
\frac12z^TPz+q^Tz
}
\tag{L5-98}
$$

With:

$$
\boxed{
l
\le
Az
\le
u.
}
\tag{L5-99}
$$

### Definition of variables

**\(z\)**: stacked MPC decision vector.

**\(P\)**: Hessian matrix objective.

**\(q\)**: linear objective vector.

**\(A\)**: constraint matrix.

**\(l\)**: lower constraint bounds.

**\(u\)**: upper constraint bounds.

### Proposed Implementation

The real-time core:

$$
\boxed{
C/C++
+
acados
+
HPIPM/BLASFEO
}
$$

And for fixed small QPs:

$$
\boxed{
OSQP
}
$$

Usable as alternative backend.

### Technical Reason

acados Obviously for the **fast embedded optimal control** It was designed; core It C the S and S of BLASFEO for linear algebra It is used by Prosperity. ([ETH Zurich Research Collection][17])

**Verschueren et al.**, “acados—a modular open-source framework for fast embedded optimal control,” *Mathematical Programming Computation*, 14(1), 147–183, 2022, DOI: 10.1007/s12532-021-00208-8. ([ETH Zurich Research Collection][17])

BLASFEO is optimized for small/medium embedded optimization matrices. ([ResearchGate][18])

**Frison et al.**, “BLASFEO: Basic Linear Algebra Subroutines for Embedded Optimization,” *ACM Transactions on Mathematical Software*, 44(4), 2018, DOI: 10.1145/3210754. ([ResearchGate][18])

OSQP also provides small footprint, warm start and factorization caching for real-time/embeded QP. ([Stanford University][19])

**Stellato et al.**, “OSQP: an operator splitting solver for quadratic programs,” *Mathematical Programming Computation*, 12(4), 637–672, 2020, DOI: 10.1007/s12532-020-00179-2. ([Stanford University][19])

---

# 24. Three Profile Computational Edge

## EDGE-LIGHT

$$
\boxed{
\mathcal E_{LIGHT}
=
\{
Tube,
HardConstraints,
Lexicographic,
PSF,
RTA
\}
}
\tag{L5-100}
$$

CVaR and broad passive sensitivity.

## EDGE-ROBUST

$$
\boxed{
\mathcal E_{ROBUST}
=
\mathcal E_{LIGHT}
\cup
\{
Covariance,
ChanceConstraints,
TopK~Sensitivity
\}
}
\tag{L5-101}
$$

## EDGE-SAFETY

$$
\boxed{
\mathcal E_{SAFETY}
=
\mathcal E_{ROBUST}
\cup
\{
CVaR,
ExtendedSensitivity
\}.
}
\tag{L5-102}
$$

### Definition of variables

**\(\mathcal E_{LIGHT}\)**: Lowest cost valid profile.

**\(\mathcal E_{ROBUST}\)**: The proposed default profile.

**\(\mathcal E_{SAFETY}\)**: More costly profile for high-risk status.

### Offer

$$
\boxed{
Default~Profile
=
EDGE\!-\!ROBUST.
}
\tag{L5-103}
$$

### Target

Adaptive complexity without adaptive safety.

### References

The qLPV-QP efficiency of González–Werner and Chen et al., embedded optimization of acados, BLASFEO and OSQP is supported. ([Wiley Online Library][9])

---

# 24A. Single-Episode Learning, KStore and Breakdown Offline/Online Simulator

This section maintains the lifecycle added in v2 and stabilized in v3 without semantic change; v4 in addition to Knowledge Reference & Persistence Plane, connects Phoenix specialization in §7A to the control path.

## 24A.1. Define only offline episode

An offline educational episode is a continuous Horizon:

$$
\boxed{
\mathfrak E^{SE}
=
\left\{
e_0^{fast},
e_1^{fast},
\ldots,
e_{T_E-1}^{fast}
\right\},
\qquad
N(\mathfrak E^{SE})=1.
}
\tag{L5-SE-15}
$$

Episodes are not broken with independent training resets; fast/meso/slow are just different time rates within the same episode.

### The entrance

Output Layer 4, guidance, policy, context, CRP/SARG/MRG and three offline Twin states.

### Output

Stream fast-step, episode aggregates, policy snapshot, and SETD-KStore.

## 24A.2. Fast-step experience

On each offline cycle:

$$
\boxed{
e_k^{fast}
=
\left\{
STD_k,
\widehat{STD}_{k+1},
c_k^*,
u_k^{exec},
\mathbf J_k,
\mathcal C_k^{act},
\Sigma_k,
\Gamma_k,
\beta_k^{dec},
W_k^{epi},
M_k^{learn},
\pi_k^{dec}
\right\}.
}
\tag{L5-SE-16}
$$

### Definition of variables

**\(e_k^{fast}\)**: Record of fast-loop experience in cycle number \(k\).

**\(STD_k\)**: Shared trans-domain state observed/aligned at the beginning of the cycle.

**\(\widehat{STD}_{k+1}\)**: The predicted state for the next cycle.

**\(c_k^*\)**: Candidate selected Layer 5.

*\(u_k^{exec}\)*: The first secure and committed action after PSF/RTA.

**\(\mathbf J_k\)**: Vector of decision objectives in the same cycle.

**\(\mathcal C_k^{act}\)**: Active constraints and safety bounds.

**\(\Sigma_k\)**: Uncertainty/covariance associated with state/candidate.

**\(\Gamma_k\)**: active fast/meso/slow guidance.

**\(\beta_k^{dec}\)**: Decision weights and not trust weights.

**\(W_k^{epi}\)**: The epistemic/trust weights of the network that read-only enter the 5 Layer.

**\(\pi_k^{dec}\)**: Provenance decision and type evidence.

## 24A.3. SS-KStore streaming

Only on `OFFLINE_SE`:

$$
\boxed{
\mathcal K_{SS}^{k+1}
=
Append
\left(
\mathcal K_{SS}^{k},
e_k^{fast}
\right).
}
\tag{L5-SE-17}
$$

SS-KStore should be append-only, chunked and bounded-RAM; full raw trajectory should not be a condition of presence in RAM.

## 24A.4. Episode aggregation and MRG

At the border of any slower \(d\) window:

$$
\boxed{
e_d^{episode}
=
Aggregate
\left(
\left\{
e_k^{fast}
\right\}_{k\in\mathcal W_d}
\right).
}
\tag{L5-SE-18}
$$

and guidance meso:

$$
\boxed{
g_d^{meso}
=
MRG
\left(
e_d^{episode},
C_{q(d)}^{CRP},
G_{s(d)}^{SARG}
\right).
}
\tag{L5-SE-19}
$$

**\(e_d^{episode}\)**: Cumulative summary of window \(d\) in the same single episode.

**\(\mathcal W_d\)**: The set of fast-steps belonging to the cumulative window.

**\(C_{q(d)}^{CRP}\)**: Context Reference Pattern corresponding to context window.

**\(G_{s(d)}^{SARG}\)**: Stage-Aware Reference Guidance corresponding to the current stage.

**\(g_d^{meso}\)**: Meso Reference-Guidance recursive for cycles later in the same episode.

## 24A.5. Termination of episode and SETD-KStore

In the terminal condition defined as training horizon:

$$
\boxed{
Done(\mathfrak E^{SE})=1
\Rightarrow
\mathcal K_{SETD}
=
\Psi_{SE}
\left(
\mathcal K_{SS},
CRP,
SARG,
\mathcal G^{MRG},
\Theta_{5,T_E},
\beta_{T_E}^{dec},
\Pi_E
\right).
}
\tag{L5-SE-20}
$$

**\(\Psi_{SE}\)**: Compression function and build package ultimate single-episode knowledge.

**\(\mathcal G^{MRG}\)**: History/summary of meso guidance generated in episode.

**\(\Pi_E\)**: Provenance of the entire episode, including version models, datasets, config, seed, and evidence type.

## 24A.6. Knowledge transfer Offline →Online without zero-shot

Start online/SITL only with a valid knowledge package:

$$
\boxed{
\left
\{
\Theta_{5,0}^{on},
\beta_{0}^{dec,on},
\mathcal B_0,
\Pi_0
\right\}
=
Load
\left(
\mathcal K_{SETD}^{valid}
\right).
}
\tag{L5-SE-21}
$$

And:

$$
\boxed{
ONLINE\_JSBSIM
\not\equiv
ZeroShotLearning.
}
\tag{L5-SE-22}
$$

## 24A.7. Offline training path: Layer 2 only

In offline, the action after safety/RTA is converted to a virtual action packet and applied to all three necessary Twins:

$$
\boxed{
\begin{aligned}
&L2:
\{WingMPET,MESA\!-
NAV,Climate\}
\\
&\rightarrow L3
\rightarrow L4
\rightarrow L5^{ERA-qLPV}
\\
&\rightarrow
\mathcal A_{2}^{virt}
\rightarrow
\{WingMPET,MESA\!-
NAV,Climate\}_{k+1}
\\
&\rightarrow
\mathcal K_{SS}
\rightarrow
\mathcal K_{SETD}.
\end{aligned}
}
\tag{L5-SE-23}
$$

The failure-closed adverb:

$$
\boxed{
M_k^{learn}=OFFLINE\_SE
\Rightarrow
Call(JSBSim_{L6})=0
\land
Call(Layer6)=0.
}
\tag{L5-SE-24}
$$

In this mode, WingMPET provides flight response/feasibility, MESA-NAV state/uncertainty navigation, and Climate disturbance/environment state in Layer 2; coupling and alignment continue to pass through Layer 3.

## 24A.8. Online training/adaptation path: JSBSim as Layer 6

In the online/SITL:

$$
\boxed{
\begin{aligned}
Load(\mathcal K_{SETD})
&\rightarrow L2
\rightarrow L3
\rightarrow L4
\rightarrow L5^{ERA-qLPV}
\\
&\rightarrow
\mathcal A_{6}^{JSB}
\rightarrow
JSBSim_{L6}
\\
&\rightarrow
\left\{
y_{k+1}^{obs},
y_{k+1}^{truth},
e_{k+1}^{event}
\right\}
\rightarrow
L7
\rightarrow
BoundedUpdate.
\end{aligned}
}
\tag{L5-SE-25}
$$

To prevent leakage between simulator truth and sensor observation:

$$
\boxed{
y^{truth}_{JSBSim}
\neq
y^{sensor\_observation}.
}
\tag{L5-SE-26}
$$

This disaggregation is consistent with the current PT_LIB data-contract, which keeps `sensor_observation`, `environment_truth`, and `simulator_event` separate.

## 24A.9. PT_LIB Edge Adapter

Online software realization should be stateful and avoid heavy per-tick spawn:

$$
\boxed{
\mathcal A_{6}^{JSB}
=
\left\langle
PrepareOnce,
ConnectPersistent,
WriteControl,
ReadBoundary,
ReadTruth,
Shutdown
\right\rangle.
}
\tag{L5-SE-27}
$$

In the `pt_lib_v20260820_0925` package, the proposed mapping is:

- `LifecycleManager.prepare()` for runtime preparation and JSBSim/ArduPilot integration;
- `PTLibInterfaceController.connect_session()` for stable session;
- `controls_session()` or `persistent_controls_step_session()` for command boundary;
- `io_snapshot_session()` for normalized I/O snapshot;
- stream read-only status/truth JSBSim for environment feedback;
- `disconnect_session()`/shutdown lifecycle for controlled teardown.

### Edge

- qLPV/QP, PSF and RTA remain in the hot path; KStore persistence is done outside of it.
- SS-KStore just keeps the current window in RAM and append the rest.
- SETD-KStore is built/compressed only once in the terminal episode.
- Online loads from SETD-KStore; does not replay the full episode again in RAM or CPU.
- PT_LIB session and truth stream are persistent; new process/container is prevented from being created on each cycle.
- CPU reductions can reduce horizon, top-K sensitivity, or CVaR samples, but `SafetyBounds`, routing invariants, and final gates don’t change.

### References / Base of this Section

1. `2607.15908v1.pdf`: Figure 3, §4.9, §4.9.2 and Figures 8–9.
2. `Arxiv_Article__SE_TDDT__Cattle_fattening_v12.pdf`: §5.5, §5.6 and Figure 6; single-episode on edge and SS-KStore →SETD-KStore.
3. `TDDT_Dynamic_NTwin_Layer5_details_FA_v2.md`: §33–§38; versioned Layer-7 update, offline evidence, three Twins and prohibits direct retraining of Layer 5.
4. `pt_lib_v20260820_0925`: `ARCHITECTURE.md`, `README.md`, `config/pt_lib_sitl.yaml`, `pt_lib/controller.py` and `pt_lib/lifecycle.py`; PT_LIB↔ArduPilot↔JSBSim, I/O boundary and environment-truth stream.


---

# 24B. Knowledge Reference & Persistence Plane — explicit use of CRP/SARG/TEP and FILE/DB storage

This section is the executable extension introduced in `v3` and retained in `v4` and does not change the ERA-qLPV-MPC kernel, the boundary of Layer 4 →5 →6 and the ownership of adaptation in Layer 7**. It aims to fix the remaining three v2 gaps: explicit TEP in Layer 5, defining the actual persistence backend as embedded file or database, and formalizing atomic persistence/recovery. According to Layer 5 documentation, TEP mainly affects the Layer 2 path and `(U,Q,V,R)→W^{epi}` derivatives, and CRP/SARG mainly enter Layer 5 from `MRG→Γ_k` path; direct raw lookup is not an architectural requirement.

## 24B.1. Knowledge Reference Bundle

In each cycle, a bundle of both versions and styles of knowledge resources is provided to Layer 5:

$$
\boxed{
\mathcal K_{5,k}^{ref}
=
\left\{
R_{CRP,k}^{ro},
R_{SARG,k}^{ro},
R_{TEP,k}^{ro},
D_{TEP,k},
\nu_{K,k},
h_{K,k},
\Pi_{K,k}
\right\}.
}
\tag{L5-K-1}
$$

**\(\mathcal K_{5,k}^{ref}\)**: Layer 5 knowledge reference bundle on \(k\) cycle.

**\(R_{CRP,k}^{ro}\)**: CRP read-only reference selected/linked to the current context, along with id/version/hash.

**\(R_{SARG,k}^{ro}\)**: The current SARG stage read-only reference, along with id/version/hash.

**\(R_{TEP,k}^{ro}\)**: Read-only reference of active TEPs for provenance/coverage/tracability.

**\(D_{TEP,k}\)**: Valid TEP derivatives reached from Layer 2/3/4, including \((U,Q,V,R,W^{epi})\) and related coverage/novelty.

**\(\nu_{K,k}\)**: Compound version of knowledge snapshot.

**\(h_{K,k}\)**: Hash compound knowledge/reference snapshot.

**\(\Pi_{K,k}\)**: provenance knowledge resources include source id, dataset version, build/config id, timestamp and evidence type.

The compatibility of knowledge snapshot with the decision snapshot should be checked before use:

$$
\boxed{
A_{K,k}^{coherent}
=
\mathbf 1
\left[
Compatible(\nu_{K,k},h_{K,k},v_k,h_k)=1
\right].
}
\tag{L5-K-2}
$$

**\(A_{K,k}^{coherent}\)**: gate Knowledge snapshot compatibility with the 4/5 snapshot layer.

**\(Compatible(\cdot)\)**: Match function version/hash/time/model-set.

**\(v_k,h_k\)**: version/hash snapshot current decision.

$$
\boxed{
A_{K,k}^{coherent}=0
\Rightarrow
UseReferenceForNormalDecision=0.
}
\tag{L5-K-3}
$$

**\(UseReferenceForNormalDecision\)**: Permission to use reference in normal ranking/decision.

## 24B.2. Explicit use of CRP

The main CRP path in Layer 5 is:

$$
\boxed{
CRP
\xrightarrow{read\!-
only}
C_{q(k)}^{CRP}
\rightarrow
MRG
\rightarrow
\Gamma_k
\rightarrow
\left\{
\beta_k^{dec},
\mathcal C_k^{active},
\Theta_{5,k}^{policy}
\right\}.
}
\tag{L5-K-4}
$$

**\(C_{q(k)}^{CRP}\)**: Context Reference Pattern corresponding to the current context.

**\(q(k)\)**: ID of the current context.

**\(MRG\)**: Meso Reference-Guidance.

**\(\Gamma_k\)**: guidance enabled Layer 5.

**\(\beta_k^{dec}\)**: Objective weights of the decision.

**\(\mathcal C_k^{active}\)**: Active constraints.

**\(\Theta_{5,k}^{policy}\)**: Current policy of Layer 5.

For Edge, lookup in fast path should be index/reference-based:

$$
\boxed{
Lookup_{L5}^{CRP}
\in
\{ID,Index,NearestRefCache\},
\qquad
FullScan_{fast}(CRP)=0.
}
\tag{L5-K-5}
$$

**\(Lookup_{L5}^{CRP}\)**: The bounded lookup method for CRP.

**\(NearestRefCache\)**: Small cache of previously resolved contexts.

**\(FullScan_{fast}(CRP)\)**: Full CRP scan on fast path; prohibited.

## 24B.3. Explicit use of SARG

SARG enters from the same direction and can also create auxiliary reference objective:

$$
\boxed{
SARG
\xrightarrow{read\!-
only}
G_{s(k)}^{SARG}
\rightarrow
\left\{
\Gamma_k,
J_{SARG,c}
\right\}.
}
\tag{L5-K-6}
$$

**\(G_{s(k)}^{SARG}\)**: Stage-Aware Reference Guidance corresponding to the current stage.

**\(s(k)\)**: current stage identifier.

**\(J_{SARG,c}\)**: Optional charge deflects candidate \(c\) from reference SARG; this reference ground truth is not absolute operational.

In runtime, CRP and SARG in Layer 5 are read-only and versioned:

$$
\boxed{
Write_{L5}^{runtime}(CRP)=0,
\qquad
Write_{L5}^{runtime}(SARG)=0.
}
\tag{L5-K-7}
$$

**\(Write_{L5}^{runtime}(\cdot)\)**: commit persistent by Layer 5 in runtime.

## 24B.4. Explicit use of TEP

TEP is a per-Twin epistemic reference, and its primary consumption/interpretation location remains Layer 2:

$$
\boxed{
TEP_i^{ref}
\rightarrow
Layer~2
\rightarrow
(U_{i,k},Q_{i,k},V_{i,k},R_{i,k})
\rightarrow
W_{i,k}^{epi}
\rightarrow
Layer~3/4
\rightarrow
Layer~5.
}
\tag{L5-K-8}
$$

**\(TEP_i^{ref}\)**: reference TEP for Twin \(i\).

**\(U_{i,k}\)**: Uncertainty related to Twin \(i\).

**\(Q_{i,k}\)**: Quality score related to Twin \(i\).

**\(V_{i,k}\)**: Validity related to Twin \(i\).

**\(R_{i,k}\)**: Reliability/evidence score related to Twin \(i\).

**\(W_{i,k}^{epi}\)**: Derived epistemic/trust weight and read-only in Layer 5.

In addition to the above derivatives, Layer 5 holds the TEP reference metadata for provenance and coverage gate:

$$
\boxed{
Use_{L5}(TEP_i)
=
\left\{
D_{TEP,i,k},
RefID_{TEP,i},
\nu_{TEP,i},
h_{TEP,i},
Coverage_{TEP,i}
\right\},
\qquad
RawRewrite_{L5}(TEP_i)=0.
}
\tag{L5-K-9}
$$

**\(D_{TEP,i,k}\)**: Derivatives of the TEP required decision, including \(U,Q,V,R,W^{epi}\).

**\(RefID_{TEP,i}\)**: ID of reference TEP.

**\(\nu_{TEP,i}\)**: Version of TEP.

**\(h_{TEP,i}\)**: TEP content hash.

**\(Coverage_{TEP,i}\)**: Coverage current context in TEP.

**\(RawRewrite_{L5}(TEP_i)\)**: Overwrite direct raw TEP by Layer 5; always zero.

If coverage is insufficient, Layer 5 will only degrade/hold mode or route evidence to Layer 7:

$$
\boxed{
Coverage_{TEP,i}<\underline C_{TEP,i}
\Rightarrow
\left(Mode^{op}\downarrow\lor HOLD\right)
\land
EmitEvidence_{7}=1.
}
\tag{L5-K-10}
$$

**\(\underline C_{TEP,i}\)**: Minimum acceptable coverage TEP for Twin \(i\).

**\(EmitEvidence_{7}\)**: Send evidence to Layer 7; this action is not direct knowledge update in Layer 5.

## 24B.5. boundary of ownership update knowledge

In `OFFLINE_SE`, Layer 5 records its decision-making experience in SS-KStore and participates in the terminal boundary in the construction of SETD-KStore; in `ONLINE_JSBSIM`, Layer 5 loads/consumes knowledge and the persistent learning authority belongs to Layer 7:

$$
\boxed{
\begin{aligned}
OFFLINE\_SE:
&\quad e_k^{fast}\rightarrow SS\!-\!KStore\rightarrow SETD\!-\!KStore,
\\
ONLINE\_JSBSIM:
&\quad Load(SETD\!-\!KStore^{valid})\rightarrow Decision,
\\
&\quad Evidence_{L5}\rightarrow Layer~7\rightarrow Validate\rightarrow Commit_{safe}^{knowledge}.
\end{aligned}
}
\tag{L5-K-11}
$$

**\(Evidence_{L5}\)**: Evidence of decision/implementation for the next adaptation.

**\(Commit_{safe}^{knowledge}\)**: Knowledge stable commit after validation in Layer 7.

$$
\boxed{
Write_{L5}^{online}
\left(
TEP^{post},CRP^{new},SARG^{new},SETD^{post}
\right)=0.
}
\tag{L5-K-12}
$$

**\(TEP^{post}\)**: posterior TEP whose stable update is performed from the Layer 7 path.

**\(CRP^{new},SARG^{new}\)**: New persistent versions of reference sources.

**\(SETD^{post}\)**: posterior/online knowledge package version.

## 24B.6. Storage Backend Abstraction

Both file and database storage methods use a common logical convention:

$$
\boxed{
B_K
\in
\left\{
FILE,
EMBEDDED\_DB
\right\}.
}
\tag{L5-K-13}
$$

**\(B_K\)**: backend enabled persistence.

**\(FILE\)**: Local file storage with append/chunk and package versioned.

**\(EMBEDDED\_DB\)**: Embedded transactional database suitable for Edge.

$$
\boxed{
\mathcal P_{KSTORE}
=
\left\langle
Open,
Append,
Checkpoint,
AtomicCommit,
Load,
Verify,
Recover,
Compact
\right\rangle.
}
\tag{L5-K-14}
$$

**\(Open\)**: Open backend and valid schema/manifest.

**\(Append\)**: Add a record without rewriting the entire history.

**\(Checkpoint\)**: Create a bounded recovery point.

**\(AtomicCommit\)**: atomic emission snapshot/package.

**\(Load\)**: Load valid snapshot.

**\(Verify\)**: Check schema/version/hash/provenance.

**\(Recover\)**: Recovery after restart/crash.

**\(Compact\)**: Compression outside of the hard-real-time path.

## 24B.7. Persistent Record Schema

Each persistent record has at least the following envelope:

$$
\boxed{
r_j^{K}
=
\left\{
seq_j,id_E,k_j,t_j,kind_j,payload_j,
\nu_{schema,j},\nu_{model,j},\nu_{data,j},
h_{payload,j},h_{prev,j},\pi_j,state_j^{commit}
\right\}.
}
\tag{L5-K-15}
$$

**\(r_j^{K}\)**: persistent record number \(j\).

**\(seq_j\)**: monotonic sequence for ordering/recovery.

**\(id_E\)**: episode/run identifier.

**\(k_j\)**: cycle identifier.

**\(t_j\)**: timestamp.

**\(kind_j\)**: Record type such as `FAST_EXPERIENCE`, `EPISODE_SUMMARY`, `DATASET_REF`, `SETD_SNAPSHOT` or `DECISION_PROVENANCE`.

**\(payload_j\)**: Knowledge payload/metadata.

**\(\nu_{schema,j}\)**: schema version.

**\(\nu_{model,j}\)**: model/twin-set version.

**\(\nu_{data,j}\)**: version of the CRP/SARG/TEP set.

**\(h_{payload,j}\)**: hash payload.

**\(h_{prev,j}\)**: previous record/segment hash for optional integrity chain.

**\(\pi_j\)**: provenance record.

**\(state_j^{commit}\)**: Status of `STAGED/COMMITTED`.

## 24B.8. File Backend

For the file backend:

$$
\boxed{
SS\!-\!KStore^{FILE}
=
\left\{
Segment_0,Segment_1,\ldots,Segment_m,Manifest_{SS}
\right\}.
}
\tag{L5-K-16}
$$

**\(Segment_m\)**: chunk append-only contains the bounded number of fast records.

**\(Manifest_{SS}\)**: manifest contains the latest sequence, hash segments, schema version and valid checkpoint.

SETD-KStore should be constructed as staging → verify → publish atomic:

$$
\boxed{
Write(tmp)
\rightarrow
DurableSync
\rightarrow
VerifyHash
\rightarrow
AtomicRename(tmp,final)
\rightarrow
CommitManifest.
}
\tag{L5-K-17}
$$

**\(tmp\)**: A file/package staging that the online loader does not consider valid.

**\(DurableSync\)**: Durable data before release.

**\(VerifyHash\)**: Check the hash package/manifest.

**\(AtomicRename\)**: atomic packet emission on appropriate or primitive transactional filesystem equivalent.

**\(CommitManifest\)**: Register the current version only after the package is complete.

The serialization format is not an architectural requirement; the format selected must be streamable, versioned, and hash-verifiable.

## 24B.9. Embedded Database Backend

For the database backend:

$$
\boxed{
AtomicCommit_{DB}(\Delta K)
=
BEGIN
\rightarrow
Write(\Delta K)
\rightarrow
VerifyConstraints
\rightarrow
COMMIT.
}
\tag{L5-K-18}
$$

**\(\Delta K\)**: small batch of knowledge/manifest records in a transaction.

**\(BEGIN/COMMIT\)**: atomic transaction boundary DB.

**\(VerifyConstraints\)**: Check sequence uniqueness, schema version, reference ids and hash metadata.

$$
\boxed{
\mathbb T_K
=
\left\{
SSRecord,
EpisodeSummary,
SETDSnapshot,
DatasetRef,
DecisionProvenance,
Manifest
\right\}.
}
\tag{L5-K-19}
$$

**\(\mathbb T_K\)**: logical table/collection set.

**\(SSRecord\)**: fast experiences.

**\(EpisodeSummary\)**: meso/slow aggregates.

**\(SETDSnapshot\)**: Loadable snapshots.

**\(DatasetRef\)**: metadata references related to CRP/SARG/TEP.

**\(DecisionProvenance\)**: audit trail decisions.

**\(Manifest\)**: current version, hashes and recovery metadata.

> A DB embedded transactional with journaling/WAL can implement this interface; specific product selection (e.g. SQLite/WAL) is the *recommendation* and is not a theoretical requirement of formalism.

## 24B.10. Atomic Persistence and Crash Recovery

No incomplete write should be seen as valid knowledge:

$$
\boxed{
Persist(r_j^K)
\in
\left\{
COMMITTED,
NOT\_VISIBLE
\right\},
\qquad
PARTIAL\_VISIBLE=0.
}
\tag{L5-K-20}
$$

**\(COMMITTED\)**: Full and loadable record/snapshot.

**\(NOT_VISIBLE\)**: incomplete staging.

**\(PARTIAL_VISIBLE\)**: Mode banned incomplete visibility.

Recovery:

$$
\boxed{
K^{recover}
=
LatestCommitted
\left(
\left\{K_j:Verify(K_j)=1\right\}
\right).
}
\tag{L5-K-21}
$$

**\(K^{recover}\)**: Last recoverable knowledge state.

**\(LatestCommitted\)**: Last checkpoint/snapshot has valid commit marker.

**\(Verify(K_j)\)**: Check hash/schema/version/manifest/provenance.

$$
\boxed{
IncompleteTail
\Rightarrow
Quarantine
\land
LoadPolicy(IncompleteTail)=0.
}
\tag{L5-K-22}
$$

**\(IncompleteTail\)**: Incomplete tail caused by crash/power loss.

**\(Quarantine\)**: Remove from intake and maintenance path for diagnostic.

## 24B.11. Fail-Closed Persistence

Persistence failure should not undermine the safety path:

$$
\boxed{
Health(\mathcal P_{KSTORE})=0
\Rightarrow
KnowledgeCommit=0
\land
Use(LastValidKnowledge)=1
\land
Raise(KStoreFault)=1.
}
\tag{L5-K-23}
$$

**\(Health(\mathcal P_{KSTORE})\)**: health backend persistence.

**\(KnowledgeCommit\)**: commit new version of Knowledge.

**\(LastValidKnowledge\)**: Last snapshot verified and committed.

**\(KStoreFault\)**: Provenance-able fault/event.

In a single episode, if critical experience is lost, the episode must not be declared successful:

$$
\boxed{
OFFLINE\_SE
\land
Loss(CriticalExperience)=1
\Rightarrow
Done(\mathfrak E^{SE})=0.
}
\tag{L5-K-24}
$$

**\(CriticalExperience\)**: Minimum record necessary to reconstruct state/decision/outcome/guidance/provenance.

## 24B.12. Locking Edge

$$
\boxed{
RAM_{K,fast}
\le
B_K^{RAM},
\qquad
Queue_{persist}
\le
N_K^{queue,max},
\qquad
FullDatasetInRAM=0.
}
\tag{L5-K-25}
$$

**\(RAM_{K,fast}\)**: RAM knowledge plane in fast path.

**\(B_K^{RAM}\)**: Authorized RAM ceiling.

**\(Queue_{persist}\)**: Queue bounded records pending persistence.

**\(N_K^{queue,max}\)**: Fixed queuing capacity.

**\(FullDatasetInRAM\)**: Full loading of CRP/SARG/TEP or episode history in RAM; must be zero.

Heavy I/O is separate from QP/safety hot path:

$$
\boxed{
\left\{
DurableSync,
Compaction,
CheckpointHeavy,
DBMaintenance
\right\}
\cap
HardRealTimeQPPath
=
\varnothing.
}
\tag{L5-K-26}
$$

**\(HardRealTimeQPPath\)**: The `Admissibility→qLPV-QP→PSF→RTA` track has the control deadline.

Minimal decision proof must be recorded in buffer bound, but heavy-duty sync/compaction/checkpoint is performed in worker I/O or meso/slow boundary.

## 24B.13. Knowledge Plane Compliance Benchmark

$$
\boxed{
Compliance_{K5}
=
A_{CRP}
A_{SARG}
A_{TEP}
A_{SS}
A_{SETD}
A_{load}
A_{file/db}
A_{atomic}
A_{recover}
A_{version}
A_{edge}
A_{L7owner}.
}
\tag{L5-K-27}
$$

**\(Compliance_{K5}\)**: Full knowledge plane Layer 5 compliance indicator.

**\(A_{CRP}\)**: CRP explicit, versioned and bounded-access.

**\(A_{SARG}\)**: SARG explicit, versioned and reference-aware.

**\(A_{TEP}\)**: Explicit TEP of the Layer 2 derivative path + metadata read-only in Layer 5.

**\(A_{SS}\)**: SS-KStore streaming/bounded.

**\(A_{SETD}\)**: SETD-KStore compact/loadable.

**\(A_{load}\)**: Offline→Online verified load.

**\(A_{file/db}\)**: Supports at least one of the FILE/EMBEDDED_DB backends of the common interface.

**\(A_{atomic}\)**: Atomic commit and lack of partial visibility.

**\(A_{recover}\)**: crash recovery up to last snapshot verified.

**\(A_{version}\)**: schema/data/model version, hash and provenance.

**\(A_{edge}\)**: bounded RAM/queue and out being heavy I/O from hot path.

**\(A_{L7owner}\)**: Maintain Layer 7 as authority update online persistent.

### Documentary Basis and Development Frontier

- `TDDT_Dynamic_NTwin_Layer5_details_FA_v2.md`, §29–§34: decision proofance, `TEP→Layer2→(U,Q,V,R)→W^{epi}→Layer3/4→Layer5` path, `CRP+SARG→MRG→Γ_k` path, optional SARG as reference and feedback versioned from Layer 7.
- `2607.15908v1.pdf`, §4.9–§4.9.2: fast experience, episode aggregation, CRP/SARG/MRG and `SS-KStore→SETD-KStore`.
- `Arxiv_Article__SE_TDDT__Cattle_fattening_v12.pdf`: SS-KStore as streaming low-memory store and SETD-KStore as the ultimate loadable package for online edge control.
- The definition of `FILE/EMBEDDED_DB`, atomic commit/recovery protocol and schema persistence in this §24B **extension v3 maintained in v4** is to address the persistence gap; the underlying documentation does not require a specific product/format backend.

---

# 25. Complete official algorithm

For each cycle \(k\):

$$
\boxed{
\begin{aligned}
&0.\quad
M_k^{learn}
\leftarrow
LearningMode();
\quad
ONLINE\_JSBSIM
\Rightarrow
LoadVerify(\mathcal K_{SETD})
\\
&1.\quad
\mathcal I_{5,k}^{v4}
\leftarrow
Receive(\mathcal Y_{4,k},\Gamma_k,\Theta_{5,k},M_k^{learn})
\\
&2.\quad
\mathcal C^{CI}
\leftarrow
IntegrityFreshnessGate(\mathcal I_{5,k}^{v4})
\\
&3.\quad
\mathcal C^{adm}
\leftarrow
Admissibility(\mathcal C^{CI})
\\
&4.\quad
\text{if }\mathcal C^{adm}=\varnothing
\Rightarrow
Fallback
\\
&5.\quad
Q_c
\leftarrow
ERA\!-\!qLPV\!-\!MPC_{PHX}
\left(c\mid\Theta_{PHX}^{airframe},S_{PHX}^{val}\right),
\quad c\in\mathcal C^{adm}
\\
&6.\quad
c^*
\leftarrow
LexicographicSelect(\{Q_c\})
\\
&7.\quad
\rho^{dec}
\leftarrow
Confidence(c^*)
\\
&8.\quad
M^{op}
\leftarrow
ModeFSM(\rho^{dec},Risk,Policy)
\\
&9.\quad
u^{PSF}
\leftarrow
SafetyFilter_{PHX}
\left(u_{k|k}^*,\mathcal U_{PHX}^{phys},S_{PHX}^{val}\right)
\\
&10.\quad
u^{exec}
\leftarrow
RTA(u^{PSF},u^B)
\\
&11.\quad
Gate^{FINAL}
\leftarrow
GovernanceAndAuthorization()
\\
&12.\quad
\mathcal E_k
\leftarrow
\mathcal R_{ENV}(M_k^{learn})
\\
&13.\quad
OFFLINE\_SE:
\quad
y_{k+1}^{sim}
\leftarrow
Rollout_{L2}(\mathcal A_2^{virt}(u^{exec}),
DT_W,DT_M,DT_C)
\\
&14.\quad
ONLINE\_JSBSIM:
\quad
\mathcal O_{5,k}
\leftarrow
AssembleL6(u^{exec},\rho^{dec},\pi^{dec}),
\quad
y_{k+1}^{JSB}
\leftarrow
PTLIB\_JSBSim(\mathcal O_{5,k})
\\
&15.\quad
e_k^{fast}
\leftarrow
Experience(STD_k,c^*,u^{exec},Outcome_k,\Gamma_k,\beta_k^{dec},\pi_k)
\\
&16.\quad
OFFLINE\_SE:
\quad
\mathcal K_{SS}
\leftarrow
Append(\mathcal K_{SS},e_k^{fast})
\\
&17.\quad
PeriodBoundary:
\quad
e_d^{episode}\leftarrow Aggregate(\mathcal K_{SS}[\mathcal W_d]),
\quad g_d^{meso}\leftarrow MRG(e_d^{episode},CRP,SARG)
\\
&18.\quad
EpisodeTerminal:
\quad
\mathcal K_{SETD}
\leftarrow
\Psi_{SE}(\mathcal K_{SS},CRP,SARG,MRG,\Theta_5,\Pi_E)
\\
&19.\quad
ONLINE\_JSBSIM:
\quad
e_k^{on}
\rightarrow
Layer7
\rightarrow
BoundedVersionedUpdate(\Theta_5).
\end{aligned}}
\tag{L5-104}
$$


## 25.1. Knowledge/Persistence Wrapper for Algorithm (L5-104)

To maintain the basic structure (L5-104), the algorithm's original semantics are maintained; v4 has specialized only step-solving and safety with Phoenix's official binding, and the three outer Knowledge/Persistence operations that were added in v3 are retained without changing the role:

$$
\boxed{
PreCycle_k:
\quad
OpenRecover(\mathcal P_{KSTORE})
\rightarrow
ResolveVerify(CRP,SARG,TEP)
\rightarrow
\mathcal K_{5,k}^{ref}.
}
\tag{L5-K-28}
$$

**\(PreCycle_k\)**: The step before executing the decision pipeline in the \(k\) cycle.

**\(OpenRecover\)**: Open/recover the persistence backend until the last valid checkpoint.

**\(ResolveVerify(CRP,SARG,TEP)\)**: resolve references and check version/hash/provenance.

In `OFFLINE_SE` after the \(e_k^{fast}\) production:

$$
\boxed{
PostCycle_k^{off}:
\quad
Append(\mathcal K_{SS},e_k^{fast})
\rightarrow
EnqueuePersist(\mathcal P_{KSTORE},e_k^{fast}),
}
\tag{L5-K-29}
$$

And in terminal boundary:

$$
\boxed{
EpisodeTerminal:
\quad
\mathcal K_{SETD}^{stage}=\Psi_{SE}(\cdot)
\rightarrow
AtomicCommit(\mathcal P_{KSTORE},\mathcal K_{SETD}^{stage}).
}
\tag{L5-K-30}
$$

**\(\mathcal K_{SETD}^{stage}\)**: package staging before atomic commit.

In the `ONLINE_JSBSIM`:

$$
\boxed{
PostCycle_k^{on}:
\quad
Evidence_{L5,k}
\rightarrow
Layer~7,
\qquad
Write_{L5}^{online}(PersistentKnowledge)=0.
}
\tag{L5-K-31}
$$

This allows persistence and dataset resolution to be connected to the algorithm without changing the original order of `Integrity→Admissibility→qLPV→Confidence→Safety→RTA→Execution`.

### Definition of variables

**\(\mathcal C^{CI}\)**: Candidates passed through integrity/freshness.

**\(\mathcal C^{adm}\)**: admissible candidate set.

**\(Q_c\)**: optimization result candidate.

**\(c^*\)**: Selected candidate.

**\(u^{PSF}\)**: control after safety filter.

**\(u^B\)**: baseline safe control.

**\(u^{exec}\)**: Final executable action.

**\(\mathcal E_k\)**: Backend of environment selected by Environment Router.

**\(y_{k+1}^{sim}\)**: Synchronized response of three Twin Layer 2 in offline.

**\(y_{k+1}^{JSB}\)**: JSBSim-based Layer 6 response in online/SITL.

**\(e_k^{on}\)**: Online evidence that is sent to Layer 7 for versioned adaptation and does not create a new episode.

### Target

Convert the whole formalism into definitive and implementable sequence.

---

# 26. Forced Layer 5 Invariants

Valid ERA-qLPV-MPC implementation should always observe the following:

$$
\boxed{
I_1:
Layer5
\not\rightarrow
Commit(W,K,G)
}
$$

$$
\boxed{
I_2:
V_c^{FF}=0
\Rightarrow
NormalExecution=0
}
$$

$$
\boxed{
I_3:
ExpiredSnapshot
\Rightarrow
NormalExecution=0
}
$$

$$
\boxed{
I_4:
Gate^{PSF}=0
\Rightarrow
AdvancedAction=0
}
$$

$$
\boxed{
I_5:
NoAdmissibleCandidate
\Rightarrow
Fallback
}
$$

$$
\boxed{
I_6:
Recommendation
\neq
Decision
\neq
ControlAction
}
$$

$$
\boxed{
I_7:
Only~u_{k|k}
~may~be~committed
}
$$

$$
\boxed{
I_8:
SafetyBounds
~are~independent~of~
CPU~budget.
}
$$

$$
\boxed{
I_9:
N_{episode}^{offline}=1
}
$$

$$
\boxed{
I_{10}:
OFFLINE\_SE
\Rightarrow
Backend=
\{WingMPET,MESA\!-
NAV,Climate\}_{L2}
}
$$

$$
\boxed{
I_{11}:
OFFLINE\_SE
\Rightarrow
Call(Layer6)=Call(JSBSim)=0
}
$$

$$
\boxed{
I_{12}:
ONLINE\_JSBSIM
\Rightarrow
Backend=PTLIB\_Adapter\circ JSBSim_{L6}
}
$$

$$
\boxed{
I_{13}:
ONLINE\_JSBSIM
\Rightarrow
Valid(\mathcal K_{SETD})=1
}
$$

$$
\boxed{
I_{14}:
ONLINE\_JSBSIM
\Rightarrow
NewTrainingEpisode=0
\land
ModelRetraining_{L5}=0
}
$$

$$
\boxed{
I_{15}:
OnlinePolicyUpdate
\Rightarrow
Bounded
\land
Versioned
\land
Layer7Authorized
}
$$

$$
\boxed{
I_{16}:
JSBSimTruth
\neq
SensorObservation
}
$$

$$
\boxed{
I_{17}:
KStorePersistence
\notin
HardRealTimeQPPath
}
$$

$$
\boxed{
I_{18}:
TEP\rightarrow Layer~2\rightarrow(U,Q,V,R,W^{epi})\rightarrow Layer~5,
\qquad RawRewrite_{L5}(TEP)=0
}
$$

$$
\boxed{
I_{19}:
CRP,SARG,TEP~References
\Rightarrow
Versioned\land Hashed\land ReadOnly_{runtime}
}
$$

$$
\boxed{
I_{20}:
Write_{L5}^{online}(PersistentKnowledge)=0,
\qquad
PersistentUpdate\rightarrow Layer~7\rightarrow Commit_{safe}
}
$$

$$
\boxed{
I_{21}:
KStoreBackend\in\{FILE,EMBEDDED\_DB\}
}
$$

$$
\boxed{
I_{22}:
PersistentVisibility\Rightarrow AtomicCommit\land VerifyHash\land ValidManifest
}
$$

$$
\boxed{
I_{23}:
Recovery\Rightarrow Load(LatestCommittedVerified)
}
$$

$$
\boxed{
I_{24}:
FullDatasetInRAM=0\land RAM_{K,fast}\le B_K^{RAM}
}
$$

$$
\boxed{
I_{25}:
PersistenceFault\Rightarrow KnowledgeCommit=0\land Use(LastValidKnowledge)=1
}
$$

$$
\boxed{
I_{26}:
OFFLINE\_SE\land Loss(CriticalExperience)=1\Rightarrow EpisodeComplete=0
}
$$

$$
\boxed{
I_{27}:
Actuators_{PHX}=\{\delta_L,\delta_R,\eta_L,\eta_R\},
\quad Separate(Rudder,Elevator,Aileron)=0
}
$$

$$
\boxed{
I_{28}:
RUDD\_DT\_GAIN=0\Rightarrow DirectYawAuthority_{DT}=0
}
$$

$$
\boxed{
I_{29}:
DirectPWM_{L5}=0
\quad\text{unless}\quad A_{PWM}^{val}=1
}
$$

$$
\boxed{
I_{30}:
Enable_{PHX}^{full}=1
\Rightarrow
A_{aero}^{full}A_{transition}^{val}A_{servo}^{id}A_{mixer}^{val}A_{DT}^{val}=1
}
$$

$$
\boxed{
I_{31}:
MotorPrediction_{PHX}
\Rightarrow
Use(\tau_m^{\uparrow},\tau_m^{\downarrow},k_T,k_Q,\omega_{max})
}
$$

$$
\boxed{
I_{32}:
FULL\_ENVELOPE\_CANDIDATE
\Rightarrow
ValidID(ServoDynamics)=1
}
$$

$$
\boxed{
I_{33}:
EngineeringEstimate_{aero}
\not\Rightarrow
SourceValidated_{aero}
}
$$

$$
\boxed{
I_{34}:
qLPVCorrection_{PHX}
\Rightarrow
MixerFeasible\land MotorFeasible\land ServoFeasible
}
$$

$$
\boxed{
I_{35}:
CPUDegrade
\not\Rightarrow
Relax(PhysicalActuatorBounds\lor TransitionValidationGate)
}
$$

These invariants are a more important part of conformance than choosing specific solver.

---

# 27. Mapping 25 requires formalism

| The need                         | Division of formalism |
| ---------------------------- | ------------ |
| 1 Contract versioned         | §1–2         |
| 2 Candidate schema           | §3           |
| 3 version/hash               | §2           |
| 4 feasibility/FF             | §4           |
| 5 consistency/stability      | §4           |
| 6 chance/CVaR                | §4, §9       |
| 7 uncertainty                | §4, §9       |
| 8 admissibility              | §4           |
| 9 \(W^{epi}\neq\beta^{dec}\) | §5           |
| 10 guidance/policy           | §6           |
| 11 multi-objective           | §10          |
| 12 lexicographic             | §10          |
| 13 tie-break/sensitivity     | §12          |
| 14 decision confidence       | §13          |
| 15 freshness                 | §2           |
| 16 operation modes           | §14          |
| 17 R≠D≠A                     | §15          |
| 18 final safety              | §16, §21     |
| 19 fallback                  | §17          |
| 20 governance/explainability | §18          |
| 21 L5→L6                     | §21          |
| 22 provenance                | §18          |
| 23 first MPC move            | §20          |
| 24 no \(G,W,K\) commit       | §19          |
| 25 evidence separation       | §18          |

### Retained requirements of v3 in v4 for SE-TDDT, simulator routing and knowledge persistence

| The added requirement | Division of formalism |
| --- | --- |
| SE-1 is an offline episode | §0.1, §24A, §26 |
| SE-2 Fast→Meso/Slow experience aggregation | §24A |
| SE-3 SS-KStore streaming | §22, §24A |
| SE-4 SETD-KStore and Offline →Online load | §1, §24A |
| SE-5 Offline Only WingMPET+MESA-NAV+Climate in Layer 2 | §0.1, §21, §24A, §26 |
| SE-6 Not using Layer 6/JSBSim in Offline | §21, §24A, §26 |
| SE-7 Online/SITL with JSBSim as Layer 6 from PT_LIB path | §0.1, §21, §24A, §25, §26 |
| SE-8 Online bounded adaptation without second episode/retraining | §6, §24A, §25, §26 |

### Knowledge/Persistence requirements retained from v3 in v4

| The added requirement | Division of formalism |
| --- | --- |
| K-1 CRP explicit, versioned and bounded lookup | §24A, §24B.1–§24B.2 |
| K-2 SARG Explicit, versioned and reference-aware | §24A, §24B.1, §24B.3 |
| Explicit K-3 TEP of Layer 2 path and read-only metadata in L5 | §24B.1, §24B.4 |
| K-4 prohibits raw rewrite TEP/CRP/SARG by Layer 5 online | §24B.3–§24B.5, §26 |
| K-5 SS-KStore streaming/bounded and SETD-KStore loadable | §24A, §24B.5–§24B.7 |
| K-6 backend file | §24B.6, §24B.8 |
| K-7 embedded database backend | §24B.6, §24B.9 |
| K-8 atomic persistence and manifest/hash | §24B.7–§24B.10 |
| K-9 crash recovery and fail-closed persistence | §24B.10–§24B.11 |
| K-10 bounded RAM/I/O out of QP hot path | §22, §24B.12, §26 |
| K-11 ownership update online persistent with Layer 7 | §24B.5, §25.1, §26 |
| K-12 Comprehensive Benchmark `Compliance_{K5}` | §24B.13 |

### Phoenix/Airframe requirements added to v4

| The added requirement | Division of formalism |
| --- | --- |
| PHX-1 Actuator Vector Actuator Dual elevon/double motor | §7A.4, §21, §26 |
| PHX-2 elevon mixer and differential-thrust gate | §7A.5, §26 |
| PHX-3 motor dynamics and thrust law source-driven | §7A.6 |
| PHX-4 servo/elevon dynamics with identification gate | §7A.7, §26 |
| PHX-5 airframe/propwash binding to qLPV matrices | §7A.2, §7A.8 |
| PHX-6 hover/transition/forward LPV scheduling with fail-closed validation | §7A.1, §7A.9, §26 |
| PHX-7 sensor+MESA-NAV+WingMPET+Climate→qLPV contract | §7A.10 |
| PHX-8 actuator/airframe hard limits and uncertain ranges | §7A.11 |
| PHX-9 specialization energy/control-effort without objective duplication | §7A.12 |
| PHX-10 `u*→PT_LIB→ArduPlane→PWM/servo/ESC` without bypass | §7A.13, §21 |
| PHX-11 Verification-Preserving physical actuator tube | §7A.14 |
| PHX-12 Edge bounded realization | §7A.15, §22, §26 |


So:

$$
\boxed{
Coverage_{Layer5}
=
25/25
}
$$

But:

$$
\boxed{
Coverage_{qLPV\ Solver}
<
25/25.
}
$$

*The entire ERA-qLPV-MPC software covers all needs; the qLPV-MPC solver itself deliberately covers only the control/optimization subset.*

Also for extension of this version:

$$
\boxed{
Coverage_{SE\!-
TDDT\ v4}
=
8/8,
\qquad
Coverage_{Knowledge\ v4}
=
12/12,
\qquad
Coverage_{Phoenix\ v4}
=
12/12.
}
$$

---

# 28. Final Official Compact View

Layer 5 formalism can be aggregated into a relation:

$$
\boxed{
\begin{aligned}
&
\left\{
\mathcal P^*,
\mathcal C^{FF},
\mathcal T^{pred},
\mathcal R^{risk},
\mathcal U^{pred},
\mathcal N^{pred},
\Pi,v,h,
\Gamma,\Theta
\right\}
\\
&\xrightarrow{\;Contract/Integrity/Freshness\;}
\mathcal C^{CI}
\\
&\xrightarrow{\;Admissibility\;}
\mathcal C^{adm}
\\
&\xrightarrow{
\substack{
Risk\!-\!Aware\\
Lexicographic\\
Tube~qLPV\!-\!MPC\\
+~Phoenix~Actuator~Binding
}}
\{Q_c\}
\\
&\xrightarrow{\;Sensitivity/TieBreak\;}
c^*
\\
&\xrightarrow{\;DecisionConfidence\;}
\rho^{dec}
\\
&\xrightarrow{\;Mode/HumanAuthority\;}
\mathcal D_k
\\
&\xrightarrow{\;PredictiveSafetyFilter\;}
u^{PSF}
\\
&\xrightarrow{\;RuntimeAssurance\;}
u^{exec}
\\
&\xrightarrow{\;Governance/Provenance\;}
\pi^{dec}
\\
&\xrightarrow{\;L6Assembler\;}
\boxed{\mathcal O_{5,k}}.
\end{aligned}
}
\tag{L5-105}
$$

And from a functional perspective:

$$
\boxed{
Layer~5
=
\underbrace{
Contract+Admissibility
}_{cheap}
+
\underbrace{
qLPV\!-\!MPC
}_{optimization}
+
\underbrace{
Safety+RTA
}_{independent}
+
\underbrace{
Governance
}_{traceability}.
}
\tag{L5-106}
$$

This structure is suitable for Edge because **Pareto generation does not replicate full-fidelity simulation, topology search and retraining in Layer 5**; qLPV is limited to bounded QPs; candidates are reduced before solver; sensitivity is performed only on Top-\(K\); and safety bounds remain constant even at reduced CPU budget. The embedded qLPV/QP design is supported by qLPV-MPC literature and acados/BLASFEO/OSQP computationally. ([Wiley Online Library][9])

## 28.1. Final view v4 with dual environment path, Knowledge Plane and Phoenix specialization.

$$
\boxed{
\begin{aligned}
&\textbf{OFFLINE\_SE:}
\\
&ResolveVerify(CRP,SARG,TEP)
\rightarrow
\{WingMPET,MESA\!-
NAV,Climate\}_{L2}
\rightarrow L3
\rightarrow L4
\rightarrow ERA\!-\!qLPV\!-\!MPC_{L5}
\xrightarrow{\mathcal S_{PHX}}
PhoenixActuatorAware
\\
&\rightarrow
Safety/RTA
\rightarrow
\mathcal A_2^{virt}
\rightarrow
\{WingMPET,MESA\!-
NAV,Climate\}_{L2}
\\
&\rightarrow
SS\!-\!KStore
\xrightarrow{AtomicPersist(FILE/DB)}
SETD\!-\!KStore
\\[3mm]
&\textbf{ONLINE\_JSBSIM:}
\\
&LoadVerify(SETD\!-\!KStore)
+ResolveVerify(CRP,SARG,TEP)
\rightarrow L2
\rightarrow L3
\rightarrow L4
\rightarrow ERA\!-\!qLPV\!-\!MPC_{L5}
\xrightarrow{\mathcal S_{PHX}}
PhoenixActuatorAware
\\
&\rightarrow
Safety/RTA
\rightarrow
PTLIB\_Adapter
\rightarrow
JSBSim_{L6}
\\
&\rightarrow
Layer7
\rightarrow
Validate/Commit_{safe}
\rightarrow
Bounded~Versioned~Knowledge~Adaptation.
\end{aligned}
}
\tag{L5-SE-28}
$$

From Edge's perspective, v4 does not intentionally change the qLPV/QP core and the safety pipeline**; episode memory is still streaming, dataset access is done with limited reference/index, and persistence of the `FILE/EMBEDDED_DB` interface is done in I/O worker or meso/slow boundary. So the new cost in fast path is mainly metadata/version/hash comparison and small record enqueue; full dataset scan, durable sync, comparison, full-fidelity simulation, Pareto generation and retraining remain outside of the 5 hot path Layer.

### Architecture and realization resources preserved from v3 and added in v4

- **Amiri, `2607.15908v1.pdf`** — Figure 3, §4.9–§4.9.2, Figures 8–9: Offline/Online split, single-episode training, progressive knowledge transformation and KStore.
- **`Arxiv_Article__SE_TDDT__Cattle_fattening_v12.pdf`** — §5.5–§5.6, Figure 6: Run single episode on Edge, SS-KStore streaming, SETD-KStore and online lightweight adaptation.
- **`TDDT_Dynamic_NTwin_Layer5_details_FA_v2.md`** — §33–§38: Layer 7 feedback, offline evidence, MESA-NAV/WingMPET/Climate and prohibit direct retraining of Layer 5.
- **`pt_lib_v20260820_0925`** — `ARCHITECTURE.md`, `README.md`, `config/pt_lib_sitl.yaml`, `pt_lib/controller.py`, `pt_lib/lifecycle.py`: realization of PT_LIB access to ArduPilot/JSBSim, stable session, 10-Hz I/O current boundary and separation of true simulator from sensor observation.

- **`phoenix_drone_v3.yaml`** — `dual_rotor_tailsitter`, dual elevon/double motor, source motor law, inertia, propwash coefficients, ArduPlane output functions, PWM bounds and explicitly `forward_flight_only=true`/`tailsitter_hover_transition_validated=false`.

### The core of this formalism

1. González Cisneros, P. S., Werner, H., *International Journal of Robust and Nonlinear Control*, 2020, DOI 10.1002/rnc.4973 — qLPV/NMPC core and QP efficiency. ([Wiley Online Library][9])
2. Chen et al., *Journal of Dynamic Systems, Measurement, and Control*, 2022, DOI 10.1115/1.4053887 — stochastic qLPV, chance constraints and tube-QP. ([DOI][10])
3. Singh et al., *Journal of Process Control*, 2026, DOI 10.1016/j.jprocont.2025.103617 — robust Tube qLPV-MPC and reduced complexity scheduling. ([ScienceDirect][11])
4. He, Wang & Sun, *Automatica*, 2015, DOI 10.1016/j.automatica.2015.04.024 — lexicographic MoMPC, capability/stability and suboptimal low-compute formulation. ([ScienceDirect][7])
5. He, Li & Du, *Automatica*, 2021, DOI 10.1016/j.automatica.2020.109433 — changing objective priorities. ([ScienceDirect][8])
6. Ning & You, *Automatica*, 2021, DOI 10.1016/j.automatica.2020.109402 — CVaR/risk-averse stochastic MPC. ([ScienceDirect][5])
7. Farina et al., *Journal of Process Control*, 2016, DOI 10.1016/j.jprocont.2016.03.005 — chance-constrained SMPC. ([ScienceDirect][4])
8. Wabersich & Zeilinger, *Automatica*, 2021, DOI 10.1016/j.automatica.2021.109597 — Predictive Safety Filter. ([ScienceDirect][15])
9. Nezami et al., *IEEE Transactions on Control Systems Technology*, DOI 10.1109/TCST.2024.3461173 — independent MPC safety supervisor and backup action. ([University of Luebeck][1])
10. Sheikhi et al., *Innovations in Systems and Software Engineering*, 2025, DOI 10.1007/s11334-024-00553-6 — Simplex Runtime Assurance. ([Stony Brook University][2])
11. Verschueren et al., *Mathematical Programming Computation*, 2022, DOI 10.1007/s12532-021-00208-8 — acados/embedded optimal control. ([ETH Zurich Research Collection][17])
12. Frison et al., *ACM Transactions on Mathematical Software*, 2018, DOI 10.1145/3210754 — BLASFEO. ([ResearchGate][18])
13. Stellato et al., *Mathematical Programming Computation*, 2020, DOI 10.1007/s12532-020-00179-2 — OSQP, warm-start and embedded QP. ([Stanford University][19])
14. Zhou, *Frontiers in Built Environment*, 2024, DOI 10.3389/fbuilt.2024.1440513 — Digital Twin integrity, hashing, traceability and provenance. ([Frontiers][3])
15. Flemisch et al., *Cognition, Technology & Work*, 2019, DOI 10.1007/s10111-019-00576-1 — shared/traded/supervisory human-machine control and authority. ([Springer][13])
20. Rodriguez-Guevara, D.; Favela-Contreras, A.; Gonzalez-Villarreal, O. J., *Machines*, 2023, 11(7):755, DOI 10.3390/machines11070755 — qLPV-MPC for the UAV quadrotor, scheduling on the horizon and QP proper real-time. ([Machines][20])
21. Zhou, W.; Li, B.; Sun, J.; Wen, C.-Y.; Chen, C.-K., *Control Engineering Practice*, 2019, 91:104125, DOI 10.1016/j.conengprac.2019.104125 — successful-linearization MPC for tail-sitter VTOL with propulsion/aerodynamic disturbance and SIL/flight test. ([Control Engineering Practice][21])
22. Yang, Y.; Zhu, J.; Yuan, X.; Wang, X.; Kuang, M.; Shi, H. et al., *Aerospace Science and Technology*, 2024, 145:108868, DOI 10.1016/j.ast.2024.108868 — dynamic characteristics and transition-specific control tail-sitter. ([Aerospace Science and Technology][22])
23. Li, Z.; Zhang, L.; Liu, H.; Zuo, Z.; Liu, C. et al., *Aerospace Science and Technology*, 2018, 81:348–361, DOI 10.1016/j.ast.2018.08.021 — nonlinear robot control in flight-mode transitions tail-sitter. ([Aerospace Science and Technology][23])
24. Tal, E.; Karaman, S., *Journal of Guidance, Control, and Dynamics*, 2022, 45(12):2332–2349, DOI 10.2514/1.G006645 — full-envelope tailsitter flying-wing, elevons in rotor wash and differential thrust. ([JGCD][24])
25. Johansen, T. A.; Fossen, T. I., *Automatica*, 2013, 49(5):1087–1103, DOI 10.1016/j.automatica.2013.01.035 — official survey control allocation, actor saturation/rate and modular hierarchy. ([Automatica][25])
26. Härkegård, O., *Journal of Guidance, Control, and Dynamics*, 2004, 27(6), DOI 10.2514/1.11607 — dynamic control allocation with constrained QP and actor position/rate saturation. ([JGCD][26])
27. Pounds, P.; Mahony, R.; Corke, P., *Control Engineering Practice*, 2010, 18(7):691–699, DOI 10.1016/j.conengprac.2010.02.008 — motor/rotor dynamics and actor-response importance in UAV. ([Control Engineering Practice][27])
28. Piljek, P.; Kotarski, D.; Krznar, M., *Applied Sciences*, 2020, 10(22):8229, DOI 10.3390/app10228229 — electric propulsion characterization, thrust-speed relation and PWM/static maps. ([Applied Sciences][28])
29. Wang, D.; Xu, J.; Qiao, Z.; Bai, Y.; Peng, C., *Aerospace Science and Technology*, 2026, 168(A):110780, DOI 10.1016/j.ast.2025.110780 — tail-sitter actuator dynamics and direct-PWM/control allocation. ([Aerospace Science and Technology][29])
30. Weiser, C.; Osmann, D.; Looye, G., *CEAS Aeronautical Journal*, 2020, 11:955–969, DOI 10.1007/s13272-020-00461-y — LPV flight-envelope scheduling and flight-test validation. ([CEAS][30])

This formalism can be used directly as the basis for **`Formalism_layer5_v4.md` and then API design, package structure, CRP/SARG/TEP/KStore schemas, FILE/DB backends, recovery tests, and conformance matrix implementation of Layer 5**.

[1]: https://research.uni-luebeck.de/en/publications/safe-control-architecture-via-model-predictive-control/ "Safe Control Architecture via Model Predictive Control - University of Luebeck"
[2]: https://researchconnect.stonybrook.edu/en/publications/the-black-box-simplex-architecture-for-runtime-assurance-of-multi/ "The black-box simplex architecture for runtime assurance of multi-agent CPS - Stony Brook University"
[3]: https://www.frontiersin.org/journals/built-environment/articles/10.3389/fbuil.2024.1440513/full?utm_source=chatgpt.com "Frontiers | Trustworthy digital twinning data platform for power infrastructure construction projects using blockchain and semantic web"
[4]: https://www.sciencedirect.com/science/article/pii/S0959152416300130?utm_source=chatgpt.com "Stochastic linear Model Predictive Control with chance constraints – A review - ScienceDirect"
[5]: https://www.sciencedirect.com/science/article/abs/pii/S000510982030604X?utm_source=chatgpt.com "Online learning based risk-averse stochastic MPC of constrained linear uncertain systems - ScienceDirect"
[6]: https://www.sciencedirect.com/science/article/abs/pii/S0005109818305545?utm_source=chatgpt.com "Risk-averse model predictive control - ScienceDirect"
[7]: https://www.sciencedirect.com/science/article/pii/S0005109815001843?utm_source=chatgpt.com "On stability of multiobjective NMPC with objective prioritization - ScienceDirect"
[8]: https://www.sciencedirect.com/science/article/abs/pii/S000510982030635X?utm_source=chatgpt.com "Lexicographic multi-objective MPC for constrained nonlinear systems with changing objective prioritization - ScienceDirect"
[9]: https://onlinelibrary.wiley.com/doi/full/10.1002/rnc.4973 "Nonlinear model predictive control for models in quasi‐linear parameter varying form - González Cisneros - 2020 - International Journal of Robust and Nonlinear Control - Wiley Online Library"
[10]: https://doi.org/10.1115/1.4053887?utm_source=chatgpt.com "Stochastic Model Predictive Control for Quasi-Linear Parameter Varying Systems: Case Study on Automotive Engine Control | J. Dyn. Sys., Meas., Control. | ASME Digital Collection"
[11]: https://www.sciencedirect.com/science/article/abs/pii/S0959152425002458?utm_source=chatgpt.com "Gain-scheduled tube-based MPC for quasi-LPV systems using vertex models - ScienceDirect"
[12]: https://www.sciencedirect.com/science/article/pii/S0925231226005011?utm_source=chatgpt.com "A dual confidence evaluation-based shared control approach for human-machine collaboration - ScienceDirect"
[13]: https://link.springer.com/article/10.1007/s10111-019-00576-1 "Joining the blunt and the pointy end of the spear: towards a common framework of joint action, human–machine cooperation, cooperative guidance and control, shared, traded and supervisory control | Cognition, Technology & Work | Springer Nature Link"
[14]: https://www.sciencedirect.com/science/article/pii/S240589631930045X?utm_source=chatgpt.com "A Framework for the Control Room of the Future: Human-in-the-loop MPC - ScienceDirect"
[15]: https://www.sciencedirect.com/science/article/abs/pii/S0005109821001175?utm_source=chatgpt.com "A predictive safety filter for learning-based control of constrained nonlinear dynamical systems - ScienceDirect"
[16]: https://link.springer.com/article/10.1007/s42454-026-00105-2?utm_source=chatgpt.com "Meta-Twins: a system-of-systems digital twin for self-descriptive and autonomous data infrastructure | Human-Intelligent Systems Integration | Springer Nature Link"
[17]: https://www.research-collection.ethz.ch/handle/20.500.11850/519261 "acados-a modular open-source framework for fast embedded optimal control"
[18]: https://www.researchgate.net/publication/315881355_BLASFEO_Basic_Linear_Algebra_Subroutines_for_Embedded_Optimization "(PDF) BLASFEO: Basic Linear Algebra Subroutines for Embedded Optimization"
[19]: https://web.stanford.edu/~boyd/papers/osqp.html "OSQP: An Operator Splitting Solver for Quadratic Programs"

[20]: https://www.mdpi.com/2075-1702/11/7/755 "A qLPV-MPC Control Strategy for Trajectory Tracking of Quadrotors - Machines"
[21]: https://www.sciencedirect.com/science/article/abs/pii/S0967066119301340 "Position control of a tail-sitter UAV using successive linearization based model predictive control - Control Engineering Practice"
[22]: https://www.sciencedirect.com/science/article/pii/S1270963824000014 "Dynamic characteristics analysis and robust transition control of tail-sitter VTOL UAVs - Aerospace Science and Technology"
[23]: https://www.sciencedirect.com/science/article/pii/S1270963817319442 "Nonlinear robust control of tail-sitter aircrafts in flight mode transitions - Aerospace Science and Technology"
[24]: https://doi.org/10.2514/1.G006645 "Global Incremental Flight Control for Agile Maneuvering of a Tailsitter Flying Wing - Journal of Guidance, Control, and Dynamics"
[25]: https://www.sciencedirect.com/science/article/pii/S0005109813000368 "Control allocation—A survey - Automatica"
[26]: https://doi.org/10.2514/1.11607 "Dynamic Control Allocation Using Constrained Quadratic Programming - Journal of Guidance, Control, and Dynamics"
[27]: https://www.sciencedirect.com/science/article/pii/S0967066110000456 "Modelling and control of a large quadrotor robot - Control Engineering Practice"
[28]: https://www.mdpi.com/2076-3417/10/22/8229 "Method for Characterization of a Multirotor UAV Electric Propulsion System - Applied Sciences"
[29]: https://www.sciencedirect.com/science/article/abs/pii/S127096382500851X "Cascaded finite-time hovering attitude control for a biplane quadrotor tail-sitter UAV considering actuator dynamics - Aerospace Science and Technology"
[30]: https://link.springer.com/article/10.1007/s13272-020-00461-y "Design and flight test of a linear parameter varying flight controller - CEAS Aeronautical Journal"
