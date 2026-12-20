## The original answer

In **layer 5 architecture TDDT**, that is:

[
\boxed{\text{Decision / Recommendation / Control Action}}
]

CCLL/CRP** and SARG** datasets are not directly decision makers or controllers. Their role in this layer is to indirectly influence final decision selection** through priors, bias, weights, reference limits and bio-guidance.

To put it more accurately:

[
\boxed{\text{CCLL/CRP specifies the context of the decision}}
]

And

[
\boxed{\text{SARG specifies priority and desired direction of decision}}
]

But:

[
\boxed{\text{The final decision is made by MPC or 5 layer decision maker}}
]

The Cowshed Implementation Paper explicitly states that MPC is the ultimate decision maker of operators, and CCLL-SEL, SARG-SEL, Light Reinforcement Learning, and Gaussian/Bayesian regulators only correct decision bias or weights, not replace MPC. 

---

# 1. What is the role of the 5 layer?

In the 3 concept paper, the 5 layer has three outputs:

* **Deciding**
* **Advice**
* **Action of Control**

The 4 layer calculates the optimized options and scenarios; then the 5 layer is calculated according to:

* cost;
* Obedience;
* Safety;
* Uncertainty;
* the multiple priorities;
* and guide transferred from the 3 and 4 layer;

It chooses a final decision.

In cowshed implementation, this decision can include the following commands:

* speed of ventilation fan;
* the status of the heater;
* The extent of the damper opening;
* fan speed air circulation;
* status of air intakes;
* On or off some equipment.

So the 5 layer is where the “optimal option” becomes an execution decision.

---

# 2. Application of CCLL/CRP in 5 layer

## 2.1 Add climate priority to decision

CCLL/CRP provides information such as:

[
(k_d,q_d,p_d)
]

In which case:

* (k_d): the identifier of the climatic context;
* (q_d): Trust or quality of matching;
* (p_d): The soft prior of the decision.

For example:

```text
context = hot_dry_normal_wind
confidence = 0.91
ventilation_bias = +0.15
heating_bias = -0.10
comfort_priority = +0.08
```

This information does not make the fan turn on directly; it affects the choice between the options prepared by the 4 layer.

The cowshed paper explains that the CCLL converts historical and local climate patterns into soft priors so that the MPC better interprets the current situation in seasonal, hot, cold, wet or transitional contexts.

---

## 2.2 Change preference among co-valued decisions

Let’s say the two candidate commands are close in cost:

* Command A: Less energy, slightly weaker comfort;
* Command B: A little more energy, better comfort.

If the CCLL indicates current conditions are a hot and high-risk context, climate prior can tilt the choice toward B.

Conceptually:

[
J'_j
====

## J_j

b_{\mathrm{CCLL}}(u_j,k_d,q_d)
]

In which case:

* (J_j): the base cost of the option (j);
* (b_{\mathrm{CCLL}}): underlying bias caused by CCLL;
* (J'_j): Amended cost for final decision.

This bias must be soft and limited; that is, it cannot violate safety restrictions or equipment restrictions.

---

## 2.3 Contributed to Conservative Decision in Unknown Conditions

If the matching quality is low:

[
q_d \ll 1
]

That is, the current situation is not well covered in the historical patterns of the CRP.

In this case the 5 layer can:

* Choose a more conservative choice;
* to reject severe orders;
* make it harder to change the operator;
* Use the fallback mode;
* Mark the decision for human approval.

This role stems from the nature of CRP as the underlying pattern having cluster quality, dispersion and data coverage. The conceptual paper defines CRP as the center of the context, dispersion, sample count and pattern quality. 

---

# 3. Application of SARG in 5 layer

## 3.1 Convert biostatus to decision priority

SARG converts biostatus into guidance package:

[
\Gamma_d=
[
T_{\mathrm{pref},d}^{low},
T_{\mathrm{pref},d}^{high},
\lambda_d^{comfort},
\lambda_d^{energy},
\lambda_d^{vent/heat},
\beta_d^{bio}
]
]

This depending on the decider says:

* What is the preferred temperature range;
* What weight is it?
* how much energy it weighs;
* What is the priority of ventilation or heating;
* How much biobias to enter in the selection.

The cowshed paper stipulates that SARG-SEL and the growth layer provide only “biosoft corrections” and do not directly issue operator commands. 

---

## 3.2 Impact on Cost Function Final Decision

In cowshed implementation, each candidate command is evaluated with the following function:

[
J(u_t^{(j)})
============

\alpha_c C_{\mathrm{comfort}}^{(j)}
+
\alpha_e C_{\mathrm{energy}}^{(j)}
+
\alpha_s C_{\mathrm{safety}}^{(j)}
+
\alpha_f C_{\mathrm{conflict}}^{(j)}
------------------------------------

\beta_b B_{\mathrm{bio}}^{(j)}
]

SARG can affect the following parameters:

[
\alpha_c,\quad
\alpha_e,\quad
\lambda_{\mathrm{vent/heat}},\quad
\beta_b
]

For example, if metabolic heat production is increased:

* The weight of the increase,
* The priority of ventilation is greater;
* Energy savings are temporarily less important;
* Options with more biocompatibility cost less.

The final command is selected from the following relationship:

[
u_t^*
=====

\arg\min_{u_t^{(j)}\in U_t}
J(u_t^{(j)})
]

Thus SARG does not directly determine the value (u_t^*), but rather changes the evaluation structure on which MPC chooses the final option. 

---

## 3.3 Preventing purely energy driven decision

Without SARG, the decision-maker may choose only the less efficient option, even if that option is:

* and increase the heat;
* reduce the consumption of food;
* disrupting daily growth;
* Ignore the heat generation of livestock.

SARG makes the final decision not just based on HVAC and energy, but also its bioeffect.

As a result:

[
\text{Energy-optimal decision}
\neq
\text{Bio-aware trans-domain decision}
]

SARG bridges the gap between the two.

---

# 4. Combined application of CCLL/CRP and SARG in 5 layer

In the 5 layer, these two datasets create two complementary modifier types:

| Data set | Type of effect on decision                   |
| ----------- | ---------------------------------- |
| CCLL/CRP    | Contextual, climatic and uncertainty correction |
| SARG        | Staged, bio- and goal-driven modification   |

Conceptually:

[
J_{\mathrm{final}}(u_j)
=======================

J_{\mathrm{base}}(u_j)
+
\Delta J_{\mathrm{context}}^{CRP}
+
\Delta J_{\mathrm{stage}}^{SARG}
]

In which case:

* (J_{\mathrm{base}}): The cost of comfort, energy, safety and conflict;
* (\Delta J_{\mathrm{context}}^{CRP}): Climatic context induced correction;
* (\Delta J_{\mathrm{stage}}^{SARG}): Stage-induced modification and biotic status.

Then:

[
u_t^*
=====

\arg\min_{u_j}
J_{\mathrm{final}}(u_j)
]

---

# 5. Practical Example in Cattle

Suppose the situation is like this:

### CCLL output

```text
context = hot_dry_normal_wind
confidence = 0.93
ventilation_prior = high
heating_prior = very_low
```

### SARG output

```text
growth_stage = middle_fattening
ADG = below_reference
heat_production = above_reference
comfort_priority = high
energy_priority = medium
biological_bias = positive_for_ventilation
```

### 4 Layer Options

| Option |    Fan |       Damper | Heating | Energy |     Comfort |   Biological effect |
| ----- | ----: | ---------: | -----: | ----: | --------: | ----------: |
| A     |    Low |   Half open |  Off |    Low |      Weak |     Inappropriate |
| B     | Average |        Open |  Off | Average |       Good |       The fit |
| C     |  A lot of it. | Fully open |  Off |  A lot of it. | Very good |       The fit |
| D     | Average |        Open |   Bright |  A lot of it. |     Average | Possession of Conflict |

### Effect of CCLL/CRP

* More ventilation options take the underlying preference;
* option having heating in the hot field is penalized;
* High-assurance decision can use climate prior.

### The SARG effect

* Due to reduced growth and high heat production, comfort and ventilation gain weight;
* Option A is abandoned due to improper bioeffects;
* Option C, despite its high comfort, may be penalized for high energy.

### Final decision

The MPC is likely to choose option B:

```text
fan = medium
damper = open
heating = off
```

However, this order is not issued directly by the CCLL or SARG; it is the result of MPC selection after the implementation of the Climate Prior and BioGuide.

---

# 6. Do CCLL/CRP and SARG read in 5 layer?

There are two possible modes:

## Dissociated architectural mode

Layer 3 and 4 send the processed output to layer 5:

```text
context_prior
context_confidence
comfort_bounds
decision_weights
ventilation_priority
biological_bias
```

In this case, the 5 layer does not read the CCLL or SARG raw file directly; it only consumes the prepared guide package.

## Compact implementation mode on the edge

In a compact controller, the MPC may directly load the SETD-KStore Knowledge Pack, which includes:

* the fields of CCLL;
* Relationships of the SARG Guide;
* the snapshots of politics;
* Cover and Uncertainty;
* Relationships are the guide-decision.

The CCLL/SARG data may be read in the same decision-maker module, but architecturally, its task is still **prior and guidance**, not independent decision. The practical paper says this knowledge is compressed into a loadable package for online edge control so that the controller starts from offline knowledge, not from zero. 

---

# 7. What is not the task of this dataset in the 5 layer?

CCLL/CRP and SARG:

* They are not MPCs.
* Direct steering does not produce fans or heaters;
* They do not bypass the strict safety limit;
* do not replace the logic of preventing operator conflict;
* do not impose the decision of the 5 layer;
* They do not send the command directly to the 6 layer.

Their task is to be grounded, conscious and bio-aware of the decision.

---

# The final result

## CCLL/CRP task in 5 layer

* providing the climate priority for the decision;
* Soft change preferred ventilation, heating, comfort or energy;
* Specify the certainty and extent of field coverage;
* support conservative choice in unknown circumstances;
* Prevent decision no matter the history and local context.

## SARG task on 5 layer

* Provide optimal limits and objectives tailored to the stage;
* Convert feed and growth status to control priorities;
* Adjusting the weights of comfort, energy and biobenefit;
* influence the rating of control options;
* Preventing a decision that is energy-good but bio-inappropriate.

So the correct path is:

[
\boxed{
\text{CCLL/CRP prior}
+
\text{SARG guidance}
+
\text{Layer 4 candidate results}
\rightarrow
\text{MPC decision in Layer 5}
}
]

And no:

[
\boxed{
\text{CCLL/CRP or SARG}
\rightarrow
\text{direct actuator command}
}
]

In one sentence:

> **At the 5 layer, CCLL/CRP modifies the context and certainty of the decision, and SARG determines the bio and phased priority of the decision; however, MPC selects the final command while observing comfort, energy, safety and equipment constraints.**

