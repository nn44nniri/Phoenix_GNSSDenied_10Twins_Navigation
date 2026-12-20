The formalism under a **New proposed synthesis for implementation Edge from Layer 4** is; I mean, fundamental relationships \(I_4,\Xi,C^*,J_C,\mu\), feasibility, objectives, Pareto, surrogate and verification From the documentary Layer 4 They are preserved, But realization Their software with alternative journal style methods/It is completed. in Layer 3 And also the packet The standard of each Twin Includes state, uncertainty, quality, validity and reliability and after the alignment to `STD` It transforms.   As well as \(W,G,K,\Phi,C^*\) Before entering the Layer 4 the Dynamic Network Layer 3 There are; So Layer 4 Them **Predictive** It does, Not build the network from scratch. 

# Formalism of the Lightweight Edge Layer 4 for Dynamic N-Twin TDDT

## 0. Overall definition

We define the Edge version of the fourth layer as follows:

$$
\boxed{
\mathcal L_{4,E}^{DNCC-qLPV}
=
\left\langle
\mathcal I_4,\,
\mathcal H_4,\,
\mathcal D_G,\,
\mathcal R_S,\,
\mathcal T_W,\,
\mathcal T_K,\,
\mathcal P_{qLPV},\,
\mathcal T_{tube},\,
\mathcal U_C,\,
\mathcal C_{WLS},\,
\mathcal F_C,\,
\mathcal M_O,\,
\mathcal R_{ROM},\,
\mathcal V_{FF},\,
\mathcal P_R,\,
\mathcal Y_4
\right\rangle .
}
\tag{E4-1}
$$

The chain of execution is:

$$
\boxed{
\begin{aligned}
\mathcal I_{4,k}
&\xrightarrow{\mathcal V_{snap}}
\text{Atomic Snapshot}\\
&\xrightarrow{\mathcal D_G+\mathcal R_S}
\text{Reduced What-if Modes}\\
&\xrightarrow{\mathcal T_W,\mathcal T_K}
\widehat W,\widehat K\\
&\xrightarrow{\mathcal P_{qLPV}}
\widehat X_{1:N}\\
&\xrightarrow{\mathcal T_{tube}}
\text{Robust Prediction}\\
&\xrightarrow{\mathcal U_C}
(\widehat\mu_X,\widehat\Sigma_X)\\
&\xrightarrow{\mathcal C_{WLS}}
(\widehat C^*,\widehat J_C,\widehat\mu)\\
&\xrightarrow{\mathcal F_C}
\text{Feasible/Chance-Safe}\\
&\xrightarrow{\mathcal M_O}
\mathcal P^*\\
&\xrightarrow{\mathcal R_{ROM}}
\mathcal C_{pre}\\
&\xrightarrow{\mathcal V_{FF}}
\mathcal C_{verified}\\
&\xrightarrow{\mathcal P_R}
\mathcal Y_{4,k}.
\end{aligned}
}
\tag{E4-2}
$$

**Objective:** Convert a Layer 3 compatible snapshot into a small set of feasible, robust, uncertain-aware, network-consistent and full-fidelity-verified futures with limited and predictable computational cost.

**Definition of the main components:**
\(\mathcal D_G\) is the DFA-based topology discrete mode manager.
\(\mathcal R_S\) is the scenario reduction operator.
\(\mathcal T_W\) predictor is Beta based trust style.
The \(\mathcal T_K\) estimator is FF-RLS-based coupling style.
\(\mathcal P_{qLPV}\) is the main qLPV predictor of the network.
\(\mathcal T_{tube}\) robust tube-MPC with terminal set is periodic.
The \(\mathcal U_C\) is the uncertainty based square-root cubature release.
\(\mathcal C_{WLS}\) is the Center of Consistency style evaluator.
The \(\mathcal F_C\) is the engine of feasibility and chance constraints.
The \(\mathcal M_O\) is the multi-objective/Pareto explicit engine.
\(\mathcal R_{ROM}\) is the POD-DEIM reduction order model.
\(\mathcal V_{FF}\) is full-fidelity validation.
\(\mathcal P_R\) is the register of provenance and candidates.

This combination is not a single published algorithm; rather, Layer 4 engineering specialization based on formal methods LPV-MPC, tube MPC, scanario MPC, CKF, WLS, explicit MO-MPC, model-order reduction, and proof. LPV-MPC specifically allows the conversion of many nonlinear dynamics to the LPV model and the use of QP/tube/set-constrained formulations.

---

# 1. atomic input convention Layer 3 → Layer 4

We define the Edge input as an extension of the Layer 4 convention:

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
\}.
}
\tag{E4-3}
$$

The \(\mathcal S_{dyn,k}\) component is added to maintain the dynamic stability status found in the Layer 3.3 interface and should not be removed when entering Edge.

All invocation scenarios of \(k\) must be conditioned

$$
\boxed{
v(s)=v_k,\qquad
t_0(s)=t_k,
\qquad
\forall s\in\mathfrak S_{4,k}
}
\tag{E4-4}
$$

They have to have it.

In Layer 3, \(STD\), \(W\), \(G\), \(K\) and CoC are generated in a given chain; the CoC also extracts the common state compatible with the evidence twins.

### Hash/Version Gate

For the snapshot:

$$
\boxed{
h_k
=
\mathscr H
\left(
v_k\Vert t_k\Vert
STD_k\Vert C_k^*\Vert J_{C,k}\Vert
W_k\Vert K_k\Vert G_k\Vert
\Sigma_k^{TD}\Vert
\Gamma_k\Vert\mathcal B_k
\right).
}
\tag{E4-5}
$$

And:

$$
\boxed{
V_{snap,k}
=
\mathbf1[
h_k=h_k^{rx}
\land
v_k=v_k^{rx}
\land
t_k\in Boundary_{L3.3}
].
}
\tag{E4-6}
$$

If \(V_{snap,k}=0\), the prediction execution stops.

**Step Objective:** Prevent a what-if from running on a combination of states belonging to different versions or synchronization boundaries.

**variables:**
\(STD_k\) is the transdomain common state established in the \(k\) invocation.
\(C_k^*\) is the real adaptation center at the moment of prediction.
\(J_{C,k}\) is the extent of the current network incompatibility.
\(W_k\) is a vector of the current Twins’ trust weights.
\(K_k\) is the set of current active couplings.
\(G_k\) is the current topology of the network.
\(\mu_k\) consistency/stability margin is the current contract.
\(\Sigma_k^{TD}\) uncertainty subscribes to the Layer 4 input.
\(\Gamma_k\) is the valid guidance generated in Layer 3.3.
\(\mathcal B_k\) Envelope is the current constraint.
\(\chi_k\) is the current context of the network and mission.
\(\mathcal S_{dyn,k}\) is the dynamic stability status declared in Layer 3.
\(v_k\) is the immutable number of the snapshot version.
\(t_k\) timestamp is the basis for snapshot.
\(\mathscr H\) is the collision-resistant hash function for snapshot content signature.
\(h_k\) is the calculated digest for snapshot.
The \(h_k^{rx}\) hash is included with the input packet.
\(V_{snap,k}\) is an indicator of the accuracy and atomicity of the input.

