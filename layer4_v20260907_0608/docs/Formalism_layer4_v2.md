# Formalism of the Lightweight Certified-Multirate Layer 4 v2 for Dynamic N-Twin TDDT

**File Name:** `Formalism_layer4_v2.md`  
**Status:**Executive supplement/replace implementation revision for `Formalism_layer4.md` by maintaining input/output conventions and the Layer 4 architecture boundary.  
**Review Objective:** Reduce online cost without eliminating prediction, robustness, uncertainty, network consistency, multi-objective/pareto or full-fidelity validation.

The present formalism retains the basic structure of the existing Layer 4: input from Layer 3 continues to be the same atomic snapshot including `STD`, `CoC`, `W`, `K`, `G`, uncertainty, guidance and constraints; the output is also the same as Pareto candidates, verified candidates, predicted trajectories, risk/UQ/network profiles, and provenance. The main change is only in computational *realization**: costly operations are eliminated or amortized from fast path, and high-fidelity is managed by a *Certified Multi-Fidelity Model Manager**. This policy is consistent with the formal multifidelity and trust-region model management literature; low-fidelity is used to reduce cost, but high-fidelity remains the ultimate source of validation [R13, R21, R22].

The principle of v2 design:

$$
\boxed{
\text{Lightweight}
\neq
\text{Lower Safety/Lower Fidelity};
\qquad
\text{Lightweight}
=
\text{Bounded Fast Path}
+
\text{Certified Reuse}
+
\text{Event-Triggered High Fidelity}.
}
\tag{E4-0v2}
$$

In this document, no ROM/qLPV/lookup/cached result alone has the right to produce `verified=true`. `verified` is allowed only when either the same candidate in the current invocation is executed with full-fidelity, or a **certificate of true full-fidelity origin** covers the same model/parameter/phase/epoch and the current candidate is placed within its validity/trust envelope. If these conditions are not met, the `\mathcal C_k^{verified}` set must remain empty or the corresponding `unverified` candidate.

# 0. Overall definition

We define the v2 Layer 4 version as follows:

$$
\boxed{
\mathcal L_{4,E}^{v2}
=
\left\langle
\mathcal I_4,
\mathcal H_4,
\mathcal D_G,
\mathcal R_S,
\mathcal T_W,
\mathcal T_K,
\mathcal P_{qLPV},
\mathcal T_{tube},
\mathcal U_{SR},
\mathcal C_{WLS},
\mathcal F_C,
\mathcal M_O,
\mathcal R_{ROM},
\mathcal M_{MF},
\mathcal V_{FF},
\mathcal P_R,
\mathcal Y_4
\right\rangle .
}
\tag{E4-1}
$$

where `\mathcal M_{MF}` is just **fidelity/certificate** admin and is not considered a new physical model or new Layer.

Layer 4 retained logic chain:

$$
\boxed{
\begin{aligned}
\mathcal I_{4,k}
&\xrightarrow{\mathcal V_{snap}}
\text{Atomic Snapshot}
\xrightarrow{\mathcal D_G+\mathcal R_S}
\text{Bounded What-if Set}\\
&\xrightarrow{\mathcal T_W,\mathcal T_K}
(\widehat W,\widehat K)
\xrightarrow{\mathcal P_{qLPV}+\mathcal T_{tube}}
\widehat X_{1:H}\\
&\xrightarrow{\mathcal U_{SR}+\mathcal C_{WLS}}
(\widehat\Sigma,\widehat C^*,\widehat J_C,\widehat\mu)
\xrightarrow{\mathcal F_C}
\text{Feasible/Chance-Safe}\\
&\xrightarrow{\mathcal M_O}
\mathcal P^*
\xrightarrow{\mathcal R_{ROM}}
\mathcal C_{pre}
\xrightarrow{\mathcal M_{MF}+\mathcal V_{FF}}
\mathcal C_{verified}\\
&\xrightarrow{\mathcal P_R}
\mathcal Y_{4,k}.
\end{aligned}
}
\tag{E4-2}
$$

**Objective:** Convert Layer 3 compatible snapshot into bounded, robust, uncertain-aware, network-consistent and traceable futures, at a predictable online cost; meanwhile, semantic output quality and full-fidelity conditions are maintained for `verified`.

**The main components of v2:**

- `\mathcal D_G`: DFA topology same as previous structure; online only reachable-mode lookup.
- `\mathcal R_S`: scanario selection with pre-built codebook/template and bound nearest/phase lookup.
- `\mathcal T_W`: Discounted-Beta with update max once in invocation and propagation style on horizon.
- `\mathcal T_K`: FF-RLS with update at most once invocation and projection on bounds.
- `\mathcal P_{qLPV}`: Small qLPV with matrix/vertex cache and warm start.
- `\mathcal T_{tube}`: Tube constraints with low-dimensional move-blocking and feasible warm-start.
- `\mathcal U_{SR}`: square-root affine covariance recursion in normal mode; SR-cubature in nonlinear event only.
- `\mathcal C_{WLS}`: CoC WLS with factorization reuse/rank update.
- `\mathcal F_C`: hard/chance featibility without undermining safety thresholds.
- `\mathcal M_O`: explicit/PWA Pareto lookup and bounded non-dominance update.
- `\mathcal R_{ROM}`: POD-DEIM screening with validity envelope.
- `\mathcal M_{MF}`: certificate/trust-region manager to determine whether or not you need high-fidelity.
- `\mathcal V_{FF}`: Run full-fidelity only in cache miss, envelope exit, phase/model change, near-boundary or refresh event; the final origin of validation remains.
- `\mathcal P_R`: Minimal provenance in hot path and heavy serialization outside critical path.

The journal base of the design includes LPV/qLPV-MPC [R1-R4], fast/warm-start MPC [R15-R20], scenario reduction [R10], POD-DEIM [R12] and multifidelity/trust-region model management [R13,R21,R22].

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

The prediction horizon retains the same definition as the previous one:

$$
\boxed{
\tau_\ell=\ell\Delta t_4,
\qquad
\ell=0,\ldots,H,
\qquad
\mathcal H_4=\{\tau_0,\ldots,\tau_H\}.
}
\tag{E4-7/E4-8}
$$

But v2 explicitly separates the two budgets:

$$
\boxed{
T_{4,k}^{fast}\le T_{4,B}^{fast},
\qquad
T_{4,k}^{verify}\le T_{4,B}^{verify},
\qquad
T_{4,B}^{fast}<T_{cycle}^{req}=\frac{1}{f_{req}}.
}
\tag{E4-9v2}
$$

For system purposes where the full Online cycle must be at least 10 Hz:

$$
\boxed{
f_{req}\ge10\,\mathrm{Hz}
\Longrightarrow
T_{cycle}^{req}\le100\,\mathrm{ms}.
}
\tag{E4-9a}
$$

