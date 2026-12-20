<div dir="ltr">

# Complete Trans-Domain Orchestration Core Formalism in Multitwin Dynamic Network Approach with Shared Adaptation Center

** Document Name:** `TDDT_Dynamic_NTwin_TDOC_details_FA_v3.md`  
** Language:** Persian  
**Topic:** `TDOC — Trans-Domain Orchestration Core`  
Approach:** Multitwin dynamic network with shared compatibility center  
**English Name of Approach:** `Dynamic N-Twin Network with Trans-Domain Center of Consistency`  
**Base Source:** Article `Trans-Domain Digital Twin: Conceptual Foundations, Architecture, and Research Outlook` and `TDDT_Dynamic_NTwin_Layer7_details_FA_v1.md` file
**Complement to this edit:** General contract and unaffiliated domain `Runtime Trigger / Invocation Ownership` in the 41.1 section, maintaining full numbering and structure of the existing sections.

---

# 0. Scientific Frontier

In the base paper, `TDOC` is not an independent *layer*; it is a *archestration core of the TDDT* seven-layer architecture. The base paper describes it as responsible for coordination among `domain-specific twins`, `shared state`, `operational coupling`, `temporal synchronization`, `decision-making`, and `error return`.

$$
\boxed{
TDOC
=
Trans\!-\!Domain~Orchestration~Core
}
\tag{1}
$$

*Definition of variables and components:** In relation to 1, $TDOC$ stands for `Trans-Domain Orchestration Core`, meaning the transdomain coordinating core of the TDDT architecture.

Location of the architecture:

$$
\boxed{
TDOC
\notin
\left\{
Layer~1,\ldots,Layer~7
\right\}
}
\tag{2}
$$

**Definition of variables and components:** In relation to (2), $TDOC$ is not a numbered layer of the seven-layer architecture, and the set to the right shows the seven main layers of TDDT.

Rather:

$$
\boxed{
TDOC
=
Orchestration~Core
\left(
Layer~2
\leftrightarrow
Layer~3
\leftrightarrow
Layer~4
\leftrightarrow
Layer~5
\leftrightarrow
Layer~7
\right)
}
\tag{3}
$$

*Definition of variables and components:* In 3 relation, $TDOC$ is the orchestration core that coordinates information flow and coordination among Layer 2 twins, fused model in Layer 3, prediction in Layer 4, decision in Layer 5, and feedback/adaptation in Layer 7.

**Important Boundaries:** Actual execution of the command takes place in Layer 6, and TDOC should not be converted to an independent actuator controller; TDOC only performs the necessary coordination and routing.

---

# 1. Definition of the basic role of TDOC in the main article

The basic article on the role of TDOC can be summarized as follows:

$$
\boxed{
TDOC^{base}
=
\left\{
DataExchange,
SharedState,
Coupling,
TimeSynchronization,
DecisionCoordination,
ErrorReturn
\right\}
}
\tag{4}
$$

**Definition of variables and components:** In relation to 4, $TDOC^{base}$, the TDOC base task set and the six components on the right are data exchange, shared trans-domain state coordination, coupling, temporal coordination, decision coordination, and error return.

In the Dynamic N-Twin development file, TDOC is expanded as follows:

$$
\boxed{
TDOC^{new}
=
TDOC^{base}
\cup
\left\{
Topology~Manager,
Weight~Manager,
Coupling~Manager,
Consistency~Monitor,
Stability~Monitor
\right\}
}
\tag{5}
$$

**Definition of variables and components:** In relation to (5), $TDOC^{new}$ is the extended version of TDOC, $TDOC^{base}$ is the basic article tasks and the five new components are topology management, twin weight, coupling, compatibility and stability.

The base file also shows the following implementation-level components for TDOC:

```text
TDOC
 │
 ├─ Twin Registry
 ├─ STD Alignment
 ├─ Dynamic Topology G(t)
 ├─ Twin Weight W(t)
 ├─ Coupling Matrix K(t)
 ├─ Center of Consistency C*(t)
 ├─ Stability Monitor Ω(t)
 ├─ Emergence Monitor X_E(t)
 └─ Fast / Meso / Slow Scheduler
```

---

# 2. Official definition of TDOC developed

$$
\boxed{
\mathcal T_{DOC}
=
\left\langle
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
\right\rangle
}
\tag{6}
$$

**Definition of variables:** In the relationship (6), $\mathcal T_{DOC}$ Perfect formalism TDOC, $\mathcal R_T$ Twin Registry, $\mathcal X_{STD}$ Management Management Shared Trans-Domain State, $\mathcal G$ Management Management topology, $\mathcal W$ Management of Epistemic Weights, $\mathcal K$ Management Management couplingHa ha, $\mathcal C$ consistency management, $\mathcal S$ stability management, $\mathcal E$ emergence/cycle monitoring, $\mathcal H$ scheduler Chanderkhi, $\mathcal D$ decision coordination, $\mathcal F$ feedback routing, $\mathcal V$ version/safe-commit management and $\mathcal P$ provenance/audit management are.

The overall process:

$$
\boxed{
Register
\rightarrow
Align
\rightarrow
BuildNetwork
\rightarrow
EvaluateConsistency
\rightarrow
Schedule
\rightarrow
Predict/Decide
\rightarrow
RouteFeedback
\rightarrow
SafeUpdate
}
\tag{7}
$$

**Define variables and components:** In relation to 7, the eight components to the right are the steps to register Twin, alignment, network construction, compatibility assessment, timing, coordination prediction/decision, feedback routing, and secure update.

---

# 3. Twin Registry

The set of registered twins:

$$
\boxed{
\mathcal D
=
\left\{
DT_1,
DT_2,
\ldots,
DT_N
\right\}
}
\tag{8}
$$

**Definition of variables:** In relation to (8), $\mathcal D$ is the set of registered twins, $DT_i$ Twin is the number of $i$ and $N$ is the number of twins.

Registry record of each Twin:

$$
\boxed{
R_i^{Twin}
=
\left\{
id_i,
type_i,
I_i,
O_i,
U_i^{schema},
F_i^{schema},
T_i^{clock},
v_i,
h_i,
p_i
\right\}
}
\tag{9}
$$

**Definition of variables:** In relation to (9), $R_i^{Twin}$ Twin registry record, $id_i$ identifier, $type_i$ model type, $I_i$ input schema, $O_i$ output schema, $U_i^{schema}$ schema units, $F_i^{schema}$ schema frames, $T_i^{clock}$ spec clock, $v_i$ version of Twin, $h_i$ health/validity description and $p_i$ proof.

Twin entry into orchestration:

$$
\boxed{
A_i^{reg}
=
\mathbf 1
\left[
Schema_i=Valid
\land
Version_i=Known
\land
Clock_i=Defined
\land
Provenance_i=Available
\right]
}
\tag{10}
$$

**Definition of variables:** In relation to (10), $A_i^{reg}$ registry acceptance index, $Schema_i$ schema status, $Version_i$ version status, $Clock_i$ clock status and $Provenance_i$ provenance status.

---

# 4. TDOC input contract from Layer 2

Standard Twin Packet:

$$
\boxed{
\mathcal P_i(t)
=
\left\{
X_i(t),
U_i(t),
Q_i(t),
V_i(t),
R_i(t),
C_i(t),
t_i,
S_i
\right\}
}
\tag{11}
$$

* Definition of variables:** In relation to (11), $\mathcal P_i(t)$ packet Twin, $X_i(t)$ state, $U_i(t)$ uncertainty, $Q_i(t)$ quality, $V_i(t)$ validity, $R_i(t)$ reliability, $C_i(t)$ context, $t_i$ timestamp and $S_i$ source/provenance.

Collective input:

$$
\boxed{
\mathcal I_{TDOC}(t)
=
\left\{
\mathcal P_1(t_1),
\ldots,
\mathcal P_N(t_N)
\right\}
}
\tag{12}
$$

**Definition of variables:** In relation to (12), $\mathcal I_{TDOC}(t)$ is the TDOC input and $\mathcal P_i(t_i)$ packet Twin number $i$ in its dedicated timestamp.

---

# 5. STD Alignment Manager

Shared Trans-Domain State includes time, context, units, domain states, data quality, uncertainty, constraints, risks, objectives, and control status.

$$
\boxed{
STD(t)
=
\left\{
time,
context,
metadata,
X_{1:N},
Q_{1:N},
U_{1:N},
constraints,
risks,
objectives,
control
\right\}
}
\tag{13}
$$

*Definition of Variables:** In relation to (13), $STD(t)$ Shared Trans-Domain State, $X_{1:N}$ Twin states, $Q_{1:N}$ qualities, $U_{1:N}$ uncertainty and other components are metadata and transdomain common variables.

Convert any heterogeneous state:

$$
\boxed{
z_i(t)
=
h_i
\left(
T_i^{sem}
\circ
T_i^{frame}
\circ
T_i^{unit}
\left(
X_i(t)
\right)
\right)
}
\tag{14}
$$

**Definition of variables:** In relation to (14), $z_i(t)$ representation Twin is the number $i$ in common space, $h_i$ semantic mapping, $T_i^{sem}$ semantic transformation, $T_i^{frame}$ frame transformation, $T_i^{unit}$ unit transformation and $X_i(t)$ raw Twin state.

Common space:

$$
\boxed{
h_i:
\mathcal X_i
\rightarrow
\mathcal Z
}
\tag{15}
$$

**Definition of variables:** In relation to (15), $h_i$ is the mapping of the heterogeneous state space $\mathcal X_i$ to the shared space $\mathcal Z$.

---

# 6. Temporal Alignment in TDOC

Age of Twin:

$$
\boxed{
A_{i,k}
=
t_k
-
t_{i,k}^{src}
}
\tag{16}
$$

**Definition of variables:** In relation to (16), $A_{i,k}$ age Twin data $i$ at tick $k$, $t_k$ network time, and $t_{i,k}^{src}$ timestamp is the last instance of the source.

freshness:

$$
\boxed{
F_{i,k}
=
\exp
\left(
-\lambda_i A_{i,k}
\right)
}
\tag{17}
$$

**Definition of variables:** In relation to (17), $F_{i,k}$ freshness Twin, $\lambda_i$ decay rate and $A_{i,k}$ age.

The time projection:

$$
\boxed{
\widetilde X_{i,k}
=
\mathcal P_i^{time}
\left(
X_i(t_{i,k}^{src}),
t_k
\right)
}
\tag{18}
$$

*Definition of variables:* In relation to (18), $\widetilde X_{i,k}$ is temporal-aligned state, $\mathcal P_i^{time}$ is temporal projection operator, $X_i(t_{i,k}^{src})$ is source state, and $t_k$ is common time.

---

# 7. Dynamic Topology Manager

Network Graph:

$$
\boxed{
G(t)
=
\left(
V,
E(t)
\right)
}
\tag{19}
$$

**Definition of variables:** In the relationship (19), $G(t)$ topology Variable time, $V$ Collection TwinHa and $E(t)$ Collection edgethe Active.

The edge variable:

$$
\boxed{
e_{ij}(t)
\in
\{0,1\}
}
\tag{20}
$$

**Definition of variables:** In relation to (20), the $e_{ij}(t)$ indicator is the presence of a directional edge from Twin number $i$ to Twin number $j$.