Hash-graph-based provenance and workflow signatures have a formal history, and new approaches have shown the possibility of generating signatures at a very low amortized cost.

---

# 2. Forecasting Horizon and Hard Budget Edge

$$
\boxed{
\tau_\ell=\ell\Delta t_4,
\qquad
\ell=0,\ldots,H
}
\tag{E4-7}
$$

And:

$$
\boxed{
\mathcal H_4=
\{\tau_0,\ldots,\tau_H\}.
}
\tag{E4-8}
$$

Layer 3 has a one-second fast tick in the existing configuration, but Layer 4 selects its prediction horizon independently.

For the edge device three hard budgets are defined:

$$
\boxed{
T_{L4}\le T_B,\qquad
M_{L4}\le M_B,\qquad
E_{L4}\le E_B.
}
\tag{E4-9}
$$

Also:

$$
\boxed{
\begin{aligned}
T_{L4}
={}&
T_{hash}
+T_{DFA}
+T_{red}
+T_{\beta}
+T_{RLS}\\
&+
N_R
\left(
T_{qLPV}
+T_{tube}
+T_{CKF}
+T_{CoC}
+T_{feas}
\right)\\
&+
T_{MO}
+T_{ROM}
+k_{FF}T_{FF}
+T_{reg}.
\end{aligned}
}
\tag{E4-10}
$$

**Step Objective:** Determine a pre-limited workload instead of algorithms with unlimited or convergence-dependent runtimes.

**variables:**
\(\Delta t_4\) is the prediction temporal resolution in Layer 4.
\(H\) is the number of prediction steps.
\(T_B\) is the maximum CPU time allowed for an invocation.
\(M_B\) is the maximum allowed memory of Layer 4.
\(E_B\) is the maximum computational energy allocated to invocation.
\(N_R\) is the number of scenarios left after reduction.
\(k_{FF}\) is the fixed and limited number of candidates allowed for full-fidelity verification.
\(T_x\) is the worst-case or profiled time of the \(x\) computational block.

Embedded MPC works have shown that by limiting dimension, precomputation and using small convex issues, MPC can be implemented on limited hardware.

---

# 3. DFA for discrete change topology

Network Topology should not be converted to a continuous LPV variable; discrete modes are managed with a DFA:

$$
\boxed{
\mathcal A_G
=
(\mathcal Q_G,\mathcal E_G,\delta_G,q_0,\mathcal Q_F).
}
\tag{E4-11}
$$

$$
\boxed{
q_{\ell+1}
=
\delta_G(q_\ell,e_\ell),
\qquad
G_\ell=g_G(q_\ell).
}
\tag{E4-12}
$$

Only accessible modes of the current state are checked:

$$
\boxed{
\mathcal G_\ell^{reach}
=
\{
g_G(\delta_G(q_\ell,e)):
e\in\mathcal E_G^{valid}(q_\ell)
\}.
}
\tag{E4-13}
$$

**Step Objective:** Model the removal/addition of Twin or Edge without inserting a large, generic MIQP into the Edge loop.

**variables:**
\(\mathcal A_G\) is topology limited automaton.
\(\mathcal Q_G\) is a limited set of network modes.
\(\mathcal E_G\) is a set of events such as degradation or loss-of-validity.
\(\delta_G\) is the deterministic function of transition mode.
\(q_0\) is the starting mode corresponding to \(G_k\).
\(\mathcal Q_F\) is allowed or final modes.
\(e_\ell\) is the hypothetical event in the \(\ell\) step.
\(g_G\) is the automaton state mapping to the actual topology of \(G\).
\(\mathcal G_\ell^{reach}\) is a small set of topologies available next.

Kobayashi and Imura have explored the use of DFA to reduce the complexity of representation in hybrid MPC and reduce the number of binary variables/retentions. In the present implementation, one step further: allowable graph is built offline and online only reachable modes are evaluated as bounded enumeration.

---

# 4. Reduced Scenario Generator

Raw Scenario:

$$
\boxed{
\mathcal S_s
=
\{
\mathbf a_s,
\mathbf d_s,
\boldsymbol\vartheta_s,
\mathcal B_s,
\mathbf o_s,
\mathbf q_s,
G_s,
p_s
\}.
}
\tag{E4-14}
$$

Compact vector of scenario:

$$
\boxed{
\zeta_s
=
\operatorname{vec}
(
\mathbf a_s,
\mathbf d_s,
\boldsymbol\vartheta_s,
\mathbf q_s,
G_s
).
}
\tag{E4-15}
$$

From the large set \(N_s\), the subset \(\mathcal R\) with \(N_R\ll N_s\) is selected:

$$
\boxed{
\mathcal R^*
=
\arg\min_{\substack{\mathcal R\subset\mathfrak S_4\\|\mathcal R|=N_R}}
\sum_{s=1}^{N_s}
p_s
\min_{r\in\mathcal R}
d_S(\zeta_s,\zeta_r).
}
\tag{E4-16}
$$

The probability mass of deleted scenarios is transmitted to a nearby representative:

$$
\boxed{
\widetilde p_r
=
p_r+
\sum_{s:\,A(s)=r}p_s.
}
\tag{E4-17}
$$

**Step Objective:** Maintain the statistical/physical view of what-if space with a much smaller number of propagation.

**variables:**
\(\mathbf a_s\) is the hypothetical action sequence or intervention of the scenario.
\(\mathbf d_s\) is the scenario disturbance.
\(\boldsymbol\vartheta_s\) is the model/scenario parameters.
The \(\mathcal B_s\) is a scenario-specific constraint.
\(\mathbf o_s\) is the setting of scenario objectives.
\(\mathbf q_s\) is the resource degradation/quality assumptions.
\(p_s\) is the probability mass of the initial scenario.
\(\zeta_s\) is a compact numerical representation of the scenario for calculating the distance.
The \(d_S\) metric is the scenario distance with physical scaling.
\(\mathcal R^*\) is a set of reduced scenarios.
\(A(s)\) mapping any deleted scenario to its retained representative.
\(\widetilde p_r\) is the modified probability of the retained scenario number \(r\).

Scenario reduction is formalized by maintaining a canonical probability criterion in the stochastic programming literature.

---

# 5. predict trust style with Discounted Beta

First, according to the Layer 4 logic, the evidence score is made of quality, validity, reliability, freshness and uncertainty:

$$
\boxed{
\eta_{i,s,\ell}
=
\frac{
\widehat Q_{i,s,\ell}
\widehat V_{i,s,\ell}
\widehat R_{i,s,\ell}
\widehat F_{i,s,\ell}
}{
\varepsilon_U+\widehat U_{i,s,\ell}
}.
}
\tag{E4-18}
$$

For use in Beta:

$$
\boxed{
e_{i,s,\ell}
=
\operatorname{clip}
\left(
\frac{\eta_{i,s,\ell}}{\eta_i^{ref}},
0,1
\right).
}
\tag{E4-19}
$$

Update for Forgetting:

$$
\boxed{
\alpha_{i,\ell+1}
=
\lambda_W\alpha_{i,\ell}
+
e_{i,\ell},
}
\tag{E4-20}
$$