Layer 4 has no right to consume all 100 ms; its actual budget is received/profiled from TDOC:

$$
\boxed{
T_{4,B}^{fast}
\le
T_{cycle}^{req}
-
\left(
T_{L2}+T_{L3}+T_{L5}+T_{L6/route}+T_{margin}
\right).
}
\tag{E4-9b}
$$

Fast Path Cost in v2:

$$
\boxed{
\begin{aligned}
T_{4}^{fast}={}&
T_{hash}+T_{DFA}+T_{scenario\_lookup}
+T_{\beta}+T_{RLS}\\
&+N_R\left(
T_{qLPV}^{WS}
+T_{tube}^{MB}
+T_{UQ}^{SR}
+T_{CoC}^{inc}
+T_{feas}
\right)\\
&+T_{Pareto}^{lookup}
+T_{ROM}
+T_{cert\_lookup}
+T_{prov}^{min}.
\end{aligned}
}
\tag{E4-10}
$$

The full-fidelity fee is no longer a mandatory component of any invocation:

$$
\boxed{
T_{4}^{verify}
=
\mathbf1[E_{FF,k}=1]\,k_{FF,k}T_{FF}
+T_{cert\_build}.
}
\tag{E4-10a}
$$

where `E_{FF,k}` is an explicit event and is defined in Section 15.

### the Computational Admission Control

Before solving each block:

$$
\boxed{
Adm_{b,k}
=
\mathbf1[
T_{elapsed,k}+\widehat T_b+T_{guard}
\le T_{4,B}^{fast}
].
}
\tag{E4-10b}
$$

If `Adm=0`, Layer 4 is only allowed to reduce **cardinality/complexity** or return candidate to `unverified/not-produced`; safety/risk/validity thresholds should not be loosened.

### Deadline semantics

$$
\boxed{
Miss_{4,k}=1
\Longrightarrow
\text{no new candidate may be labeled verified solely from incomplete computation}.
}
\tag{E4-10c}
$$

**Objective:** The worst runtime is bounded and the solver or full-fidelity cannot block the fast path for a few seconds. Fast MPC, online active-set and QP solvers with factorization/warm-start have shown that exploiting the problem structure can greatly reduce online cost [R15-R18].

**variables:**

- `T_{4,B}^{fast}` is the hard fast path layer 4 budget.
- `T_{4,B}^{verify}` is a separate verification event budget.
- `f_{req}` is the total control/decision rate required by the system.
- `T_{guard}` margin is the time to avoid deadline overrun.
- `\widehat T_b` worst-case/profiled cost is the next block.
- `Adm_{b,k}` is the permission to execute the `b` block in current invocation.
- `E_{FF,k}` trigger is full fidelity execution.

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

The semantic definition of the scenario and its variables remain **unchanged**:

$$
\boxed{
\mathcal S_s
=
\{\mathbf a_s,\mathbf d_s,\boldsymbol\vartheta_s,\mathcal B_s,\mathbf o_s,\mathbf q_s,G_s,p_s\}.
}
\tag{E4-14}
$$

And:

$$
\boxed{
\zeta_s
=
\operatorname{vec}(\mathbf a_s,\mathbf d_s,\boldsymbol\vartheta_s,\mathbf q_s,G_s).
}
\tag{E4-15}
$$

The canonical reduction of the scenario according to Dupačová et al. [R10] remains the basis of **Offline**:

$$
\boxed{
\mathcal R^*
=
\arg\min_{|\mathcal R|=N_R}
\sum_{s=1}^{N_s}p_s\min_{r\in\mathcal R}d_S(\zeta_s,\zeta_r).
}
\tag{E4-16}
$$

And the crime of probability:

$$
\boxed{
\widetilde p_r
=
p_r+\sum_{s:A(s)=r}p_s.
}
\tag{E4-17}
$$

### Change v2: Scenario Codebook

Solving combinatorial reduction in fast path is prohibited. The result of offline reduction becomes phase/context dependent codebook:

$$
\boxed{
\mathbb D_S
=
\{(\phi,c,j,\bar\zeta_j,\mathcal R_j^*,\widetilde p_j,\mathcal E_j^S)\}_{j=1}^{N_D}.
}
\tag{E4-17a}
$$

Online:

$$
\boxed{
j_k^*
=
\arg\min_{j\in\mathcal J(\phi_k,c_k)}
\|D_S(\zeta_k-\bar\zeta_j)\|_2,
}
\tag{E4-17b}
$$

The codebook is valid only when:

$$
\boxed{
V_{S,k}^{dict}
=
\mathbf1[
\zeta_k\in\mathcal E_{j_k^*}^{S}
\land h_{dict}=h_{dict}^{rx}
].
}
\tag{E4-17c}
$$

If `V_S^{dict}=0`, the allowable fallback is a **bounded small candidate set**; full reconstruction of a scenario tree is not allowed on the fast path.

**Objective:** Maintain the statistical quality of reduction in Offline, but limit Online to lookup/nearest-prototype. This change does not change the input or output of Layer 4; it only amortizes the way `\mathcal R^*` is constructed.

---

# 5. predict trust style with Discounted Beta

The definition of evidence and beta posterior is maintained:

$$
\boxed{
\eta_{i,k}
=
\frac{\widehat Q_{i,k}\widehat V_{i,k}\widehat R_{i,k}\widehat F_{i,k}}
{\varepsilon_U+\widehat U_{i,k}},
\qquad
e_{i,k}=\operatorname{clip}(\eta_{i,k}/\eta_i^{ref},0,1).
}
\tag{E4-18/E4-19}
$$

$$
\boxed{
\alpha_{i,k+1}=\lambda_W\alpha_{i,k}+e_{i,k},
\qquad
\beta_{i,k+1}=\lambda_W\beta_{i,k}+(1-e_{i,k}).
}
\tag{E4-20/E4-21}
$$

$$
\boxed{
\bar w_{i,k}=\frac{\alpha_{i,k}}{\alpha_{i,k}+\beta_{i,k}},
\qquad
\widehat w_{i,k}=\frac{\bar w_{i,k}}{\sum_j\bar w_{j,k}}.
}
\tag{E4-22/E4-23}
$$

### Change v2: Update-once, predict-cheap

Beta update should not be repeated for each scanario and each horizon step. The update is done only once from the current snapshot; then the horizon prediction is either constant-hold or drift limited:

$$
\boxed{
\widehat W_{k+\ell|k}
=
\Pi_{\Delta W}
\left(
\widehat W_k+\ell\,\widehat{\dot W}_k\Delta t_4
\right),
\quad
\|\widehat W_{k+\ell|k}-\widehat W_k\|\le\Delta_W^{max}.
}
\tag{E4-23a}
$$

`\widehat{\dot W}=0` can be taken in nominal mode. Update again only required in the following event:

$$
\boxed{
E_W=1
\iff
\Delta Q>\epsilon_Q
\vee\Delta V>\epsilon_V
\vee\Delta U>\epsilon_U
\vee\text{phase/topology change}.
}
\tag{E4-23b}
$$

This change does not remove semantic trust; it merely removes unnecessary repetitive computation from the inner scene loop.

---

# 6. Predicting coupling with Forgetting-Factor RLS

Existing FF-RLS is retained:

$$
\boxed{
y_{ij,k}=\phi_{ij,k}^{T}\theta_{ij,k}+\nu_{ij,k}.
}
\tag{E4-24}
$$

$$
\boxed{
L_{ij,k}
=
\frac{P_{ij,k}\phi_{ij,k}}
{\lambda_K+\phi_{ij,k}^{T}P_{ij,k}\phi_{ij,k}}.
}
\tag{E4-25}
$$

$$
\boxed{
\widehat\theta_{ij,k+1}
=
\widehat\theta_{ij,k}
+L_{ij,k}(y_{ij,k}-\phi_{ij,k}^{T}\widehat\theta_{ij,k}),
}
\tag{E4-26}
$$

$$
\boxed{
P_{ij,k+1}
=\lambda_K^{-1}
\left[P_{ij,k}-L_{ij,k}\phi_{ij,k}^{T}P_{ij,k}\right].
}
\tag{E4-27}
$$

And:

$$
\boxed{
\widehat K_{ij,k}
=
\Pi_{K_{ij}^{bounds}}
[\mathcal K_{ij}(\widehat\theta_{ij,k})].
}
\tag{E4-28}
$$

### Change v2: One-update-per-edge-per-invocation

RLS runs only for active edges and only once in current invocation. In Horizon:

$$
\boxed{
\widehat K_{ij,k+\ell|k}
=
\Pi_{K_{ij}^{bounds}}
\left(
\widehat K_{ij,k}
+\ell\,\widehat{\dot K}_{ij,k}\Delta t_4
\right),
}
\tag{E4-28a}
$$

With the bound:

$$
\boxed{
\|\widehat K_{ij,k+\ell|k}-\widehat K_{ij,k}\|
\le \Delta K_{ij}^{max}(\ell).
}
\tag{E4-28b}
$$

If the excitation/innovation is not sufficient for the valid estimate, `\widehat{\dot K}=0` and the coupling-related uncertainty will be increased; the new estimate should not be made with weak data.

**Objective:** Remove `O(N_R H |E| p_K^2)` execution and convert it to almost `O(|E|p_K^2)+O(N_RH|E|)` with simple projection, without changing the official representation of `K`.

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

# 8. Periodically-Contractive Tube qLPV-MPC with Warm-Start and Move-Blocking

The previous robust core is retained:

$$
\boxed{
\bar x_{\ell+1}
=A(\bar\rho_\ell,G_\ell)\bar x_\ell
+B_a(\bar\rho_\ell,G_\ell)\bar a_\ell,
\qquad
e_\ell=x_\ell-\bar x_\ell.
}
\tag{E4-35/E4-36}
$$

$$
\boxed{
a_\ell=\bar a_\ell+L_\ell e_\ell,
\qquad
x_\ell\in\bar x_\ell\oplus\mathcal E_\ell.
}
\tag{E4-37/E4-38}
$$

Robust propagation and tightening are also maintained without weakening:

$$
\boxed{
[A(\rho,G)+B_a(\rho,G)L_\ell]\mathcal E_\ell
\oplus\mathcal D_\ell
\subseteq\mathcal E_{\ell+1}.
}
\tag{E4-39}
$$

$$
\boxed{
\bar x_\ell\in\mathcal X_\ell\ominus\mathcal E_\ell,
\qquad
\bar a_\ell\in\mathcal A_\ell\ominus L_\ell\mathcal E_\ell.
}
\tag{E4-40/E4-41}
$$

The terminal contractual family is also maintained:

$$
\boxed{
A_{cl}(\rho)\mathcal X_f^{(r)}\oplus\mathcal D
\subseteq\mathcal X_f^{((r+1)\bmod M_p)}.
}
\tag{E4-42}
$$

### 8.1 Least-restrictive move blocking

Instead of `H n_a` independent action variable, a low-dimensional vector `v` is defined:

$$
\boxed{
\bar{\mathbf a}=B_{MB}\mathbf v,
\qquad
n_v\ll Hn_a.
}
\tag{E4-42a}
$$

`B_MB` is selected from a family that maintains a strong capability/invariant domain; move-blocking is merely a reduction in dimension and should not exclude hard constraints. This selection is consistent with Gondhalekar and Imura's conclusions about least-restrictive move blocking [R19].

### 8.2 Warm start

The previous solution is to shift:

$$
\boxed{
\mathbf v_k^{0}
=
Shift(\mathbf v_{k-1}^{*},\phi_k,G_k).
}
\tag{E4-42b}
$$

If phase/topology has been changed, warm start is used only when the validity map allows.

### 8.3 Bounded QP solve

The online problem should be convex small-QP/LP. Solver can be active-set or operator-splitting [R15-R18]:

$$
\boxed{
\mathbf v_k^*
=
\arg\min_{\mathbf v}
\frac12\mathbf v^TH_k\mathbf v+q_k^T\mathbf v,
\quad
l_k\le A_k\mathbf v\le u_k.
}
\tag{E4-42c}
$$

Accept output solver only if:

$$
\boxed{
V_{QP,k}
=
\mathbf1[
Feasible_k=1
\land r_{prim}\le\epsilon_p
\land r_{dual}\le\epsilon_d
\land Gap_k\le\epsilon_{opt}
].
}
\tag{E4-42d}
$$

If the deadline arrives but there is a feasible incumbent with contractual bounds, that candidate can be **feasible-but-suboptimal** for the next steps; but the `verified` tag is still dependent on Section 15. If there is no feasible incumbent, the candidate will not be generated.

### 8.4 Real-time iteration interpretation

In the case of small variations between invocations, a limited update with warm start is engineering-wise equivalent to real-time iteration/continuation; RTI literature suggests that the online optimization approach can be refine per sample and have a bound on loss of optimality [R20]. In v2, RTI is not allowed to pass through the facility/safety gate.

---

# 9. Hybrid Square-Root UQ: Affine-by-Default, Cubature-on-Event

In the previous version, SR-cubature was implemented with `2n_u` propagation for each step. This method is valid [R5], but when the main predictor is qLPV/affine, running cubature on all scenarios×horizon creates unnecessary costs.

### 9.1 Default path: exact/first-order moment recursion on qLPV

For fixed/obvious scheduling in step `\ell`:

$$
\boxed{
\mu_{\ell+1}
=A_\ell\mu_\ell+B_{a,\ell}a_\ell+B_{d,\ell}\mu_{d,\ell}+b_\ell.
}
\tag{E4-43v2}
$$

