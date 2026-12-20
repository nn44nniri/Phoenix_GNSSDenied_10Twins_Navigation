<div dir="ltr">

# Complete formalism of 5 layer in a multitwin dynamic network approach with shared compatibility center

** Document Name:** `TDDT_Dynamic_NTwin_Layer5_details_FA_v20260811_0953.md`  
** Language:** Persian  
**Layer:** `Layer 5 — Decision / Recommendation / Control Action`  
Dynamic N-Twin Network with Trans-Domain Center of Consistency  
**Base Source:** `TDDT_Dynamic_NTwin_Layer7_details_FA_v1.md` and TDDT Base Article

---

## 0. Purpose, scope and boundary of this document

In the base article, Layer 5 is the location of *decision, recommendation, or choice of control action*. Layer 4 generates and evaluates optimal/acceptable futures, scenarios, and options, but does not make the final execution decision; Layer 6 also executes only a command that has passed through Layer 5. In the multitwin dynamic network approach with the shared compatibility center, Layer 5's position does not change, but its decision-making criteria are developed to factor into the final decision, in addition to mission, performance, energy, risk, and uncertainty implications, the compatibility status and health of the N-Twin network.

The principle of Layer 5 architecture in this approach is:

$$
\boxed{
Layer~4
\rightarrow
Layer~5
\rightarrow
Layer~6,
\qquad
Layer~3/4
\not\rightarrow
Actuator
}
\tag{0}
$$

*Definition of variables and components:** In the relation (0), $Layer~4$ is the Prediction/What-if/Optimization layer, $Layer~5$ is the Decision/Recommendation/Control layer, $Layer~6$ is the actual execution environment and $Actuator$ is the physical operator; this relation states that the path to issue an executive order must pass through Layer 5.

The conceptual boundary of Layer 4 and Layer 5 is maintained as follows:

$$
\boxed{
Layer~4:\ \text{What can happen and which options are best?}
}
\tag{1}
$$

* Definition of variables and components: * In 1 relation, $Layer~4$ is a layer that generates and evaluates possible futures, feasible options, and optimal candidates, or Pareto.

$$
\boxed{
Layer~5:\ \text{Which option shall actually be executed?}
}
\tag{2}
$$

* Definition of variables and components: * In relation to 2, $Layer~5$ is a layer that selects from approved candidates the final option according to mission, risk, uncertainty, consistency, sustainability, policy and safety.

---

# 1. Layer 5 status relative to base article and new approach

In the basic article, the final decision should not be obtained only from local optimization of a domain; because the cost or risk of a domain may be transferred to other domains. Therefore, the decision function should meet multi-domain objectives such as performance, safety, energy, sustainability, cost, health, risk, uncertainty and control quality at the same time.

The base form of the multidomain objective function can be written as follows:

$$
\boxed{
J_{TD}
=
w_1J_{physical}
+
w_2J_{biological}
+
w_3J_{energy}
+
w_4J_{cyber}
+
w_5J_{economic}
+
w_6J_{environmental}
+
w_7J_{risk}
+
w_8J_{uncertainty}
}
\tag{3}
$$

*Definition of variables:** In relation to 3, $J_{TD}$ total trans-domain decision cost, $J_{physical}$ physical objective, $J_{biological}$ biological objective, $J_{energy}$ energy objective, $J_{cyber}$ cyber objective, $J_{economic}$ economic objective, $J_{environmental}$ environmental objective, $J_{risk}$ risk cost, $J_{uncertainty}$ uncertain cost and $w_1$ to $w_8$ are decision weights corresponding to these criteria.

The base decision is expressed as follows:

$$
\boxed{
u_{TD}^{*}
=
\arg\min_{u\in\mathcal U_{feasible}}
J_{TD}(u)
}
\tag{4}
$$

**Definition of variables:** In relation to (4), $u_{TD}^{*}$ is the optimal transdomain decision or action, $u$ is the decision option, $\mathcal U_{feasible}$ is the set of allowed decisions, and $J_{TD}(u)$ is the total transdomain cost for $u$.

In the general formalism of the basic article, risk and uncertainty can also be explicitly added to the decision function:

$$
\boxed{
u_{TD}^{*}(t)
=
\arg\min_{u\in\mathcal U_{feasible}}
\left[
\sum_{i=1}^{N}
w_i^{dec}(t)\,
J_i\!\left(STD(t),u\right)
+
\lambda_R R(t,u)
+
\lambda_U U(t,u)
\right]
}
\tag{5}
$$

**Definition of variables:** In relation to (5), $u_{TD}^{*}(t)$ Transdomain decision at time $t$, $\mathcal U_{feasible}$ Feasible decision set, $N$ Number of domains, $w_i^{dec}(t)$ Decision weight domain number $i$, $J_i(STD(t),u)$ Domain cost $i$ under shared state and decision $u$, $STD(t)$ Transdomain common state, $\lambda_R$ Risk weight, $R(t,u)$ Risk criterion, $\lambda_U$ Uncertainty weight and $U(t,u)$ criterion Uncertainty decision.

In the new approach, the role of Layer 5 is fixed, but the decision criterion develops:

$$
\boxed{
\text{Layer 5: Role = Unchanged, Decision Criteria = Extended}
}
\tag{6}
$$

* Definition of variables and components: * In the 6 relationship, $Layer~5$ remains the final decision selection layer, and $Decision~Criteria~Extended$ states that criteria for consistency, stability, network trust, and uncertainty are also added to the decision process.

---

# 2. Official Layer Definition 5

We define Layer 5 as follows:

$$
\boxed{
\mathcal L_5^{DNCC}
=
\left\langle
\mathcal I_5,
\mathcal C_5,
\mathcal G_5,
\mathcal M_5,
\mathcal R_5,
\mathcal H_5,
\mathcal S_5,
\mathcal D_5,
\mathcal A_5,
\mathcal O_5,
\mathcal P_5
\right\rangle
}
\tag{7}
$$

**Definition of variables:** In relation to (7), $\mathcal L_5^{DNCC}$ formalism Layer 5, $\mathcal I_5$ input from Layer 4 and upstream policies, $\mathcal C_5$ set decision candidates, $\mathcal G_5$ set acceptance gates, $\mathcal M_5$ multi-criteria decision mechanism, $\mathcal R_5$ risk/uncertainty-aware decision mechanism, $\mathcal H_5$ human-in-the-loop logic, $\mathcal S_5$ safety/fallback logic, $\mathcal D_5$ final decision object, $\mathcal A_5$ decision conversion to control action, $\mathcal O_5$ output for Layer 6 and $\mathcal P_5$ proof and audit trail.

The overall process of Layer 5 is:

$$
\boxed{
\mathcal I_5
\rightarrow
\mathcal C_5
\rightarrow
\mathcal G_5
\rightarrow
\mathcal M_5
\rightarrow
\mathcal R_5
\rightarrow
\mathcal H_5
\rightarrow
\mathcal S_5
\rightarrow
\mathcal D_5
\rightarrow
\mathcal A_5
\rightarrow
\mathcal O_5
}
\tag{8}
$$

**Definition of variables:** In relation to (8), $\mathcal I_5$ input Layer 5, $\mathcal C_5$ candidates, $\mathcal G_5$ qualification gates, $\mathcal M_5$ multi-criteria decision, $\mathcal R_5$ risk assessment and uncertainty, $\mathcal H_5$ human control, $\mathcal S_5$ safety/fallback, $\mathcal D_5$ final decision, $\mathcal A_5$ control-action synthesis and $\mathcal O_5$ output package are Layer 5.

---

# 3. The official contract of the Layer 5 input from Layer 4

The output of Layer 4 in the extended version is entered into Layer 5 as follows:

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
\tag{9}
$$

**Definition of variables:** In relation to (9), $\mathcal Y_{4,k}$ outputs Layer 4 in invocation number $k$, $\mathcal P_k^*$ Pareto front, $\mathcal C_k^{verified}$ set of verified candidates, $\mathcal T_k^{pred}$ predicted trajectories, $\mathcal R_k^{risk}$ risk profiles, $\mathcal U_k^{pred}$ unknown profiles, and $v_k$ snapshot is the basis for analysis.