$$
\boxed{
\beta_{i,\ell+1}
=
\lambda_W\beta_{i,\ell}
+
(1-e_{i,\ell}),
\qquad
0<\lambda_W\le1.
}
\tag{E4-21}
$$

Average of the posterior:

$$
\boxed{
\bar w_{i,\ell}
=
\frac{\alpha_{i,\ell}}
{\alpha_{i,\ell}+\beta_{i,\ell}}.
}
\tag{E4-22}
$$

and network normalization:

$$
\boxed{
\widehat w_{i,\ell}
=
\frac{\bar w_{i,\ell}}
{\sum_{j=1}^{N}\bar w_{j,\ell}}.
}
\tag{E4-23}
$$

**Step Objective:** Predict trust with just two accumulators per Twin, no neural network or heavy Bayesian model.

**variables:**
\(\widehat Q_i\) is the predicted Twin \(i\).
\(\widehat V_i\) is the predicted validity of Twin \(i\).
\(\widehat R_i\) is the predicted reliability of the Twin \(i\).
\(\widehat F_i\) is the predicted freshness of the Twin \(i\).
\(\widehat U_i\) is the uncertainty scaler normalized Twin \(i\).
\(\varepsilon_U\) is a small positive constant to avoid division by zero.
\(\eta_i\) raw evidence is trust.
\(\eta_i^{ref}\) is the reference value for converting evidence to \([0,1]\) interval.
\(e_i\) is the fractional evidence used in Beta update.
\(\alpha_i\) pseudo-count evidence is positive.
\(\beta_i\) pseudo-count evidence is negative.
\(\lambda_W\) is forgetting factor trust.
\(\bar w_i\) is the mean posterior beta before normalization between twins.
The \(\widehat w_i\) trust weight is the ultimate forecast.

Beta reputation is implemented on sensor motes to predict the future behavior of nodes, and BTRES uses Beta distribution for credibility in sensor networks; the use of fractional/discounted evidence here is the TDDT style adaptation.

---

# 6. Predicting coupling with Forgetting-Factor RLS

For each active edge and each parametric coupling:

$$
\boxed{
y_{ij,\ell}
=
\boldsymbol\phi_{ij,\ell}^{T}
\boldsymbol\theta_{ij,\ell}
+
\nu_{ij,\ell}.
}
\tag{E4-24}
$$

Gain:

$$
\boxed{
L_{ij,\ell}
=
\frac{
P_{ij,\ell}\boldsymbol\phi_{ij,\ell}
}{
\lambda_K+
\boldsymbol\phi_{ij,\ell}^{T}
P_{ij,\ell}
\boldsymbol\phi_{ij,\ell}
}.
}
\tag{E4-25}
$$

Update:

$$
\boxed{
\widehat{\boldsymbol\theta}_{ij,\ell+1}
=
\widehat{\boldsymbol\theta}_{ij,\ell}
+
L_{ij,\ell}
\left(
y_{ij,\ell}
-
\boldsymbol\phi_{ij,\ell}^{T}
\widehat{\boldsymbol\theta}_{ij,\ell}
\right).
}
\tag{E4-26}
$$

$$
\boxed{
P_{ij,\ell+1}
=
\frac{1}{\lambda_K}
\left[
P_{ij,\ell}
-
L_{ij,\ell}
\boldsymbol\phi_{ij,\ell}^{T}
P_{ij,\ell}
\right].
}
\tag{E4-27}
$$

Then:

$$
\boxed{
\widehat K_{ij,\ell}
=
\Pi_{K_{ij}^{bounds}}
\left[
\mathcal K_{ij}
(
\widehat{\boldsymbol\theta}_{ij,\ell}
)
\right].
}
\tag{E4-28}
$$

**Step Objective:** Track the smooth changes of couplings with \(O(p_K^2)\) memory and computation for each edge enabled.

**variables:**
\(y_{ij,\ell}\) response is visible coupling between \(i,j\) twins.
\(\boldsymbol\phi_{ij,\ell}\) regression vector is small coupling.
\(\boldsymbol\theta_{ij,\ell}\) is the unknown parameters of the local coupling model.
\(\nu_{ij,\ell}\) is the model/measurement error in regression.
\(P_{ij,\ell}\) is the inverse covariance/information matrix of RLS.
\(L_{ij,\ell}\) gain is an update to RLS.
\(\lambda_K\) forgetting factor coupling estimation.
\(\mathcal K_{ij}\) is the mapping of RLS parameters to the official \(K_{ij}\) representation.
\(\Pi_{K^{bounds}}\) projection is on the permissible bounds issued from Layer 3.

RLS with forgetting factor is a classic online way of tracking time-varying parameters, preventing the entire history from being kept.

---

# 7. Network-Augmented qLPV Predictor

The physical state/twin is:

$$
\boxed{
x_{s,\ell}
=
\operatorname{col}
(
X_{1,s,\ell},
\ldots,
X_{N,s,\ell}
).
}
\tag{E4-29}
$$

scheduling vector:

$$
\boxed{
\rho_{s,\ell}
=
\operatorname{col}
\left(
\chi_{s,\ell},
\widehat W_{s,\ell},
\operatorname{vec}\widehat K_{s,\ell},
\rho^{env}_{s,\ell},
\rho^{dyn}_{s,\ell}
\right).
}
\tag{E4-30}
$$

The qLPV model:

$$
\boxed{
x_{s,\ell+1}
=
A(\rho_{s,\ell},G_{s,\ell})x_{s,\ell}
+
B_a(\rho_{s,\ell},G_{s,\ell})a_{s,\ell}
+
B_d(\rho_{s,\ell},G_{s,\ell})d_{s,\ell}
+
b(\rho_{s,\ell},G_{s,\ell}).
}
\tag{E4-31}
$$

The polytopic presentation:

$$
\boxed{
A(\rho,G)
=
\sum_{r=1}^{N_v}
\xi_r(\rho,G)A_r^{(G)},
\quad
\xi_r\ge0,
\quad
\sum_r\xi_r=1,
}
\tag{E4-32}
$$

And similarly for the \(B_a,B_d,b\).

The coupling effect between twins is also maintained:

$$
\boxed{
I_{i,s,\ell}
=
I_{i,s,\ell}^{ext}
+
\sum_{j\ne i}
e_{ji,s,\ell}
\widehat K_{ji,s,\ell}
\Phi_{ji}
(
\widehat X_{j,s,\ell},
\widehat X_{i,s,\ell}
).
}
\tag{E4-33}
$$

and the full network state:

$$
\boxed{
\widehat\Xi_{s,\ell}
=
\{
\widehat X_{1:N,s,\ell},
\widehat C^*_{s,\ell},
\widehat W_{s,\ell},
\widehat K_{s,\ell},
G_{s,\ell},
\widehat J_{C,s,\ell},
\widehat\mu_{s,\ell}
\}.
}
\tag{E4-34}
$$

**Step Objective:** Convert multitwin nonlinear co-simulation into small, solvable affine/linear-parameter-varying predictor with LP/QP.