And:

$$
\boxed{
\Sigma_{\ell+1}
=A_\ell\Sigma_\ell A_\ell^T
+B_{d,\ell}\Sigma_{d,\ell}B_{d,\ell}^T
+Q_\ell
+\Sigma_{model,\ell}.
}
\tag{E4-44v2}
$$

For numerical stability, the square-root factor directly propagates:

$$
\boxed{
S_{\ell+1}
=
\operatorname{tria}
\left[
A_\ell S_\ell,
B_{d,\ell}S_{d,\ell},
S_{Q,\ell},
S_{model,\ell}
\right].
}
\tag{E4-45v2}
$$

This path does not generate any cubature points.

### 9.2 Nonlinearity / envelope indicator

$$
\boxed{
\kappa_{nl,k}
=
\max\left(
\frac{\|r_{ROM}\|}{\epsilon_{ROM}},
\frac{\|\Delta\rho\|_{D_\rho}}{\epsilon_\rho},
\frac{\|\Delta f_{nl}\|}{\epsilon_{nl}}
\right).
}
\tag{E4-46v2}
$$

### 9.3 SR-cubature only on nonlinear event

$$
\boxed{
E_{CKF,k}
=
\mathbf1[\kappa_{nl,k}>1\ \vee\ nearSafetyBoundary_k=1].
}
\tag{E4-47v2}
$$

Only in this case, the existing cubature formula is maintained and applied in the active uncertain subspace:

$$
\boxed{
Z_j=m+S\xi_j,
\qquad
\xi_j=\pm\sqrt{n_u}e_j,
\qquad
j=1,\ldots,n_u.
}
\tag{E4-48v2}
$$

$$
\boxed{
Y_j=f_E(Z_j,a,\rho,G),
\quad
m^+=\frac{1}{2n_u}\sum_jY_j,
\quad
S^+=\operatorname{tria}[\{(Y_j-m^+)/\sqrt{2n_u}\}_j,S_Q].
}
\tag{E4-49}
$$

### 9.4 Conservative inflation

When affine path is used, model-form discrepancy is added to the covariance with `\Sigma_model` and certificate error bound; stylization should not make uncertainty optimistic:

$$
\boxed{
\Sigma_{model,k}
\succeq
\operatorname{Cov}(e_{ROM/LPV}\mid\mathcal E_{valid}).
}
\tag{E4-49a}
$$

**Objective:** UQ quality is maintained, but `2n_u` propagation pays only when the nonlinear indicator really justifies it. qLPV/LPV has been formally investigated for converting nonlinear control problem into small QP/tube structures [R2,R3].

---

# 10. Incremental Lightweight WLS Center of Consistency

The definition of CoC and its objective does not change:

$$
\boxed{z_i=h_i(\widehat X_i).}
\tag{E4-50}
$$

$$
\boxed{
\widehat C^*
=
\arg\min_c
\left[
\sum_i\widehat w_i\|z_i-H_ic\|_{\Omega_i}^2
+
\sum_{(i,j)\in E}\lambda_{ij}\|L_{ij}c-b_{ij}\|^2
\right].
}
\tag{E4-51}
$$

$$
\boxed{
M_C
=
\sum_i\widehat w_iH_i^T\Omega_iH_i
+
\sum_{ij}\lambda_{ij}L_{ij}^TL_{ij},
\qquad
b_C
=
\sum_i\widehat w_iH_i^T\Omega_i z_i
+
\sum_{ij}\lambda_{ij}L_{ij}^Tb_{ij}.
}
\tag{E4-52/E4-53}
$$

And `\widehat C^*` is calculated with solve, not explicit inverse:

$$
\boxed{M_C\widehat C^*=b_C.}
\tag{E4-54}
$$

`J_C`, residual and margin are also retained:

$$
\boxed{
\widehat J_C
=
\sum_i\widehat w_i\|z_i-H_i\widehat C^*\|_{\Omega_i}^{2}
+
\sum_{ij}\lambda_{ij}\|r_{ij}\|^2,
\quad
\rho_{ij}=\|r_{ij}\|/\epsilon_{ij},
\quad
\widehat\mu=1-\max_{ij}\rho_{ij}.
}
\tag{E4-55/E4-57}
$$

### Change v2: Factorization Reuse

If topology and sparsity pattern are constant, the previous factorization is reused:

$$
\boxed{
M_{C,k}
=M_{C,k-1}+\sum_{r=1}^{q_k}\sigma_r u_ru_r^T,
\qquad q_k\ll n_C.
}
\tag{E4-57a}
$$

Cholesky/LDL rank update/downdate takes the place of complete factorization. Complete factorization is only necessary when:

$$
\boxed{
E_{refac}=1
\iff
G_k\ne G_{k-1}
\vee Cond(M_C)>\kappa_{max}
\vee update\_failure.
}
\tag{E4-57b}
$$

For the N-Twin, centralized small WLS network remains low-cost; networked WLS literature suggests matrix structures can be exploited for rapid convergence [R11].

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

The normalization and definition of Pareto remain unchanged:

$$
\boxed{
\widetilde J_{m,s}
=
\frac{J_{m,s}-J_m^{lo}}{J_m^{hi}-J_m^{lo}+\varepsilon_J}.
}
\tag{E4-70}
$$

$$
\boxed{
\mathcal P^*
=ND\{\widetilde{\mathbf J}_s:F_s=1,\widehat P_{viol,s}\le\alpha_{risk}\}.
}
\tag{E4-71}
$$

### 13.1 Offline explicit regions

$$
\boxed{
\theta\in\mathcal R_r
\Longrightarrow
a^{(r)}(\theta)=F_r\theta+g_r.
}
\tag{E4-72}
$$

This section is retained from the previous structure and is compatible with the multiobjective explicit MPC [R8].

### 13.2 Online bounded lookup

Instead of building/sorting the big front at each tick:

$$
\boxed{
\mathcal C_{MO,k}
=
Lookup_{K_P}(\theta_k,\phi_k,G_k),
\qquad K_P\le K_P^{max}.
}
\tag{E4-72a}
$$

Only new or changed candidates enter the small non-dominance set:

$$
\boxed{
\mathcal P_k^*
=ND_{inc}(\mathcal P_{k-1}^{shift}\cup\mathcal C_{MO,k}).
}
\tag{E4-72b}
$$

If region lookup is not valid, a small QP/LP bounded is executed; evolutionary search online, GA/NSGA-II or unbounded Pareto sweep is not allowed.

**Objective:** Multi-objective semantic and Pareto are completely preserved, but online complexity is limited to lookup + few comparisons.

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

# 15. Certified Multi-Fidelity Verification: Full-Fidelity Origin, Event-Triggered Execution