The full Layer 5 input in addition to $\mathcal Y_{4,k}$ can include the decision policy and valid Layer 3.3 guidance:

$$
\boxed{
\mathcal I_{5,k}
=
\left\{
\mathcal Y_{4,k},
\Gamma_k,
\Theta_{5,k}^{policy},
M_k^{op},
t_k
\right\}
}
\tag{10}
$$

**Definition of variables:** In relation to (10), $\mathcal I_{5,k}$ input packet Layer 5, $\mathcal Y_{4,k}$ output Layer 4, $\Gamma_k$ valid guidance derived from Layer 3.3 loops, $\Theta_{5,k}^{policy}$ current decision policy, $M_k^{op}$ operating mode, and $t_k$ decision time.

Layer 5 should only accept candidates that are compatible with the current snapshot version:

$$
\boxed{
v(c)=v_k
}
\tag{11}
$$

**Definition of variables:** In relation to (11), $v(c)$ is the snapshot version recorded for candidate number $c$ and $v_k$ is the snapshot version of the current input Layer 4.

If the versions are not compatible, the candidate should be removed from the executive decision:

$$
\boxed{
v(c)\neq v_k
\Rightarrow
A_c^{version}=0
}
\tag{12}
$$

**Definition of variables:** In relation to (12), $v(c)$ is the candidate version, $v_k$ is the current snapshot version, and $A_c^{version}$ is the candidate acceptance index in terms of version consistency.

---

# 4. Standard package of each candidate

Each decision candidate must enter Layer 5 as an independent, traceable package:

$$
\boxed{
\mathcal C_{k,c}
=
\left\{
id_c,
\mathbf u_c,
\widehat{\Xi}_{c,0:H},
\Sigma_{c,0:H},
\mathbf J_c,
F_c,
P_{viol,c},
V_c^{full},
\widehat J_{C,c,0:H},
\widehat\mu_{c,0:H},
\pi_c,
v_c
\right\}
}
\tag{13}
$$

**Definition of variables:** In relation to (13), $\mathcal C_{k,c}$ candidate package $c$, $id_c$ candidate ID, $\mathbf u_c$ proposed action sequence, $\widehat{\Xi}_{c,0:H}$ predictive trajectory network state, $\Sigma_{c,0:H}$ trajectory covariance or uncertainty, $\mathbf J_c$ vector objectives, $F_c$ feasibility index, $P_{viol,c}$ contraint, $V_c^{full}$ full-model verification, $\widehat J_{C,c,0:H}$ trajectory network inconsistency, $\widehat\mu_{c,0:H}$ trajectory margin compatibility/sustainability, $\pi_c$ providence and $v_c$ snapshot candidate.

The initial Layer 5 candidate set is defined as:

$$
\boxed{
\mathcal C_{5,k}^{raw}
=
\mathcal P_k^*
\cup
\mathcal C_k^{verified}
}
\tag{14}
$$

**Definition of variables:** In relation to (14), $\mathcal C_{5,k}^{raw}$ is the set of raw candidates Layer 5, $\mathcal P_k^*$ is the set of Pareto fronts and $\mathcal C_k^{verified}$ is the set of full-model verified candidates in Layer 4.

In practical implementations, a member that is not verified should not be directly executed just because it is on the Pareto front; therefore, the final admissibility in Layer 5 is checked independently of being Pareto.

---

# 5. Primary Gate Candidate Qualification

Checks the first gate, feasibility and verification:

$$
\boxed{
A_c^{base}
=
\mathbf 1
\left[
F_c=1
\land
V_c^{full}=1
\land
v_c=v_k
\right]
}
\tag{15}
$$

**Definition of variables:** In relation to (15), $A_c^{base}$ is the basic qualification index of candidate, $\mathbf 1[\cdot]$ function indicator, $F_c$ capability, $V_c^{full}$ full-model verification, $v_c$ is the candidate version and $v_k$ is the current snapshot version.

The set of authorized base candidates:

$$
\boxed{
\mathcal C_{5,k}^{base}
=
\left\{
c\in\mathcal C_{5,k}^{raw}
\mid
A_c^{base}=1
\right\}
}
\tag{16}
$$

**Definition of variables:** In relation to (16), $\mathcal C_{5,k}^{base}$ is the set of accepted base candidates, $c$ is a candidate, $\mathcal C_{5,k}^{raw}$ is the set of raw candidates, and $A_c^{base}$ is the base qualification index.

---

# 6. Consistency and Stability as Hard Constraint

In the new approach, a decision that is great for a domain but leads the network to an incompatible state should not be accepted without an additional gate.

The upper limit of inconsistency in Horizon:

$$
\boxed{
J_{C,c}^{peak}
=
\max_{0\le\ell\le H}
\widehat J_{C,c,\ell}
}
\tag{17}
$$

**Definition of variables:** In relation to (17), $J_{C,c}^{peak}$ is the most inconsistency predicted candidate number $c$, $\widehat J_{C,c,\ell}$ network inconsistency in the $\ell$ and $H$ step of the prediction horizon.

Minimum network margin in Horizon:

$$
\boxed{
\mu_c^{min}
=
\min_{0\le\ell\le H}
\widehat\mu_{c,\ell}
}
\tag{18}
$$

**Definition of variables:** In relation to (18), $\mu_c^{min}$ is the lowest margin of compatibility/sustainability candidate number $c$, $\widehat\mu_{c,\ell}$ margin predicted in $\ell$ and $H$ step forecast horizon.

Hard Grid Gate:

$$
\boxed{
A_c^{net}
=
\mathbf 1
\left[
J_{C,c}^{peak}
\le
J_C^{max}
\land
\mu_c^{min}
\ge
\mu_{min}
\right]
}
\tag{19}
$$

**Definition of variables:** In relation to (19), $A_c^{net}$ network acceptance index, $J_{C,c}^{peak}$ worst incompatibility candidate, $J_C^{max}$ maximum allowed incompatibility, $\mu_c^{min}$ lowest margin candidate, and $\mu_{min}$ minimum allowed margin.

The conceptual equivalent form of the persistence/compatibility adverb outlined in the base file:

$$
\boxed{
C^*(t+\tau\mid u)
\in
\Omega_{stable}
\qquad
\forall \tau\in\mathcal H
}
\tag{20}
$$

**Definition of variables:** In relation to (20), $C^*(t+\tau\mid u)$ is the predicted future adaptation center of $t+\tau$ under decision $u$, $\Omega_{stable}$ is the permissible adaptation/sustainability zone, $\tau$ time horizon, and $\mathcal H$ is the set of horizon times.

---

# 7. Risk-aware Gate

Candidate risk must be controlled before final ranking:

$$
\boxed{
A_c^{risk}
=
\mathbf 1
\left[
P_{viol,c}
\le
\alpha_{risk}
\right]
}
\tag{21}
$$

**Definition of variables:** In relation to (21), $A_c^{risk}$ risk acceptance index, $P_{viol,c}$ the probability of breaching at least one constraint by candidate numbers $c$ and $\alpha_{risk}$ is the maximum acceptable risk under the current policy.

If the distribution of losses or costs is available, the CVaR criterion for tail risk can be defined:

$$
\boxed{
CVaR_{\alpha,c}
=
\min_{\eta\in\mathbb R}
\left[
\eta
+
\frac{1}{1-\alpha}
\mathbb E
\left(
L_c-\eta
\right)_+
\right]
}
\tag{22}
$$

**Definition of variables:** In relation to (22), $CVaR_{\alpha,c}$ Conditional Value-at-Risk candidate number $c$ at the level of $\alpha$, $\eta$ threshold parameter, $\mathbb R$ set of real numbers, $\alpha$ confidence level, $\mathbb E$ hope math, $L_c$ random variable damage candidate and $(x)_+=\max(x,0)$ positive part of $x$ value.

Optional tail-risk gate:

$$
\boxed{
A_c^{tail}
=
\mathbf 1
\left[
CVaR_{\alpha,c}
\le
R_{tail}^{max}
\right]
}
\tag{23}
$$