**variables:**
\(x_{s,\ell}\) is the vector of dynamic states required by the predictor.
\(\rho_{s,\ell}\) is the scheduling vector qLPV.
\(\rho^{env}\) scheduling variables are ambient such as wind and air density.
\(\rho^{dyn}\) scheduling variables are dynamic variables such as airspeed, attitude or operating regime.
\(A\) state-transition matrix is dependent on scheduling and topology.
\(B_a\) is the hypothetical action effect matrix.
\(B_d\) is the disturbance matrix.
\(b\) affine residual term is the model.
\(N_v\) is the number of vertex LPV polytope.
\(\xi_r\) is the barycentric vertex weight of \(r\).
\(A_r^{(G)}\) is the pre-computed matrix for vertex \(r\) and mode \(G\).
\(e_{ji}\) indicator is the active edge \(j\rightarrow i\).
\(\Phi_{ji}\) is the valid cross-domain mapping between two Twins.
The \(I_i^{ext}\) external input is independent of coupling for the Twin \(i\).
\(\widehat\Xi\) is the predicted complete state of the network.

Lu and Arkun formulated qLPV/LPV predictive control for polytopic LPV and scheduling parameters with unknown futures; the review by Morato et al. also covers LPV-MPCs QP, robust, tube, and set-constrained. Abbas's newer method uses LPV embedding for nonlinear systems and anticipated scheduling tubes, limiting the online problem to a single QP.

---

# 8. Periodically-Contractive Tube qLPV-MPC

nominal model:

$$
\boxed{
\bar x_{\ell+1}
=
A(\bar\rho_\ell,G_\ell)\bar x_\ell
+
B_a(\bar\rho_\ell,G_\ell)\bar a_\ell.
}
\tag{E4-35}
$$

Definition of error:

$$
\boxed{
e_\ell=x_\ell-\bar x_\ell.
}
\tag{E4-36}
$$

The hypothetical action robust:

$$
\boxed{
a_\ell
=
\bar a_\ell
+
L_\ell e_\ell.
}
\tag{E4-37}
$$

tube:

$$
\boxed{
x_\ell\in\bar x_\ell\oplus\mathcal E_\ell.
}
\tag{E4-38}
$$

Robust propagating condition:

$$
\boxed{
\left[
A(\rho,G)+B_a(\rho,G)L_\ell
\right]\mathcal E_\ell
\oplus\mathcal D_\ell
\subseteq
\mathcal E_{\ell+1},
\quad
\forall\rho\in\mathcal P_{\rho,\ell}.
}
\tag{E4-39}
$$

constraint tightening:

$$
\boxed{
\bar x_\ell
\in
\mathcal X_\ell\ominus\mathcal E_\ell,
}
\tag{E4-40}
$$

$$
\boxed{
\bar a_\ell
\in
\mathcal A_\ell
\ominus
L_\ell\mathcal E_\ell.
}
\tag{E4-41}
$$

For periodic terminal sets:

$$
\boxed{
A_{cl}(\rho)
\mathcal X_f^{(r)}
\oplus\mathcal D
\subseteq
\mathcal X_f^{((r+1)\bmod M_p)}.
}
\tag{E4-42}
$$

**Step goal:** Guaranteed robust feasibility under limited uncertainty without min-max tree or Monte-Carlo wide.

**variables:**
\(\bar x_\ell\) nominal state is the center of the tube.
\(\bar a_\ell\) is nominal hypothetical action.
\(e_\ell\) is the deviation between the actual/predicted state and the nominal trajectory.
\(L_\ell\) feedback gain is internal tube and differs from coupling matrix \(K\).
\(\mathcal E_\ell\) is the admissible error set in \(\ell\) step.
The \(\mathcal D_\ell\) disrupt set is bounded.
\(\mathcal P_{\rho,\ell}\) is the set of scheduling parameters in \(\ell\).
\(\mathcal X_\ell\) is the set of constraints state.
\(\mathcal A_\ell\) is the set of hypothetical constraints action.
The \(\ominus\) Pontryagin difference is for tight fitting.
\(\mathcal X_f^{(r)}\) terminal set is the \(r\) number in the cycle.
\(M_p\) is the duration of the terminal invariant family.
The \(A_{cl}\) closed-loop state-transition matrix is inside the tube.

Hanema, Lazar, and Tóth have shown that periodic/finite-step contractual sets can be less complex and their formulation reaches an online LP with variable/concrete numbers with linear growth than the horizon; recursive feasibility and persistence are also established under the assumptions of the paper.

---

# 9. Square-Root Cubature UQ

To avoid Monte-Carlo wide, uncertainty is only propagated in the effective subspace with dimension \(n_u\).

Assumption:

$$
\boxed{
z\sim\mathcal N(m,SS^T).
}
\tag{E4-43}
$$

Cubature Points:

$$
\boxed{
\xi_j=\sqrt{n_u}\,e_j,
\qquad
\xi_{j+n_u}=-\sqrt{n_u}\,e_j,
\quad
j=1,\ldots,n_u.
}
\tag{E4-44}
$$

$$
\boxed{
Z_j=m+S\xi_j,
\qquad
\omega_j=\frac{1}{2n_u}.
}
\tag{E4-45}
$$

propagation:

$$
\boxed{
Y_j
=
f_E(Z_j,a,\rho,G).
}
\tag{E4-46}
$$

mean:

$$
\boxed{
m^+
=
\frac{1}{2n_u}
\sum_{j=1}^{2n_u}Y_j.
}
\tag{E4-47}
$$

covariance:

$$
\boxed{
\Sigma^+
=
\frac{1}{2n_u}
\sum_{j=1}^{2n_u}
(Y_j-m^+)(Y_j-m^+)^T
+
Q.
}
\tag{E4-48}
$$

In square-root implementation, instead of repeated \(\Sigma\) formation and factorization, \(S^+\) is directly computed with QR/triangularization of the array of deviations and \(S_Q\):

$$
\boxed{
S^+
=
\operatorname{tria}
\left[
\frac{Y_1-m^+}{\sqrt{2n_u}},
\ldots,
\frac{Y_{2n_u}-m^+}{\sqrt{2n_u}},
S_Q
\right].
}
\tag{E4-49}
$$

**Step Objective:**Uncertainty nonlinear second-order propagation with exactly \(2n_u\) propagation per step instead of an infinite number of Monte-Carlo samples.

**variables:**
\(z\) is the uncertain variables vector selected for cubature.
\(m\) mean vector is uncertain.
\(S\) square-root factor covariance that establishes \(\Sigma=SS^T\).
\(n_u\) dimension is the uncertainty subspace enabled.
\(e_j\) is the unit base vector of \(j\).
The \(\xi_j\) cubature point is standard.
\(Z_j\) cubature point moved to current mean/covariance.
\(\omega_j\) is equal weight cubature point.
The \(f_E\) predictor is the style used for UQ.
\(Y_j\) is the propagated cubature point image.
\(m^+\) means is the next forecast.
\(\Sigma^+\) is the next predicted covariance.
\(Q\) is process/model-form covariance.
\(S_Q\) square-root is the \(Q\) agent.
\(\operatorname{tria}\) is a numerical triangularization operator such as QR.

Arasaratnam and Haykin presented the spherical-radial cubature rule of the third order, whose number of points increases linearly with dimension, and whose square-root version is also provided for numerical stability.