Activation score:

$$
\boxed{
\rho_{ij}(t)
=
f_{topo}
\left(
STD(t),
Context(t),
Q_i,Q_j,
U_i,U_j,
Risk_{ij},
Dependency_{ij}
\right)
}
\tag{21}
$$

* Definition of variables:** In relation to (21), $\rho_{ij}(t)$ score edge, $f_{topo}$ function topology policy, $STD(t)$ shared state, $Context(t)$ context, $Q_i,Q_j$ qualities, $U_i,U_j$ uncertainty, $Risk_{ij}$ risk edge and $Dependency_{ij}$ evidence dependency.

The simple rule of activation:

$$
\boxed{
e_{ij}^{cand}(t)
=
\mathbf 1
\left[
\rho_{ij}(t)
\ge
\theta_{ij}^{on}
\right]
}
\tag{22}
$$

**Definition of variables:** In relation to (22), $e_{ij}^{cand}(t)$ is the candidate edge status, $\rho_{ij}(t)$ score and $\theta_{ij}^{on}$ threshold activation.

---

# 8. Hysteresis and Dwell-Time Topology

$$
\boxed{
e_{ij}(t^+)
=
\begin{cases}
1,
&
\rho_{ij}\ge\theta_{ij}^{on}
\land
T_{ij}^{off}\ge T_{ij}^{min},
\\
0,
&
\rho_{ij}\le\theta_{ij}^{off}
\land
T_{ij}^{on}\ge T_{ij}^{min},
\\
e_{ij}(t),
&
\text{If not}.
\end{cases}
}
\tag{23}
$$

**Definition of variables:** In relation to (23), $e_{ij}(t^+)$ new state edge, $\rho_{ij}$ score, $\theta_{ij}^{on}$ and $\theta_{ij}^{off}$ thresholds hysteresis, $T_{ij}^{off}$ and $T_{ij}^{on}$ time off/on and $T_{ij}^{min}$ sleep-time minimum.

The condition of hysteresis:

$$
\boxed{
\theta_{ij}^{off}
<
\theta_{ij}^{on}
}
\tag{24}
$$

**Definition of variables:** In relation to (24), $\theta_{ij}^{off}$ threshold is removed and $\theta_{ij}^{on}$ threshold is edge activation.

---

# 9. Scalability and Sparse Topology

Maximum number of pairwise relationships without direction:

$$
\boxed{
|E|_{max}
=
\frac{
N(N-1)
}{
2
}
}
\tag{25}
$$

*Definition of variables:* In relation to (25), $|E|_{max}$ is the maximum number of undirected edges and $N$ is the number of twins.

The purpose of the sparse network:

$$
\boxed{
|E(t)|
\ll
N^2
}
\tag{26}
$$

*Definition of variables: *In relation (26), $|E(t)|$ is the number of active edges and $N^2$ scale is the number of complete relationships.

Budget of the Edge:

$$
\boxed{
|E(t)|
\le
B_E
}
\tag{27}
$$

**Definition of variables:** In relation to (27), $B_E$ is the budget of the maximum active edges.

---

# 10. Weight Manager

Trust runtime score:

$$
\boxed{
\eta_i(t)
=
\frac{
Q_i(t)
V_i(t)
R_i(t)
F_i(t)
}{
\varepsilon_U
+
\widetilde U_i(t)
}
}
\tag{28}
$$

**Definition of variables:** In relation to (28), $\eta_i(t)$ raw trust score Twin number $i$, $Q_i$ quality, $V_i$ validity, $R_i$ reliability, $F_i$ freshness, $\widetilde U_i$ uncertainly normalized and $\varepsilon_U$ small constant.

Normalized Weight:

$$
\boxed{
w_i(t)
=
\frac{
\eta_i(t)
}{
\sum_{j=1}^{N}\eta_j(t)
}
}
\tag{29}
$$

**Definition of variables:** In relation to (29), $w_i(t)$ is the epistemic weight of Twin number $i$, $\eta_i(t)$ is the trust score and $N$ is the number of Twins.

Weight vector:

$$
\boxed{
W(t)
=
\left[
w_1(t),
w_2(t),
\ldots,
w_N(t)
\right]^T
}
\tag{30}
$$

**Definition of variables:** In relation to (30), $W(t)$ is the epistemic weight vector of the network and $w_i(t)$ is the weight of each Twin.

---

# 11. Coupling Manager

coupling strength:

$$
\boxed{
K_{ij}(t)
=
\kappa_{ij}
\left(
STD(t),
Context(t),
U_i,U_j,
Q_i,Q_j,
W(t)
\right)
}
\tag{31}
$$

**Definition of variables:** In relation to (31), $K_{ij}(t)$ is the coupling intensity from Twin $i$ to Twin $j$, $\kappa_{ij}$ policy coupling, $STD(t)$ shared state, $Context(t)$ context, $U_i,U_j$ uncertainty, $Q_i,Q_j$ qualities and $W(t)$ network weights.

coupling effective:

$$
\boxed{
\widetilde K_{ij}(t)
=
e_{ij}(t)
K_{ij}(t)
}
\tag{32}
$$

**Definition of variables:** In relation to 32, $\widetilde K_{ij}(t)$ effective coupling, $e_{ij}(t)$ indicator edge and $K_{ij}(t)$ intensity coupling.

Dynamic Coupled Twin:

$$
\boxed{
\dot X_i
=
F_i(X_i)
+
\sum_{j\neq i}
e_{ji}(t)
K_{ji}(t)
\Phi_{ji}
\left(
X_j,X_i
\right)
}
\tag{33}
$$

**Definition of variables:** In relation to (33), $\dot X_i$ is the derivative of Twin state number $i$, $F_i$ local dynamics, $e_{ji}(t)$ indicator edge, $K_{ji}(t)$ coupling intensity and $\Phi_{ji}$ mapping of Twin $j$ effect on Twin $i$.

---

# 12. Six Type Coupling Base

TDOC should maintain the routing and policy of six basic article coupling types:

$$
\boxed{
\mathcal K_{type}
=
\left\{
Data,
Model,
State,
Error,
Objective,
Control
\right\}
}
\tag{34}
$$

*Definition of variables and components:** In relation to (34), $\mathcal K_{type}$ is the set of coupling types and the six members to the right of coupling are data, model, state, error, objective and control.

Each edge must have a type:

$$
\boxed{
type_{ij}
\subseteq
\mathcal K_{type}
}
\tag{35}
$$

*Definition of variables:** In relation to (35), $type_{ij}$ is the set of coupling types edge $i\rightarrow j$ and $\mathcal K_{type}$ is the set of allowed types.

---

# 13. Center of Consistency Manager

For heterogeneous states, TDOC should not average raw states.

$$
\boxed{
z_i
=
h_i(X_i)
\in
\mathcal Z
}
\tag{36}
$$

**Definition of variables:** In relation to (36), $z_i$ is the common representation of Twin, $h_i$ semantic mapping, $X_i$ state and $\mathcal Z$ is the common space.

CoC:

$$
\boxed{
C^*(t)
=
\arg\min_{c\in\mathcal Z}
\left[
\sum_{i=1}^{N}
w_i(t)
D_i
\left(
z_i(t),
c
\right)
+
\sum_{m=1}^{M_c}
\lambda_m
r_m^2(c)
\right]
}
\tag{37}
$$

**Definition of variables:** In relation to (37), $C^*(t)$ Center of Consistency, $c$ shared candidate, $\mathcal Z$ shared space, $N$ number of Twins, $w_i(t)$ twin weight, $D_i$ metric distance, $z_i(t)$ state mapped, $M_c$ number of common constraints, $\lambda_m$ constraint and $r_m(c)$ residual constraint.

The point of architecture:

$$
\boxed{
C^*(t)
\neq
STD(t)
}
\tag{38}
$$

In 38, $C^*(t)$ is a derived consistency solution and $STD(t)$ shared state container.

And:

$$
\boxed{
C^*(t)
\neq
Ground~Truth
}
\tag{39}
$$

*Definition of variables and components:* In relation to 39, $C^*(t)$ is the congruence center and $Ground~Truth$ is the independent physical truth.

---

# 14. Consistency Monitor

Criterion of Incompatibility:

$$
\boxed{
J_C(t)
=
\sum_{i=1}^{N}
w_i(t)
D_i
\left(
z_i(t),
C^*(t)
\right)
+
\sum_{m=1}^{M_c}
\lambda_m
r_m^2
\left(
C^*(t)
\right)
}
\tag{40}
$$

**Definition of variables:** In relation (40), $J_C(t)$ inconsistency metric, $w_i$ Twin weight, $D_i$ distance, $z_i$ representation, $C^*(t)$ compatibility center, $\lambda_m$ constraint weight and $r_m$ residual weight.

Residual tolerance:

$$
\boxed{
\rho_{ij}(t)
=
\frac{
\|r_{ij}(t)\|
}{
\epsilon_{ij}
}
}
\tag{41}
$$

*Definition of variables:* In the 41 relation, $\rho_{ij}(t)$ residual ratio edge, $r_{ij}(t)$ residual relation and $\epsilon_{ij}$ tolerance edge.

Compatibility margin:

$$
\boxed{
\mu_{\Omega}(t)
=
1
-
\max_{(i,j)\in E(t)}
\rho_{ij}(t)
}
\tag{42}
$$

*Definition of variables:* In the 42 relation, $\mu_{\Omega}(t)$ consistency/admissibility margin, $E(t)$ active edges and $\rho_{ij}(t)$ residual ratio.

---

# 15. Consistency Region

$$
\boxed{
\Omega_{cons}(t)
=
\left\{
X
\mid
\|r_{ij}(X)\|
\le
\epsilon_{ij},
\quad
\forall(i,j)\in E(t)
\right\}
}
\tag{43}
$$

*Definition of Variables:** 43, $\Omega_{cons}(t)$ compatibility zone, $X$ network state, $r_{ij}(X)$ residual edge, $\epsilon_{ij}$ tolerance and $E(t)$ topology are enabled.

If only the relation (43) holds, it is better to use `consistency/admissibility region`; the claim of `dynamic stability` requires an independent criterion.

---

# 16. Stability Monitor

If Jacobian Network Dynamics is available:

$$
\boxed{
A_{net}(t)
=
\frac{
\partial F_{net}
}{
\partial X
}
}
\tag{44}
$$

* Definition of variables:** In relation to 44, $A_{net}(t)$ Jacobian network, $F_{net}$ coupled dynamic network and $X$ network state.

spectral abscissa:

$$
\boxed{
\alpha_{spec}(t)
=
\max_{\lambda\in eig(A_{net}(t))}
Re(\lambda)
}
\tag{45}
$$

**Definition of variables:** In relation to (45), $\alpha_{spec}(t)$ spectral abscissa, $eig(A_{net})$ is the eigenvalue and $Re(\lambda)$ is the real part of the eigenvalue.

Local condition for continuous system:

$$
\boxed{
\alpha_{spec}(t)
<
-\delta_{stab}
}
\tag{46}
$$

*Definition of variables:** In relation to (46), $\alpha_{spec}(t)$ spectral abscissa and $\delta_{stab}$ margin is positive for stability.