**Definition of variables:** In relation to (23), $A_c^{tail}$ the tail-risk acceptance index, $CVaR_{\alpha,c}$ the candidate sequence risk, and $R_{tail}^{max}$ the maximum tail-risk is allowed.

---

# 8. Uncertainty-aware Gate

Let’s define an uncertain candidate criterion:

$$
\boxed{
U_c^{agg}
=
\frac{1}{H+1}
\sum_{\ell=0}^{H}
\operatorname{tr}
\left(
\Sigma_{c,\ell}
\right)
}
\tag{24}
$$

**Definition of variables:** In relation to (24), $U_c^{agg}$ uncertainty is the cumulative candidate number $c$, $H$ number of horizon steps, $\operatorname{tr}$ trace matrix and $\Sigma_{c,\ell}$ covariance network state in $\ell$ step.

Gate uncertainty:

$$
\boxed{
A_c^{unc}
=
\mathbf 1
\left[
U_c^{agg}
\le
U_{max}^{decision}
\right]
}
\tag{25}
$$

**Definition of variables:** In relation to (25), $A_c^{unc}$ is the Uncertainty Acceptance Index, $U_c^{agg}$ Uncertainty Cumulative Candidate, and $U_{max}^{decision}$ is the Maximum Uncertainty Allowed for Executive Decision.

---

# 9. Gate Final Decision Candidates

The initial acceptance of the candidate is made up of a combination of the main gates:

$$
\boxed{
A_c^{adm}
=
A_c^{base}
A_c^{net}
A_c^{risk}
A_c^{unc}
A_c^{tail}
}
\tag{26}
$$

**Definition of variables:** In relation to (26), $A_c^{adm}$ is the ultimate candidate admissibility index, $A_c^{base}$ base gate, $A_c^{net}$ network gate, $A_c^{risk}$ risk gate, $A_c^{unc}$ gate uncertain and $A_c^{tail}$ gate tail-risk; if CVaR is not used in the implementation, $A_c^{tail}$ is considered equal to one.

List of Admissible Candidates:

$$
\boxed{
\mathcal C_{5,k}^{adm}
=
\left\{
c\in\mathcal C_{5,k}^{base}
\mid
A_c^{adm}=1
\right\}
}
\tag{27}
$$

**Definition of variables:** In relation to (27), $\mathcal C_{5,k}^{adm}$ is the set of allowed candidates for the final ranking, $c$ is a candidate, $\mathcal C_{5,k}^{base}$ is the set of base candidates, and $A_c^{adm}$ is the admissibility indicator.

---

# 10. Distinction of Twin Epistemic Weight and Decision Weight

In the Dynamic N-Twin approach, the two types of weight should not be confused:

$$
\boxed{
W^{epi}(t)
=
\left[
w_1^{epi}(t),\ldots,w_N^{epi}(t)
\right]
}
\tag{28}
$$

**Definition of variables:** In relation to (28), $W^{epi}(t)$ is the epistemic weight vector of Twins, $w_i^{epi}(t)$ is the trust weight of Twins, $i$ is the trust weight of Twins and $N$ is the number of Twins.

In contrast, weighting the goals of the decision:

$$
\boxed{
\beta^{dec}(t)
=
\left[
\beta_1^{dec}(t),\ldots,\beta_M^{dec}(t)
\right],
\qquad
\beta_m^{dec}(t)\ge0,
\qquad
\sum_{m=1}^{M}\beta_m^{dec}(t)=1
}
\tag{29}
$$

**Definition of variables:** In relation to (29), $\beta^{dec}(t)$ is the vector of decision weights, $\beta_m^{dec}(t)$ is the weight of criterion number $m$, $M$ is the number of decision criteria and $t$ is the time of decision.

The epistemic weight of $W^{epi}$ states “which Twin we trust”, while $\beta^{dec}$ states “how important is in the current decision of which objective.”

---

# 11. Guidance entry Meso/Slow loops into decision weights

The base file explains that CRP/SARG/MRG can change context, guidance, decision weight, constraints, and optimizer parameters for the next cycle. In Layer 5, we write this effect as a controlled update of decision weights:

$$
\boxed{
\beta_{k+1}^{dec}
=
\Pi_{\mathcal B}
\left(
\beta_k^{dec}
+
B_\beta
g_k^{meso}
+
B_s
g_k^{slow}
\right)
}
\tag{30}
$$

**Definition of variables:** In relation to (30), $\beta_{k+1}^{dec}$ next cycle decision weights, $\Pi_{\mathcal B}$ projection on the set of allowed weights, $\beta_k^{dec}$ current weights, $B_\beta$ gain guidance middle, $g_k^{meso}$ meso loop guidance, $B_s$ gain guidance slow and $g_k^{slow}$ supervisory guidance slow loop.

In this order CRP/SARG/TEP Directly to Layer 5 As lookup Raw are not imposed; Their effect is mainly through Layer 2/3, $\Gamma_k$, $W^{epi}$, constraints and decision weights Enter Layer 5 It will be.

---

# 12. Normalization of Objectives

To prevent large units from overpowering, each objective candidate is normalized:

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
\tag{31}
$$

**Definition of variables:** In relation to (31), $\widetilde J_{m,c}$ objective normalized benchmark number $m$ for candidate number $c$, $J_{m,c}$ raw value of criterion, $J_m^{best}$ best reference value, $J_m^{worst}$ worst reference value and $\varepsilon_J$ small positive constant to avoid division by zero.

---

# 13. Extended multi-criteria decision function

We define the Layer 5 cost function as follows:

$$
\boxed{
J_{5,c}
=
\sum_{m=1}^{M}
\beta_m^{dec}
\widetilde J_{m,c}
+
\lambda_C
\widetilde J_{C,c}
+
\lambda_\Omega
\widetilde J_{\Omega,c}
+
\lambda_R
\widetilde R_c
+
\lambda_U
\widetilde U_c
+
\lambda_S
\widetilde S_c^{dec}
}
\tag{32}
$$

**Definition of variables:** In relation to (32), $J_{5,c}$ Final decision cost for candidate number $c$, $M$ Number of objectives, $\beta_m^{dec}$ Benchmark decision weight $m$, $\widetilde J_{m,c}$ Normalized objective, $\lambda_C$ Inconsistency weight, $\widetilde J_{C,c}$ Normalized consistency cost, $\lambda_\Omega$ Margin weight, $\widetilde J_{\Omega,c}$ Deficit margin penalty, $\lambda_R$ Risk weight, $\widetilde R_c$ Normalized risk, $\lambda_U$ Uncertainty weight, $\widetilde U_c$ Uncertainty normalized, $\lambda_S$ Decision sensitivity weight and $\widetilde S_c^{dec}$ Normalized candidate sensitivity.

Consistency cost can be made up of the average and peak incompatibility:

$$
\boxed{
J_{C,c}^{dec}
=
\alpha_C
\frac{1}{H+1}
\sum_{\ell=0}^{H}
\widehat J_{C,c,\ell}
+
(1-\alpha_C)
J_{C,c}^{peak}
}
\tag{33}
$$

**Definition of variables:** In relation to (33), $J_{C,c}^{dec}$ Consistency candidate cost, $\alpha_C$ Composition coefficient between mean and peak, $H$ Predictive horizon, $\widehat J_{C,c,\ell}$ Inconsistency in $\ell$ and $J_{C,c}^{peak}$ step is the most inconsistency candidate.

The penalty for margin:

$$
\boxed{
J_{\Omega,c}^{dec}
=
\frac{1}{H+1}
\sum_{\ell=0}^{H}
\max
\left(
0,
\mu_{target}
-
\widehat\mu_{c,\ell}
\right)^2
}
\tag{34}
$$

**Definition of variables:** In relation to (34), $J_{\Omega,c}^{dec}$ is the shortcoming margin cost for candidate, $H$ forecast horizon, $\mu_{target}$ target margin, and $\widehat\mu_{c,\ell}$ margin predicted in $\ell$ step.

---

# 14. Multi-Criteria selection rule

In the scalarized mode, the final candidate is selected as follows:

