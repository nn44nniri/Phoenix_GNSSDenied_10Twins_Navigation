# Application of CRP and SARG datasets in 3 layer TDDT architecture for UAV navigation

In the 3 layer of the TDDT architecture, the CRP and SARG datasets do not play the role of "domain twin" or "final decision maker"; rather, they are to convert the output of the various twins of the 2 layer into a common reference and context applicable to the transdomain pair.

To put it simply:

\[
\boxed{\text{CRP Determine what environment the drone is now in–The place is located}}
\]

And:

\[
\boxed{\text{SARG Specifies in this field, Phase and Mission Regime, What is reference behavior?}}
\]

The 3 layer then combines the current state of the three twins `MESA_NAV`, `WingMPET` and `MicroMetTwin` with these two references to create the current context, deviation from the reference, matching quality, and trans-domain guidance for the next layers.

The fundamental point is that:

\[
\boxed{
MicroMetTwin \neq CRP
}
\]

`MicroMetTwin` calculates the current or predicted climate status in coordinates, altitudes and times, while `CRP` is a reference context library for classifying and interpreting the current state.

Also:

\[
\boxed{
SARG \neq \text{The definitive truth of the field}
}
\]

`SARG` is an offline reference and prior library built from `WingMPET` reference execution and `MESA-NAV` navigation evaluation and used for comparison and guidance.

---

# 1. Why are these two data sets required in 3 layer?

The 3 layer consists of three main parts:

* **3.1 Common Transdomain Status**
* **3.2 Couple Ultra Domain**
* **3.3 Chronological Synchronization and Multinerchy Loops**

2's twins output is not directly equivalent or scaled.

For a sample:

* `MESA_NAV` generates position, ground speed, attitude, estimated wind, covariance, observability and navigation validity indicators;
* `WingMPET` produces the flight path and mechanical status, airspeed, time, energy, feasibility, ground margins and obstacles and mission phase status;
* `MicroMetTwin` produces temperature, humidity, pressure, local wind and, in 3D development, the components of 3D wind and its spatial and temporal derivatives at the requested position and time.

These variables in terms of meaning, frame, Unit Unit, Sampling and Uncertainty Rates Are Different. List of layers 3 They have to:

1. to share time;
2. frame and unit align them;
3. put in a cross-domain common situation;
4. identify the current environmental-spatial context;
5. determine or receive the associated phase and operating regime;
6. compare the current situation with the appropriate reference;
7. the effect of one domain on other domains;
8. Consider the quality, validity and uncertainty of the reference and the current situation in the interpretation of the result.

`CRP` and `SARG` are reference tools for performing the context-aware and reference-aware portion of the same operation.

In this architecture:

\[
\boxed{
\text{Current Twin Outputs}
\rightarrow
\text{Shared State}
\rightarrow
\text{CRP Context}
\rightarrow
\text{SARG Reference}
\rightarrow
\text{Deviation/Guidance}
}
\]

---

# 2. CRP task in 3 layer

## Definition

**CRP** stands for *Context Reference Patterns*, meaning "Context Reference Patterns".

In drone navigation, CRP is a region-based underlying dataset that converts valid spatial and environmental conditions within the operating area into compressed reference clusters.

CRP can cover areas of this type:

* temperature and humidity;
* pressure and density of air;
* the speed and direction of the wind;
* components of the wind;
* the window of time;
* the height of the earth;
* the slope and the direction of the slope;
* local relief;
* natural and artificial barriers;
* land infrastructure;
* Magnetic field and magnetic anomaly, if this layer is present on the map.

In runtime, the CRP valid set should be limited to clusters that have *valid location evidence within the operating range*:

\[
\boxed{
CRP_{\mathrm{runtime}}
=
CRP_{\mathrm{in-region}}
}
\]

Mere clusters in the catalog, without a valid location in the region, are kept for proofing and auditing, but should not be artificially attributed to the current state of the drone.

## The main question of CRP.

The CRP replies:

> What field of reference is the current state of the drone's environment and operating position most closely related to?

For example, the current situation can be close to one of these areas in combination:

* strong wind on steep terrain;
* Weak wind in an almost flat area;
* lower pressure at higher altitude;
* Area with greater obstacle density;
* Terrain with a lot of relief;
* field with magnetic gradient suitable for navigation anchor;
* Environmental condition outside of reference coverage.

Thus, CRP is not just a “climate”, but it can be a multilayered context of the environment-earth-time-field.

## CRP input data in runtime

In runtime, the CRP is not re-created. A current field vector is generated from the 3 layer data, for example:

