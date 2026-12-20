## The original answer

In **layer 4 architecture TDDT**, that is:

[
\boxed{\text{Prediction + What-if Simulation + Optimization}}
]

CCLL/CRP** and SARG** datasets are no longer used solely for "status recognition"; they are used as input reference knowledge to predict scenarios and set up the optimization problem.

In a nutshell:

[
\boxed{\text{CCLL/CRP makes the prediction proportional to the current context}}
]

And

[
\boxed{\text{SARG directs optimization to fit the stage and desired behavior}}
]

The 4 layer predicts and evaluates different scenarios using these two datasets, but does not yet execute the final command. The final decision selection or submission belongs to the 5 layer. The 3 figure assigns the 4 layer explicitly to prediction, "what if" simulation, and optimization. 

---

# 1. Differences in the role of these datasets in 3 layer and 4 layer

This separation is important:

| Layer   | Role of CCLL/CRP and SARG                                              |
| ------ | ---------------------------------------------------------------- |
| The 3 layer | Context matching, reference selection, syncing and cross-domain guide generation |
| The 4 layer | Consume it guides on forecasting, scenario evaluation and optimization setting    |
| The 5 layer | Choosing or converting the result into a decision, recommendation or command                   |

Thus in layer 3 it is possible to generate the following result:

```text
The field: Warm, Wet and low wind
Stage: Middle Growth
Matching Trust: 0.88
Growth deviation: Less than reference
Biopriority: Increased ventilation and comfort
```

The 4 layer takes this information and asks:

> If fans, dampers, heating or ventilation rates are adjusted in different ways, how do temperature, humidity, energy, comfort and growth change, and which scenario is less costly and more appropriate?

---

# 2. CCLL/CRP task in 4 layer

## 2.1 Create underlying prior for prediction

The CCLL/CRP tells the forecast model which climate or operational pattern the current situation should be interpreted.

For example, the prediction of cowshed response is not the same in the following situations:

* the cold and dry day;
* The day is hot and humid;
* the air of transmission;
* A lot of wind;
* Low wind combined with high thermal load of livestock.

CCLL produces soft priors in cowshed implementation, from historical and local climate patterns, so that the MPC does not interpret the current situation based on the instantaneous sample only. 

The underlying output of the CCLL is conceptually:

[
Y_{\mathrm{CCLL},d}
===================

(c_d,k_d,q_d,p_d)
]

In which case:

* (c_d): the current climate vector;
* (k_d): context or reference cluster;
* (q_d): Quality or trust matching;
* (p_d): soft prior applicable in prediction and MPC.

The practical paper states that p_d can bias ventilation, heating, comfort or energy decisions based on long-term local patterns. 

---

## 2.2 Select or adjust the appropriate predictive model

In the 4 layer, the CRP can determine which model, parameter, or prediction coefficients are most appropriate for the current situation.

Conceptually:

[
\hat{x}_{t+1}
=============

F_{k_d}
\left(
x_t,u_t,w_t,h_d
\right)
]

In this regard:

* (F_{k_d}): model or prediction parameters proportional to the context (k_d);
* (x_t): the current state of the state;
* (u_t): The candidate command;
* (w_t): the external condition;
* (h_d): Thermal load of livestock.

For example, the coefficients of the thermal model or QLPV in "hot-wet" conditions can be different from "cold-dry" conditions.

The cowshed paper states that the climate simulator in MPC is used to predict the short-term effect of candidate commands, and the QLPV style model can be used to reduce computational cost. CCLL provides the necessary context for interpreting and biasing this prediction.

---

## 2.3 Build ‘what if’ scenarios

The CRP defines what scenarios are most realistic or likely in the current context.

For example, in the context of “hot and wet”, the 4 layer can examine the following scenarios:

1. Increase ventilation;
2. More opening of the damper;
3. increase the fan speed of air circulation;
4. Combining ventilation and heating reduction;
5. Lack of intervention.

Each scenario runs on the forecast horizon:

[
\hat{x}^{(j)}_{t:t+H}
=====================

M_c
\left(
x_t,u_t^{(j)},w_t,h_d,p_d
\right)
]

where (p_d) is the underlying CCLL prior.

CCLL/CRP therefore helps evaluate scenarios based on the real context, rather than on a generic model without climate memory.

---

## 2.4 Set Uncertainty and Validity Forecasts

The quality of the CRP matching, i.e. (q_d), can determine the degree to which the forecast is trusted.