$$
\boxed{
c_k^{*}
=
\arg\min_{c\in\mathcal C_{5,k}^{adm}}
J_{5,c}
}
\tag{35}
$$

**Definition of variables:** In relation to (35), $c_k^{*}$ candidate selected in the $k$ cycle, $\mathcal C_{5,k}^{adm}$ set of admissible candidates and $J_{5,c}$ is the multi-criteria candidate number $c$.

Corresponding decision:

$$
\boxed{
u_k^{*}
=
u(c_k^{*})
}
\tag{36}
$$

**Definition of variables:** In relation to (36), $u_k^{*}$ action or selected decision, $c_k^{*}$ candidate selected and $u(c_k^{*})$ action corresponding to that candidate.

---

# 15. Select from Pareto Front

If Layer 4 produces a Pareto front, Layer 5 holds only its admissible members:

$$
\boxed{
\mathcal P_{5,k}^{adm}
=
\mathcal P_k^{*}
\cap
\mathcal C_{5,k}^{adm}
}
\tag{37}
$$

**Definition of variables:** In relation to (37), $\mathcal P_{5,k}^{adm}$ is the admissible part of the Pareto front, $\mathcal P_k^{*}$ Pareto front generated in Layer 4 and $\mathcal C_{5,k}^{adm}$ is the set of permitted Layer 5 candidates.

Selection from Pareto can be made based on the decision policy:

$$
\boxed{
c_k^{*}
=
\mathcal M_5
\left(
\mathcal P_{5,k}^{adm},
\beta_k^{dec},
\Theta_{5,k}^{policy}
\right)
}
\tag{38}
$$

**Definition of variables:** In relation to (38), $c_k^{*}$ candidate selected, $\mathcal M_5$ multi-criteria decision operator, $\mathcal P_{5,k}^{adm}$ Pareto set allowed, $\beta_k^{dec}$ decision weights and $\Theta_{5,k}^{policy}$ current decision policy.

---

# 16. Mission Prioritization with Lexicographic Rule

For safety-critical missions, some criteria are better not just weighted sum.

$$
\boxed{
\mathcal O^{lex}
=
\left(
O_1,
O_2,
\ldots,
O_L
\right),
\qquad
O_1\succ O_2\succ\cdots\succ O_L
}
\tag{39}
$$

**Definition of variables:** In relation to (39), $\mathcal O^{lex}$ lexicographic order of criteria, $O_\ell$ objective level $\ell$, $L$ number of priority levels and $\succ$ symbol denotes the left-hand hard priority over the right.

At each level, candidates with almost the best value are retained:

$$
\boxed{
\mathcal C^{(\ell)}
=
\left\{
c\in\mathcal C^{(\ell-1)}
\mid
J_{\ell,c}
\le
J_\ell^{min}
+
\epsilon_\ell
\right\}
}
\tag{40}
$$

*Definition of variables:** In relation to (40), $\mathcal C^{(\ell)}$ candidates remaining after priority level $\ell$, $\mathcal C^{(\ell-1)}$ set previous stage, $J_{\ell,c}$ objective cost $\ell$ for candidate number $c$, $J_\ell^{min}$ is the best value of that objective in the current set and $\epsilon_\ell$ tolerance decision at that level.

---

# 17. Tie-Breaking Between Candidates of Almost Same Value

The two candidates are about the same in terms of the original score if:

$$
\boxed{
\left|
J_{5,a}
-
J_{5,b}
\right|
\le
\epsilon_{tie}
}
\tag{41}
$$

**Definition of variables:** In relation to (41), $J_{5,a}$ and $J_{5,b}$ decision costs of candidates $a$, $b$ and $\epsilon_{tie}$ tolerance are approximate parity detection.

In tie mode, the secondary function is defined:

$$
\boxed{
T_c
=
\omega_\rho
\rho_c^{decision}
-
\omega_R
\widetilde R_c
-
\omega_U
\widetilde U_c
+
\omega_\mu
\widetilde\mu_c
-
\omega_A
\widetilde A_c
}
\tag{42}
$$

**Definition of variables:** In relation to (42), $T_c$ tie-break candidate score, $\rho_c^{decision}$ confidence decision, $\widetilde R_c$ normalized risk, $\widetilde U_c$ uncertainly normalized, $\widetilde\mu_c$ margin normalized, $\widetilde A_c$ normalized effort or intensity of action normalized, and $\omega_\rho,\omega_R,\omega_U,\omega_\mu,\omega_A$ tie-break weights.

Pick of tie-break:

$$
\boxed{
c_k^{*}
=
\arg\max_{c\in\mathcal C_{tie}}
T_c
}
\tag{43}
$$

**Definition of variables:** In relation to (43), $c_k^{*}$ candidate selected, $\mathcal C_{tie}$ set of candidates approximately the same value, and $T_c$ is the tie-break score of each candidate.

---

# 18. Sensitivity of decision

To prevent the selection of fragile candidates, decision sensitivity to perturbation is defined as:

$$
\boxed{
S_c^{dec}
=
\max_{\delta\in\Delta}
\left|
J_{5,c}(\theta+\delta)
-
J_{5,c}(\theta)
\right|
}
\tag{44}
$$

**Definition of variables:** In relation to (44), $S_c^{dec}$ candidate sensitivity No. $c$, $\Delta$ set of plausible perturbations, $\delta$ is a perturbation, $J_{5,c}$ is the decision cost function, and $\theta$ is the vector of the base parameters of the decision.

A candidate with a good score but very high sensitivity can be penalized in the function (32) or removed by a separate gate.

---

# 19. Decision Confidence

The confidence of the decision must be distinct from the confidence of a Twin or a single probability. First, the relative distance of the first and second candidate is defined:

$$
\boxed{
\Delta_k^{rank}
=
\frac{
J_{5,(2)}-J_{5,(1)}
}{
\left|J_{5,(1)}\right|
+
\varepsilon_{rank}
}
}
\tag{45}
$$

**Definition of variables:** In relation to (45), $\Delta_k^{rank}$ is the rank interval between the first and second candidate, $J_{5,(1)}$ is the lowest decision cost, $J_{5,(2)}$ is the second lowest cost, and $\varepsilon_{rank}$ is the small positive constant.

The separation factor:

$$
\boxed{
\rho_k^{sep}
=
1-
\exp
\left(
-\kappa_{sep}
\Delta_k^{rank}
\right)
}
\tag{46}
$$

**Definition of variables:** In relation to (46), $\rho_k^{sep}$ confidence arises from rank distance, $\kappa_{sep}$ is sensitivity factor, and $\Delta_k^{rank}$ is rank distance.

The Uncertainty Factor:

$$
\boxed{
\rho_k^{unc}
=
\exp
\left(
-\kappa_U
\widetilde U_{c_k^{*}}
\right)
}
\tag{47}
$$

*Definition of variables:** In 47 relation, $\rho_k^{unc}$ confidence caused by uncertainty, $\kappa_U$ uncertainty penalty coefficient, and $\widetilde U_{c_k^{*}}$ uncertainty normalized candidate selected.

The network margin factor:

$$
\boxed{
\rho_k^{net}
=
\operatorname{clip}
\left(
\frac{
\mu_{c_k^{*}}^{min}-\mu_{min}
}{
\mu_{target}-\mu_{min}+\varepsilon_\mu
},
0,
1
\right)
}
\tag{48}
$$

**Definition of variables:** In relation to (48), $\rho_k^{net}$ confidence resulting from the network margin, $\mu_{c_k^{*}}^{min}$ is the lowest margin candidate selected, $\mu_{min}$ is the minimum margin allowed, $\mu_{target}$ target margin, $\varepsilon_\mu$ is the small constant and $\operatorname{clip}(\cdot,0,1)$ is the limit operator to the interval from zero to one.

The risk factor:

$$
\boxed{
\rho_k^{risk}
=
\operatorname{clip}
\left(
1-
\frac{
P_{viol,c_k^{*}}
}{
\alpha_{risk}+\varepsilon_R
},
0,
1
\right)
}
\tag{49}
$$

**Definition of variables:** In relation to (49), $\rho_k^{risk}$ confidence caused by risk, $P_{viol,c_k^{*}}$ probability of breaching constraint by selected candidate, $\alpha_{risk}$ risk ceiling and $\varepsilon_R$ small positive constant.