\[
c_m =
\left[
T_m,
RH_m,
p_m,
\rho_m,
\mathbf W_m,
h_T,
slope,
relief,
obstacle,
magnetic,
time
\right]
\]

In which case:

* \(T_m\): Local temperature;
* \(RH_m\): Local relative humidity;
* \(p_m\): Local pressure;
* \(\rho_m\): air density, if available or calculated;
* \(\mathbf W_m\): Local wind vector;
* \(h_T\): The height of the ground;
* `slope`: The slope of the earth;
* `relief`: Local ruggedness;
* `obstacle`: Compressive description of obstacles;
* `magnetic`: description of the magnetic field;
* `time`: context or time window.

Then the matching of the field is done:

\[
\boxed{
(k_m,q_m,d_m,\nu_m)
=
Match_{CRP}(c_m)
}
\]

In which case:

* \(k_m\): ID of the selected CRP cluster;
* \(q_m\): Quality or confidence matching;
* \(d_m\): Distance or criterion dissimilar to cluster;
* \(\nu_m\): Coverage status, validity or field unknown.

If no cluster of sufficient quality is found, the result should be marked as **out-of-context/unknown**; the nearest cluster should not be accepted as definitive truth.

## Application of CRP in 3 layer substrates

### In the 3.1 substrate: Common status

CRP adds to the common transdomain status, environmental context and quality:

\[
STD_m=
[
X_m^{MESA},
X_m^{Wing},
X_m^{Climate},
k_m,
q_m,
d_m,
\nu_m
]
\]

So `STD` is not just a set of raw states; it specifies:

* And what is the land of the land?
* Which field of reference cluster is concerned with;
* How high is this matching;
* Whether the situation is contained within the reference data coverage or not.

### 3.2 Substrate: Ultradomain Couple

CRP helps the 3 layer interpret the output of twins according to the actual conditions of the region.

For example:

* Increased navigation error in a nearly flat terrain can mean a different meaning of the same error value in a strong gradient terrain;
* The MESA wind error in a nearly uniform wind field is not interpreted as the same error in a field with the same extreme gradient;
* Higher power consumption of WingMPET against headwinds may be acceptable with the reference record of the same field;
* Decreased magnetic visibility in a field with a smooth field can be expected;
* The reduction in clearance in a cluster with a high density obstacle should be interpreted more sensitively.

So the CRP helps:

\[
\boxed{
\text{An identical numerical value}
\not\Rightarrow
\text{Same interpretation in all fields}
}
\]

### In the 3.3 substrate: temporal coordination

Quick loop data can be aggregated in a meso window:

\[
E_m^{agg}
=
Aggregate
\left(
E_k^{fast}
\right)
\]

Then the field vector is created from this aggregated data:

\[
c_m=\Phi_C(E_m^{agg})
\]

And the appropriate CRP is selected:

\[
(k_m,q_m,d_m,\nu_m)=Match_{CRP}(c_m)
\]

In this way, CRP builds a bridge between fast three-twin data and context-aware analysis at a lower rate.

## True CRP output

The output of the CRP is not a flight command or an actuator command. An underlying package can be as follows:

```text
crp_id              = 17
context_distance     = 0.21
context_confidence   = 0.84
coverage             = known
time_window          = 12-18
terrain_class        = high_relief
wind_class           = strong_crosswind
magnetic_context     = informative
obstacle_context     = moderate
```

These values are used for **interpretation, reference selection, coupling and subsequent layer redirects**.

---

# 3. SARG task in 3 layer

## Definition

**SARG** stands for *Stage-Aware Reference Guidance*, meaning "Step-Aware Reference Guide".

In drone navigation, SARG is an offline, stage-aware, context-aware library of reference behavior **mission–flight–energy–navigation**.

Each SARG canonical record belongs to a specified combination:

\[
\boxed{
\text{Regime}
\times
\text{Mission Phase}
\times
\text{CRP}_{in-region}
}
\]

In the SARG build, `WingMPET` and `MESA-NAV` are run stand-alone, and SARG is used as a runtime reference, rather than being generated in runtime again from scratch.

Mission phases can include:

\[
\mathcal P=
\{P1,P2,P3,P4,P5,PX\}
\]

The SARG contract is used for normal procedures and emergency/return situations, respectively.

SARG can also have several reference operating regimes, e.g. corresponding regimes of economic range, durability, balanced flight, rapid flight, wind resistance, ground/barrier safety, return, emergency situation, failure tolerance and exit risk.

## The main question of SARG

SARG responds:

> Given the context of the current CRP, mission phase and operational regime, what was the behavior of the flight reference and navigation, and how much has the current situation deviated from it?