This is the key change section of v2. In the previous version, `top-k` full-fidelity would have dominated bottleneck in any invocation. v2 implements the multifidelity principle as **certificate-based and fail-closed**: low-fidelity/ROM is for speedup, but high-fidelity remains the ultimate source of validation [R13,R21,R22].

## 15.1 Shortlist before verification

The shortlist definition is retained:

$$
\boxed{
\mathcal C_{pre}
=
Select_{k_{pre}}
\left(
\mathcal P^*
\cap
\{s:e_{ROM,s}\le\epsilon_{ROM}\}
\right),
\qquad k_{pre}\le k_{pre}^{max}.
}
\tag{E4-79}
$$

## 15.2 Full-Fidelity Verification Certificate

Any actual full-fidelity execution that is successful will generate the following certificate:

$$
\boxed{
\mathcal Z_j^{FF}
=
\{
cert_j,
\phi_j,
\mathcal E_j^{x},
\mathcal E_j^{a},
\mathcal E_j^{d},
\mathcal E_j^{\rho},
h_{model,j},h_{param,j},h_{climate,j},h_{map,j},
\epsilon_{ROM,j},\epsilon_{J,j},
J_{C,j}^{max},\mu_j^{min},\alpha_{risk,j},
\tau_j^{fresh},
h_{FF,j}
\}.
}
\tag{E4-79a}
$$

`h_FF,j` is created only when the actual co-simulation/full-fidelity has been performed:

$$
\boxed{
\widehat\Xi_{s,0:H}^{FF}
=
\mathcal F_{FF}(\Xi_k,\mathcal S_s).
}
\tag{E4-80}
$$

And the main validation continues to include feasibility/risk/objective/CoC:

$$
\boxed{
V_s^{FF,current}
=
\mathbf1[
F_s^{FF}=1
\land P_{viol,s}^{FF}\le\alpha_{risk}
\land\|\mathbf J_s^{FF}-\mathbf J_s^{ROM}\|_D\le\epsilon_J
\land\max_\ell J_{C,s,\ell}^{FF}\le J_C^{max}
\land\min_\ell\mu_{s,\ell}^{FF}\ge\mu_{min}
].
}
\tag{E4-81/E4-82}
$$

## 15.3 Phase Capability Gate

phase is extracted from `\chi_k` and no new top-level input is added:

$$
\boxed{\phi_k=Phase(\chi_k).}
\tag{E4-82a}
$$

Capability sets are made only from certificates of full-fidelity origin:

$$
\boxed{
\mathbb{Cap}_{4}^{FF}
=
\{\phi:\exists\mathcal Z_j^{FF}\;\text{with}\;\phi_j=\phi\land V_j^{FF,current}=1\}.
}
\tag{E4-82b}
$$

So:

$$
\boxed{
\phi_k\notin\mathbb{Cap}_{4}^{FF}
\Longrightarrow
\mathcal C_{k,\phi}^{verified}=\varnothing.
}
\tag{E4-82c}
$$

This rule prevents artificial `verified` for phases where L4 has not actually validate.

## 15.4 Certificate reuse gate

An existing certificate can only be reused if **all** of the following conditions are in place. The `scenario_id` and `candidate_id` executable identifiers are merely proofs and do not enter in eligibility; reproduction of the same physical scenario with the new identifier should be measured based on `scenario_semantics_hash` and physical envelopes, not the temporary identity of the generator. Legacy certificates without `scenario_semantics_hash` can only be reused with the exact legacy signature and are not automatically broaden.

$$
\boxed{
\begin{aligned}
V_{s,j}^{reuse}=\mathbf1[&
\phi_s=\phi_j
\land h_{model}=h_{model,j}
\land h_{param}=h_{param,j}\\
&\land h_{climate}=h_{climate,j}
\land h_{map}=h_{map,j}\\
&\land x_s\in\mathcal E_j^x
\land a_s\in\mathcal E_j^a
\land d_s\in\mathcal E_j^d
\land\rho_s\in\mathcal E_j^\rho\\
&\land e_{ROM,s}\le\epsilon_{ROM,j}
\land\widehat J_{C,s}^{ub}\le J_{C,j}^{max}
\land\widehat\mu_s^{lb}\ge\mu_j^{min}\\
&\land \widehat P_{viol,s}^{ub}\le\alpha_{risk,j}
\land age(\mathcal Z_j^{FF})\le\tau_j^{fresh}
].
\end{aligned}
}
\tag{E4-82d}
$$

Upper/lower bounds should be conservative:

$$
\boxed{
\widehat J_C^{ub}=\widehat J_C+\Delta J_C^{model},
\qquad
\widehat\mu^{lb}=\widehat\mu-\Delta\mu^{model},
\qquad
\widehat P_{viol}^{ub}=\widehat P_{viol}+\Delta P^{model}.
}
\tag{E4-82e}
$$

## 15.5 Final verification semantics

$$
\boxed{
V_s^{FF}
=
V_s^{FF,current}
\vee
\left(
\exists j:V_{s,j}^{reuse}=1
\land Origin(\mathcal Z_j)=FF
\right).
}
\tag{E4-82f}
$$

So `certificate reuse` does not mean surrogate-only validation; the certificate is bound to a real traceable FF execution.

## 15.6 Event-triggered high-fidelity

Full-fidelity is performed only when at least one of these events occurs:

$$
\boxed{
\begin{aligned}
E_{FF,k}=1\iff{}&
NoValidCert
\vee PhaseChangeWithoutCert
\vee ModelHashChange
\vee TopologyChange\\
&\vee EnvelopeExit
\vee NearHardConstraint
\vee UQGrowth
\vee ROMResidualHigh\\
&\vee CertificateExpired
\vee PeriodicAuditDue.
\end{aligned}
}
\tag{E4-82g}
$$

`PeriodicAuditDue` must be bounded/configurable and does not replace safety events.

## 15.7 if budget is not enough for FF

$$
\boxed{
E_{FF,k}=1
\land T_{rem}<T_{FF}^{wcet}
\Longrightarrow
V_s^{FF}=0
\quad\text{for any candidate without a valid reusable certificate}.
}
\tag{E4-82h}
$$

There is no downgrade from `verified` to "almost verified". Layer 4 can give Pareto/ROM prediction, but `\mathcal C^{verified}` is left blank for that candidate.

**Computational result:** In known regions that are Offline/previously covered with FF, online verification is reduced to hash/envelope/residential checks; high-fidelity is paid only when exiting region or changing context. This philosophy is exactly consistent with model-management in multifidelity [R13,R21,R22].

---

# 16. Candidate Registry and Provenance

The existing provenance structure is maintained:

$$
\boxed{
\pi_s
=
\{v_k,t_k,id_s,id_{scenario},h_k,h_{model},h_{param},h_{solver},h_{result}\}.
}
\tag{E4-83}
$$