Overall Confidence of the Decision:

$$
\boxed{
\rho_k^{decision}
=
\left(
\rho_k^{sep}
\rho_k^{unc}
\rho_k^{net}
\rho_k^{risk}
\rho_k^{verify}
\rho_k^{fresh}
\right)^{1/6}
}
\tag{50}
$$

**Definition of variables:** In relation to (50), $\rho_k^{decision}$ overall decision confidence, $\rho_k^{sep}$ confidence rank distance, $\rho_k^{unc}$ confidence uncertainty, $\rho_k^{net}$ network confidence, $\rho_k^{risk}$ risk confidence, $\rho_k^{verify}$ confidence verification and $\rho_k^{fresh}$ confidence is the novelty of the snapshot.

This confidence should be reported as **decision confidence** and should not be confused with proven operational reliability.

---

# 20. Freshness and Decision Expiration

Age of Snapshot Decision:

$$
\boxed{
A_k^{decision}
=
t_k^{now}
-
t_k^{snapshot}
}
\tag{51}
$$

**Definition of variables:** In relation to (51), $A_k^{decision}$ decision age, $t_k^{now}$ current time, and $t_k^{snapshot}$ snapshot time is the basis for Layer 4/5.

The freshness factor:

$$
\boxed{
\rho_k^{fresh}
=
\exp
\left(
-\lambda_5
A_k^{decision}
\right)
}
\tag{52}
$$

**Definition of variables:** In relation to (52), $\rho_k^{fresh}$ confidence freshness, $\lambda_5$ is the old penalty rate and $A_k^{decision}$ is the age of the decision.

Gate Expiration:

$$
\boxed{
A_k^{decision}
>
A_{max}^{decision}
\Rightarrow
Gate_k^{fresh}=0
}
\tag{53}
$$

**Definition of variables:** In relation to (53), $A_k^{decision}$ is the age of decision, $A_{max}^{decision}$ is the highest allowed age, and $Gate_k^{fresh}$ is the index of freshness acceptance.

---

# 21. Decision Modes: Autonomous, Supervised, Advisory and Hold

The decision mode in Layer 5 is defined as:

$$
\boxed{
M_k^{op}
\in
\left\{
AUTO,
SUPERVISED,
ADVISORY,
HOLD
\right\}
}
\tag{54}
$$

**Definition of variables:** In relation to (54), $M_k^{op}$ operating mode of Layer 5 and $AUTO$, $SUPERVISED$, $ADVISORY$ and $HOLD$ values are automatic control, automatic control with human approval, automatic recommendation without execution and stop/no issuing commands, respectively.

The need for human approval is determined by the policy function:

$$
\boxed{
H_k^{req}
=
\mathbf 1
\left[
M_k^{op}=SUPERVISED
\lor
Risk_k\ge R_{human}
\lor
\rho_k^{decision}<\rho_{human}
\right]
}
\tag{55}
$$

**Definition of variables:** In relation to (55), $H_k^{req}$ is the indicator of need for human verification, $M_k^{op}$ operating mode, $Risk_k$ selected risk decision, $R_{human}$ human verification risk threshold, $\rho_k^{decision}$ confidence decision and $\rho_{human}$ confidence threshold for reference to humans.

The Human Gate:

$$
\boxed{
Gate_k^{human}
=
\mathbf 1
\left[
H_k^{req}=0
\lor
H_k^{approve}=1
\right]
}
\tag{56}
$$

**Definition of variables:** In relation to (56), $Gate_k^{human}$ is the human gate permit index, $H_k^{req}$ requires approval, and $H_k^{approve}$ is the result of human verification.

---

# 22. Separation of Recommendation, Decision and Control Action

Recommendation is the analytical output of Layer 5, which does not yet have an execution requirement:

$$
\boxed{
\mathcal R_{5,k}
=
\left\{
\mathcal C_{ranked,k},
c_k^{rec},
\rho_k^{decision},
\mathcal E_k^{reason},
\pi_k
\right\}
}
\tag{57}
$$

**Definition of variables:** In relation to (57), $\mathcal R_{5,k}$ is the recommendation package, $\mathcal C_{ranked,k}$ ranked candidates, $c_k^{rec}$ recommended candidate, $\rho_k^{decision}$ confidence decision, $\mathcal E_k^{reason}$ explanation/reason of choice and $\pi_k$ provenance.

Decision is a logical commitment to a candidate:

$$
\boxed{
\mathcal D_{5,k}
=
\left\{
c_k^{*},
u_k^{*},
M_k^{op},
\rho_k^{decision},
\mathcal C_k^{active},
\mathcal S_k^{safe},
\nu_k
\right\}
}
\tag{58}
$$

**Definition of variables:** In relation to (58), $\mathcal D_{5,k}$ final decision object, $c_k^{*}$ candidate selected, $u_k^{*}$ action selected, $M_k^{op}$ operational mode, $\rho_k^{decision}$ confidence, $\mathcal C_k^{active}$ active constraints, $\mathcal S_k^{safe}$ safety policy and $\nu_k$ decision version.

Control action can be converted to an executive order:

$$
\boxed{
\mathbf u_k^{cmd}
=
\Psi_{act}
\left(
\mathcal D_{5,k}
\right)
}
\tag{59}
$$

**Definition of variables:** In relation to (59), $\mathbf u_k^{cmd}$ is the decision-level command vector, $\Psi_{act}$ is the decision-to-action operator, and $\mathcal D_{5,k}$ is the final decision object.

Therefore, three concepts should not be assumed to be one:

$$
\boxed{
Recommendation
\neq
Decision
\neq
Control~Action
}
\tag{60}
$$

**Define variables and components:** In relation to (60), $Recommendation$ is the analytical proposal, $Decision$ is the committed choice and $Control~Action$ is the command sent to Layer 6.

---

# 23. Safety Gate Before Layer 6

Safety gate Layer 5 must be independent of the validation of the Layer 6 executable. The gate of the 5 layer checks that the *self-decision* can be issued in terms of the available information:

$$
\boxed{
Gate_k^{safe}
=
Gate_k^{cand}
Gate_k^{risk}
Gate_k^{net}
Gate_k^{conf}
Gate_k^{fresh}
Gate_k^{human}
Gate_k^{auth}
}
\tag{61}
$$

**Definition of variables:** In relation to (61), $Gate_k^{safe}$ final gate Layer 5, $Gate_k^{cand}$ candidate acceptance, $Gate_k^{risk}$ risk acceptance, $Gate_k^{net}$ consistency/stability, $Gate_k^{conf}$ confidence acceptance, $Gate_k^{fresh}$ newness of decision, $Gate_k^{human}$ human verification if needed and $Gate_k^{auth}$ policy/security authorization.

Gate confidence:

$$
\boxed{
Gate_k^{conf}
=
\mathbf 1
\left[
\rho_k^{decision}
\ge
\rho_{min}^{decision}
\right]
}
\tag{62}
$$

**Definition of variables:** In relation to (62), $Gate_k^{conf}$ is the acceptance index of confidence, $\rho_k^{decision}$ confidence decision and $\rho_{min}^{decision}$ is the minimum confidence allowed.

If the final gate is rejected, the issuance of a normal command is prohibited:

$$
\boxed{
Gate_k^{safe}=0
\Rightarrow
\mathbf u_k^{cmd}
\notin
\mathcal U_{normal}
}
\tag{63}
$$

*Definition of variables:** In relation to (63), $Gate_k^{safe}$ safety gate, $\mathbf u_k^{cmd}$ decision command, and $\mathcal U_{normal}$ is the set of normal operations commands.

---

# 24. Fallback and Degraded-Mode Decision

If there is no acceptable candidate:

$$
\boxed{
\left|
\mathcal C_{5,k}^{adm}
\right|
=
0
\Rightarrow
M_k^{deg}=1
}
\tag{64}
$$

**Definition of variables:** In relation to (64), $\left|\mathcal C_{5,k}^{adm}\right|$ is the number of admissible candidates and $M_k^{deg}$ is the indicator of entering degraded mode.