---

# 10. Lightweight WLS Center of Consistency

First, each Twin’s state maps to the common space:

$$
\boxed{
z_i=h_i(\widehat X_i).
}
\tag{E4-50}
$$

The Edge version of CoC is limited to a small weighted least-squares:

$$
\boxed{
\widehat C^*
=
\arg\min_c
\left[
\sum_i
\widehat w_i
\|z_i-H_ic\|_{\Omega_i}^{2}
+
\sum_{(i,j)\in E}
\lambda_{ij}
\|L_{ij}c-b_{ij}\|^2
\right].
}
\tag{E4-51}
$$

With:

$$
\boxed{
M_C
=
\sum_i
\widehat w_iH_i^T\Omega_iH_i
+
\sum_{ij}
\lambda_{ij}L_{ij}^TL_{ij},
}
\tag{E4-52}
$$

$$
\boxed{
b_C
=
\sum_i
\widehat w_iH_i^T\Omega_i z_i
+
\sum_{ij}
\lambda_{ij}L_{ij}^Tb_{ij},
}
\tag{E4-53}
$$

As a result:

$$
\boxed{
\widehat C^*
=
M_C^{-1}b_C,
}
\tag{E4-54}
$$

Which in implementation should be done with Cholesky/LDL solve and not explicit inverse.

Inconsistency:

$$
\boxed{
\widehat J_C
=
\sum_i
\widehat w_i
\|z_i-H_i\widehat C^*\|_{\Omega_i}^{2}
+
\sum_{ij}
\lambda_{ij}
\|r_{ij}\|^2.
}
\tag{E4-55}
$$

Normalized residual:

$$
\boxed{
\rho_{ij}
=
\frac{\|r_{ij}\|}{\epsilon_{ij}}.
}
\tag{E4-56}
$$

margin:

$$
\boxed{
\widehat\mu
=
1-\max_{(i,j)\in E}\rho_{ij}.
}
\tag{E4-57}
$$

This specialization is compatible with existing CoC; the current CoC also weighted projection defines Twins output to common state and \(J_C\) as mismatch.

**Step Objective:** Calculate \(C^*,J_C,\mu\) per future step with a small linear solve, not a generic optimizer.

**variables:**
\(h_i\) is the semantic/physical state Twin \(i\) mapping to shared space.
\(z_i\) is the predicted observation of Twin \(i\) in CoC space.
\(H_i\) observation matrix is the local CoC.
\(\Omega_i\) information matrix is usually inverse covariance valid observation.
\(c\) candidate state is in shared space.
\(L_{ij}c=b_{ij}\) is the linear approximation of the common edge \(ij\).
\(\lambda_{ij}\) is the importance of coupling constraint.
\(M_C\) normal/information matrix is the WLS problem.
\(b_C\) right-hand-side is the WLS problem.
\(r_{ij}\) is physical/meaningful coupling.
\(\epsilon_{ij}\) is the authorized residual \(ij\) tolerance.
The \(\rho_{ij}\) residual is normalized.
\(\widehat J_C\) is the predicted network mismatch.
\(\widehat\mu\) consistency margin is contractually anticipated.

WLS for networked systems and interconnected networks has formal distributed/fast-convergent formulations; in your small three-Twin network, a small centralized solution of the same problem has less computation.

---

# 11. Feasibility and Chance Constraints

## 11.1 Hard Bonding

$$
\boxed{
g_r^{phys}(\widehat\Xi_{s,\ell},a_{s,\ell})\le0.
}
\tag{E4-58}
$$

$$
\boxed{
g_r^{mission}(\widehat\Xi_{s,\ell},a_{s,\ell})\le0.
}
\tag{E4-59}
$$

$$
\boxed{
\widehat V_{i,s,\ell}\ge V_i^{min}.
}
\tag{E4-60}
$$

$$
\boxed{
\widehat J_{C,s,\ell}\le J_C^{max},
\qquad
\widehat\mu_{s,\ell}\ge\mu_{min}.
}
\tag{E4-61}
$$

Total Feasibility:

$$
\boxed{
F_s
=
\prod_{\ell=0}^{H}
\mathbf1[
\mathcal B_{s,\ell}^{phys}
\land
\mathcal B_{s,\ell}^{mission}
\land
\mathcal B_{s,\ell}^{twin}
\land
\mathcal B_{s,\ell}^{network}
].
}
\tag{E4-62}
$$

Safety-critical constraints such as stall, load factor, terrain/obstacle clearance, and deterministic limits of actor/energy remain hard; only non-safe preferences are allowed to soften.

## 11.2 chance constraint with reduced scenes

$$
\boxed{
\widehat P_{viol}
=
\sum_{r\in\mathcal R^*}
\widetilde p_r
\mathbf1
\left[
\exists\ell:
g(\widehat\Xi_{r,\ell})>0
\right].
}
\tag{E4-63}
$$

Condition of acceptance:

$$
\boxed{
\widehat P_{viol}
\le
\alpha_{risk}.
}
\tag{E4-64}
$$

Step Objective: * Remove candidates that are nominally good but physically invalid, network-inconsistent, or uncertain in terms of the likelihood of a constraint violation.

**variables:**
\(g_r^{phys}\) is the physical adverb of \(r\).
\(g_r^{mission}\) is the mission adverb of \(r\).
\(V_i^{min}\) is the minimum permissible validity of Twin \(i\).
\(J_C^{max}\) is the maximum inconsistency allowed.
\(\mu_{min}\) is the network margin.
The \(F_s\) indicator is the feasibility of the whole scenario.
\(\widehat P_{viol}\) is an estimate of the probability of breaching at least one constraint.
\(\alpha_{risk}\) is the contractual ceiling of probability of violation.

Scenario-based MPC for LPV has been formally developed with a finite number of predicted parameter trajectories, and Scenario MPC also provides probabilistic bounds for constraint violations.

---

# 12. Vector of Layer 4 targets

$$
\boxed{
J_{m,s}
=
\sum_{\ell=0}^{H-1}
\gamma^\ell
L_m(\widehat\Xi_{s,\ell},a_{s,\ell})
+
\Phi_m(\widehat\Xi_{s,H}).
}
\tag{E4-65}
$$

Especially:

$$
\boxed{
J_{cons,s}
=
\sum_{\ell=0}^{H}
\gamma^\ell\widehat J_{C,s,\ell},
}
\tag{E4-66}
$$

$$
\boxed{
J_{unc,s}
=
\sum_{\ell=0}^{H}
\gamma^\ell
\operatorname{tr}(\Sigma_{s,\ell}),
}
\tag{E4-67}
$$

$$
\boxed{
J_{margin,s}
=
\sum_{\ell=0}^{H}
\gamma^\ell
\max(0,\mu_{target}-\widehat\mu_{s,\ell})^2.
}
\tag{E4-68}
$$

The objective vector:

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
]^T.
}
\tag{E4-69}
$$

Step Objective: Avoid choosing a path that is, for example, fast or low energy but has too much uncertainty, risk, or cross-domain inconsistency.

