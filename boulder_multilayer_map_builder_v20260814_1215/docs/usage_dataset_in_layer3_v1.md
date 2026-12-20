In the 3 layer of the TDDT architecture, the CCLL/CRP and SARG datasets do not play the role of "domain model" or "final decision maker"; rather, their role is to convert the output of different twins into a common context and reference for the transdomain couple.

To put it simply:

[
\boxed{\text{CCLL/CRP says what field we are in now}}
]

And

[
\boxed{\text{SARG says in this context and stage, what is the optimal situation}}
]

The 3 layer then generates a guide pack for predicting and deciding the next layers by comparing the current situation with these two references.

---

## 1. Why are these two datasets required in 3 layer?

In the 3 form, the 3 layer consists of three parts:

* **3.1 Common Transdomain Status**
* **3.2 Couple Ultra Domain**
* **3.3 Chronological Synchronization and Multinerchy Loops**

2 layer twins output is not directly comparable. For example, in cattle:

* Climate twini produces temperature, humidity, airflow and energy in a five-minute interval;
* Twini calculates growth in the daily range of weight, daily growth, feed consumption, feed efficiency and heat production.

These variables differ in terms of both meaning and timescale. The 3 layer should include:

1. And the time is at hand;
2. in a common situation;
3. to recognize the current context;
4. determine the current stage of the system;
5. compare the actual situation with the desired pattern;
6. Move the effect of one domain to another.

CCLL/CRP and SARG are reference tools for the same operation. The conceptual paper also introduces CRP, SARG, Middle Loop and KStore as proposed mechanisms for joint status, coupling and temporal coordination. 

---

# 2. CCLL/CRP task in 3 layer

## Definition

**CRP** stands for *Context Reference Patterns*, meaning "Context Reference Patterns".

In the cowshed implementation, its specific domain form is used as **CCLL** or *Climate-Context Local Library*.

[
\text{CCLL} \approx \text{Climate and local implementation of CRP}
]

CRP is the general concept of architecture, but CCLL is the specialized version for the cowshed climate.

## The main question of CCLL/CRP

CCLL/CRP responds:

> What is the current state of the system similar to known historical or simulated context?

For example, the current situation may belong to one of these areas:

* warm and moist;
* cold and dry;
* warm and low wind;
* the transitional season;
* high thermal load of livestock;
* Abnormal or out of coverage climate.

The cowshed paper defines CCLL as a climate context local memory that converts historical and local patterns into soft priors for interpretation of the current situation by the MPC. 

## CCLL Input Data

In cowshed implementation, raw data includes things like:

[
Y=
{
t,,
T_{\text{out}},,
RH_{\text{out}},,
v_{\text{wind}},,
\theta_{\text{wind}},,
R,,
P,,
Rain
}
]

Then the data:

* They will be cleansed;
* on a common time axis;
* They will be resampled and completed;
* become daily and seasonal indicators;
* are encoded into climatic contexts.

Its process is stated in the article as follows:

[
Y_{\mathrm{CCLL}}
=================

Context
\Big(
Aggregate
\big(
ResampleFill
(
Sync
(
Clean(Y)
)
)
\big)
\Big)
]

The final output consists of these components:

[
Y_{\mathrm{CCLL},d}
===================

(c_d,k_d,q_d,p_d)
]

In which case:

* (c_d): Current day climate field vector;
* (k_d): the nearest field or reference cluster;
* (q_d): Quality or reliability of matching;
* (p_d): soft prior to directing subsequent calculations.

This structure is explicitly described in the cowshed implementation paper. 

## Application of CCLL/CRP in 3 layer substrates

### In the 3.1 Substrate: Common Status

CCLL/CRP adds to the common status of the context tag:

[
STD_d=
[
x_d^{climate},
x_d^{growth},
x_d^{energy},
k_d,
q_d,
p_d
]
]

So the common situation does not just contain raw numbers, it specifies:

* What context belongs to;
* how similar it is to reference data;
* How confident is the interpretation of the context.

### In the 3.2 Substrate: Transdomain Couple

The CCLL outlines how current climate conditions should be factored into the interpretation of growth output, energy and control.

For example:

* The same temperature in winter and summer may not have the same control meaning;
* Increasing your energy consumption on a very cold day may be normal.
* Increased ventilation in hot and humid conditions may be more bio-essential.