**Description:** The spectral/Lyapunov criterion comes from a new development for formalizing stability; the basic article called stability coupling in a research ageda requiring independent testing.

---

# 17. Emergence Monitor

The resultant state:

$$
\boxed{
X_E(t)
=
\mathcal E
\left(
\{X_i(t)\}_{i=1}^{N},
G(t),
K(t),
W(t),
C^*(t),
STD(t)
\right)
}
\tag{47}
$$

**Definition of variables:** In the relationship (47), $X_E(t)$ emergent state, $\mathcal E$ The operator emergence, $X_i(t)$ statethe High Twin, $G(t)$ topology, $K(t)$ coupling matrix, $W(t)$ Weights, $C^*(t)$ the Center for Adaptation and $STD(t)$ shared state is.

The non-network baseline:

$$
\boxed{
X_A(t)
=
\mathcal A
\left(
X_1(t),
\ldots,
X_N(t)
\right)
}
\tag{48}
$$

* Definition of variables: * In relation to 48, $X_A(t)$ baseline aggregate, and $\mathcal A$ is non-network aggregation operator.

emergence deviation:

$$
\boxed{
\Delta_E(t)
=
D_E
\left(
X_E(t),
X_A(t)
\right)
}
\tag{49}
$$

*Definition of variables:* In relation to 49, $\Delta_E(t)$ is the size of the emergence, $D_E$ metric distance, $X_E(t)$ emergent state, and $X_A(t)$ baseline aggregate.

---

# 18. Hidden Loop / Cycle Monitor

A cycle:

$$
\boxed{
c
=
\left(
i_1\rightarrow i_2\rightarrow\cdots\rightarrow i_m\rightarrow i_1
\right)
\in
\mathcal C(G)
}
\tag{50}
$$

**Definition of variables:** In relation to (50), $c$ is the directional cycle, $i_1,\ldots,i_m$ is the nodes and $\mathcal C(G)$ is the set of topology cycles.

Base LCI:

$$
\boxed{
LCI_c(t,\tau_c)
=
\left\|
x_{i_1}^{obs}(t+\tau_c)
-
x_{i_1}^{direct}(t+\tau_c)
\right\|
}
\tag{51}
$$

**Definition of variables:** In relation to (51), $LCI_c(t,\tau_c)$ Loop Current Index cycle, $x_{i_1}^{obs}$ state observed after effect return, $x_{i_1}^{direct}$ direct prediction and $\tau_c$ horizon is cycle.

TDOC uses LCI for alarm/routing, and permanent $G/K$ update must pass Layer 7 and safe commit.


# 19. Fast / Meso / Slow Scheduler

The basic article defines three progressive time scales:

$$
\boxed{
\Delta t
<
\Delta t_m
<
\Delta T
}
\tag{52}
$$

*Definition of variables:** In relation to (52), $\Delta t$ is the fast loop period, $\Delta t_m$ is the meso loop period, and $\Delta T$ is the slow loop period.

Network Clocks:

$$
\boxed{
t_k
=
t_0
+
k\Delta t
}
\tag{53}
$$

**Definition of variables:** In relation to (53), $t_k$ is the fast tick number $k$, $t_0$ is the start time, $k$ is the fast tick and $\Delta t$ is the fast tick period.

$$
\boxed{
\tau_m
=
t_0
+
m\Delta t_m
}
\tag{54}
$$

**Definition of variables:** In relation to (54), $\tau_m$ is the meso tick number $m$, $m$ is the meso index and $\Delta t_m$ is the meso period.

$$
\boxed{
T_q
=
t_0
+
q\Delta T
}
\tag{55}
$$

**Definition of variables:** In relation to (55), $T_q$ is the slow boundary time of $q$, $q$ is the slow index and $\Delta T$ is the slow period.

The relationship between nested:

$$
\boxed{
\Delta t_m
=
M\Delta t,
\qquad
\Delta T
=
L\Delta t_m
=
LM\Delta t
}
\tag{56}
$$

In 56, $M$ is the number of fast ticks in a meso window and $L$ is the number of meso windows in a slow window.

---

# 20. Network Temporal State

In the new approach, the scheduler doesn’t just time the state Twins, but also manages the state of the network:

$$
\boxed{
\Xi(t)
=
\left\{
STD(t),
X(t),
W(t),
K(t),
G(t),
C^*(t),
J_C(t),
\Omega(t),
\Gamma(t)
\right\}
}
\tag{57}
$$

**Definition of variables:** In relation to (57), $\Xi(t)$ network temporal state, $STD(t)$ shared state, $X(t)$ set states, $W(t)$ weights, $K(t)$ couplings, $G(t)$ topology, $C^*(t)$ compatibility center, $J_C(t)$ incompatibility, $\Omega(t)$ compatibility/sustainability area and $\Gamma(t)$ guidance is enabled.

Map of the scheduler:

$$
\boxed{
\mathcal H_{TDOC}:
\Xi(t)
\rightarrow
\left\{
Fast,
Meso,
Slow
\right\}
}
\tag{58}
$$

*Definition of variables:* In relation to 58, $\mathcal H_{TDOC}$ scheduler TDOC and $\Xi(t)$ state is a network that is measured on three scales: fast, meso and slow orchestration.

---

# 21. Fast Loop Orchestration

In each fast tick, TDOC should read a snapshot version:

$$
\boxed{
S_k^{net}
=
\left\{
v_q,
STD_k,
G_m,
W_k,
K_k,
C_k^*,
\Gamma_m
\right\}
}
\tag{59}
$$

**Definition of variables:** In relation to (59), $S_k^{net}$ fast atomic snapshot, $v_q$ active policy, $STD_k$ shared state, $G_m$ active meso topology, $W_k$ weights, $K_k$ couplings, $C_k^*$ compatibility center and $\Gamma_m$ guidance meso.

The principle of atomicity:

$$
\boxed{
v
=
constant
\qquad
\text{In all calculations a fast tick}
}
\tag{60}
$$

*Definition of Variables:** In the 60 relation, $v$ is the active configuration version that does not change during a fast transaction.

fast record:

$$
\boxed{
e_k^{fast}
=
\left\{
t_k,
STD_k,
\mathcal P_{1:N,k},
W_k,
K_k,
G_m,
C_k^*,
J_{C,k},
\mu_{\Omega,k},
\hat y_k,
u_k,
g_{m-1}
\right\}
}
\tag{61}
$$

**Definition of variables:** In relation to (61), $e_k^{fast}$ fast record, $t_k$ time, $STD_k$ shared state, $\mathcal P_{1:N,k}$ packets Twin, $W_k$ weights, $K_k$ couplings, $G_m$ topology, $C_k^*$ compatibility center, $J_{C,k}$ incompatibility, $\mu_{\Omega,k}$ margin, $\hat y_k$ prediction, $u_k$ current action and $g_{m-1}$ previous guidance.

---

# 22. Meso Orchestration

aggregate fast records:

$$
\boxed{
E_m^{agg}
=
\mathcal A_m
\left(
\left\{
e_k^{fast}
\right\}_{k\in\mathcal I_m}
\right)
}
\tag{62}
$$

**Definition of variables:** In relation to (62), $E_m^{agg}$ aggregate meso, $\mathcal A_m$ aggregate aggregation operator, $e_k^{fast}$ fast records and $\mathcal I_m$ is the set of fast ticks belonging to the meso window.

context extraction:

$$
\boxed{
c_m
=
\Phi_C
\left(
E_m^{agg}
\right)
}
\tag{63}
$$

**Definition of variables:** In relation to (63), $c_m$ context description meso, $\Phi_C$ context extraction function and $E_m^{agg}$ aggregate.

CRP matching:

$$
\boxed{
k_m^*
=
Match_{CRP}
\left(
c_m
\right)
}
\tag{64}
$$

**Definition of variables:** In the relation (64), $k_m^*$ is the CRP pattern identifier selected, $Match_{CRP}$ is the matching operator, and $c_m$ is the current context.

SARG selection:

$$
\boxed{
G_m^{SARG}
=
Select_{SARG}
\left(
r_m,
s_m,
k_m^*
\right)
}
\tag{65}
$$

**Definition of variables:** In relation to (65), $G_m^{SARG}$ pattern reference SARG, $Select_{SARG}$ canonical select operator, $r_m$ current/selected regime, $s_m$ current stage/phase, and $k_m^*$ CRP context selected. Three values of $(r_m,s_m,k_m^*)$ are equivalent to `(regime_id, phase_id, crp_id)`. If $r_m$ is not yet specified, TDOC/SARG must deliver valid candidates of the same $(s_m,k_m^*)$ to the decision layer and not select any implicit regime.

MRG:

$$
\boxed{
g_m^{meso}
=
MRG
\left(
E_m^{agg},
\mathcal C_{k_m^*}^{CRP},
G_m^{SARG}
\right)
}
\tag{66}
$$

**Definition of variables:** In relation to (66), $g_m^{meso}$ guidance meso, $MRG$ is the Meso Reference-Guidance operator, $E_m^{agg}$ aggregate, $\mathcal C_{k_m^*}^{CRP}$ context pattern and $G_m^{SARG}$ reference behavior.

---

# 23. Slow Orchestration

slow aggregate:

$$
\boxed{
E_q^{slow}
=
\mathcal A_S
\left(
\left\{
E_m^{agg},
g_m^{meso}
\right\}_{m\in\mathcal J_q}
\right)
}
\tag{67}
$$

**Definition of variables:** In relation to (67), $E_q^{slow}$ aggregate slow, $\mathcal A_S$ slow aggregation operator, $E_m^{agg}$ aggregates meso, $g_m^{meso}$ guidelines, and $\mathcal J_q$ sets meso windows slow interval.

candidate policy update:

$$
\boxed{
\Delta\Theta_q^{cand}
=
\mathcal S_{slow}
\left(
E_q^{slow}
\right)
}
\tag{68}
$$

**Definition of variables:** In relation to (68), $\Delta\Theta_q^{cand}$ candidate update and $\mathcal S_{slow}$ is the slow analysis operator.

**Architectural Principle:** Slow guidance can set the next supervisory envelope, but sustained changes in $G,W,K,\Omega$ must pass through Layer 7 and safe commit.

---

# 24. Decision Coordination Interface

The basic article lists TDOC as the decision-making coordinator, but the final choice of action belongs to Layer 5.

The input of Layer 4:

$$
\boxed{
\mathcal Y_{4,k}
=
\left\{
\mathcal P_k^*,
\mathcal C_k^{verified},
\mathcal T_k^{pred},
\mathcal R_k^{risk},
\mathcal U_k^{pred},
v_k
\right\}
}
\tag{69}
$$

**Definition of variables:** In relation to (69), $\mathcal Y_{4,k}$ outputs Layer 4, $\mathcal P_k^*$ Pareto set, $\mathcal C_k^{verified}$ candidates verified, $\mathcal T_k^{pred}$ trackers, $\mathcal R_k^{risk}$ risk profiles, $\mathcal U_k^{pred}$ unknown, and $v_k$ snapshot version.

TDOC routed this set:

$$
\boxed{
Route_{decision}
\left(
\mathcal Y_{4,k}
\right)
\rightarrow
Layer~5
}
\tag{70}
$$