If:

[
q_d \approx 1
]

The current context is well covered in the reference data, and the model can use prior with more trust.

If:

[
q_d \ll 1
]

Current status is out of coverage or uncertain. In this case, the 4 layer can:

* The forecast will be shorter.
* The penalty increases the risk;
* It makes it harder to secure.
* reduce the prior effect;
* Choose more conservative scenarios.

This application is deduced from the structure of CRP including cluster center, dispersion, sample number and cluster quality; the conceptual paper defines CRP as a set of these components. 

---

# 3. SARG task on 4 layer

## 3.1 Defining Desirable Goal Fits Step

SARG determines what behavior or output is desired at the current stage.

In cattle farming this reference can include:

[
G_s^{SARG}
==========

[
BW_s^{ref},
ADG_s^{ref},
FI_s^{ref},
FE_s^{ref},
HP_s^{ref},
L_s^{ref}
]
]

It means:

* weight of reference;
* optimal daily weight gain;
* The consumption of food is desirable;
* feed yield;
* the production of metabolic heat;
* The acceptable limits of limiting factors.

SARG-SEL uses growth–ration reference pathways and livestock stage information to translate growth status and feed response into climate control priorities. 

---

## 3.2 Convert biotargets to optimization problem parameters

The growth model cannot directly tell the MPC how fast the fan should operate. SARG fills this semantic gap.

For example, if:

* The daily weight gain is less than the reference;
* high metabolic heat generation;
* The risk of heat stress increases;

SARG produces a bioguide package:

[
\Gamma_d =
[
T_{\mathrm{pref},d}^{low},
T_{\mathrm{pref},d}^{high},
\lambda_d^{comfort},
\lambda_d^{energy},
\lambda_d^{vent/heat},
\beta_d^{bio}
]
]

This package can change the following:

* about the temperature of the comfort;
* the weight of the fine;
* weight of energy consumption;
* Priority ventilation or heating;
* Biobias of cost function.

The practical paper introduces this package explicitly as a modifier of MPC preferences and priorities. 

---

## 3.3 Set Multi-Criteria Goal Function

In the 4 layer, SARG enters the target function, not as direct command.

The sample cost function in cowry essay is:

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

SARG can affect:

[
\alpha_c,\quad
\alpha_e,\quad
\beta_b,\quad
T_{\mathrm{pref}}^{low},\quad
T_{\mathrm{pref}}^{high}
]

For example:

* at the risk of thermal stress, (\alpha_c) increases;
* Under normal biological conditions, the weight of energy can be greater;
* At a stage with high heat generation, ventilation priority increases;
* If the growth is less than the reference, (B_{\mathrm{bio}}) becomes more important.

The article emphasizes that SARG only provides soft bioremediation and that MPC still observes comfort, energy, safety and equipment requirements at the same time.

---

## 3.4 Bioconsequential Assessment of Scenarios

SARG is not just a fixed target value. In the "what if" simulation, each scenario is evaluated relative to the bio-reference path.

For each candidate command (u_t^{(j)}):

[
\hat{x}^{(j)}_{t:t+H}
=====================

M_c(x_t,u_t^{(j)},\ldots)
]

Then it can be calculated for its biocompatibility:

[
B_{\mathrm{bio}}^{(j)}
======================

\mathcal{B}
\left(
\hat{x}^{(j)}_{t:t+H},
G_s^{SARG},
\Gamma_d
\right)
]

Let’s see if the candidate scenario is:

* Reduces the risk of thermal stress or not;
* is compatible with livestock heat generation or not;
* support the growth path and feed;
* Reduces the cost of energy without biodamage or not.

---

# 4. Combined application of CCLL/CRP and SARG in 4 layer

In the 4 layer these two datasets are used in complementary form:

[
\boxed{
\text{CRP: The conditions in which we predict.}
}
]

[
\boxed{
\text{SARG: The metric by which we evaluate the forecast results}
}
]

The full flow goes like this:

[
\begin{aligned}
&\text{Shared state from Layer 3}\
&\downarrow\
&\text{CRP/CCLL context and confidence}\
&\downarrow\
&\text{Select/configure prediction model}\
&\downarrow\
&\text{Generate candidate what-if scenarios}\
&\downarrow\
&\text{SARG stage-aware reference and guidance}\
&\downarrow\
&\text{Score climate, energy, safety and biological outcomes}\
&\downarrow\
&\text{Optimize and rank candidates}\
&\downarrow\
&\text{Send optimized result to Layer 5}
\end{aligned}
]