A compressed reference vector can be written like this:

\[
G_{r,p,c}^{ref}
=
[
L^{ref},
t^{ref},
E^{ref},
V_a^{ref},
V_g^{ref},
C_{ground}^{ref},
C_{obstacle}^{ref},
\sigma_p^{ref},
O_p^{ref},
q_{nav}^{ref}
]
\]

In which case:

* \(L^{ref}\): length of reference path;
* \(t^{ref}\): reference flight time;
* \(E^{ref}\): energy or fuel reference;
* \(V_a^{ref}\): Air speed reference;
* \(V_g^{ref}\): Ground speed reference;
* \(C_{ground}^{ref}\): The margin of reference ground;
* \(C_{obstacle}^{ref}\): the margin of the reference barrier;
* \(\sigma_p^{ref}\): Uncertainty of the reference position;
* \(O_p^{ref}\): Reference observability index;
* \(q_{nav}^{ref}\): Quality or confidence of navigation reference.

SARG can also hold `status`, `phase_used`, `flight_ok`, `nav_ok`, reference path/waypoint and provenance records.

## SARG input in 3 layer

SARG in runtime uses two groups of information.

### Current Status Information

A comparable current state vector can be constructed from `STD`:

\[
y_m^{UAV}
=
[
\hat{\mathbf p},
\hat{\mathbf v}_g,
\mathbf V_a,
\mathbf W,
E,
C_{ground},
C_{obstacle},
\mathbf P_p,
O_p,
Feasibility
]
\]

It is a combination of the output of three twins and the variables derived in the 3 layer.

### SARG Reference Key

Selecting a SARG record should be done as a minimum of these three dimensions:

\[
\boxed{
(r_m,p_m,k_m)
}
\]

In which case:

* \(r_m\): Current operating regime or reference regime evaluated;
* \(p_m\): Mission Phase;
* \(k_m\): The current CRP identifier.

So:

\[
\boxed{
G_m^{SARG}
=
Select_{SARG}(r_m,p_m,k_m)
}
\]

If the regime has not yet been determined in the 3 layer, the 3 layer should not select a regime as the final decision; in that case, it can prepare the SARG candidate set for the same phase and CRP:

\[
\mathcal G_m^{SARG}
=
\left\{
G_{r,p_m,k_m}^{ref}
\mid
r\in\mathcal R
\right\}
\]

To evaluate the prediction/optimization and decision layers further.

## Calculation of deviation from SARG

The current situation is compared to the selected authority:

\[
\boxed{
e_m^{SARG}
=
y_m^{UAV}
-
G_m^{SARG}
}
\]

For example:

\[
e_L=L_m-L^{ref}
\]

\[
e_t=t_m-t^{ref}
\]

\[
e_E=E_m-E^{ref}
\]

\[
e_{\sigma_p}
=
\sigma_{p,m}-\sigma_p^{ref}
\]

\[
e_{O_p}
=
O_{p,m}-O_p^{ref}
\]

These deviations should be interpreted together with the confidence and validity of both parties. If the current status or SARG record is invalid or low-trust, the numerical discrepancy alone should not be used as a deterministic deviation.

## Application of SARG in 3 layer substrates

### In 3.1 Substrate: Completing Common Status

SARG can add to common status, phase, regime, reference and deviation:

\[
STD_m=
[
\text{current states},
\text{CRP context},
\text{mission phase},
\text{regime},
\text{SARG reference},
\text{deviations}
]
\]

So the common situation doesn’t just tell where the drone is now or how fast it is, it also specifies:

* in which phase of the mission is located;
* In what environment is it located;
* what SARG reference is recoverable for this situation;
* How much is the current status difference with reference.

### In 3.2 Substrate: Creating a Flight–Navigation–Climate Couple

SARG helps compare the heterogeneous outputs of three twins in the form of a shared mission reference.

For a sample:

* `WingMPET` can show mechanically the route is feasible;
* `MESA_NAV` can show the same path in terms of poor navigation observability;
* The `MicroMetTwin` can show local wind change relative to the SARG reference field.

In this case, the SARG does not redirect directly, but a guide packet is generated for the next layers, for example:

\[
\Gamma_m=
[
\delta_{path},
\delta_{time},
\delta_{energy},
\delta_{clearance},
\delta_{nav},
q_{ref},
q_{context}
]
\]

This package can state:

* The current path is longer or shorter than the reference.
* The time of arrival has increased relative to the reference;
* Energy consumption has crossed the reference range;
* the edge of the earth or barrier has been reduced;
* Uncertainty navigation has been increased;
* Horizontal visibility has been reduced;
* The context or reference quality is sufficient or inadequate to apply the guide.