*Definition of variables:* In relation to (70), $Route_{decision}$ is the decision routing operator, $\mathcal Y_{4,k}$ candidate package, and $Layer~5$ is the final decision layer.

Border of Responsibility:

$$
\boxed{
TDOC
\neq
Final~Decision~Authority
}
\tag{71}
$$

**Definition of variables and components:** In relation to (71), $TDOC$ is the orchestration core and $Final~Decision~Authority$ is the reference for selecting the executable action in Layer 5.

---

# 25. Interface with Layer 6

TDOC can coordinate status and routing, but execution semantics belongs to Layers 5 and 6.

$$
\boxed{
Layer~5
\rightarrow
Layer~6
\rightarrow
Execution~Evidence
\rightarrow
TDOC/Layer~7
}
\tag{72}
$$

**Define variables and components:** In relation to (72), $Layer~5$ decision issuer, $Layer~6$ execution environment, $Execution~Evidence$ actual execution data and $TDOC/Layer~7$ return evidence.

TDOC should not create bypass:

$$
\boxed{
TDOC
\not\rightarrow
Actuator
\quad
\text{as the route independent of Layer 5/6}
}
\tag{73}
$$

* Definition of variables and components: * In relation to 73, $TDOC$ is the orchestration core and $Actuator$ is the physical operator.

---

# 26. Feedback Router

Basic error of the article:

$$
\boxed{
e_{TD}^{online}(t)
=
y_{real}(t)
-
\hat y_{TD}(t)
}
\tag{74}
$$

**Definition of variables:** In relation to (74), $e_{TD}^{online}(t)$ is the over-domain online error, $y_{real}(t)$ is the actual output, and $\hat y_{TD}(t)$ is the predicted output.

Base route:

$$
\boxed{
Route(e_{TD})
=
\begin{cases}
Layer~2,
&
e_{domain}
>
\tau_{domain},
\\
Layer~3,
&
e_{alignment}
+
e_{coupling}
+
e_{sync}
>
\tau_{TD},
\\
Layer~2+Layer~3,
&
\text{If both groups of threshold They will pass.}
\end{cases}
}
\tag{75}
$$

**Definition of variables:** In relation to (75), $Route(e_{TD})$ routing function, $e_{domain}$ domain-level error, $\tau_{domain}$ threshold domain, $e_{alignment}$ alignment error, $e_{coupling}$ coupling error, $e_{sync}$ synchronization error, and $\tau_{TD}$ threshold are transdomain.

TDOC must register the destination, reason, and version of this route.

---

# 27. Feedback Routing Extended

$$
\boxed{
Route_{TDOC}(e)
=
\left\{
R_2,
R_{3.1},
R_{3.2},
R_{3.3},
R_5
\right\}
}
\tag{76}
$$

**Definition of variables:** In relation to (76), $Route_{TDOC}(e)$ routing developed, $R_2$ route to Layer 2, $R_{3.1}$ route to STD alignment, $R_{3.2}$ route to dynamic coupling network, $R_{3.3}$ route to scheduler and $R_5$ route to policy/decision correction.

**Bordering:** Detailed decomposition and updates are performed in Layer 7; TDOC coordinates orchestration/routing and does not replace Layer 7 itself.

---

# 28. Offline Error Coupling to TDOC

The basic article in Figure 11 compares the output of simulators with mirror/reference models and uses residuals to build UQ surrogate and error function.

residual:

$$
\boxed{
e^{offline}
=
y_{sim}
-
y_{mirror/ref}
}
\tag{77}
$$

**Definition of variables:** In relation to (77), $e^{offline}$ remains offline, $y_{sim}$ output simulator and $y_{mirror/ref}$ output mirror/reference model.

UQ surrogate:

$$
\boxed{
e(z)
\sim
\mathcal N
\left(
\mu_e(z),
\sigma_e^2(z)
\right)
}
\tag{78}
$$

**Definition of variables:** In relation to (78), $e(z)$ error model in input $z$, $\mathcal N$ Gaussian distribution, $\mu_e(z)$ is the mean predicted error and $\sigma_e^2(z)$ predictive variation.

Figure 11 path:

$$
\boxed{
Simulator/Mirror~Residuals
\rightarrow
UQ~Surrogate
\rightarrow
Error~Coupling
\rightarrow
TDOC
}
\tag{79}
$$

*Define variables and components: *In the 79 relation, the simulator/mirror residuals are used to create the surrogate and then the error coupling is passed to the TDOC.

**Offline residual should not be equated with operational error.

---

# 29. Network Update Coordination with Layer 7

Basic version of the development file:

$$
\boxed{
e_{TD}(t)
\rightarrow
\left\{
X_i,
w_i,
K_{ij},
E(t),
\theta_{ij},
\Omega_{stable}
\right\}
}
\tag{80}
$$

**Definition of variables:** In relation to (80), $e_{TD}(t)$ ultra-domain error, $X_i$ state twin, $w_i$ weight, $K_{ij}$ coupling, $E(t)$ edge set, $\theta_{ij}$ thresholds topology/coupling, and $\Omega_{stable}$ are stability/consistency zone.

Weight update:

$$
\boxed{
W(t)
\rightarrow
W(t+1)
}
\tag{81}
$$

**Definition of variables:** In relation to (81), $W(t)$ is the weight vector before and $W(t+1)$ is the weight vector after adaptation.

update coupling:

$$
\boxed{
K(t)
\rightarrow
K(t+1)
}
\tag{82}
$$

*Definition of variables:** In relation to (82), $K(t)$ is the coupling matrix before and $K(t+1)$ is the matrix after the adaptation.

update topology:

$$
\boxed{
G(t)
\rightarrow
G(t+1)
}
\tag{83}
$$

**Definition of variables:** In relation to (83), $G(t)$ is the current topology and $G(t+1)$ topology after update.

**Important Principle:** Layer 7 generates/validates candidate update and TDOC orchestrates the commited version in the next snapshot.

---

# 30. Edge change example

If coupling is a fault:

$$
\boxed{
K_{25}
\downarrow
}
\tag{84}
$$

**Definition of variables:** In relation to (84), $K_{25}$ is the coupling intensity from Twin number 2 to Twin number 5, and the downward arrow indicates its decline.

Remove the edge:

$$
\boxed{
e_{25}
=
0
}
\tag{85}
$$

*Definition of variables:* In relation to (85), $e_{25}$ indicator edge is from Twin 2 to Twin 5, and zero is the passive edge.

Activation of missing coupling:

$$
\boxed{
e_{37}:
0
\rightarrow
1
}
\tag{86}
$$

**Definition of variables:** In relation to (86), the $e_{37}$ indicator is the edge from Twin 3 to Twin 7 and represents a zero change to an edge activation.

---

# 31. Safe Commit Manager

candidate policy:

$$
\boxed{
\Theta_q^{cand}
=
\left\{
G_q^{cand},
W_q^{cand},
K_q^{cand},
\Omega_q^{cand},
\epsilon_q^{cand},
\Theta_{model,q}^{cand}
\right\}
}
\tag{87}
$$

**Definition of variables:** In relation to (87), $\Theta_q^{cand}$ candidate configuration, $G_q^{cand}$ topology, $W_q^{cand}$ weights, $K_q^{cand}$ couplings, $\Omega_q^{cand}$ compatibility/sustainability area, $\epsilon_q^{cand}$ tolerances and $\Theta_{model,q}^{cand}$ are model parameters.

safe commit:

$$
\boxed{
\Theta_{q+1}^{active}
=
Commit_{safe}
\left(
\Theta_q^{active},
\Theta_q^{cand},
Gate_q^{val}
\right)
}
\tag{88}
$$

**Definition of variables:** In relation to (88), $\Theta_{q+1}^{active}$ next active configuration, $Commit_{safe}$ secure commit operator, $\Theta_q^{active}$ current version, $\Theta_q^{cand}$ candidate and $Gate_q^{val}$ result validation.

---

# 32. Synchronization Barrier

$$
\boxed{
Commit_q
=
1
\Rightarrow
Boundary_q^{safe}
=
1
}
\tag{89}
$$

**Definition of variables:** In relation to (89), $Commit_q$ is the commit index and $Boundary_q^{safe}$ is the secure boundary synchronization index.

This rule prevents mixing of two copies in a fast tick.

---

# 33. Version Manager

$$
\boxed{
v_{q+1}
=
v_q
+
1
}
\tag{90}
$$

* Definition of variables: * In relation to (90), $v_{q+1}$ is the new version and $v_q$ is the previous version of network policy.

versioned network state:

$$
\boxed{
\Xi^{(v_q)}(t)
=
\left\{
STD,
G,
W,
K,
C^*,
\Omega,
\Gamma
\right\}_{v_q}
}
\tag{91}
$$

**Definition of variables:** In relation to (91), the $\Xi^{(v_q)}(t)$ state of the network under version $v_q$ and the components within braces are the orchestration elements of the same version.

---

# 34. Provenance Manager

Each orchestration event is:

$$
\boxed{
\pi_k^{TDOC}
=
\left\{
event_id,
time,
source,
destination,
type,
input_version,
output_version,
reason,
status
\right\}
}
\tag{92}
$$

**Definition of variables and components:** In relation to (92), $\pi_k^{TDOC}$ provenance event $k$ number and the components to the right are the identifier, time, origin, destination, event type, input version, output version, cause and status.

traceability of each coupling:

$$
\boxed{
Trace_{ij}
=
\left(
source_i,
destination_j,
type_{ij},
K_{ij},
version,
time
\right)
}
\tag{93}
$$

**Definition of variables:** In relation to (93), $Trace_{ij}$ trace edge record, $source_i$ origin, $destination_j$ destination, $type_{ij}$ coupling type, $K_{ij}$ intensity, $version$ version and $time$ event time.

This section is consistent with the baseline article acceptance criterion for clear identification of the source, destination and type of each coupling.

---

# 35. Health State Own TDOC

The orchestration core must also have visible health/status.

$$
\boxed{
H_{TDOC}(t)
=
\left\{
H_{registry},
H_{alignment},
H_{scheduler},
H_{network},
H_{decisionRoute},
H_{feedbackRoute},
H_{version}
\right\}
}
\tag{94}
$$

*Definition of variables:* In relation to 94, $H_{TDOC}(t)$ health state and its seven components are registry health, alignment, scheduler, network manager, decision routing, feedback routing, and version manager.

Overall status:

$$
\boxed{
H_{TDOC}^{global}(t)
=
\min
\left(
H_{registry},
H_{alignment},
H_{scheduler},
H_{network},
H_{version}
\right)
}
\tag{95}
$$

**Definition of variables:** In relation to (95), $H_{TDOC}^{global}(t)$ overall health and the right components of the health score are critical subsystems.

**Description:** The formal health manager is an implementation-level completion and the basic article does not provide a unique formula for the health of the TDOC itself.

---

# 36. Degraded Mode

If TDOC fails to commit the new network policy with confidence:

$$
\boxed{
Gate^{val}=0
\Rightarrow
Mode_{TDOC}
=
HOLD\_LAST\_SAFE
}
\tag{96}
$$

**Definition of variables:** In relation to (96), $Gate^{val}$ validation gate and $Mode_{TDOC}$ mode is the kernel, which is maintained in the `HOLD_LAST_SAFE` mode of the last version.

