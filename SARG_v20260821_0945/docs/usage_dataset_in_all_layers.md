## The main summation

The datasets **CRP/CCLL** and **SARG** should not be limited to a single layer. In the 3 seven-layer architecture:

* **The main read, match and mix location: 3 layer**
* **Main computational use location for prediction and optimization: 4 layer**
* **Final but indirect effect location: Layer 5**
* **Data source for building them: 1 and 2 layers**
* **Possible online modification or update location: 7 layer**

Therefore, the exact answer is that **CRP/CCLL and SARG are mainly knowledge components of the 3 and 4 layers, resulting in the decision of the 5 layer**. These data sets themselves do not directly issue control commands.

---

# 1. Their place in 3 shape architecture

Figure 3 defines the TDDT architecture paper as:

1. Multi-domain physical system
2. Twins Dedicated Domain
3. Transdomain Unified Model

   * 3.1 Transdomain Common Status
   * 3.2 Ultra-Domain Couple
   * 3.3 Chronological Synchronization and Multilayer Loops
4. Prediction, scenario simulation and optimization
5. Decision, Proposal or Control Action
6. The Real Execution Environment
7. Error feedback and online compatibility

In the offline path, the article states that training and validation are mainly done between the 2, 3 and 4* layers. 

## Compressive mapping

| Data set |          Source layer | Main Usage Layer |         Impact layer |
| ----------- | -----------------: | ----------------: | --------------------: |
| CRP or CCLL |              1 and 2 |             3 and 4 | 5 and if 7 compatibility |
| SARG        | 2 and slow loop output |             3 and 4 | 5 and in case of 7 compatibility |

---

# 2. What is the exact task of CRP?

## CRP in Concept Paper

CRP stands for **Context Reference Patterns**, meaning "Context Reference Patterns".

This dataset converts the various conditions in which the system may be placed into identifiable reference patterns. Historical, simulated, or operational data is first erased, synchronized, unified, and normalized; then similar samples are converted into underlying clusters.

For example, in a drone, CRP can include:

* different wind regimes;
* Type of topography;
* the quality of the sensors;
* the stage of flight;
* level of uncertainty;
* The kind of environmental disturbance.

In cattle use, the functional form of CRP is implemented as **CCLL-SEL**.

## What is CCLL related to CRP?

CCLL stands for **Climate-Context Local Library**. In the Cattle article, CCLL can be seen as **implementation of the CRP specific domain for the Cattle Climatic Context**, rather than a completely separate concept.

CCLL converts historical and local climate data into fields such as:

* the cold season;
* the warm season;
* Wet conditions;
* dry conditions;
* the transitional conditions;
* little or much wind;
* Low or high radiation.

The cowshed paper explains that CCLL erases, synchronizes, resamples and aggregates raw climate data, and ultimately creates a context memory including the climate vector, closest context, matching quality, and soft prior for the MPC. 

## Practical Task of CRP/CCLL

Suppose the current state of the cowshed is:

* the temperature outside is high;
* a lot of moisture;
* Low wind;
* A lot of radiation;
* The summer season.

CCLL compares the current situation to historical patterns, saying:

> The current state belongs to the "warm-wet-low-wind" cluster with confidence 0.87.

This output helps the MPC not interpret the current situation based solely on a momentary measure, but also from the historical experience of the same type of situation.

So the CRP/CCLL task is:

[
\text{Current State}
\rightarrow
\text{Context Matching}
\rightarrow
\text{Context ID, confidence, prior}
]

It means:

1. detection of the current context;
2. Find the nearest reference pattern;
3. Calculate the quality or reliability of matching;
4. Generating soft prior for forecasting and decision making;
5. Prevent decision-maker start from the state of no experience.

---

# 3. What is the exact SARG task?

SARG stands for Stage-Aware Reference Guidance, meaning "Step-Aware Reference Guide".

The CRP says:

> What field are we in now?

But SARG says:

> Given the current stage of the system, what should be the desired behavior or reference?

Thus SARG is not a purely descriptive dataset; it contains the desired reference paths, ranges and behaviors at different stages of operation.

## in cattle application

In the cattle article, SARG-SEL uses the following:

* the stage of growth;
* the weight of the body;
* weight gain daily;
* the consumption of food;
* feed yield;
* the production of metabolic heat;
* Limit energy or protein;
* Growth and Diet Reference Path.

This information is then converted into usable guidance for the MPC. The article stipulates that SARG-SEL transforms growth status, feed response, heat generation and limiting factors into "biological guides for climate control decisions." 

For example, the SARG output could be:

* The preferred temperature comfort range is reduced;
* The weight of the penalty increases;
* The priority of ventilation is greater;
* The energy limit becomes a little softer;
* Due to the higher heat generation of heavy livestock, the priority of heat disposal is increased.

In the cowhide article, the generated guide can be displayed as the following package:

[
\Gamma_d =
[
T_{\mathrm{pref},d}^{low},
T_{\mathrm{pref},d}^{high},
\lambda_d^{comfort},
\lambda_d^{energy},
\lambda_d^{vent},
\beta_d^{bio}
]
]

This package includes preferred comfort range, comfort weight, energy weight, ventilation priority and biobias.

---

# 4. CRP and SARG joint task in TDDT loops

The concept paper states the following path:

[
\text{Fast records}
\rightarrow
\text{Aggregation}
\rightarrow
\text{CRP matching}
\rightarrow
\text{SARG selection/comparison}
\rightarrow
\text{MRG}
\rightarrow
\text{Optimizer update}
]

First, the quick loop records are aggregated. Then:

1. Aggregated status is matched to CRP clusters;
2. Based on the detected field and the current stage, the appropriate SARG pattern is selected;
3. The actual or simulated behavior is compared to the desired behavior of SARG;
4. Differences between them, along with constraints, uncertainty and matching qualities are converted into MRG signals;
5. MRG is returned to the fast loop to correct weights, targets, constraints and optimizer parameters. 

Conceptually:

[
g_d^{meso}
==========

MRG
\left(
e_d^{episode},
C_k^{CRP},
G_s^{SARG}
\right)
]

In which case:

* (e_d^{episode}): Aggregated experience of the period;
* (C_k^{CRP}): the reference field selected;
* (G_s^{SARG}): reference behavior proportional to the step;
* (g_d^{meso}): An inter-loop guide to correcting subsequent decisions.

---

# 5. Their role in each layer

## Layer 1: Multi-Domain Physical System

CRP and SARG do not run on this layer, but their initial data can be sourced from this layer.

In the cattle shed:

* temperature and humidity;
* the conditions of the outside air;
* the consumption of energy;
* the state of the operators;
* the weight of the livestock;
* the consumption of food;
* Growth data.

So the 1 layer is **operating data source**, not the primary location of data set usage.

---

## 2 Layer: Domain-specific twinsies

The 2 layer contains specialized simulators; in the example of cattle ranching:

* climate and energy twin;
* Twin growing livestock;
* Model of feed consumption and digestion;
* Model of heat generation.

The output of these twins is used to construct or complete SARG and evaluate CRP samples.

For example:

[
\text{Growth Twin Outputs}
==========================

[BW,ADG,FI,FE,HP,L]
]

These outputs are compared to SARG reference paths.

But CRP and SARG are not the twin of the 2 layer**. They are not independent simulator models; they are knowledge sources and reference patterns that use the output of twins.

---

## Layer 3: Transdomain Unified Model — Original Matching Location

This layer is the main site of use for CRP and SARG.

### In the 3.1 Substrate: Common Status

The current features of the system are aligned in the form of a situation:

* the time;
* the field;
* stage of operation;
* the state of the climate;
* the state of life;
* Uncertainty;
* The quality of the data.

This is the basis for searching in CRP and SARG.

### In the 3.2 Substrate: Transdomain Couple

CRP and SARG make communication between domains usable:

* the climate context of CRP;
* Growth stage and optimal behavior of SARG;
* Effect of growth on thermal load;
* Effect of climate on growth and feed.

### In the 3.3 substrate: time loops

Here the quick loop data is aggregated and compared to CRP and SARG. This is the same role as the middle loop or the interloop guide.

So **reading files, record selection, near-context matching, step reference selection and MRG generation are mainly done in the 3 layer**.

---

## Layer 4: Forecasting and Optimization — Computational Consumption Location

CRP and SARG outputs are used in the 4 layer to modify prediction and optimization calculations.