The CRP therefore provides context in which the relationship between climate, growth and energy cannot be interpreted regardless of historical or seasonal conditions.

### In the 3.3 substrate: temporal harmony

Fast loop five-minute records are converted into daily indicators and then adapted to CCLL fields. As a result, CCLL creates a bridge between fast climate data and slow loop daily analysis.

## True CCLL/CRP output

The CCLL output is not a control command. Its output is a context packet like this:

```text
context_id       = warm_humid_low_wind
context_distance = 0.18
confidence       = 0.86
coverage         = known
climate_prior    = {
    ventilation_bias: +0.12,
    heating_bias: -0.08,
    comfort_priority: +0.05,
    energy_priority: -0.02
}
```

These values are only used for interpreting, coupling and directing subsequent layers.

---

# 3. SARG task on 3 layer

## Definition

**SARG** stands for *Stage-Aware Reference Guidance*, meaning "Step-Aware Reference Guide".

A SARG is a set of reference patterns and paths that determine what the desired state of the system should be at each stage of operation.

In cattle farming, stages can be defined based on:

* the age or day of the breeding period;
* the weight of the body;
* the stage of growth;
* Type of ration;
* level of feed consumption;
* energy or protein restriction status;
* Production of metabolic heat.

The cattle paper introduces SARG-SEL as a phase-driven bioguide component that transforms growth-gray reference pathways and livestock stage information into bioguide for climate decisions. 

## The main question of SARG

SARG responds:

> Given the current stage of growth and existing conditions, what is the optimal biostatus or reference?

For example, at a particular growth stage the reference values may be:

[
G_s^{ref}
=========

[
BW_s^{ref},
ADG_s^{ref},
FI_s^{ref},
FE_s^{ref},
HP_s^{ref},
L_s^{acceptable}
]
]

Which includes:

* weight of reference;
* Daily weight gain reference;
* feed consumption reference;
* feed efficiency reference;
* generating the heat of reference;
* The acceptable range of limiting factors.

## SARG input on 3 layer

SARG uses two groups of information:

### Current Status Information

[
y_d^{growth}
============

[
BW_d,
ADG_d,
FI_d,
FE_d,
HP_d,
L_d
]
]

This information is generated by the 2 layer growth twini.

### Stage Reference Information

[
r_s^{SARG}
==========

[
stage_s,
diet_s,
growth_path_s,
thermal_preference_s,
limits_s
]
]

The current situation is then compared with the appropriate reference of the same step:

[
e_d^{SARG}
==========

## y_d^{growth}

G_s^{ref}
]

For example:

[
e_{ADG}=ADG_d-ADG_s^{ref}
]

[
e_{FI}=FI_d-FI_s^{ref}
]

[
e_{HP}=HP_d-HP_s^{ref}
]

## Application of SARG in 3 layer substrates

### In 3.1 Substrate: Completing Common Status

SARG adds to the common status, “Current Stage” and “Reference Values of the Same Stage”:

[
STD_d=
[
\text{current states},
\text{context},
\text{growth stage},
\text{reference path},
\text{deviations}
]
]

So the common situation doesn’t just say what the livestock now weighs, it specifies:

* At what stage is it located;
* What is the expected weight at this stage?
* How much is the deviation from the reference path.

### In the 3.2 substrate: Creating a climate-bio-energy coupling

SARG converts the growth twin output into variables that climate twin and optimizer can use.

For example, "daily growth slowdown" is not directly a fan command. SARG turns it into a guide package:

[
\Gamma_d=
[
T_{\mathrm{pref},d}^{low},
T_{\mathrm{pref},d}^{high},
\lambda_d^{comfort},
\lambda_d^{energy},
\lambda_d^{vent},
\beta_d^{bio}
]
]

This package can say:

* the temperature range of comfort changes;
* The weight of comfort in the function of cost increases;
* The priority of ventilation is greater;
* Energy savings temporarily become less of a priority;
* Biobias to be added to the decision.

In the practical paper, growth reference paths and stage information become the same type of bio-guide for MPC. 

### On 3.3 Substrate: Slow loop connection to fast loop

Growth outputs are produced on a daily scale, but climate control is performed every five minutes.

SARG transforms the daily guide into a form that can be used in all of the next day’s quick loop steps:

[
\Gamma_d
\longrightarrow
{\Gamma_{d,t}}_{t=1}^{288}
]

If the control step is five minutes, a day consists of 288 step. The bio guide is fixed or gradually modulated in these steps and will only be updated when the new slow loop result is received.

---

# 4. Common relationship of CCLL/CRP and SARG

These two data sets complement each other, and one should not replace the other.

| The component        | CCLL/CRP                             | SARG                                      |
| ------------ | ------------------------------------ | ----------------------------------------- |
| The subject        | Current Context                           | Desirable stage reference                          |
| Question         | What condition are we in now?            | Where should we be at this stage?              |
| Baseline         | History, Environment and Local Conditions           | Growth stage, ration and reference path               |
| Output Type    | context, centroid, confidence, prior | reference, deviation, biological guidance |
| Role          | Interpretation of the situation                          | Assessing the situation relative to the target                 |
| Effect          | Choosing the Right Field                   | Determine the direction of correction                           |
| Direct command | It does not                                | It does not                                     |

Their relationship can be written as follows:

[
k_d,q_d,p_d
===========

Match_{CRP}(c_d)
]

[
s_d
===

StageSelect(y_d^{growth},r_d)
]

[
e_d
===

y_d^{growth}-G_{s_d}^{ref}
]

[
g_d^{meso}
==========

MRG(c_d,k_d,q_d,p_d,s_d,e_d)
]

So:

1. CCLL/CRP identifies the current context;
2. SARG selects the appropriate reference of the stage;
3. The current situation is compared to the reference;
4. Deviations are interpreted according to context;
5. An extra-domain guide is generated.

---

# 5. Accurate data flow in Cattle 3 layer

The practical path can be represented as:

[
\begin{aligned}
&\text{Climate twin records at 5 min}\
&\quad \downarrow\
&\text{Daily aggregation}\
&\quad \downarrow\
&\text{CCLL context matching}\
&\quad \downarrow\
&\text{Growth twin}\
&\quad \downarrow\
&[BW,ADG,FI,FE,HP,L]\
&\quad \downarrow\
&\text{SARG stage/reference matching}\
&\quad \downarrow\
&\text{Context-aware biological guidance}\
&\quad \downarrow\
&\text{Layer 4 prediction and optimization}
\end{aligned}
]

The practical paper explains that the architecture connects the fast-climate loop and the slow-growth loop, and that CCLL and SARG provide climate context support and bioguidance, respectively; while the MPC remains the ultimate decision-maker. 

---

# 6. Do SARG and CCLL/CRP decide on 3 layer?

**No.**

Layer 3:

* It combines the situation;
* It recognizes the ground;
* It sets the stage;
* calculates deviation from reference;
* It produces an extra-domain guide.

But the final command selection, such as turning on the fan or changing the heating power, is done at the decision layer.

So the correct path is:

[
\boxed{
CCLL/CRP + SARG
\rightarrow
\text{Context-aware guidance in Layer 3}
\rightarrow
\text{Optimization in Layer 4}
\rightarrow
\text{Decision in Layer 5}
}
]

No:

[
CCLL/CRP + SARG
\rightarrow
\text{direct actuator command}
]

---

# The final result

In the 3 layer of the TDDT architecture:

### CCLL/CRP

It is a **field memory** that adapts the current situation to historical, local or simulated patterns and generates:

* the ID of the field;
* the nearest centroid;
* distance or similarity;
* Quality and reliability matching;
* the first soft;
* Coverage status or field unknown.

### SARG

is a **step reference memory** for the current step:

* He chooses the right path;
* compares the actual situation with reference;
* specifies the deviation of growth, feed, yields and heat production;
* This makes deviations a usable guide to climate and energy ranges.

Therefore, their combined task in the 3 layer is:

[
\boxed{
\text{multidomain raw state}
\rightarrow
\text{Context detection with CCLL/CRP}
\rightarrow
\text{Selecting step reference with SARG}
\rightarrow
\text{Calculate deviation}
\rightarrow
\text{Production of transdomain guide}
}
]

In one phrase:

> **CCLL/CRP defines the current situation and SARG determines the desired direction of correction; by combining the two, the 3 layer transforms heterogeneous climate, growth, feed and energy data into a common, simultaneous and usable guide for forecasting and decision-making.**