### 3.3 substrate: connecting the meso loop to the fast loop

Fast records of three twins are aggregated in the meso window. At the end of the window:

1. The current CRP field is determined;
2. The mission phase is determined or received from the mission state;
3. The current regime or set of candidate regimes is determined;
4. The appropriate SARG record is retrieved;
5. The current state deviation is calculated from the reference;
6. The meso guide package is created.

This guide will be available to the quick loop until the next update, but it should not replace the true state of three twins.

In a compact form:

\[
\Gamma_m
\longrightarrow
\{
\Gamma_{m,k}
\}_{k\in \text{fast window}}
\]

---

# 4. Relationship between CRP and SARG

These two data sets complement each other, and one should not replace the other.

| The component | CRP | SARG |
| --- | --- | --- |
| The subject | Environmental and Spatial Current Context | Mission Behavior Reference in a Regime and Phase |
| Question | What field are we in now? | In this context and phase, what is the reference behavior? |
| Baseline | Climate, Earth, Time, Obstacles, Fields of Reference | Offline Run WingMPET and MESA-NAV for Reference Scenarios |
| Main runtime key | `CRP_ID` | `Regime × Phase × CRP_ID` |
| Output Type | context, distance, confidence, coverage | reference, status, confidence, deviation |
| Role | Interpreting the current situation | Assessment of status relative to reference |
| Effect | Choosing the Right Field | Build diversion guide and reference |
| Direct command | It does not | It does not |

Their relationship can be written as follows:

\[
(k_m,q_m,d_m,\nu_m)
=
Match_{CRP}(c_m)
\]

\[
p_m
=
PhaseSelect(STD_m)
\]

\[
G_m^{SARG}
=
Select_{SARG}(r_m,p_m,k_m)
\]

\[
e_m^{SARG}
=
Compare
\left(
y_m^{UAV},
G_m^{SARG}
\right)
\]

\[
g_m^{meso}
=
MRG
\left(
c_m,
k_m,
q_m,
d_m,
\nu_m,
p_m,
r_m,
e_m^{SARG},
q_m^{SARG}
\right)
\]

So:

1. CRP identifies the current context;
2. The mission phase is determined;
3. The current regime or regime candidates are specified;
4. SARG retrieves the appropriate reference;
5. The current situation is compared to the reference;
6. Deviations are interpreted according to context and confidence;
7. An extra-domain guide is generated.

Two principles should always be maintained:

\[
\boxed{
CRP\ \text{state It does not replace current}
}
\]

And:

\[
\boxed{
SARG\ \text{The final decision does not issue the mission}
}
\]

---

# 5. Accurate data flow in 3 navigation layer of UAV

The practical path of the data can be represented as follows:

\[
\begin{aligned}
&
\left\{
MESA\_NAV,
WingMPET,
MicroMetTwin
\right\}
\\
&\quad \downarrow
\\
&
\text{Fast Layer-2 records}
\\
&\quad \downarrow
\\
&
\text{Time / Unit / Frame / Quality / Uncertainty alignment}
\\
&\quad \downarrow
\\
&
STD_k
\\
&\quad \downarrow
\\
&
\text{Meso aggregation}
\\
&\quad \downarrow
\\
&
c_m=\Phi_C(E_m^{agg})
\\
&\quad \downarrow
\\
&
CRP\ context\ matching
\\
&\quad \downarrow
\\
&
(k_m,q_m,d_m,\nu_m)
\\
&\quad \downarrow
\\
&
\text{Mission Phase + Regime / Regime Candidates}
\\
&\quad \downarrow
\\
&
SARG\ reference\ lookup
\\
&\quad \downarrow
\\
&
\text{Current vs. Reference deviation}
\\
&\quad \downarrow
\\
&
\text{Meso Reference Guidance}
\\
&\quad \downarrow
\\
&
\text{Layer 4 prediction and optimization}
\\
&\quad \downarrow
\\
&
\text{Layer 5 decision}
\end{aligned}
\]

In the fast loop, the most important source of information is the actual output of the twins.

For a sample:

\[
X_k^{fast}
=
\left[
\hat{\mathbf p}_k^{MESA},
\hat{\mathbf v}_{g,k}^{MESA},
\mathbf P_k^{MESA},
O_{p,k}^{MESA},
\mathbf V_{a,k}^{Wing},
E_k^{Wing},
F_k^{Wing},
\mathbf W_k^{Climate},
p_k^{Climate},
T_k^{Climate}
\right]
\]