If the alignment is incomplete:

$$
\boxed{
H_{alignment}
<
H_{min}
\Rightarrow
FusionMode
=
DEGRADED
}
\tag{97}
$$

* Definition of variables: * In relation to (97), $H_{alignment}$ is the alignment health, $H_{min}$ is the minimum acceptable, and $FusionMode$ mode fusion.

---

# 37. Failing to convert TDOC to "Super-Twin"

TDOC itself is not a Digital Twin independent of the real world:

$$
\boxed{
TDOC
\neq
DT_{super}
}
\tag{98}
$$

*Definition of variables and components:* In relation to 98, $TDOC$ is the orchestration core and $DT_{super}$ is an independent upper twin with separate state and physical counterpart.

TDOC state is managed, but its role is coordination, not replacement of domain twins.

---

# 38. Failure to replace Layer 3 by TDOC

$$
\boxed{
TDOC
\neq
Layer~3
}
\tag{99}
$$

*Definition of variables and components:* In relation to 99, $TDOC$ orchestration core and $Layer~3$ Fused Trans-Domain Model.

The Right Relationship:

$$
\boxed{
TDOC
\supset
Coordination
\left(
Layer~3
\right)
}
\tag{100}
$$

*Definition of variables and components: *In relation to 100, $TDOC$ provides the coordination necessary to execute Layer 3 components, but does not conceptually replace the layer itself.

---

# 39. Relationship with Co-Simulation, FMI and HLA

The base article differs between co-simulator and Layer 3; FMI/HLA can be the infrastructure for implementing distributed models/simulations, but TDDT goes beyond co-simulation to shared state, operational coupling, and decision coordination.

$$
\boxed{
FMI/HLA
\subseteq
Execution/Interoperability~Mechanism
}
\tag{101}
$$

*Definition of variables and components:* In 101 relation, $FMI/HLA$ are model/co-simulation or distributed simulation exchange mechanisms, and the right side shows their infrastructure role.

But:

$$
\boxed{
TDOC
>
Pure~CoSimulation~Scheduling
}
\tag{102}
$$

**Definition of variables and components:** In the relationship (102), $TDOC$ In addition to scheduling, shared state, coupling, decision coordination, feedback routing and network management and also the orchestration It does.

---

# 40. Interface with Device Communication Sublayer

The base article considers communication/data acquisition/timestamping/unit conversion/data quality control/command transmission to be a sublayer interface between Layers 1 and 2.

$$
\boxed{
Layer~1
\rightarrow
Device~Interface
\rightarrow
Layer~2
}
\tag{103}
$$

* Definition of variables and components: * In the 103 relation, the $Device~Interface$ sublayer is the device relation between the physical system and the Twins.

TDOC uses the output metadata of this interface for alignment, but the interface should not be assumed to be identical with TDOC.

$$
\boxed{
Device~Interface
\neq
TDOC
}
\tag{104}
$$

* Definition of variables and components: * In relation to 104, $Device~Interface$ is responsible for acquisition/communication and $TDOC$ is responsible for transdomain orchestration.


# 41. Role of TDOC in Extended Seven Layer Architecture

TDOC must maintain orchestration along this path:

$$
\boxed{
Layer~1
\rightarrow
Layer~2
\rightarrow
Layer~3
\rightarrow
Layer~4
\rightarrow
Layer~5
\rightarrow
Layer~6
\rightarrow
Layer~7
}
\tag{105}
$$

*Definition of variables and components:** In the 105 relation, the seven members on the right are the seven main layers of the TDDT architecture, from physical system to feedback and adaptation.

TDOC acts as a coordination strip across the architecture:

$$
\boxed{
TDOC:
\quad
\mathcal O
\left(
L_2,L_3,L_4,L_5,L_7
\right)
}
\tag{106}
$$

*Definition of variables:* In relation to (106), $\mathcal O(\cdot)$ the orchestration operator and $L_2,L_3,L_4,L_5,L_7$ are the digital/decision/feedback layers between which TDOC coordinates.

## 41.1. General Contract of Ownership of Trigger and Call Between Layers

### 41.1.1. Disambiguation between flow direction and call ownership

The architectural arrows in the 105 relationship primarily indicate the direction of the evidence/data flow, the computational dependency, and the causal order of the processing*, and should not be interpreted alone to mean a direct application call of a Layer by the adjacent Layer. To avoid ambiguity, four independent relationships are defined:

$$
\boxed{
L_i
\xrightarrow{\;Data/Causal\;}
L_j
\quad\neq\quad
L_i
\xrightarrow{\;Direct~Call\;}
L_j
}
\tag{106-A}
$$

**Definition of variables and components:** In relation to (106-A), $L_i$ and $L_j$ are two layers of architecture; $Data/Causal$ shows evidence or computational dependency, and $Direct~Call$ expresses ownership of direct implementation-level call.

The four official concepts are:

$$
\boxed{
\mathfrak R_{TDOC}
=
\left\{
Flow,
Invoke,
Route,
Feedback
\right\}
}
\tag{106-B}
$$

**Definition of variables and components:** $Flow$ Data stream/knowledge, $Invoke$ Ownership starting execution of a component, $Route$ transferring the output version of a component to the next component input, and $Feedback$ is the evidence and adaptation path back.

The principle of architecture is that **mainstream is bottom-up, but owns the orchestration and trigger in the TDOC/Scheduler digital layers**:

$$
\boxed{
Flow_{online}:
L_1\rightarrow L_2\rightarrow L_3\rightarrow L_4\rightarrow L_5\rightarrow L_6,
\qquad
Owner_{trigger}=TDOC/\mathcal H_{TDOC}
}
\tag{106-C}
$$

**Definition of variables and components:** $Flow_{online}$ is the main online processing path, $Owner_{trigger}$ is the logical owner of the start of the next step execution, and $\mathcal H_{TDOC}$ multilayer TDOC scheduler.

### 41.1.2. The principle of mutual non-ownership of Layers

A Layer must not be the owner of the adjacent layer's lifecycle or internal implementation for normal execution of the architecture.

$$
\boxed{
L_i
\not\owns
Invoke(L_{i+1}),
\qquad
L_{i+1}
\not\owns
Internals(L_i)
}
\tag{106-D}
$$

*Define variables and components:* $Invoke(L_{i+1})$ is the beginning of the execution of the next layer and $Internals(L_i)$ state, solver, models, and internal lifecycle of the previous layer.

This principle has two results:

1. The lower layer should not architecturally import/instantiate the higher layer and control its lifecycle;
2. The higher layer should also not go back inside the lower layer to build its input and re-run its calculations outside of the formal contract.

As a result, the correct software-level relationship is:

$$
\boxed{
TDOC
\xrightarrow{Invoke}
L_i
\xrightarrow{\mathcal O_i}
TDOC
\xrightarrow{VersionedRoute}
\mathcal I_{i+1}
\xrightarrow{Invoke}
L_{i+1}
}
\tag{106-E}
$$

**Definition of variables and components:** $\mathcal O_i$ is the contractual output of Layer $i$, $\mathcal I_{i+1}$ is the contractual input of the next layer and $VersionedRoute$ controlled routing with maintaining provenance and version consistency.

### 41.1.3. Excluding Layer 1 and Device Interface boundary

Layer 1 is the physical system and is not "called" by TDOC in a software sense. The actual observation, event or disturbance of the Device Interface enters the cycle and TDOC coordinates the implementation of Layer 2 after qualification and synchronization:

$$
\boxed{
Physical/Event
\rightarrow
Device~Interface
\rightarrow
TDOC
\xrightarrow{Invoke}
Layer~2
}
\tag{106-F}
$$

*Definition of variables and components:* $Physical/Event$ is the actual data or event, $Device~Interface$ is the acquisition/communication boundary, and $Layer~2$ is the set of domain twins.

TDOC does not own the physical universe; TDOC owns the digital orchestration after valid evidence enters the runtime.

### 41.1.4. Ready/Trigger Gate General

The output of Layer $i$ is allowed to trigger the next step only if the valid version, in the allowed time boundary, is generated from the healthy component:

$$
\boxed{
Ready_i(k)
=
Valid(\mathcal O_{i,k})
\land
VersionOK(v_{i,k})
\land
BoundaryOK_i(k)
\land
Health_i(k)
}
\tag{106-G}
$$

And:

$$
\boxed{
Trigger_{i+1}(k)
=
\mathbf 1
\left[
Ready_i(k)=1
\land
PolicyRoute_{i\rightarrow i+1}(k)=1
\right]
}
\tag{106-H}
$$

**Definition of variables and components:** $Ready_i(k)$ Output readiness Layer $i$ in transaction number $k$, $Valid$ gate Contract authenticity, $VersionOK$ Version matching, $BoundaryOK_i$ Authenticity boundary synchronization, $Health_i$ Health component, $PolicyRoute$ Routing permission and $Trigger_{i+1}$ Next Layer initiation occurrence.

Owns $Ready_i$ evaluation and issue $Trigger_{i+1}$, TDOC and scheduler; Layer $i$ itself publishes only the output and contractual status.

### 41.1.5. Trigger Official Layer 4

Layer 4 should not call Layer 3 or Layer 2 Twins independently to provide its input. Its trigger is issued only after the Layer 3.3 atomic snapshot is ready:

$$
\boxed{
Trigger_4(k)
=
\mathbf 1
\left[
SnapshotReady_{3.3}(k)
\land
Atomic(S_k^{net})
\land
VersionConsistent(S_k^{net})
\land
Health_{TDOC}(k)=1
\right]
}
\tag{106-I}
$$

Then:

$$
\boxed{
TDOC
\xrightarrow[
S_k^{net},\,v_k
]{Invoke}
Layer~4
\xrightarrow{\mathcal Y_{4,k}}
TDOC
}
\tag{106-J}
$$

**Definition of variables and components:** $SnapshotReady_{3.3}$ announces the readiness of the output Layer 3.3, $Atomic(S_k^{net})$ is the atomicity of the snapshot, $VersionConsistent$ is the version of the snapshot component, $Health_{TDOC}$ health orchestration core, and $\mathcal Y_{4,k}$ outputs prediction/what-if/optimization Layer 4.

Layer 4 in current invocation must consume the same fixed snapshot and is not entitled to mix newer states with current snapshot by pulling directly from Layer 2/3.

### 41.1.6. Trigger Layer 5, Layer 6 and feedback path

After the valid Layer 4 output is ready, TDOC routes it to Layer 5; Layer 5 selects the decision and TDOC/Execution Gateway brings it to Layer 6:

$$
\boxed{
Ready_4
\Rightarrow
TDOC\xrightarrow{Invoke}L_5
\xrightarrow{\mathcal D^{exec}}
TDOC/Execution~Gateway
\rightarrow
L_6
}
\tag{106-K}
$$

**Definition of variables and components:** $Ready_4$ Valid output readiness Layer 4, $\mathcal D^{exec}$ executable decision Layer 5 and $Execution~Gateway$ are the controlled boundary of decision transfer to the execution environment.

The reverse path is not the reverse call chain of layers; it is independent feedback/adaptation:

$$
\boxed{
L_6
\xrightarrow{ExecutionEvidence}
L_7
\xrightarrow{AdaptationEvidence}
TDOC
\xrightarrow{Route}
\left\{
L_2,L_{3.1},L_{3.2},L_{3.3},TDOC
\right\}
}
\tag{106-L}
$$