fallback policy:

$$
\boxed{
u_k^{fallback}
=
\Pi_{safe}
\left(
STD_k,
\Theta_k^{fallback},
\mathcal C_k^{active}
\right)
}
\tag{65}
$$

**Definition of variables:** In relation to (65), $u_k^{fallback}$ action fallback, $\Pi_{safe}$ safe fallback policy, $STD_k$ shared trans-domain current state, $\Theta_k^{fallback}$ fallback parameters and $\mathcal C_k^{active}$ constraints are enabled.

The fallback selection order can be defined as a policy hierarchy:

$$
\boxed{
\mathcal F_k
=
\left[
u_k^{last-safe},
u_k^{conservative},
u_k^{hold},
u_k^{shutdown}
\right]
}
\tag{66}
$$

**Definition of variables:** In relation to (66), $\mathcal F_k$ fallback hierarchy, $u_k^{last-safe}$ last valid safe action, $u_k^{conservative}$ conservative action, $u_k^{hold}$ state retention command and $u_k^{shutdown}$ safe stop command in applications where shutdown is defined.

The choice of fallback:

$$
\boxed{
u_k^{fallback}
=
\operatorname{FirstAdmissible}
\left(
\mathcal F_k
\right)
}
\tag{67}
$$

**Definition of variables:** In relation to (67), $u_k^{fallback}$ action fallback selected, $\operatorname{FirstAdmissible}$ is the select operator of the first allowed option and $\mathcal F_k$ is the fallback priority list.

---

# 25. Decision in Degraded Confidence Terms

If the confidence is below the auto-run limit but beyond the stop limit, the mode can be reduced from AUTO to SUPERVISED or ADVISORY:

$$
\boxed{
M_k^{op}
=
\begin{cases}
AUTO,
&
\rho_k^{decision}\ge\rho_{auto},
\\
SUPERVISED,
&
\rho_{sup}\le\rho_k^{decision}<\rho_{auto},
\\
ADVISORY,
&
\rho_{hold}\le\rho_k^{decision}<\rho_{sup},
\\
HOLD,
&
\rho_k^{decision}<\rho_{hold}.
\end{cases}
}
\tag{68}
$$

**Definition of variables:** In relation to (68), $M_k^{op}$ operating mode, $\rho_k^{decision}$ confidence decision, $\rho_{auto}$ automatic execution threshold, $\rho_{sup}$ supervised mode threshold, and $\rho_{hold}$ hold threshold.

---

# 26. Governance, Explainability and Auditability

For sensitive decisions, a sovereign gate is also required:

$$
\boxed{
Gate_k^{gov}
=
\mathbf 1
\left[
Traceable_k=1
\land
Authorized_k=1
\land
PolicyCompliant_k=1
\right]
}
\tag{69}
$$

**Definition of variables:** In relation to (69), $Gate_k^{gov}$ is the acceptance indicator of governance, $Traceable_k$ is the traceability of decision, $Authorized_k$ is the authorisation of issuer/policy, and $PolicyCompliant_k$ is the compliance of decision with organizational or functional policies and constraints.

This section is consistent with the requirements of trustworthiness, transparency, accountability, auditability, and human control in the basic article.

---

# 27. Decision explanation package

An evidence package is created for each decision:

$$
\boxed{
\mathcal E_k^{reason}
=
\left\{
id_{selected},
Rank_k,
Tradeoff_k,
Risk_k,
U_k,
J_{C,k},
\mu_k,
Constraints_k,
Human_k
\right\}
}
\tag{70}
$$

**Definition of variables:** In relation to (70), $\mathcal E_k^{reason}$ decision explanation package, $id_{selected}$ selected candidate ID, $Rank_k$ ranking position, $Tradeoff_k$ trade-off summary, $Risk_k$ risk, $U_k$ uncertainty, $J_{C,k}$ network inconsistencies, $\mu_k$ margin, $Constraints_k$ effective constraints and $Human_k$ human intervention status.

---

# 28. Exact Contract Layer 5 → Layer 6

The output of the Layer 5 executable must be converted exactly to the template received by Layer 6:

$$
\boxed{
\mathcal O_{5,k}
=
\mathcal D_k^{exec}
=
\left\{
\mathbf u_k^{cmd},
\mathcal A_k^{target},
\mathcal C_k^{exec},
\mathcal S_k^{safe},
\tau_k^{apply},
\tau_k^{deadline},
\rho_k^{decision},
\pi_k^{decision},
\nu_k
\right\}
}
\tag{71}
$$

**Definition of variables:** In relation to (71), $\mathcal O_{5,k}$ output Layer 5, $\mathcal D_k^{exec}$ executable decision package, $\mathbf u_k^{cmd}$ decision level command, $\mathcal A_k^{target}$ set target actuators, $\mathcal C_k^{exec}$ executable constraints, $\mathcal S_k^{safe}$ safety policy bundled decision, $\tau_k^{apply}$ optimal time of application, $\tau_k^{deadline}$ deadline execution, $\rho_k^{decision}$ confidence decision, $\pi_k^{decision}$ determination proof and $\nu_k$ decision/network version.

Official route:

$$
\boxed{
\mathcal O_{5,k}
\longrightarrow
Layer~6
}
\tag{72}
$$

**Definition of variables:** In relation to (72), $\mathcal O_{5,k}$ is the executable packet exported from Layer 5 and $Layer~6$ is the actual execution environment.

Layer 6 should accept only a packet whose source is Layer 5:

$$
\boxed{
Source(\mathcal O_{5,k})=Layer~5
}
\tag{73}
$$

*Definition of variables:* In relation to (73), $Source(\mathcal O_{5,k})$ is the source of the executable packet and $Layer~5$ is the only source allowed for the standard executable decision.

---

# 29. Making Provenance Decision

The proofance of the decision should allow for a complete reconstruction of the cause of the choice:

$$
\boxed{
\pi_k^{decision}
=
\left\{
id_{decision},
id_{candidate},
v_k,
v_{policy},
\beta_k^{dec},
\rho_k^{decision},
t_k,
id_{human},
id_{modelset}
\right\}
}
\tag{74}
$$

**Definition of variables:** In relation to (74), $\pi_k^{decision}$ decision proof, $id_{decision}$ decision ID, $id_{candidate}$ selected candidate ID, $v_k$ snapshot version, $v_{policy}$ policy version, $\beta_k^{dec}$ decision weights, $\rho_k^{decision}$ confidence, $t_k$ decision time, $id_{human}$ human approver ID if present and $id_{modelset}$ is the model/twins identifier.

---

# 30. Layer 5 relation to TEP, CRP, SARG and MRG

TEP is primarily used in Layer 2 to construct the Twin epistemic profile, and its effect is transmitted to Layer 5 mainly through the network’s uncertainty, validity, reliability, and epistemic weights:

$$
\boxed{
TEP
\rightarrow
Layer~2
\rightarrow
(U,Q,V,R)
\rightarrow
W^{epi}
\rightarrow
Layer~3/4
\rightarrow
Layer~5
}
\tag{75}
$$

**Definition of variables and components:** In relation to (75), $TEP$ epistemic profile Twin, $U$ uncertainty, $Q$ quality, $V$ validity, $R$ reliability, $W^{epi}$ epistemic weights and $Layer~3/4/5$ are fusion, prediction/optimization and decision layers.

CRP/SARG/MRG mainly enters Layer 5 through guidance and decision weights:

$$
\boxed{
CRP+SARG
\rightarrow
MRG
\rightarrow
\Gamma_k
\rightarrow
\left\{
\beta_k^{dec},
\mathcal C_k^{active},
\Theta_{5,k}^{policy}
\right\}
}
\tag{76}
$$

**Definition of variables:** In relation to (76), $CRP$ context reference patterns, $SARG$ step reference guidance, $MRG$ meso reference-guidance signal, $\Gamma_k$ active guidance, $\beta_k^{dec}$ decision weights, $\mathcal C_k^{active}$ active constraints and $\Theta_{5,k}^{policy}$ policy layer 5.