The CRP/CCLL can be:

* the prior determination;
* Identify more likely scenarios;
* select the parameters of the QLPV model;
* The weight is uncertain.

The SARG can:

* determine the reference path;
* change the desired range;
* Set goals and constraints;
* modify the weights of the cost function;
* Calculate the current and desired state difference.

In the cowshed paper, MPC is the final decision maker, but CCLL, SARG, RL and the Gaussian/Bayesian regulator provide only prior, guidance or decision bias. 

---

## Layer 5: Decision or Control — Indirect Impact

The CRP and SARG in the 5 layer are not read directly to issue the operator command.

The final command is determined by the MPC:

[
u_t^*
=====

\arg\min_{u_t^{(j)}\in U_t}
J(u_t^{(j)})
]

CRP and SARG only modify components of the cost function, constraints, priorities or weights.

So the correct path is:

[
CRP/SARG
\rightarrow
\text{Guidance}
\rightarrow
\text{Prediction/Optimization}
\rightarrow
MPC
\rightarrow
u_t^*
]

No:

[
CRP/SARG
\not\rightarrow
\text{Actuator Command Directly}
]

The practical paper also emphasizes that the MPC uses bio-guidance as a soft modification and still observes comfort, energy, safety and equipment requirements. 

---

## Layer 6: Real Execution

In this layer only the final command of the 5 layer is executed on the fan, heater, damper and other equipment.

CRP and SARG are not directly tasked at this layer.

---

## Layer 7: Online Feedback and Compatibility

After the execution of the decision:

* The actual response is measured;
* The prediction error is determined;
* The quality of CRP matching is assessed;
* The appropriateness of the SARG guide is checked;
* Uncertainty and cover patterns are updated.

Therefore, the 7 layer can be used in the adaptive version of the system for:

* Modification of the center of CRP clusters;
* correcting the certainty of any field;
* identification of unknown context;
* Modification of the course or limits of the SARG reference;
* reducing the validity of an unsuccessful pattern;
* Update weights and uncertainty.

However, in the article, **CRP/SARG’s primary position is not the 7 layer**; the 7 layer provides only the feedback necessary to modify or calibrate them.

---

# 6. Difference between CRP/CCLL and SARG

| Feature        | CRP / CCLL                                      | SARG                                           |
| ------------ | ----------------------------------------------- | ---------------------------------------------- |
| The main question    | What field are we in now?                     | At this point, what is the desired behavior?                |
| The nature of nature        | Descriptive and Context-Based                             | Guided and driven stage                            |
| Main Data    | Climate, Environment, Mission, Sensor Quality, Disturbing       | Stage, Reference Path, Objectives and Desirable Scopes     |
| Output        | field id, centroid, distance, confidence, prior | Favorable reference, limits, priorities, weights and guidance |
| Role in MPC   | Interpretation of status and prior selection                      | Modification of purpose, adverb and cost function                    |
| Direct command | Good                                             | Good                                            |

---

# The final result

In mapping in the form of 3:

> **CRP/CCLL and SARG are essentially reference knowledge data sets for the 3 layer and the 4 layer.**

* In **layer 3** the current state of alignment, the CRP field is detected, the SARG pattern is selected and the inter-ring guide is made.
* In **4 Layer** this guide is used for forecasting, scenario simulation, setting goals, constraints and optimizer weights.
* In the 5 layer, only the result of them through MPC affects the final decision.
* Layers **1 and 2** generate the data and model output necessary to construct and evaluate these datasets.
* Layer **7** can correct their validity, uncertainty or content using actual error.
* They are not directly involved in the 6 layer.

So the more accurate statement is:

[
\boxed{
L1/L2:\ Data\ Source
\rightarrow
L3:\ Match\ and\ Fuse
\rightarrow
L4:\ Predict\ and\ Optimize
\rightarrow
L5:\ Indirect\ Decision\ Influence
\rightarrow
L7:\ Feedback\ and\ Update
}
]

In cowshed implementations, CCLL is CRP-specific and domain-specific climate sample** and SARG stage-driven bioguide memory**; both are stored in the final knowledge pack so that the edge controller starts with the climatological prior and pre-learned bioguide instead of learning from zero. 