and signature:

$$
\boxed{
h_s
=\mathscr H(h_k\Vert id_s\Vert h_{model}\Vert h_{param}\Vert h_{solver}\Vert h_{result}).
}
\tag{E4-84}
$$

v2 just adds metadata verification in `\Pi_k`, without changing top-level output:

$$
\boxed{
\pi_s^{v2}
=
\pi_s\cup
\{verification\_origin,cert\_id,h_{FF},phase,validity\_envelope,deadline\_status\}.
}
\tag{E4-84a}
$$

`verification_origin` is just one of the following values:

$$
\boxed{
verification\_origin\in
\{FF\_CURRENT,FF\_CERT\_REUSE,UNVERIFIED\}.
}
\tag{E4-84b}
$$

The Semantic Candidate record is maintained:

$$
\boxed{
\mathcal R_s
=
\{\widehat\Xi_{s,0:H},\Sigma_{s,0:H},\mathbf J_s,F_s,P_{viol,s},V_s^{FF},\pi_s^{v2},h_s\}.
}
\tag{E4-85}
$$

### Fast-path provenance policy

In fast path, only `\pi_s^{v2}` and rolling hash are written in memory. JSON/HTML/CSV serialization, compression, and large history flush should not be done in the critical compute path:

$$
\boxed{
h_{roll,k}=\mathscr H(h_{roll,k-1}\Vert h_s\Vert v_k\Vert t_k).
}
\tag{E4-85a}
$$

This change does not reduce auditability; it only leaves heavy representation to the writer outside the critical section. provenance and hash-based workflow signatures for reproducibility have been reported in the official literature [R23,R24].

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

# 19. Official Bounded-Compute and Multi-Rate Policy for UAV Edge

Complexity parameters still have a definite ceiling:

$$
\boxed{
H\le H_{max},\quad
N_R\le N_R^{max},\quad
n_u\le n_u^{max},\quad
|\mathcal G^{reach}|\le N_G^{max},\quad
r\le r_{ROM}^{max},\quad
m\le m_{DEIM}^{max},\quad
k_{pre}\le k_{pre}^{max}.
}
\tag{E4-90}
$$

v2 defines a load reduction hierarchy:

$$
\boxed{
\mathfrak L_{deg}
=
\big[
N_R\downarrow,
H\downarrow,
n_u\downarrow,
K_P\downarrow,
\text{reuse factors},
\text{ROM screening}\uparrow
\big].
}
\tag{E4-91}
$$

However, none of the following criteria can be undermined:

$$
\boxed{
\{g^{safety},J_C^{max},\mu_{min},V_i^{min},\alpha_{risk},V_{snap},V_{cert},\mathbb{Cap}_4^{FF}\}
\quad\text{immutable under CPU pressure}.
}
\tag{E4-92}
$$

## 19.1 Fast path

$$
\boxed{
FastPath_{4}
=
Hash+DFA+ScenarioLookup+Beta/RLS_{once}
+WarmQP+SR\!\!\text{-}UQ+IncWLS+ParetoLookup+ROM+CertGate.
}
\tag{E4-92a}
$$

## 19.2 Verification path

$$
\boxed{
VerifyPath_{4}
=
FF\_CURRENT+CertificateBuild/Audit,
\quad\text{only when }E_{FF}=1.
}
\tag{E4-92b}
$$

## 19.3 Quality monotonicity

Lightening is allowed only when the upper-bound risk/error is considered worse or equal to reality:

$$
\boxed{
\widehat Risk^{used}\ge\widehat Risk^{nominal},
\qquad
\widehat Unc^{used}\succeq\widehat Unc^{nominal}
\quad\text{under approximation/degradation}.
}
\tag{E4-92c}
$$

This means that the reduction in computing should not result in an optimal safety assessment.

## 19.4 Claim rule

Layer 4 can only be declared `10Hz-capable` after benchmarking on the hardware target:

$$
\boxed{
C_{10Hz}^{L4}
=
\mathbf1[P99(T_4^{fast})\le T_{4,B}^{fast}\land MissRate=0\ \text{in qualification suite}].
}
\tag{E4-92d}
$$

Formalism enables speed, but without measuring WCET/P99 on Edge, no 10 Hz claims would be made prior.

---

# 20. Segmentation Offline / Online

To maintain quality and move heavy workloads where deadline does not have, v2 requires this segmentation.

## 20.1 Offline / preparation

$$
\boxed{
\begin{aligned}
Offline=\{&
LPV\ vertices,
DFA\ topology,
tube/terminal\ sets,
scenario\ reduction+codebook,\\
& POD/DEIM\ bases,
explicit\ Pareto\ regions,
normalization\ bounds,
validity\ envelopes,\\
& solver\ structure/codegen,
move\!\!\text{-}blocking\ maps,
WCET\ profiles,\\
& full\!\!\text{-}fidelity\ certificate\ bank,
phase\ capability\ map
\}.
\end{aligned}
}
\tag{E4-93}
$$

The offline certificate bank only accepts certificates that are actually `FF_CURRENT` and have full provenance/hash.

## 20.2 Online fast path

$$
\boxed{
\begin{aligned}
Online_{fast}=\{&
Hash,
DFA/phase\ lookup,
scenario\ codebook,
Beta/RLS\ once,\\
& warm\ small\ QP,
move\ blocking,
SR\ covariance,
small\ incremental\ WLS,\\
& chance/hard\ tests,
PWA/Pareto\ lookup,
ROM,
certificate\ gate,
minimal\ provenance
\}.
\end{aligned}
}
\tag{E4-94}
$$

## 20.3 Online verification events

$$
\boxed{
Online_{verify}
=
\{top\!\!\text{-}k\ FF\ only\ on\ E_{FF},\ certificate\ refresh/audit\}.
}
\tag{E4-94a}
$$

This separation is compatible with embedded/fast MPC: exploit structure, warm start and precomputation can dramatically reduce online time [R14-R18], while multifidelity keeps the high-fidelity management model for accuracy/validation [R13,R21,R22].

---

# 21. Invariants Official Adoption Implementation

The implementation of Layer 4 v2 is conformant only when:

$$
\boxed{
\begin{aligned}
\mathfrak C_{L4,v2}={}&
C_{atomic}
\land C_{bounded}
\land C_{deadline}
\land C_{coupled}
\land C_{UQ}\\
&\land C_{network}
\land C_{chance}
\land C_{Pareto}
\land C_{ROM-valid}\\
&\land C_{FF-origin}
\land C_{cert-envelope}
\land C_{phase-capability}\\
&\land C_{trace}
\land C_{no-commit}
\land C_{IO-compat}.
\end{aligned}
}
\tag{E4-95}
$$

Definitions:

- `C_atomic`: All scenes start with a snapshot/hash/version.
- `C_bounded`: workload does not exceed approximately `H,N_R,n_u,N_G,k_pre` and CPU/energy budgets and **incremental per-invocation working-set memory**; absolute/historical RSS of the entire TDOC process is diagnostic only and should not be charged as `M_L4`.
- `C_deadline`: Fast path deadline-aware and overrun does not produce artificially verified output.
- `C_coupled`: Twins are not predicted independently of `K,G,\Phi`.
- `C_UQ`: Uncertainty in Horizon propagate and approximation does not cause under-estimation.
- `C_network`: `W,K,G,C^*,J_C,\mu` is maintained in future state.
- `C_chance`: Probability of violation is controlled.
- `C_Pareto`: Multi-objective trade-off is maintained.
- `C_ROM-valid`: ROM can only be used in validity envelope; out-of-envelope candidate cannot be rejected with ROM.
- `C_FF-origin`: Each `verified=true` must be connected to the actual full-fidelity execution of the actual FF origin.
- `C_cert-envelope`: reuse is allowed only in the same phase/model/epoch and trust envelope.
- `C_phase-capability`: Phase without FF capability will never produce `verified`.
- `C_trace`: Verification origin/certificate/model/scenario/solver can be tracked.
- `C_no-commit`: Layer 4 does not perform any activity/network commit.
- `C_IO-compat`: `\mathcal I_{4,k}^{E}` and `\mathcal Y_{4,k}^{E}` top-level remain exactly compatible with the previous contract.

### Compatibility assertion

$$
\boxed{
Schema(\mathcal I_{4}^{v2})=Schema(\mathcal I_{4}^{v1}),
\qquad
Schema(\mathcal Y_{4}^{v2})=Schema(\mathcal Y_{4}^{v1}).
}
\tag{E4-95a}
$$

The new v2 metadata is only placed inside `\Pi_k`/provenance, and does not impose a new mandatory field on Layer 5 consumers.

---

# 22. Compressed Final Form

V2 formalism in a hybrid relationship:

$$
\boxed{
\begin{aligned}
\mathcal Y_{4,k}^{E}
={}&
\mathcal P_R^{rolling}
\circ
(\mathcal M_{MF}^{cert}\!+\!\mathcal V_{FF}^{event})
\circ
\mathcal R_{POD-DEIM}\\
&\circ
\mathcal M_{Explicit-Pareto}^{lookup}
\circ
\mathcal F_{Chance}
\circ
\mathcal C_{WLS-CoC}^{inc}\\
&\circ
\mathcal U_{SR}^{affine/event\!\!\text{-}cubature}
\circ
\mathcal T_{Periodic-Tube}^{move\!\!\text{-}blocked}
\circ
\mathcal P_{qLPV}^{warm}\\
&\circ
(\mathcal T_{Beta-W}^{once},\mathcal T_{FF-RLS-K}^{once})
\circ
\mathcal R_{Scenario}^{codebook}
\circ
\mathcal D_{DFA}
\circ
\mathcal V_{Hash}
(\mathcal I_{4,k}^{E}).
\end{aligned}
}
\tag{E4-96}
$$

In the language of architecture:

$$
\boxed{
\begin{aligned}
\text{Trusted L3 Snapshot}
&\rightarrow\text{Bounded Scenario/Topology Lookup}\\
&\rightarrow\text{Warm qLPV/Tube Prediction}\\
&\rightarrow\text{Square-Root UQ + Incremental CoC}\\
&\rightarrow\text{Chance-Safe Explicit Pareto}\\
&\rightarrow\text{ROM Screening}\\
&\rightarrow\text{FF-Certificate Gate}\\
&\rightarrow
\begin{cases}
\text{reuse real FF certificate},&V_{reuse}=1,\\
\text{event-triggered FF},&E_{FF}=1\land budget,\\
\text{UNVERIFIED/fail-closed},&\text{otherwise}
\end{cases}\\
&\rightarrow\text{Traceable Layer-4 Output}.
\end{aligned}
}
\tag{E4-97}
$$

### The result of the design

v2 does not remove any fundamental functionality of Layer 4. The stylization comes from seven sources:

1. scanario reduction offline and lookup online;
2. Beta/RLS only once per invocation;
3. warm-start + move-blocking for qLPV/tube QP;
4. square-root affine covariance rather than permanent cubature;
5. incremental/factorization-reuse for CoC;
6. explicit/PWA Pareto lookup;
7. **full-fidelity certificate reuse with event-triggered refresh** instead of mandatory full-fidelity per tick.

But quality gates remain the same: hard safety, chance risk, CoC margin, uncertainty conservatism, ROM validity, full-fidelity origin, phase capacity, and provenance.

---

# Main scientific sources and basis of v2 review

**[R1]** Y. Lu, Y. Arkun, “Quasi-Min-Max MPC algorithms for LPV systems,” *Automatica*, 36(4), 527–540, 2000. DOI: `10.1016/S0005-1098(99)00176-4`.

**[R2]** M. M. Morato, J. E. Normey-Rico, O. Sename, “Model predictive control design for linear parameter varying systems: A survey,” *Annual Reviews in Control*, 49, 64–80, 2020. DOI: `10.1016/j.arcontrol.2020.04.016`.

**[R3]** H. S. Abbas, “Linear parameter-varying model predictive control for nonlinear systems using general polytopic tubes,” *Automatica*, 160, 111432, 2024. DOI: `10.1016/j.automatica.2023.111432`.

**[R4]** J. Hanema, M. Lazar, R. Tóth, “Stabilizing tube-based model predictive control: Terminal set and cost construction for LPV systems,” *Automatica*, 85, 137–144, 2017. DOI: `10.1016/j.automatica.2017.07.046`.

**[R5]** I. Arasaratnam, S. Haykin, “Cubature Kalman Filters,” *IEEE Transactions on Automatic Control*, 54(6), 1254–1269, 2009. DOI: `10.1109/TAC.2009.2019800`.

**[R6]** G. C. Calafiore, L. Fagiano, “Stochastic model predictive control of LPV systems via scenario optimization,” *Automatica*, 49(6), 1861–1866, 2013. DOI: `10.1016/j.automatica.2013.02.060`.

**[R7]** G. Schildbach, L. Fagiano, C. Frei, M. Morari, “The scenario approach for stochastic model predictive control with bounds on closed-loop constraint violations,” *Automatica*, 50(12), 3009–3018, 2014. DOI: `10.1016/j.automatica.2014.10.035`.

**[R8]** A. Bemporad, D. Muñoz de la Peña, “Multiobjective model predictive control,” *Automatica*, 45(12), 2823–2830, 2009. DOI: `10.1016/j.automatica.2009.09.032`.