---

# 5. Practical Example in Cattle

Let the 3 layer deliver the following information:

```text
CCLL context:
  warm_humid_low_wind
  confidence = 0.91

Growth stage:
  middle_fattening

SARG deviations:
  ADG below reference
  heat production above reference
  feed efficiency slightly reduced
```

The 4 layer checks a few candidate commands:

| Scenario | Ventilation | Heating |       Damper | Predicted result          |
| ------ | ----: | -----: | ---------: | --------------------------- |
| A      |    Low |  Off |   Half open | Low energy, high tension risk      |
| B      | Average |  Off |        Open | Better comfort, average energy     |
| C      |  A lot of it. |  Off | Fully open | Low tension, high energy.          |
| D      | Average |     Low |        Open | Likelihood of heating and ventilation at the same time |

### Role of CCLL

CCLL says in the context of warm–wet–low wind:

* The heat is more difficult.
* The effect of natural ventilation is less;
* The risk of humidity and heat stress is greater;
* The model should evaluate mechanical ventilation enhancement more realistically.

### Role of SARG

SARG says due to reduced ADG and increased heat generation:

* And it is more important.
* A scenario that only reduces energy is not appropriate;
* Priority should be increased;
* Biohazard must be entered at the cost of the scenario.

As a result, the 4 layer may send scenario B to the 5 layer as the best option. But the final command and execution are still carried out in the 5 and 6 layers.

---

# 6. Their Role in Offline Training 4 Layer

In the offline path, the concept paper places training and validation mainly between the 2, 3 and 4 layers. 

In the process:

1. Simulators generate the future state of each decision;
2. The loop experiences are quickly aggregated;
3. Experience is matched with CRP;
4. The appropriate SARG pattern is selected;
5. The observed and reference behavior difference is calculated;
6. The MRG signal is made;
7. Weights, goals, constraints and optimizer parameters are modified for the next cycle.

The article summarizes this route like this:

[
\text{Fast experience}
\rightarrow
\text{aggregation}
\rightarrow
\text{CRP matching}
\rightarrow
\text{SARG comparison}
\rightarrow
\text{MRG}
\rightarrow
\text{decision-weight update}
]

As a result, CRP and SARG in 4 layer training make the optimizer not just learn from instantaneous rewards, but also:

* know the context of the experience;
* the stage of the system;
* compare the result with a reference behavior;
* Save decision weights for similar future contexts.

---

# 7. What is not CCLL/CRP and SARG task in 4 layer?

This data set:

* They are not climate or growth simulators themselves;
* They do not directly calculate the future state;
* Not the MPC algorithm alone;
* do not issue fan, heater or damper steering;
* do not replace safety and equipment restrictions;
* The final decision does not directly impose the 5 layer.

They are *reference knowledge for configuring, directing and evaluating 4* layer calculations.

---

# The final result

## CCLL/CRP in the 4 layer

Its task is to:

* the ground for the anticipation;
* providing a climate or operational priority;
* Selecting or adjusting the appropriate model and parameters;
* Determine the extent of trust and uncertainty;
* Prioritization of possible scenarios;
* Soft bias decisions ventilation, heating, comfort and energy.

## SARG on the 4 layer

Its task is to:

* providing optimal behavior commensurate with the stage;
* Determine the reference of growth, feed and heat production;
* Converting biodiversion into usable targets and constraints;
* Adjust the weights of the cost function;
* Evaluation of the biocompatibility of candidate scenarios;
* Create soft guide for the optimizer, without issuing direct commands.

Thus, their combined application in the 4 layer is:

[
\boxed{
\text{CCLL/CRP}
\rightarrow
\text{Context-conditioned prediction}
}
]

[
\boxed{
\text{SARG}
\rightarrow
\text{Stage-conditioned objective and evaluation}
}
]

And in a perfect relationship:

[
\boxed{
\text{current context}
+
\text{stage reference}
+
\text{ predictive models}
\rightarrow
\text{simulation of scenarios}
\rightarrow
\text{multi-criteria optimization}
\rightarrow
\text{optimal option for layer 5}
}
]

In one sentence:

> **In the 4 layer, CCLL/CRP determines the predictions under what context and with what priority and certainty, and SARG determines the predicted results based on what bio-target of the pivotal stage should be evaluated and optimized.**