Therefore, raw lookup direct TEP/CRP/SARG in Layer 5 is not an architecture requirement; Layer 5 preferably receives their interpreted and versioned results from Layer 2/3/4.

---

# 31. Optional use of SARG as a decision reference

If candidates are compared to reference stage-aware, the cost of deviating SARG is defined as:

$$
\boxed{
J_{SARG,c}
=
D_{SARG}
\left(
z_c,
z_s^{*}
\right)
}
\tag{77}
$$

**Definition of variables:** In relation to (77), $J_{SARG,c}$ is the cost of deviation of candidate number $c$ from SARG, $D_{SARG}$ distance criterion, $z_c$ behavior or state representative of candidate and $z_s^{*}$ desired state reference for stage number $s$.

This cost can be objectively auxiliary, but SARG should not be interpreted as absolute operational ground truth.

---

# 32. MPC as optional realization Layer 5

If the selected candidate is a horizontal control sequence:

$$
\boxed{
\mathbf U_k^{*}
=
\left[
u_{k|k}^{*},
u_{k+1|k}^{*},
\ldots,
u_{k+H-1|k}^{*}
\right]
}
\tag{78}
$$

**Definition of variables:** In relation to (78), $\mathbf U_k^{*}$ is the optimal control sequence in the invocation number $k$, $u_{k+\ell|k}^{*}$ action predicted for the time $k+\ell$ based on the time information $k$ and $H$ control horizon.

In receiving-horizon logic only the first action is applied:

$$
\boxed{
u_k^{cmd}
=
u_{k|k}^{*}
}
\tag{79}
$$

**Definition of variables:** In relation to (79), $u_k^{cmd}$ is the command sent in the current cycle, and $u_{k|k}^{*}$ is the first action of the MPC sequence.

After receiving the new state, the entire process is executed again, and the rest of the previous sequence is not necessarily committed.

---

# 33. Layer 5 relationship with Layer 7

Layer 5 should not retrain weights, topology or models directly with the actual data. The actual result of the decision after Layer 6 enters Layer 7:

$$
\boxed{
\mathcal O_{5,k}
\rightarrow
Layer~6
\rightarrow
y_k^{real}
\rightarrow
Layer~7
}
\tag{80}
$$

*Definition of variables:** In relation to (80), $\mathcal O_{5,k}$ executable decision, $Layer~6$ execution environment, $y_k^{real}$ is the actual observed response, and $Layer~7$ is the error feedback and online adaptation layer.

Policy Layer 5 correction should return from versioned feedback:

$$
\boxed{
\Theta_{5,k+1}^{policy}
=
Update_5
\left(
\Theta_{5,k}^{policy},
\Delta\Theta_{5,k}^{(7)}
\right)
}
\tag{81}
$$

**Definition of variables:** In relation to (81), $\Theta_{5,k+1}^{policy}$ policy updated Layer 5, $Update_5$ controlled update operator, $\Theta_{5,k}^{policy}$ current policy, and $\Delta\Theta_{5,k}^{(7)}$ is a proposed and approved modification of Layer 7.

---

# 34. Offline behavior and lack of real data

In offline mode, Layer 5 can test policy and ranking on simulation/reference evidence, but the resulting confidence should not be called operational confidence:

$$
\boxed{
\rho_{k}^{offline}
\neq
\rho_{k}^{operational}
}
\tag{82}
$$

*Definition of variables:* In 82 relation, $\rho_{k}^{offline}$ confidence is based on simulation/reference and $\rho_{k}^{operational}$ confidence is based on actual operation evidence.

In offline mode, Provenance must register the type of evidence:

$$
\boxed{
EvidenceType_k
\in
\left\{
simulation,
reference,
HIL,
field
\right\}
}
\tag{83}
$$

**Definition of variables:** In the relationship (83), $EvidenceType_k$ Type of type evidence Decision and amounts $simulation$, $reference$, $HIL$ and $field$ In order evidence Simulation, Reference, hardware-in-the-loop And they are field data.

---

# 35. Conceptual example of three Candidate

The base file gives the following example for the Layer 4/5 boundary: One candidate may be best in time but weak in risk and consistency, another candidate has better energy and risk, and a third candidate is very conservative but slow. Layer 4 produces trade-offs; Layer 5 must choose the actual decision.

For the three candidates $A$, $B$ and $C$, let’s assume:

| Candidate | Time | Energy | Risk | Consistency | Margin |
|---|---:|---:|---:|---:|---:|
| $A$ | The Best | Average | Up top | Weak | Low |
| $B$ | Average | The Best | Low | Good | Positive |
| $C$ | Slowing down | Average | Very little | Very good | A lot of it. |

If $A$ violates the network or risk adverb:

$$
\boxed{
A_A^{adm}=0
}
\tag{84}
$$

**Definition of variables:** In relation to (84), $A_A^{adm}$ is the admissibility candidate index of $A$, and the value of zero means candidate is not allowed to select executables despite good local performance.

Layer 5 decides only between admissible candidates such as $B$ and $C$.

---

# 36. Example fits MESA-NAV, WingMPET and Climate

For the three-twin network:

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
\tag{85}
$$

**Definition of variables:** In relation to (85), $\mathcal D$ is the set of active twins, $DT_M$ twin MESA-NAV, $DT_W$ twin WingMPET and $DT_C$ twin Climate.

Layer 4 can generate different route candidates or flight profiles with $J_C$, $\mu$ trajectories, energy, time, risk, and uncertainty; Layer 5 must select from them an option that not only satisfies the mission objective, but also keeps the uncertainty of navigation, climate and compatibility between MESA ground speed, WingMPET air speed and Climate wind within the permissible limits.

If the evidence of the magnetic anomaly within MESA-NAV weakens, this effect should first appear in $U_M$, $Q_M$, $V_M$ or $R_M$, and then in $W_M^{epi}$ and the prediction of Layer 4; Layer 5 does not directly rewrite the magnetic anomaly algorithm, but rather takes its consequence into account risk, uncertainty and decision confidence.

---

# 37. Safety and Security Boundary with Layer 6

Layer 5 checks the safety of decision, but Layer 6 checks the safety of execution independently:

$$
\boxed{
Safety_{decision}
\neq
Safety_{execution}
}
\tag{86}
$$

**Define variables and components:** In relation to (86), $Safety_{decision}$ is decision safety in Layer 5 and $Safety_{execution}$ validating the actuator, range, unit, timing, health, acknowledgedgment and gateway in Layer 6.

Therefore, passing the security gate Layer 5 does not mean bypassing the device-level gate in Layer 6.

---

# 38. Invariants of the Layer 5 architecture

Invariant First:

$$
\boxed{
Layer~5
\not\rightarrow
Update(G,W,K)
}
\tag{87}
$$

**Definition of variables:** In relation to (87), $Layer~5$ decision layer and $G$ network topology, $W$ are epistemic weights and $K$ coupling strengths; the stable change of these components must pass through Layer 3.3/Layer 7.

The second Invariant:

$$
\boxed{
Layer~5
\not\rightarrow
Model~Retraining
}
\tag{88}
$$

*Definition of variables and components: *In relation to 88, $Layer~5$ is not allowed to directly retrain Twins, and $Model~Retraining$ is a stable modification of the model that goes into the adaptation path.

The third Invariant:

$$
\boxed{
Layer~5
\rightarrow
Layer~6
\quad
\text{only if}
\quad
Gate_k^{safe}=1
}
\tag{89}
$$

**Definition of variables:** In relation to (89), $Layer~5$ is the decision layer, $Layer~6$ is the execution environment, and $Gate_k^{safe}$ is the ultimate decision safety gate.

---

# 39. Criteria for Minimum Compliance of an Implementation with Layer 5 formalism

A temporal implementation with this Layer 5 is compatible to establish at least the following conditions:

$$
\boxed{
Compliance_5
=
A_{input}
A_{verified}
A_{multi}
A_{risk}
A_{network}
A_{confidence}
A_{safety}
A_{trace}
A_{L6}
}
\tag{90}
$$