In the meso interval, these data are converted into features comparable to CRP and SARG.

## `MicroMetTwin`'s role in this stream

`MicroMetTwin` should meet **current/forecast** climate conditions.

For example:

```text
temperature
relative_humidity
pressure
wind_u
wind_v
wind_w
wind_gradient
wind_temporal_derivative
```

This data directly describes the current state of the environment.

CRP should not replace this data in the normal case.

## `WingMPET`'s role in this stream

The `WingMPET` provides the mechanical and missional status of the flight:

```text
path / trajectory state
airspeed
groundspeed
flight time
energy or fuel
ground clearance
obstacle clearance
feasibility
phase
```

In SARG, WingMPET’s offline outputs are the role of **mission simulation reference**.

## `MESA_NAV`'s role in this stream

`MESA_NAV` provides GNSS-free navigation status:

```text
estimated position
estimated velocity
attitude
estimated wind
covariance
horizontal observability
anchor validity
navigation confidence
```

In runtime, these outputs are the real state of the estimator; in SARG, the offline execution output of MESA plays the navigation capability reference role.

## The key to the three twins.

One of the basic relationships for comparing the state of the three domains:

\[
\boxed{
\mathbf V_g
=
\mathbf V_a
+
\mathbf W
}
\]

It is.

In the interpretation of Layer 3, compatibility can be residual as:

\[
\mathbf r_V
=
\mathbf V_g^{MESA}
-
\mathbf V_a^{Wing}
-
\mathbf W^{Climate}
\]

He complimented.

This residual is an example of transdomain consistency and is not the same as CRP/SARG. CRP and SARG help *interpret and reference* it.

---

# 6. Do SARG and CRP decide on 3 layer?

**No.**

Layer 3:

* The state of twins is aligned;
* Creates a cross-domain common situation;
* It recognizes the CRP field;
* registers or determines the mission phase;
* retrieves the appropriate SARG reference;
* It calculates the deviations;
* interpret consistency, quality and uncertainty;
* Generates an extradomain guide for subsequent layers.

However, the 3 layer should not directly:

* the command to servo;
* change the throttle;
* impose a new final waypoint to autopilot;
* select the final operating regime without deciding the higher layers;
* Issue a final decision on return, landing or change of mission.

So the correct path is:

\[
\boxed{
CRP + SARG
\rightarrow
\text{Context/Reference-aware Guidance in Layer 3}
\rightarrow
\text{Prediction/Optimization in Layer 4}
\rightarrow
\text{Decision in Layer 5}
}
\]

No:

\[
CRP + SARG
\rightarrow
\text{Direct Flight-Control Command}
\]

Even if a SARG record shows that a track, regime, or phase performed well in similar offline conditions, this result is only a valid **reference/prior within its coverage area**.

---

# Final result

In the 3 layer TDDT architecture for drone navigation:

### CRP

A **area-based context memory** that adapts the current state to environmental-spatial reference patterns and generates or provides:

* the field identifier or `CRP_ID`;
* centroid or cluster reference description;
* distance or similarity;
* confidence or matching quality;
* the state of coverage;
* the field of climate;
* terrain and obstacle;
* the context of the time;
* Magnetic field, if any.

### SARG

A **step reference memory and mission-aware context** is used to combine:

\[
\boxed{
Regime
\times
Phase
\times
CRP_{\mathrm{in-region}}
}
\]

It provides reference information, including:

* the direction and behavior of the flight reference;
* Time and energy reference;
* mechanical capability;
* ground clearance and barrier;
* the MESA-NAV navigation indicators;
* uncertainty and observation;
* status and confidence;
* deviation of current status relative to reference.

Thus, their combined task in the 3 layer is:

\[
\boxed{
\text{Raw multi-twin states}
\rightarrow
\text{Shared trans-domain state}
\rightarrow
\text{CRP context identification}
\rightarrow
\text{SARG reference retrieval}
\rightarrow
\text{Deviation and consistency interpretation}
\rightarrow
\text{Trans-domain guidance}
}
\]

In one phrase:

\[
\boxed{
\text{CRP He says «What field are we in?»;
SARG He says «For this context, Phase and Regime What Reference Do We Have»;
Layer 3 The current status dispute with it turns the reference into a transdomain guide.}
}
\]

And the final boundary should always be preserved:

\[
\boxed{
\text{Layer 3 = State + Context + Coupling + Reference Guidance}
}
\]

\[
\boxed{
\text{Layer 4 = Prediction / Optimization}
}
\]

\[
\boxed{
\text{Layer 5 = Final Decision}
}
\]