**Definition of variables and components:** $ExecutionEvidence$ are actual evidence of execution, $AdaptationEvidence$ output attribution/adaptation Layer 7 and the right set of allowed correction destinations.

Feedback does not mean “higher layer calls lower layer for normal execution”; feedback is an independent, evidence-gated, versioned transaction.

### 41.1.7. Independence from technology run

This contract does not depend on implementation technology. All of the following modes are permitted, provided that the logical ownership of trigger and provenance is maintained:

$$
\boxed{
Implementation
\in
\left\{
InProcess,
RPC,
MessageBus,
PubSub,
Actor,
DistributedService
\right\}
}
\tag{106-M}
$$

**Define variables and components:** The set to the right is the allowable software/runtime execution patterns, and none alone alters the semantics of the architecture.

If multiple Layers are placed in a process for demo, test harness, or simple deployment, direct call function is mechanically allowed, but **the logical ownership of the invocation should continue to be attributed to TDOC Runtime/Scheduler and recorded in the provenance**; therefore software co-location should not be converted into Layer architecture ownership.

### 41.1.8. Behavior in failure or lack of readiness

If $Ready_i=0$, downstream Layer should not re-enforce the upstream out of contract. TDOC should apply one of the authorized hold/skip/degrade/fallback policies:

$$
\boxed{
Ready_i=0
\Rightarrow
Trigger_{i+1}=0
\land
Action_{TDOC}
\in
\left\{
Hold,
Skip,
Degrade,
Fallback,
Alarm
\right\}
}
\tag{106-N}
$$

**Define variables and components:** $Action_{TDOC}$ is the container policy chosen by orchestration core if upstream is not ready.

### 41.1.9. Forced provenance for invocation

Each invocation should be independently traceable:

$$
\boxed{
\pi_k^{invoke}
=
\left\{
invocation\_id,
trigger\_owner,
source,
destination,
input\_version,
boundary,
reason,
status,
time
\right\}
}
\tag{106-O}
$$

*Definition of variables and components:** $\pi_k^{invoke}$ provenance Calling $k$ number and fields within the set are identifier, owner trigger, origin, destination, entry version, temporal boundary, cause, state, and event time respectively.

The rule of acceptance:

$$
\boxed{
ConformantInvocation
=
1
\Rightarrow
\left
\{
Owner_{trigger}=TDOC/\mathcal H_{TDOC},
\;AtomicVersion=1,
\;DirectLayerOwnership=0,
\;Traceable=1
\right\}
}
\tag{106-P}
$$

**Definition of variables and components:** $ConformantInvocation$ Call compliance indicator, $AtomicVersion$ Atomic version accuracy, $DirectLayerOwnership$ Direct ownership Layer-to-Layer and $Traceable$ Invocation traceability.

**Scientific Boundaries of this Supplement:** Relationships (106-A) to (106-P) are formal/implementation-level completions for disambiguation of the Invocation Ownership in the Dynamic N-Twin approach; these relationships should be understood as the proposed TDOC supplement, and it is not claimed that all of these relationships are explicitly stated in the Base Article.


---

# 42. TDOC contract with Layer 3.1

Input:

$$
\boxed{
\mathcal I_{3.1}
=
\left\{
\mathcal P_{1:N},
Schema_{1:N},
Clock_{1:N}
\right\}
}
\tag{107}
$$

**Definition of variables:** In relation to (107), $\mathcal I_{3.1}$ are input Sublayer 3.1, $\mathcal P_{1:N}$ packets Twin, $Schema_{1:N}$ schemas semantic/unit/frame, and $Clock_{1:N}$ clock metadata.

Output:

$$
\boxed{
\mathcal O_{3.1}
=
\left\{
STD,
\mathcal Z,
\Sigma_{STD},
AlignmentStatus
\right\}
}
\tag{108}
$$

**Definition of variables:** In relation to (108), $\mathcal O_{3.1}$ is the output of Sublayer 3.1, $STD$ shared state, $\mathcal Z$ shared space, $\Sigma_{STD}$ uncertainty shared and $AlignmentStatus$ alignment status.

---

# 43. TDOC contract with Layer 3.2

Input:

$$
\boxed{
\mathcal I_{3.2}
=
\left\{
STD,
\mathcal Z,
W,
Policy_G,
Policy_K
\right\}
}
\tag{109}
$$

**Definition of variables:** In relation to (109), $\mathcal I_{3.2}$ are input network coupling, $STD$ shared state, $\mathcal Z$ shared space, $W$ weights, $Policy_G$ policy topology, and $Policy_K$ policy coupling.

Output:

$$
\boxed{
\mathcal O_{3.2}
=
\left\{
G,
K,
C^*,
J_C,
\Omega,
X_E,
LCI
\right\}
}
\tag{110}
$$

**Definition of variables:** In relation to (110), $\mathcal O_{3.2}$ output sublayer 3.2, $G$ topology, $K$ coupling matrix, $C^*$ compatibility center, $J_C$ inconsistency, $\Omega$ compatibility/sustainability area, $X_E$ emergent state and $LCI$ cycle indicator.

---

# 44. TDOC contract with Layer 3.3

Input:

$$
\boxed{
\mathcal I_{3.3}
=
\left\{
STD,
G,
W,
K,
C^*,
J_C,
\Omega,
TEP,
CRP,
SARG
\right\}
}
\tag{111}
$$

**Definition of variables:** In relation to (111), $\mathcal I_{3.3}$ are input time coordination, $TEP$ epistemic profile, $CRP$ context reference, $SARG$ reference guidance, and other components of the network state.

Output:

$$
\boxed{
\mathcal O_{3.3}
=
\left\{
S_k^{net},
E_m^{agg},
E_q^{slow},
\Gamma,
g^{meso},
g^{slow}
\right\}
}
\tag{112}
$$

**Definition of variables:** In relation to (112), $\mathcal O_{3.3}$ output scheduler, $S_k^{net}$ snapshot fast, $E_m^{agg}$ aggregate meso, $E_q^{slow}$ aggregate slow, $\Gamma$ guidance enabled, $g^{meso}$ guidance meso and $g^{slow}$ guidance slow.

---

# 45. TDOC contract with Layer 4

$$
\boxed{
\mathcal I_4^{TDOC}
=
\left\{
STD,
C^*,
J_C,
W,
K,
G,
\mu_\Omega,
\Sigma^{TD},
\Gamma,
\mathcal B,
\chi,
v
\right\}
}
\tag{113}
$$

**Definition of variables:** In relation to (113), $\mathcal I_4^{TDOC}$ snapshot sent to Layer 4, $\mu_\Omega$ consistency/admissibility margin, $\Sigma^{TD}$ uncertainty trans-domain, $\mathcal B$ constraints, $\chi$ context and $v$ versions.

TDOC ensures that Layer 4 receives all components from the same snapshot. Under the General Contract of Section 41.1, the issuance of `Trigger_4` and the invocation ownership are also owned by TDOC/Scheduler, and Layer 4 should not directly call 2 or 3 layers to recreate this snapshot.

---

# 46. TDOC contract with Layer 5

$$
\boxed{
\mathcal I_5^{TDOC}
=
\left\{
\mathcal Y_4,
\Gamma,
\Theta_5^{policy},
v
\right\}
}
\tag{114}
$$

**Definition of variables:** In relation to (114), $\mathcal I_5^{TDOC}$ is the input packet of Layer 5, $\mathcal Y_4$ is the output of prediction/optimization, $\Gamma$ guidance, $\Theta_5^{policy}$ policy decision and $v$ version.

TDOC only guarantees version routing and consistency; the final choice of action belongs to Layer 5.

---

# 47. TDOC contract with Layer 7

$$
\boxed{
\mathcal I_7^{TDOC}
=
\left\{
ExecutionEvidence,
PredictionEvidence,
NetworkSnapshot,
DecisionTrace,
v
\right\}
}
\tag{115}
$$

**Definition of variables and components:** In relation to (115), $\mathcal I_7^{TDOC}$ is the evidence layer package 7, $ExecutionEvidence$ actual execution data, $PredictionEvidence$ corresponding prediction, $NetworkSnapshot$ network state, $DecisionTrace$ trace decision and $v$ shared version.

Output Layer 7 to TDOC:

$$
\boxed{
\mathcal O_7^{TDOC}
=
\left\{
\Delta X,
\Delta\Theta,
\Delta W,
\Delta K,
G^{cand},
\Delta\Omega,
\Delta\Gamma,
v^{cand}
\right\}
}
\tag{116}
$$

* Definition of variables:** In relation to (116), $\mathcal O_7^{TDOC}$ candidate adaptation, $\Delta X$ state correction, $\Delta\Theta$ model/policy correction, $\Delta W$ weight update, $\Delta K$ coupling update, $G^{cand}$ candidate topology, $\Delta\Omega$ region update, $\Delta\Gamma$ guidance environment update and $v^{cand}$ candidate version.

---

# 48. Orchestration Invariants

Invariant First: Every Twin must be traceable.

$$
\boxed{
\forall DT_i\in\mathcal D:
\quad
id_i
\land
version_i
\land
provenance_i
\neq
\varnothing
}
\tag{117}
$$

**Definition of variables:** In relation to (117), $DT_i$ Twin, $id_i$ identifier, $version_i$ version, $provenance_i$ provenance and $\varnothing$ empty.

Second Invariant: Unknown coupling is not allowed.

$$
\boxed{
e_{ij}=1
\Rightarrow
type_{ij}
\land
K_{ij}
\land
Trace_{ij}
\text{ They are defined}
}
\tag{118}
$$

**Definition of variables:** In relation to (118), $e_{ij}$ edge state, $type_{ij}$ coupling type, $K_{ij}$ coupling intensity and $Trace_{ij}$ trace record.

Third Invariant: The final decision is not bypassed.

$$
\boxed{
TDOC
\not\rightarrow
Layer~6
\quad
\text{As independent executive decision}
}
\tag{119}
$$

**Define variables and components:** In the 119 relationship, $TDOC$ is the orchestration core and $Layer~6$ is the execution environment and prohibits the bypass relationship of the decision layer.

Fourth Invariant: Structural adaptation does not commit without validation.

$$
\boxed{
\Delta G
\lor
\Delta K^{base}
\lor
\Delta W^{base}
\lor
\Delta\Omega
\Rightarrow
Gate^{val}=1
}
\tag{120}
$$

**Definition of variables:** In relation to (120), $\Delta G$ change topology, $\Delta K^{base}$ change coupling baseline, $\Delta W^{base}$ change weight baseline, $\Delta\Omega$ change region and $Gate^{val}$ validation gate.

---

# 49. Consistency between Versions

For a transaction:

$$
\boxed{
v_{STD}
=
v_G
=
v_W
=
v_K
=
v_{\Gamma}
=
v_{policy}
}
\tag{121}
$$

In 121, $v_{STD},v_G,v_W,v_K,v_\Gamma,v_{policy}$ are shared state policy, topology, weights, coupling, guidance, and decision policy.

If a mismatch occurs:

$$
\boxed{
VersionMismatch
=
1
\Rightarrow
Transaction
=
ABORT/RETRY
}
\tag{122}
$$