**Definition of variables:** In the relationship (90), $Compliance_5$ Compliance Index Layer 5, $A_{input}$ Acceptance of entry contract Layer 4, $A_{verified}$ The use of candidatethe High verified, $A_{multi}$ The decision is multi-criteria, $A_{risk}$ In terms of risk/Uncertainty, $A_{network}$ In terms of consistency/stability, $A_{confidence}$ Production decision confidence, $A_{safety}$ Existence of existence safety gate, $A_{trace}$ provenance/auditability and $A_{L6}$ Compliance with the Contract Layer 5→6 are.

If any essential component is zero, the claim of “Full Layer 5 formalism in the DNCC approach” does not hold.

---

# 40. Full Layer Algorithm 5

The execution process can be summarized as follows:

$$
\boxed{
\begin{aligned}
&\mathcal Y_{4,k}
\\
&\downarrow
\\
&\text{Version / Verification / Feasibility Gate}
\\
&\downarrow
\\
&\mathcal C_{5,k}^{base}
\\
&\downarrow
\\
&\text{Risk + Uncertainty + Consistency + Stability Gate}
\\
&\downarrow
\\
&\mathcal C_{5,k}^{adm}
\\
&\downarrow
\\
&\text{Mission Priority + Multi-Criteria / Pareto Decision}
\\
&\downarrow
\\
&\text{Tie-Break + Sensitivity + Decision Confidence}
\\
&\downarrow
\\
&\text{Human / Governance Gate if required}
\\
&\downarrow
\\
&\text{Safety Gate}
\\
&\downarrow
\\
&\mathcal D_{5,k}
\\
&\downarrow
\\
&\mathbf u_k^{cmd}
\\
&\downarrow
\\
&\mathcal O_{5,k}
\\
&\downarrow
\\
&Layer~6
\end{aligned}
}
\tag{91}
$$

**Definition of variables:** In relation to (91), $\mathcal Y_{4,k}$ output Layer 4, $\mathcal C_{5,k}^{base}$ valid base candidates, $\mathcal C_{5,k}^{adm}$ admissible candidates, $\mathcal D_{5,k}$ final decision, $\mathbf u_k^{cmd}$ decision level command, $\mathcal O_{5,k}$ output package Layer 5 and $Layer~6$ the actual execution environment.

---

# 41. Ultimate Compact Formalism Layer 5

The entire Layer 5 can be summarized by the following composition:

$$
\boxed{
\mathcal O_{5,k}
=
\operatorname{Package}
\circ
\operatorname{Actuate}
\circ
\operatorname{SafetyGate}
\circ
\operatorname{HumanGate}
\circ
\operatorname{Confidence}
\circ
\operatorname{Decide}
\circ
\operatorname{Admissibility}
\left(
\mathcal I_{5,k}
\right)
}
\tag{92}
$$

**Define variables and operators:** In relation to (92), $\mathcal O_{5,k}$ final output Layer 5, $\operatorname{Package}$ executable package build, $\operatorname{Actuate}$ decision conversion to control action, $\operatorname{SafetyGate}$ safety gate, $\operatorname{HumanGate}$ human control, $\operatorname{Confidence}$ calculation decision confidence, $\operatorname{Decide}$ multi-criteria selection rule, $\operatorname{Admissibility}$ remove invalid candidates and $\mathcal I_{5,k}$ input Layer 5.

---

# 42. Define the purpose of each formalism part

| the Division | Target |
|---|---|
| $\mathcal I_5$ | Get versioned and verified candidates from Layer 4 and valid policy/guidance |
| $\mathcal C_5$ | Create standard representation for each candidate |
| $\mathcal G_5$ | Remove infeasible, risky, uncertain or incompatible candidates |
| $\mathcal M_5$ | Select multiple criteria from Pareto/verified candidates |
| $\mathcal R_5$ | Apply risk-aware, uncertain-aware and sensitivity-aware decision |
| $\mathcal H_5$ | Designate autonomous/supervised/advisory/hold and human approval |
| $\mathcal S_5$ | safety gate, degraded mode and fallback |
| $\mathcal D_5$ | The final decision. |
| $\mathcal A_5$ | Convert decision to control action deliverable to Layer 6 |
| $\mathcal O_5$ | Create an official contract Layer 5 → Layer 6 |
| $\mathcal P_5$ | proof, auditability, explanation and versioning |

---

# 43. Difference Layer 5 The base and Layer 5 the Network Dynamic N-Twin

| The subject | Basic article | Dynamic N-Twin Approach |
|---|---|---|
| Place of Decision | Layer 5 | No change |
| The entrance | Result of prediction/scenario/optimization | verified Pareto candidates + network health |
| objective | multi-domain cost/risk/uncertainty | Same + consistency + margin + decision sensitivity |
| Decision | Minimum cost or maximum utility | network-aware multi-criteria selection |
| uncertainty | Explicit | Open and gate/confidence-aware |
| consistency | Implicit | $J_C$ is hard/soft criticism |
| stability | Constraint General | $\mu$ or $\Omega_{stable}$ explicitly |
| Twin trust | Indirectly | $W^{epi}$ Effect from Layer 2/3/4 |
| Pareto | No explicit requirement | Natural input from Layer 4 |
| confidence | Recommended as transparency | Decision confidence formalized |
| tie-breaking | It is not explicit. | The secondary formal rule |
| fallback | application-dependent | Degraded/fallback chain formalized |
| human control | The principle of trustworthiness | explicit human mode and gate |
| safety | Kelly | safety-of-decision gate + Layer 6 execution gate |
| Output | decision/recommendation/control | Standard and versioned executable package |
| adaptation | feedback downstream | Change policy only from Layer 7 path |

---

# 44. Moved and integrated items from the base file

The following items scattered in `TDDT_Dynamic_NTwin_Layer7_details_FA_v1.md` about Layer 5 are integrated into this document:

1. Maintain Layer 5 position as the final action selection reference;
2. Principle “Layer 4 generates and optimizes options, Layer 5 decides which options to execute”;
3. Development of decision function from mere dependence on $STD$ to use $C^*$, network resultant status, compatibility and stability;
4. Constraint the future of the Adaptation Center in $\Omega_{stable}$;
5. Use uncertainty and risk in the decision;
6. Using Pareto/verified candidates generated in Layer 4;
7. Transfer the official $\mathcal Y_{4,k}$ output to Layer 5;
8. prohibiting direct action from Layer 4 to the actuator;
9. Differentiating the final decision from optimisation;
10. Role of CRP/SARG/MRG guidance in decision weights, constraints and policy;
11. Twin epistemic weight separation from objective weight decision;
12. No direct commit $G$, $W$ and $K$ by Layer 5;
13. Layer 5 → Layer 6 → Layer 7;
14. The necessity of transparency, uncertainty reporting, human control, accountability and auditability;
15. Layer 5 compatibility with MPC as optional predictive decision-making realization;
16. Layer 5 output contract that is compatible with the official Layer 6 input.

---

# 45. Final result

In a multitwin dynamic network approach with a shared compatibility center, Layer 5 does not change in architectural position; the main change is in its selection criteria, acceptance gates, and execution convention. Layer 4 may produce dozens or hundreds of optimal futures, robust, or Pareto, but only Layer 5 is allowed to convert one into recommendation, then decision, and finally control action.

Final conceptual definition:

$$
\boxed{
\textbf{Layer 5}
=
\text{Verified Candidate Selection}
+
\text{Multi-Criteria Decision}
+
\text{Risk/Uncertainty Awareness}
+
\text{Consistency/Stability Gate}
+
\text{Decision Confidence}
+
\text{Human/Safety Governance}
+
\text{Execution Packaging}
}
\tag{93}
$$

*Definition of variables and components:* In relation to 93, $Layer~5$ is the final decision layer, and the expression components represent the selection of valid candidate, multi-criteria decision, risk and uncertainty, consistency/stability control, confidence calculation, human/safety governance, and execution package construction for Layer 6.

Practically speaking, an option can only pass Layer 5 if it is *verified, feasible, version-consistent, network-consistent, sufficiently stable, risk-bounded, uncertain-bounded, policy-compliant, and safety-approved**; otherwise Layer 5 must go into degraded/fallback mode or simply generate recommendations and refuse to issue normal control action.

</div>