**[R9]** K. Kobayashi, J.-i. Imura, “Deterministic finite automata representation for model predictive control of hybrid systems,” *Journal of Process Control*, 22(9), 1670–1680, 2012. DOI: `10.1016/j.jprocont.2012.07.003`.

**[R10]** J. Dupačová, N. Gröwe-Kuska, W. Römisch, “Scenario reduction in stochastic programming,” *Mathematical Programming*, 95, 493–511, 2003. DOI: `10.1007/s10107-002-0331-0`.

**[R11]** D. E. Marelli, M. Fu, “Distributed weighted least-squares estimation with fast convergence for large-scale systems,” *Automatica*, 51, 27–39, 2015. DOI: `10.1016/j.automatica.2014.10.077`.

**[R12]** V. B. Nguyen, S. B. Q. Tran, S. A. Khan, J. Rong, J. Lou, “POD-DEIM model order reduction technique for model predictive control in continuous chemical processing,” *Computers & Chemical Engineering*, 133, 106638, 2020. DOI: `10.1016/j.compchemeng.2019.106638`.

**[R13]** B. Peherstorfer, K. Willcox, M. Gunzburger, “Survey of Multifidelity Methods in Uncertainty Propagation, Inference, and Optimization,” *SIAM Review*, 60(3), 550–591, 2018. DOI: `10.1137/16M1082469`.

**[R14]** D. K. M. Kufoalor et al., “Automatically generated embedded model predictive control: Moving an industrial PC-based MPC to an embedded platform,” *Optimal Control Applications and Methods*, 36(5), 705–727, 2015. DOI: `10.1002/oca.2182`.

**[R15]** Y. Wang, S. Boyd, “Fast Model Predictive Control Using Online Optimization,” *IEEE Transactions on Control Systems Technology*, 18(2), 267–278, 2010. DOI: `10.1109/TCST.2009.2017934`.

**[R16]** H. J. Ferreau, H. G. Bock, M. Diehl, “An online active set strategy to overcome the limitations of explicit MPC,” *International Journal of Robust and Nonlinear Control*, 18(8), 816–830, 2008. DOI: `10.1002/rnc.1251`.

**[R17]** H. J. Ferreau, C. Kirches, A. Potschka, H. G. Bock, M. Diehl, “qpOASES: a parametric active-set algorithm for quadratic programming,” *Mathematical Programming Computation*, 6(4), 327–363, 2014. DOI: `10.1007/s12532-014-0071-1`.

**[R18]** B. Stellato, G. Banjac, P. Goulart, A. Bemporad, S. Boyd, “OSQP: an operator splitting solver for quadratic programs,” *Mathematical Programming Computation*, 12(4), 637–672, 2020. DOI: `10.1007/s12532-020-00179-2`.

**[R19]** R. Gondhalekar, J.-i. Imura, “Least-restrictive move-blocking model predictive control,” *Automatica*, 46(7), 1234–1240, 2010. DOI: `10.1016/j.automatica.2010.04.010`.

**[R20]** M. Diehl, H. G. Bock, J. P. Schlöder, “A Real-Time Iteration Scheme for Nonlinear Optimization in Optimal Feedback Control,” *SIAM Journal on Control and Optimization*, 43(5), 1714–1736, 2005. DOI: `10.1137/S0363012902400713`.

**[R21]** N. M. Alexandrov, J. E. Dennis Jr., R. M. Lewis, V. Torczon, “A trust-region framework for managing the use of approximation models in optimization,” *Structural and Multidisciplinary Optimization*, 15(1), 16–23, 1998. DOI: `10.1007/BF01197433`.

**[R22]** B. Peherstorfer, K. Willcox, M. Gunzburger, “Optimal Model Management for Multifidelity Monte Carlo Estimation,” *SIAM Journal on Scientific Computing*, 38(5), A3163–A3194, 2016. DOI: `10.1137/15M1046472`.

**[R23]** N. J. Pritchard, A. Wicenec, “Formal definition and implementation of reproducibility tenets for computational workflows,” *Future Generation Computer Systems*, 166, 107684, 2025. DOI: `10.1016/j.future.2024.107684`.

**[R24]** L. Moreau et al., “The Open Provenance Model core specification (v1.1),” *Future Generation Computer Systems*, 27(6), 743–756, 2011.

---

# Summing up the change relative to `Formalism_layer4.md`

- **Top-level input and output contract has not been changed.**
- qLPV/tube, UQ, CoC, hard/chance constraints, multi-objective/Pareto, ROM, full-fidelity and provenance are not excluded.
- Duplicate calculations are scenario/trust/coupling/UQ/CoC/Pareto bound or amortized.
- full-fidelity has gone from "mandatory per invocation" to "FF-origin certificate + event-triggered refresh".
- Certificate reuse is only valid in phase/model/epoch/envelope and with conservative bounds.
- Phase lacking full-fidelity capability will never produce a verified candidate.
- Deadline miss or lack of funding only reduces complexity; safety/validity/risk thresholds are not weakened.
- This document considers lightweight a benchmarkable property, not a claim without WCET/P99 measurement.

---

# Executive Extension 2026-09-22: EP-CMF and Under Two Seconds Contract

Final implementation in addition to certificate Positive, One `Layer4-FF-rejection-certificate-v2` It has a. this certificate Just from `ATTEMPTED_AND_REJECTED` It is made real; digest Semantic and run-independent It phase/time/model/parameter/map/climate And the full contract candidate/scenario the Exactly bind It does, tolerance It does not and authority It `reject_only_never_verified` is. snapshot hash and registry paththe Possession of run-id They do not enter the identity. reuse It replay It removes duplicates but outputs `NOT_ATTEMPTED` and unverified Keeps; So there is no fresh route to `verified=true` It does not create.

In the final acceptance implementation, the positive certificate is also limited from the envelope-authority to **exact semantic replay**: phase/time, model/parameter/map/climate, scenario semantics, initial state, and the entire action sequence must be exactly the same as the stable `FF_CURRENT` record. Previous envelopes are only diagnostic metadata and do not have the authority to generate `verified=true`; thus, changing even `1e-12` in the action will cause cache miss and run current FF.

The certificate bank is indexed with the `(phase, model_hash, parameter_hash, context_signature)` key and the issuance readback reads only the new `fsync` record, not the entire history. The gzip archive of complete candidates has also been removed from critical invocation and moved to `Layer4Adapter.close()`; safety certificates are excluded from this defer.

The TDOC execution contract is `T_L4_boundary < 2 s` and applies to `configs/tdoc.yaml`. Compliance claims are allowed only when the maximum of all cycles of a complete mission is under two seconds, `C_FF_audit_complete=true` remains, and no late output is consumed. The independent description of this revision and terminal schedule is contained in `doc/Formalisms_specialized_architectures/Formalism_layer4_v2.md` and `TDOC_TERMINAL_SCHEDULE_CONTRACT_FA.md` documents.