**variables:**
\(m\) is the index of an objective.
\(L_m\) stage cost is the benchmark \(m\).
\(\Phi_m\) terminal cost is the benchmark \(m\).
\(\gamma\in(0,1]\) discount factor is the horizon.
\(J_{mission}\) is the cost of deviating from mission requirements.
\(J_{time}\) is the projected time cost.
\(J_{energy}\) is the cost of energy.
\(J_{risk}\) is the physical and mission risk cost.
\(J_{unc}\) is the cumulative uncertain cost.
\(J_{cons}\) is the cost of network inconsistency.
\(J_{margin}\) is the reduced consistency margin cost.
\(\mu_{target}\) margin is the optimal target of the network.

---

# 13. Explicit Multi-Objective / Pareto Engine

The goals are normalized first:

$$
\boxed{
\widetilde J_{m,s}
=
\frac{
J_{m,s}-J_m^{lo}
}{
J_m^{hi}-J_m^{lo}+\varepsilon_J
}.
}
\tag{E4-70}
$$

Front of the Pareto:

$$
\boxed{
\mathcal P^*
=
ND
\{
\widetilde{\mathbf J}_s:
F_s=1,
\widehat P_{viol,s}\le\alpha_{risk}
\}.
}
\tag{E4-71}
$$

For Edge, the multiparametric part is calculated as offline as possible:

$$
\boxed{
\theta\in\mathcal R_r
\quad\Longrightarrow\quad
a^{(r)}(\theta)
=
F_r\theta+g_r.
}
\tag{E4-72}
$$

Online only region lookup and evaluate a limited number of Pareto Laws.

**Step Objective:** Generate true multi-objective trade-off without GA/NSGA-II online and without unlimited evolutionary search.

**variables:**
\(J_m^{lo}\) lower normalization bound is the benchmark \(m\).
\(J_m^{hi}\) upper normalization bound is the benchmark for \(m\).
The \(\widetilde J_m\) objective is normalized.
\(ND\) is the non-dominated point extraction operator.
\(\mathcal P^*\) is the set of Pareto candidates.
The \(\theta\) parameter vector is the MPC explicit problem, which includes state/context/preference.
\(\mathcal R_r\) critical region number \(r\).
\(F_r,g_r\) are pre-calculated affine law coefficients of region.

Bemporad and Muñoz de la Peña have shown that MPC multiobjective can be rewritten into multiparametric multiobjective LP/QP and display Pareto-optimal solutions as piecewise-affine functions of state and objective weights; this feature is suitable for transferring computation to offline.

---

# 14. POD-DEIM Surrogate Screening

## 14.1 POD

From Snapshot Matrix Offline:

$$
\boxed{
X_{snap}
=
[
x^{(1)},x^{(2)},\ldots,x^{(N_{snap})}
].
}
\tag{E4-73}
$$

SVD:

$$
\boxed{
X_{snap}
=
U\Sigma V^T.
}
\tag{E4-74}
$$

Base of order reduction:

$$
\boxed{
V_r=U(:,1:r),
\qquad
x\approx V_rx_r.
}
\tag{E4-75}
$$

## 14.2 DEIM for nonlinear terms

If:

$$
x^+
=
A x
+
f_{nl}(x,\rho)
+
Bu,
$$

Then:

$$
\boxed{
f_{nl}(x,\rho)
\approx
U_m
(P^TU_m)^{-1}
P^T
f_{nl}(x,\rho).
}
\tag{E4-76}
$$

and reduced predictor:

$$
\boxed{
x_r^+
=
V_r^TAV_rx_r
+
V_r^TU_m(P^TU_m)^{-1}
P^Tf_{nl}(V_rx_r,\rho)
+
V_r^TBu.
}
\tag{E4-77}
$$

Credit bet:

$$
\boxed{
e_{ROM}(z)
=
\|
\mathcal F_{FF}(z)
-
\mathcal F_{ROM}(z)
\|
\le
\epsilon_{ROM}.
}
\tag{E4-78}
$$

If the entry is out of the ROM credentials domain, the candidate must not be rejected by the ROM and must be moved to the full-fidelity path.

**Step Objective:** Quickly remove manifestly weak candidates with a very small model, without replacing the original model.

**variables:**
\(X_{snap}\) is the offline ROM tutorial trajectory/snapshot matrix.
\(U,\Sigma,V\) are single value decomposition factors.
\(V_r\) is POD projection basis with rank \(r\).
\(x_r\) is reduced state.
\(f_{nl}\) is the nonlinear full-order model.
\(U_m\) base is a nonlinear term snapshot.
\(P\) is the DEIM interpolation-selection matrix.
\(m\) is the number of DEIM points.
\(\mathcal F_{ROM}\) is the order reduction predictor.
\(\mathcal F_{FF}\) is the baseline full-fidelity predictor.
\(e_{ROM}\) measured surrogate error.
\(\epsilon_{ROM}\) is the maximum allowable surrogate error in the validation domain.

In a journal MPC study, POD-DEIM greatly reduced model dimension and reduced computation time by about two orders of magnitude, while aiming to satisfy real-time MPC.

---

# 15. Selective Top-\(k\) Full-Fidelity Verification

The shortlist should be limited:

$$
\boxed{
\mathcal C_{pre}
=
Select_{k_{FF}}
\left(
\mathcal P^*
\cap
\{s:e_{ROM,s}\le\epsilon_{ROM}\}
\right).
}
\tag{E4-79}
$$

Then, for each \(s\in\mathcal C_{pre}\), complete co-simulation of twins and actual couplings is performed:

$$
\boxed{
\widehat\Xi_{s,0:H}^{FF}
=
\mathcal F_{FF}
(
\Xi_k,
\mathcal S_s
).
}
\tag{E4-80}
$$

Confirm the candidate:

$$
\boxed{
V_s^{FF}
=
\mathbf1
\left[
F_s^{FF}=1
\land
P_{viol,s}^{FF}\le\alpha_{risk}
\land
\|\mathbf J_s^{FF}-\mathbf J_s^{ROM}\|_D
\le
\epsilon_{J}
\right].
}
\tag{E4-81}
$$

Also:

$$
\boxed{
\max_\ell J_{C,s,\ell}^{FF}
\le J_C^{max},
\qquad
\min_\ell\mu_{s,\ell}^{FF}
\ge\mu_{min}.
}
\tag{E4-82}
$$

Step Objective: Use full fidelity only where it really has computational value and avoid accepting candidates based on surrogate alone.

**variables:**
\(\mathcal C_{pre}\) is a limited shortlist of candidates.
\(Select_{k_{FF}}\) deterministic selection is the maximum \(k_{FF}\) candidate under CPU budget.
\(\mathcal F_{FF}\) is the complete co-simulation of MESA-NAV, WingMPET, MicroMetTwin and network couplings.
The \(F_s^{FF}\) features the full-fidelity model.
\(\mathbf J_s^{FF}\) objective vector is full-fidelity.
\(\mathbf J_s^{ROM}\) objective vector is the order reduction model.
\(D\) scaling matrix is the objective error.
\(\epsilon_J\) tolerance is the difference between surrogate and full-fidelity.
\(V_s^{FF}\) is the ultimate verification indicator.