*Definition of variables and components:** In relation to (122), $VersionMismatch$ is the mismatch index and $Transaction$ transaction orchestration that must be aborted or retryed.

---

# 50. Deadline and Latency in Orchestration

Latency of each stage:

$$
\boxed{
L_k^{TDOC}
=
t_k^{out}
-
t_k^{in}
}
\tag{123}
$$

* Definition of variables: * In relation to (123), $L_k^{TDOC}$ latency orchestration event, $t_k^{in}$ is arrival time and $t_k^{out}$ is departure time.

deadline gate:

$$
\boxed{
L_k^{TDOC}
\le
L_{max}^{mode}
}
\tag{124}
$$

*Definition of variables:* In relation to 124, $L_k^{TDOC}$ is the current latency and $L_{max}^{mode}$ is the highest latency allowed for the current temporal mode.

If the deadline is broken, the TDOC should enable the degradation/fallback policy and should not mark the old timestamp as fresh state.

---

# 51. Orchestration of Uncertainty

Uncertainty of the network:

$$
\boxed{
U_{TD}(t)
=
\mathcal U
\left(
U_{1:N}(t),
\Sigma_{STD}(t),
U_{cpl}(t),
U_{sync}(t)
\right)
}
\tag{125}
$$

*Definition of variables:** In relation (125), $U_{TD}(t)$ uncertainty total transdomain, $\mathcal U$ uncertainty integration operator, $U_{1:N}$ uncertainty twins, $\Sigma_{STD}$ uncertainty shared state, $U_{cpl}$ uncertainty coupling, and $U_{sync}$ uncertainty synchronization.

**Description:** The basic article considers Uncertainty to be STD and decision correction; the exact form is aggregation application-dependent.

---

# 52. Quality Gate for Orchestration

$$
\boxed{
A_{i,k}^{use}
=
\mathbf 1
\left[
Q_{i,k}\ge Q_i^{min}
\land
V_{i,k}\ge V_i^{min}
\land
F_{i,k}\ge F_i^{min}
\right]
}
\tag{126}
$$

**Definition of variables:** In relation to (126), $A_{i,k}^{use}$ is the index of using Twin, $Q_{i,k}$ quality, $Q_i^{min}$ minimum quality, $V_{i,k}$ validity, $V_i^{min}$ minimum validity, $F_{i,k}$ freshness and $F_i^{min}$ minimum freshness.

Invalid Twin can be hard-gated:

$$
\boxed{
A_{i,k}^{use}=0
\Rightarrow
w_{i,k}=0
}
\tag{127}
$$

**Definition of variables:** In relation to (127), $A_{i,k}^{use}$ is the index of use and $w_{i,k}$ is the epistemic weight of Twin.

---

# 53. Orchestration of Decision Constraints

TDOC should route active constraints from Layer 3/slow guidance to Layer 4/5:

$$
\boxed{
\mathcal B_k^{active}
=
Merge
\left(
\mathcal B^{physical},
\mathcal B^{mission},
\mathcal B^{network},
\mathcal B^{slow}
\right)
}
\tag{128}
$$

**Definition of variables:** In relation to (128), $\mathcal B_k^{active}$ active constraints, $Merge$ combination operator, $\mathcal B^{physical}$ physical constraints, $\mathcal B^{mission}$ mission constraints, $\mathcal B^{network}$ compatibility/sustainability constraints and $\mathcal B^{slow}$ slow loop envelope.

---

# 54. Separation of Epistemic Weight and Decision Weight

$$
\boxed{
W^{epi}(t)
\neq
W^{dec}(t)
}
\tag{129}
$$

*Definition of variables:* In the relationship (129), $W^{epi}(t)$ are the cognitive trust weights of Twins and $W^{dec}(t)$ are the decision objective weights.

TDOC should keep the schema and routing of the two separate so that the network weight manager is not confused with multi-criteria decision weights.

---

# 55. Example Three Current Twin

For the current instantiation:

$$
\boxed{
\mathcal D
=
\left\{
DT_M,
DT_W,
DT_C
\right\}
}
\tag{130}
$$

*Definition of variables:* In relation to (130), $\mathcal D$ are set Twins, $DT_M$ MESA-NAV, $DT_W$ WingMPET and $DT_C$ Climate Twin.

Common relationship:

$$
\boxed{
V_g
=
V_a
+
W_{\parallel}
}
\tag{131}
$$

**Definition of variables:** In relation to (131), $V_g$ ground speed MESA-NAV, $V_a$ air speed WingMPET and $W_{\parallel}$ the wind component is the direction of Climate Twin.

The TDOC in this example should:
- Register three Twins in the Registry;
- align unit/frame/time;
- Enables MESA↔Wing and Climate →Wing/MESA edges according to policy;
- Build $W(t)$ weights from $U,Q,V,R$;
- to set $K(t)$;
- monitor the relation (131) in CoC;
- Run the fast/meso/slow scheduler;
- Send the snapshot to Layer 4;
- decision trace to Layer 5 route;
- Return execution error to Layer 7.

---

# 56. Example Packet Orchestration

$$
\boxed{
P_k^{TDOC}
=
\left\{
v_k,
t_k,
STD_k,
G_k,
W_k,
K_k,
C_k^*,
J_{C,k},
\mu_{\Omega,k},
X_{E,k},
\Gamma_k,
Health_k
\right\}
}
\tag{132}
$$

**Definition of variables:** In the relationship (132), $P_k^{TDOC}$ packet orchestration, $v_k$ Version version, $t_k$ Time, $STD_k$ shared state, $G_k$ topology, $W_k$ weights, $K_k$ coupling, $C_k^*$ CoC, $J_{C,k}$ inconsistency, $\mu_{\Omega,k}$ margin, $X_{E,k}$ emergent state, $\Gamma_k$ guidance and $Health_k$ health status are.

---

# 57. Acceptance Criteria for TDOC

Conceptual acceptance criteria include completeness, traceability, temporal definition, multi-domain decision participation, feedback routing, and uncertainty recording.

For the TDOC:

$$
\boxed{
A_{TDOC}
=
A_{complete}
A_{trace}
A_{time}
A_{decision}
A_{feedback}
A_{uncertainty}
}
\tag{133}
$$

In 133, $A_{TDOC}$ is the conceptual acceptance index and the six factors on the right are completeness, traceability, temporal coordination, decision coordination, feedback routing, and uncertainty recording.

For the Dynamic N-Twin approach, added criteria:

$$
\boxed{
A_{TDOC}^{DNCC}
=
A_{TDOC}
A_G
A_W
A_K
A_C
A_\Omega
A_{version}
A_{safecommit}
}
\tag{134}
$$

**Definition of variables:** In relation to (134), $A_{TDOC}^{DNCC}$ new version compliance criterion, $A_G$ topology management, $A_W$ weights, $A_K$ couplings, $A_C$ consistency, $A_\Omega$ stability/admissibility, $A_{version}$ versioning and $A_{safecommit}$ commit are secure.

Supplemental criterion of invocation compliance according to Section 41.1:

$$
\boxed{
A_{invoke}
=
A_{owner}
A_{boundary}
A_{atomic}
A_{trace}
A_{no-direct-ownership}
}
\tag{134-A}
$$

**Definition of variables and components:** $A_{invoke}$ conformance criterion call orchestration, $A_{owner}$ correctness of owner trigger, $A_{boundary}$ correctness of boundary synchronization, $A_{atomic}$ atomization version, $A_{trace}$ traceability and $A_{no-direct-ownership}$ not ownship are direct Layer-to-Layer.

---

# 58. TDOC and Architectural Maturity Level

The basic article emphasizes that the mere existence of a designation called TDOC is not sufficient for maturity.

$$
\boxed{
Label(TDOC)
\not\Rightarrow
TDDT~Compliance
}
\tag{135}
$$

**Definition of variables and components:** In relation to (135), $Label(TDOC)$ merely uses the name TDOC and $TDDT~Compliance$ is true conformity to the TDDT architecture conditions.

Actual performance should show traceable coupling, aligned state, multi-domain decision, and feedback.

---

# 59. Safety Principle

$$
\boxed{
TDOC~Adaptation
\Rightarrow
Bounded
+
Validated
+
Traceable
+
Reversible
}
\tag{136}
$$

*Definition of variables and components: *In 136 relation, $TDOC~Adaptation$ change orchestration policy and the four statements on the right state limit, validation, traceability, and rollback capability.

---

# 60. Security / Authorization Boundary

Any structural change should be allowed:

$$
\boxed{
Commit^{struct}
=
1
\Rightarrow
Authorization^{struct}
=
1
}
\tag{137}
$$

**Definition of variables:** In relation to (137), $Commit^{struct}$ is the structural commit index and $Authorization^{struct}$ is the permission to change topology/coupling/weight policy.

**Description:** The basic article discusses security, data ownership, accountability, and runtime safety in the deployment requirements; this gate is a formalization implementation-level.

---

# 61. Rollback Coordination

Healthy version:

$$
\boxed{
v^{safe}
=
\max
\left\{
v
\mid
Health(v)=1
\right\}
}
\tag{138}
$$

**Definition of variables:** In relation to (138), $v^{safe}$ is the newest healthy version, $v$ is the candidate version, and $Health(v)$ is the health index of the version.

rollback:

$$
\boxed{
Rollback=1
\Rightarrow
v^{active}
\leftarrow
v^{safe}
}
\tag{139}
$$

**Definition of variables:** In relation to (139), $Rollback$ trigger is return, $v^{active}$ is active and $v^{safe}$ is healthy.

---

# 62. Anti-Chattering Manager

Rate of change topology:

$$
\boxed{
C_q^{topo}
=
\frac{
|E_q\triangle E_{q-1}|
}{
\max(1,|E_{q-1}|)
}
}
\tag{140}
$$

*Definition of variables:* In relation to (140), $C_q^{topo}$ is the chattering topology rate, $E_q$ and $E_{q-1}$ edge sets current and previous and $\triangle$ symmetrical difference.

If it is too much:

$$
\boxed{
C_q^{topo}
>
C_{max}
\Rightarrow
Commit_G
=
0
}
\tag{141}
$$

**Definition of variables:** In relation to (141), $C_q^{topo}$ chattering rate, $C_{max}$ is the limit and $Commit_G$ is the commit topology license.

---

# 63. TDOC Failure Containment

If a Twin fails:

$$
\boxed{
Health_i
=
0
\Rightarrow
\left\{
w_i=0,
e_{ij}=0,
e_{ji}=0
\right\}
\quad
\text{for edgethe Non-Necessary}
}
\tag{142}
$$

**Definition of variables:** In relation to (142), $Health_i$ health Twin, $w_i$ its weight, $e_{ij}$ output edges and $e_{ji}$ input edges.

**Description:** This behavior is a proposed fail-isolation policy and must be adapted to application constraints and mandatory edges.

---

# 64. TDOC Event Types

$$
\boxed{
\mathcal E_{TDOC}^{type}
=
\left\{
Register,
Data,
Align,
Couple,
Schedule,
PredictRoute,
DecisionRoute,
FeedbackRoute,
AdaptCandidate,
Commit,
Rollback,
Alarm
\right\}
}
\tag{143}
$$