The principle of multifidelity is that the low-fidelity model is used for speedup, but the high-fidelity model stays in the loop to maintain accuracy/validation.

**Edge Vital Rule:** If the deadline is not sufficient for even a full-fidelity run, the output should remain `candidate_verified = false`; the ROM run should not be incorrectly called full-fidelity verification.

---

# 16. Candidate Registry and Provenance

For each candidate:

$$
\boxed{
\pi_s
=
\{
v_k,
t_k,
id_s,
id_{scenario},
h_k,
h_{model},
h_{param},
h_{solver},
h_{result}
\}.
}
\tag{E4-83}
$$

Chain signature:

$$
\boxed{
h_s
=
\mathscr H
\left(
h_k
\Vert id_s
\Vert h_{model}
\Vert h_{param}
\Vert h_{solver}
\Vert h_{result}
\right).
}
\tag{E4-84}
$$

Final record:

$$
\boxed{
\mathcal R_s
=
\{
\widehat\Xi_{s,0:H},
\Sigma_{s,0:H},
\mathbf J_s,
F_s,
P_{viol,s},
V_s^{FF},
\pi_s,
h_s
\}.
}
\tag{E4-85}
$$

**Step Objective:** Ensures reproducibility, auditability and the ability to reconstruct exactly which snapshot, model, parameter and solver each prediction was generated.

**variables:**
\(\pi_s\) provenance record is minimal candidate.
\(id_s\) is the unique identifier of the candidate.
\(id_{scenario}\) is the identifier of the scenario template/instance.
The \(h_{model}\) is the largest version of the model/twins.
The \(h_{param}\) digest is the prediction implementation parameters.
\(h_{solver}\) is the version identifier and configuration solver.
\(h_{result}\) is the candidate output data.
\(h_s\) is chained execution signature.
The \(\mathcal R_s\) record is the complete cache of candidate.

The Open Provenance Model provides a technology-independent model for provenance, and Pritchard and Wicenec work has formulated and implemented hash-graph workflow signatures for computational reproducibleness.

---

# 17. Official Edge Layer 4 output

For each invocation:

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
\right\}.
}
\tag{E4-86}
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
\}_{0:H}.
}
\tag{E4-87}
$$

**Step Objective:** The output of Layer 4 should hold the future of epistemic health and network compatibility, in addition to physical trajectory.

**variables:**
\(\mathcal P_k^*\) is the Pareto candidates invoking \(k\).
\(\mathcal C_k^{verified}\) is the set of candidates with \(V_s^{FF}=1\).
\(\mathcal T_k^{pred}\) physical/twinian trajectories are predicted.
\(\mathcal R_k^{risk}\) is the risk profile of prediction.
\(\mathcal U_k^{pred}\) is the uncertainty of prediction profiles.
\(\mathcal N_k^{pred}\) is the future of network-level variables.
\(\Pi_k\) is a set of provenance records.

---

# 18. Non-Commit principle in Layer 4

All Layer 4 network changes should remain with the \(\widehat{\cdot}\) mark:

$$
\boxed{
(\widehat W,\widehat K,\widehat G)
\neq
(W^{commit},K^{commit},G^{commit}).
}
\tag{E4-88}
$$

And:

$$
\boxed{
\mathcal L_{4,E}
:
\text{Predict/Evaluate/Optimize/Verify}
\quad
\not\Rightarrow
\quad
\text{Actuate/Commit}.
}
\tag{E4-89}
$$

*Objective:* Maintain the architectural boundary; Layer 4 only calculates futures and candidates.

This principle is also consistent with the existing architecture summary; Layer 3 provides multitwin knowledge for the prediction/decision of the higher layers, and does not take the actor decision itself.

---

# 19. Official Bounded-Compute Policy for UAV Edge

The following parameters must have a definite ceiling in configuration:

$$
\boxed{
\begin{aligned}
&H\le H_{max},\\
&N_R\le N_R^{max},\\
&n_u\le n_u^{max},\\
&|\mathcal G^{reach}|\le N_G^{max},\\
&r\le r_{ROM}^{max},\\
&m\le m_{DEIM}^{max},\\
&k_{FF}\le k_{FF}^{max}.
\end{aligned}
}
\tag{E4-90}
$$

Computational adaptation is only allowed to reduce complexity:

$$
\boxed{
\mathcal B_{CPU}\downarrow
\Longrightarrow
\{
N_R,H,n_u,k_{FF}
\}\downarrow,
}
\tag{E4-91}
$$

But in no way:

$$
\boxed{
\{
g^{safety},
J_C^{max},
\mu_{min},
V_i^{min},
\alpha_{risk},
V_{snap}
\}
\quad
\text{It should not be reduced CPU They are weakened}.
}
\tag{E4-92}
$$

**Objective:** Computational Graceful Degradation Without Degradation Constraints Safety and Validity.

**variables:**
\(H_{max}\) is the applicable skyline ceiling on hardware.
\(N_R^{max}\) is the maximum reduced scenarios.
\(n_u^{max}\) is the maximum dimension cubature uncertainty.
The \(N_G^{max}\) is the maximum topology of the evaluable modes of invocation.
\(r_{ROM}^{max}\) is the maximum POD rank.
\(m_{DEIM}^{max}\) is the maximum nonlinear DEIM points.
\(k_{FF}^{max}\) is the maximum full-fidelity candidates.
\(\mathcal B_{CPU}\) is the remaining processing budget in runtime.

---

# 20. Segmentation Offline / Online

In order for formalism to be truly suitable for UAV Edge, the following operations are done **offline**:

$$
\boxed{
\begin{aligned}
Offline=
\{&
LPV\ vertices,\;
DFA\ topology,\;
tube/terminal\ sets,\\
&
scenario\ templates,\;
POD/DEIM\ bases,\;
explicit\ Pareto\ regions,\\
&
normalization\ bounds,\;
validity\ envelopes,\;
solver\ code\ generation
\}.
\end{aligned}
}
\tag{E4-93}
$$

While runtime is limited to:

$$
\boxed{
\begin{aligned}
Online=
\{&
Hash,\ DFA\ lookup,\ scenario\ reduction,\ Beta,\ RLS,\\
&
small\ LP/QP,\ 2n_u\ cubature,\ small\ WLS,\\
&
chance/constraint\ tests,\ PWA/Pareto\ lookup,\\
&
ROM,\ top\!-\!k\ full\ fidelity,\ hash\ registry
\}.
\end{aligned}
}
\tag{E4-94}
$$

This philosophy is consistent with embedded MPC: practical studies have shown the transition of MPC from industrial PC to embedded hardware with limited resources possible.

---

# 21. Invariants Official Adoption Implementation

Layer 4 implementation is conformant only when:

$$
\boxed{
\begin{aligned}
\mathfrak C_{L4,E}=
&
C_{atomic}
\land C_{bounded}
\land C_{coupled}
\land C_{UQ}\\
&
\land C_{network}
\land C_{chance}
\land C_{Pareto}\\
&
\land C_{ROM-valid}
\land C_{FF}
\land C_{trace}
\land C_{no-commit}.
\end{aligned}
}
\tag{E4-95}
$$

Which:

* \(C_{atomic}\): All scenes start with a snapshot/hash/version.
* \(C_{bounded}\): The workload does not exceed about \(H,N_R,n_u,N_G,k_{FF}\).
* \(C_{coupled}\): Twins are not predicted independently of \(K,G,\Phi\).
* \(C_{UQ}\): Uncertainty will be propagated on Horizon.
* \(C_{network}\): \(W,K,G,C^*,J_C,\mu\) exists in the future state.
* \(C_{chance}\): Probability of violation is controlled.
* \(C_{Pareto}\): Multi-objective trade-off is maintained.
* \(C_{ROM-valid}\): ROM can only be used in its validity envelope.
* \(C_{FF}\): candidate with the verified tag must be full-fidelity.
* \(C_{trace}\): Candidate can be traced to snapshot/model/scenario/solver.
* \(C_{no-commit}\): Layer 4 does not commit any physical changes or network policy.

---

# 22. Compressed Final Form

All formalism can be summed up in a hybrid relationship:

$$
\boxed{
\begin{aligned}
\mathcal Y_{4,k}^{E}
=
\mathcal P_R
\circ
\mathcal V_{FF}^{top-k}
\circ
\mathcal R_{POD-DEIM}
\circ
\mathcal M_{Explicit-Pareto}
\circ
\mathcal F_{Chance}
\circ
\mathcal C_{WLS-CoC}\\
\circ
\mathcal U_{SR-Cubature}
\circ
\mathcal T_{Periodic-Tube}
\circ
\mathcal P_{qLPV}
\circ
(\mathcal T_{Beta-W},\mathcal T_{FF-RLS-K})
\circ
\mathcal R_{Scenario}
\circ
\mathcal D_{DFA}
\circ
\mathcal V_{Hash}
(
\mathcal I_{4,k}^{E}
).
\end{aligned}
}
\tag{E4-96}
$$

Or in the language of architecture:

$$
\boxed{
\text{Trusted L3 Snapshot}
\rightarrow
\text{Bounded Possible Futures}
\rightarrow
\text{Robust qLPV Prediction}
\rightarrow
\text{Uncertainty + Network Consistency}
\rightarrow
\text{Chance-Safe Pareto Candidates}
\rightarrow
\text{ROM Screening}
\rightarrow
\text{Selective Full-Fidelity Verification}
\rightarrow
\text{Traceable Candidate Registry}.
}
\tag{E4-97}
$$

This is the proposed definition of Lightweight Edge Layer 4* in the Dynamic N-Twin with Center of Consistency approach.
Two design points determine this formalism: first, **qLPV-MPC is the core dynamic/robust prediction, not the entire Layer 4**; second, lightness is achieved not by removing Layer 4 functionality, but by moving heavy computations to offline, limiting cardinality of online issues, and full-fidelity only the final candidate \(k_{FF}\). This is especially important for UAVs, as the worst execution time of any invocation should be budgetable, not just the average run time.

---

# Main Scientific Sources

1. Y. Lu, Y. Arkun, “Quasi-Min-Max MPC algorithms for LPV systems,” *Automatica*, 36(4), 527–540, 2000, DOI `10.1016/S0005-1098(99)00176-4`.
2. M. M. Morato, J. E. Normey-Rico, O. Sename, “Model predictive control design for linear parameter varying systems: A survey,” *Annual Reviews in Control*, 49, 64–80, 2020, DOI `10.1016/j.arcontrol.2020.04.016`.
3. H. S. Abbas, “Linear parameter-varying model predictive control for nonlinear systems using general polytopic tubes,” *Automatica*, 160, 111432, 2024, DOI `10.1016/j.automatica.2023.111432`.
4. J. Hanema, M. Lazar, R. Tóth, “Stabilizing tube-based model predictive control: Terminal set and cost construction for LPV systems,” *Automatica*, 85, 137–144, 2017, DOI `10.1016/j.automatica.2017.07.046`.
5. I. Arasaratnam, S. Haykin, “Cubature Kalman Filters,” *IEEE Transactions on Automatic Control*, 54(6), 1254–1269, 2009, DOI `10.1109/TAC.2009.2019800`.
6. G. C. Calafiore, L. Fagiano, “Stochastic model predictive control of LPV systems via scenario optimization,” *Automatica*, 49(6), 1861–1866, 2013, DOI `10.1016/j.automatica.2013.02.060`.
7. G. Schildbach, L. Fagiano, C. Frei, M. Morari, “The scenario approach for Stochastic Model Predictive Control with bounds on closed-loop constraint violations,” *Automatica*, 50(12), 3009–3018, 2014, DOI `10.1016/j.automatica.2014.10.035`.
8. A. Bemporad, D. Muñoz de la Peña, “Multiobjective model predictive control,” *Automatica*, 45(12), 2823–2830, 2009, DOI `10.1016/j.automatica.2009.09.032`.
9. K. Kobayashi, J.-i. Imura, “Deterministic finite automata representation for model predictive control of hybrid systems,” *Journal of Process Control*, 22(9), 1670–1680, 2012, DOI `10.1016/j.jprocont.2012.07.003`.
10. J. Dupačová, N. Gröwe-Kuska, W. Römisch, “Scenario reduction in stochastic programming,” *Mathematical Programming*, 95, 493–511, 2003, DOI `10.1007/s10107-002-0331-0`.
11. A. K. Joensen, H. A. Nielsen, T. S. Nielsen, H. Madsen, “Tracking time-varying parameters with local regression,” *Automatica*, 36(8), 1199–1204, 2000, DOI `10.1016/S0005-1098(00)00029-7`.
12. S. Ganeriwal, L. K. Balzano, M. B. Srivastava, “Reputation-based framework for high integrity sensor networks,” *ACM Transactions on Sensor Networks*, 4(3), Article 15, 2008, DOI `10.1145/1362542.1362546`.
13. D. E. Marelli, M. Fu, “Distributed weighted least-squares estimation with fast convergence for large-scale systems,” *Automatica*, 51, 27–39, 2015, DOI `10.1016/j.automatica.2014.10.077`.
14. V. B. Nguyen et al., “POD-DEIM model order reduction technique for model predictive control in continuous chemical processing,” *Computers & Chemical Engineering*, 133, 106638, 2020, DOI `10.1016/j.compchemeng.2019.106638`.
15. B. Peherstorfer, K. Willcox, M. Gunzburger, “Survey of Multifidelity Methods in Uncertainty Propagation, Inference, and Optimization,” *SIAM Review*, 60(3), 550–591, 2018, DOI `10.1137/16M1082469`.
16. L. Moreau et al., “The Open Provenance Model core specification (v1.1),” *Future Generation Computer Systems*, 27(6), 743–756, 2011.
17. N. J. Pritchard, A. Wicenec, “Formal definition and implementation of reproducibility tenets for computational workflows,” *Future Generation Computer Systems*, 166, 107684, 2025, DOI `10.1016/j.future.2024.107684`.
18. D. K. M. Kufoalor et al., “Automatically generated embedded model predictive control: Moving an industrial PC-based MPC to an embedded platform,” *Optimal Control Applications and Methods*, 36(5), 705–727, 2015, DOI `10.1002/oca.2182`.