**Define variables and components:** In relation to (143), $\mathcal E_{TDOC}^{type}$ is the set of event types orchestration and its members are the core operations.

To clarify trigger ownership, the following invocation events are also defined as complementary subcategories:

$$
\boxed{
\mathcal E_{invoke}^{type}
=
\left\{
Ready,
Invoke,
Route,
Hold,
Skip,
Fallback
\right\}
}
\tag{143-A}
$$

**Define variables and components:** $\mathcal E_{invoke}^{type}$ specifies the call lifecycle events and all these events must be exported or recorded by TDOC Runtime/Scheduler.

---

# 65. Full TDOC Algorithm

$$
\boxed{
\begin{aligned}
&\text{Receive Twin Packets}
\\
&\downarrow
\\
&\text{Registry / Schema / Version Check}
\\
&\downarrow
\\
&\text{Unit + Frame + Semantic + Time Alignment}
\\
&\downarrow
\\
&STD(t)
\\
&\downarrow
\\
&\text{Compute }W(t)
\\
&\downarrow
\\
&\text{Resolve }G(t),K(t)
\\
&\downarrow
\\
&\text{Compute }C^*(t),J_C(t),\Omega(t),X_E(t),LCI(t)
\\
&\downarrow
\\
&\text{Fast/Meso/Slow Scheduling}
\\
&\downarrow
\\
&\text{Atomic Snapshot to Layer 4}
\\
&\downarrow
\\
&\text{Route Verified Candidates to Layer 5}
\\
&\downarrow
\\
&\text{Observe Layer 6 Execution Evidence}
\\
&\downarrow
\\
&\text{Route Error to Layer 7}
\\
&\downarrow
\\
&\text{Validate Candidate Adaptation}
\\
&\downarrow
\\
&Commit_{safe}/Rollback
\\
&\downarrow
\\
&\text{Next Versioned Cycle}
\end{aligned}
}
\tag{144}
$$

**Define variables and components:** In relation (144), $W(t)$ weights, $G(t)$ topology, $K(t)$ coupling, $C^*(t)$ compatibility center, $J_C(t)$ incompatibility, $\Omega(t)$ compatibility/sustainability zone, $X_E(t)$ emergent state, $LCI(t)$ cycle metric and $Commit_{safe}$ commit are secure.

**Supplemental Execution Rule:** All major transitions (144) must be interpreted as `Ready → TDOC Trigger → Invoke → VersionedRoute` according to Section 41.1. Thus, statements such as "Atomic Snapshot to Layer 4" or "Route Verified Candidates to Layer 5" do not mean direct ownership of Layer 3 over Layer 4 or Layer 4 over Layer 5.

---

# 66. Compact formalism of TDOC

$$
\boxed{
\mathcal O_{TDOC}
=
\operatorname{VersionedRoute}
\circ
\operatorname{SafeCommit}
\circ
\operatorname{FeedbackCoordinate}
\circ
\operatorname{DecisionCoordinate}
\circ
\operatorname{Schedule}
\circ
\operatorname{Monitor}_{C,\Omega,E}
\circ
\operatorname{Manage}_{G,W,K}
\circ
\operatorname{AlignSTD}
\circ
\operatorname{Register}
\left(
\mathcal I_{TDOC}
\right)
}
\tag{145}
$$

**Definition of variables and operators:** In relation to (145), $\mathcal O_{TDOC}$ output orchestration, $\operatorname{VersionedRoute}$ versioned routing, $\operatorname{SafeCommit}$ secure commit, $\operatorname{FeedbackCoordinate}$ feedback coordination, $\operatorname{DecisionCoordinate}$ decision coordination, $\operatorname{Schedule}$ multilinear scheduler, $\operatorname{Monitor}_{C,\Omega,E}$ consistency/stability/emergence monitoring, $\operatorname{Manage}_{G,W,K}$ management topology/weights/couplings, $\operatorname{AlignSTD}$ alignment shared state, $\operatorname{Register}$ Twin Registry and $\mathcal I_{TDOC}$ core input.

---

# 67. Difference between TDOC and TDOC of Dynamic N-Twin network

| The subject | TDOC Basic Article | TDOC developed |
|---|---|---|
| The Place | Core orchestration, not Layer independent | No change |
| Data exchange | Coordinates | It is maintained |
| Shared state | Coordinates | STD alignment + versioned state |
| Coupling | Coordinates six types of coupling | Coupling Manager with $K(t)$ |
| Topology | Dynamic Manager is not explicit. | Dynamic Topology Manager with $G(t)$ |
| Twin trust | There is uncertainty/quality in architecture | Weight Manager with $W(t)$ |
| Consistency | shared state/coupling | CoC + $J_C$ Explicit |
| Stability | The Agenda requires a test. | Stability Monitor and $\Omega$ |
| Emergence | It does not have an independent object | Emergence Monitor with $X_E$ |
| Hidden loop | There is an LCI | the Network Cycle Monitor |
| Time | fast/meso/slow | scheduler of network state |
| Decision | coordination | network-aware decision routing |
| Feedback | error return / Route(e) | fine-grained routing + safe update |
| Offline error | error coupling to TDOC | Maintain + versioned UQ route |
| Versioning | Architecture and Deployment Requirements | explicit atomic snapshot manager |
| Safe commit | It is not defined as an independent manager. | explicit Commit-safe |
| Rollback | requirement trustworthy deployment | explicit rollback coordination |

---

# 68. Items transferred from `TDDT_Dynamic_NTwin_Layer7_details_FA_v1.md` file

All explicit TDOC-related items are preserved and organized in the base file in this document:

1. TDOC is not separate in the Layer Base article.
2. TDOC is the "architectural orchestration core".
3. Responsible for `data exchange`.
4. Responsible for `shared state`.
5. Responsible for `coupling`.
6. Responsible for `synchronization`.
7. Responsible for `decision coordination`.
8. Responsible for `error return`.
9. In the new approach, `Topology Manager` should be added.
10. In the new approach, `Weight Manager` should be added.
11. In the new approach, `Coupling Manager` should be added.
12. In the new approach, `Consistency Monitor` should be added.
13. In the new approach, `Stability Monitor` should be added.
14. The implementation structure includes `Twin Registry`.
15. The implementation structure includes `STD Alignment`.
16. The management of `Dynamic Topology G(t)`.
17. The management of `Twin Weight W(t)`.
18. The management of `Coupling Matrix K(t)`.
19. The management of `Center of Consistency C*(t)`.
20. Monitor the `Stability Ω(t)`.
21. Monitor the `Emergence X_E(t)`.
22. Run the `Fast/Meso/Slow Scheduler`.
23. Insert TDOC within/width of the 3 orchestration Layer without becoming the new Layer.
24. Need to develop TDOC because of the variable time state of the network itself.
25. TDOC communication with Layer 7 to update models.
26. TDOC communication with Layer 7 to update $W(t)$.
27. TDOC communication with Layer 7 to update $K(t)$.
28. TDOC communication with Layer 7 to update $G(t)$.
29. TDOC communication with Layer 7 to update $\Omega_{stable}$.
30. Example Reduction $K_{25}$.
31. Example Remove edge $e_{25}=0$.
32. Edge $e_{37}:0\rightarrow1$ activation example.
33. Maintaining the principle that the final decision continues to belong to Layer 5.
34. Maintain 3.1/3.2/3.3 structure and use TDOC for coordination.
35. Extending the temporal coordination from mere twin states to network state including $W,K,G,C^*,J_C,\Omega$.
36. Maintain fast/meso/slow routes and fail to convert 3.3 or TDOC to decision layer.
37. TDOC is included in the expanded Graphic Design Layer 3 as Trans-Domain Orchestration Core.

---

# 69. Items transferred from base article

The following directly rely on the role of the TDOC in the basic article:

1. Introducing TDOC in essay contributions.
2. coordination between domain twins, shared state, decisions, and feedback.
3. coordination data exchange, shared state, operational coupling, temporal synchronization, decision-making and error return.
4. The Role of TDOC in the Seven Layer Figure 3 Architecture.
5. Connecting the online loop from real system to domain twins, decision, execution and returned error.
6. The offline path is mainly between 2, 3 and 4.
7. Move error coupling from UQ surrogate/mirror error function to TDOC in Figure 11.
8. Route(eTD) between Layer 2 and Layer 3.
9. update models/states/weights/constraints/couplings in feedback architecture.
10. traceability coupling from source to destination and type.
11. Temporary policy as required by TDDT.
12. Uncertainty recording as acceptance dimension.
13. TDOC design alone is not enough for maturity.
14. Future Work requires reference architecture, API, provenance, coupling contracts and compliance testing.
15. Requires runtime safety, fallback, security, explanation and decision accountability.

---

# 70. Items added in this document as a new formal completion

To be clear about contribution, the following are **not an explicit formula of the base article** and are proposed to complete TDOC in the Dynamic N-Twin approach:

- formal Twin Registry schema;
- edge activation function;
- hysteresis and doll-time;
- edge budget and sparse graph manager;
- trust score and weight normalization;
- formal $K_{ij}(t)$ policy;
- CoC optimization;
- explicit $J_C$ and consistency margin;
- spectral stability monitor;
- emergence function;
- full network snapshot;
- fine-grained contracts with 3.1/3.2/3.3;
- safe commit manager;
- atomic version consistency;
- rollback coordinator;
- anti-chattering manager;
- TDOC own health state;
- latency/deadline gate;
- authorization gate;
- failure isolation;
- explicit compliance expression;
- formal trigger/invocation ownership contract with `Flow / Invoke / Route / Feedback` segregation and TDOC/Scheduler ownership.

These should be introduced in the new paper as *proposed formal development*, not as the relationships in the base paper.

---

# 71. Final result

In basic architecture, TDOC is a core that transforms seven-layer components from a set of independent models and loops into a coordinated operation path. In a multitwin dynamic network approach with a shared compatibility center, this core must go one step further and orchestrate not only "data flow and time" but also the state of the twins network itself.

Final conceptual definition:

$$
\boxed{
\textbf{TDOC}^{DNCC}
=
\text{Registry}
+
\text{STD Alignment}
+
\text{Dynamic }G(t)
+
\text{Epistemic }W(t)
+
\text{Coupling }K(t)
+
\text{CoC/Consistency}
+
\text{Stability/Emergence}
+
\text{Multi-Rate Scheduling}
+
\text{Decision Coordination}
+
\text{Feedback Routing}
+
\text{Versioned Safe Adaptation}
}
\tag{146}
$$

**Definition of variables and components:** In relation to (146), $TDOC^{DNCC}$ extended version of TDOC, $G(t)$ dynamic topology, $W(t)$ epistemic weights, $K(t)$ couplings, and other expressions express new and basic orchestration tasks.

Highly Compressed Form:

$$
\boxed{
TDOC:
\quad
\left(
\text{Operationally Coupled TDDT}
\right)
\rightarrow
\left(
\text{Coordinated Dynamically Stable N-Twin TDDT}
\right)
}
\tag{147}
$$

**Definition of variables and components:** In relation to 147, the left-hand side of the TDDT architecture with operational coupling and the right-hand side shows its extension to the N-Twin network consistent with the topology, trust, consistency, and stability of the variable time.

</div>
