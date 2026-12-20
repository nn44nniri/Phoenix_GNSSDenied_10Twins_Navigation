# Integrated mechanical–track–time–energy formalism Phoenix VTOL — FA version compatible with dual-rotor tailsitter
## The retained name of formalism: **WingMPET**

**Layer alignment version 2:** `20260820_1141` — compatible with `TDDT_Dynamic_NTwin_Layer2_details_FA_v2.md`

Wing Mechanics–Path–Energy–Time Formalism for Phoenix VTOL  
**Phoenix dual-rotor tailsitter VTOL according to `config/phoenix_drone_v3.yaml`  
**Flight skirt:** Vertical takeoff, hover, forward transition, cruise, reverse transition and vertical landing  
**Execution Framework:** Reference model 6-DOF with reduced cost model for online programming on edge  
**Authorized operators:** Left motor only, Right motor, Left elevon and Right elevon available in Phoenix  
Sensors used for energy matching/validation:* Battery only, IMU, airspeed, barometer and valid wind input from MESA/Climate; no new sensors are added to the aircraft.  

> **Rule of Version:** Any fixed-wing-only relation of the previous version that was incompatible with hover or transition, in this version either converted to the all-flying envelope 6-DOF relation or kept only as wing-borne reduction with explicit gate.

## Abstract

This version extends WingMPET from a point-mass fixed-wing formalism to a specific Phoenix dual-rotor tailsitter mechanical–energy formalism, without losing the 2.5D structure of the map, collision constraint, objective function, and independence from graphics. The reference mechanical model uses the nonlinear dynamics of six degrees of freedom of tailsitter and force/rotation component decomposition; this selection is consistent with the published full-envelope models for dual-rotor tail-sitters [11]. For transition, the reduced longitudinal model and offline solution of trajectory optimization are maintained as light surrogate [12] and the actuator dynamics and input latency are entered according to transition studies [13].

In Phoenix, the propulsion model is based on two real rotors with `7.864e-6 N/(rad/s)^2` constants, `800 rad/s` maximum speed, and `0.016/0.020 s` high/low time constants. The propwash effect on each elevon is modeled with the officially calibrated coefficients found in `phoenix_drone_v3.yaml`, and YAML's low-trust forward-flight derivatives are only used as cruise engineering surrogates, not "Phoenix validated dynamics".

For edge, iterative solving of 6-DOF over the long horizon is avoided: 6-DOF propagation with fixed-dimensional vector algebra, detailed first-order engine updates, fixed lookups, and an 3-DOF transition model is used for reference generation. This separation is consistent with real-time execution of models and tail-sitter controllers on flight/HIL hardware in official sources [11], [14], [15].

## Source Policy and Credit Level

- **[P]** is the explicit parameter in `phoenix_drone_v3.yaml` and is used in this document as the configuration contract.
- **[S]** The source-identified parameter is from the official Phoenix/SDF model and its provenance is recorded in YAML.
- **[J]** is a relationship whose structure is adapted from a peer-reviewed journal article tail-sitter/VTOL.
- **[A]** is a low-cost engineering approximation for edge implementation and must be validated with the actual data/official Phoenix model.

---

# 1. Domain, Claim and Validity Level of Formalism

## 1.1. Target

The goal is to define a closed, computable problem for Phoenix VTOL that simultaneously generates:

1. 3D path without collision on 2.5D map;
2. the time of flight;
3. the electrical energy consumption;
4. Ability to run a path in one of the modes `HOVER`, `TRANSITION` or `WINGBORNE`;
5. Low cost trajectory/reference for downstream controller without adding new actuator or sensor.

The official flight mode set is

$$
\boxed{\mathcal M_F=\{H,T,W\}}
$$

$H$ is hover/vertical mode, $T$ is transition mode and $W$ is wing-borne mode.

## 1.2. Nature of compilation

The reference model of this version uses rigid-body dynamics of six degrees of freedom and the sum of the forces and torques of the body; this structure for cover hover to cruise is consistent with the nonlinear full-angle-of-attack tail-sitter model reported in Mechatronics [11]. The planner model for transition can use a longitudinal reduction of three degrees of freedom, as this reduction in optimization and flight experiment of a tail-sitter is used for the sweep transition [12].

The two computational levels are separate:

$$
\boxed{
\mathcal F_{WingMPET}
=\mathcal F_{6DOF}^{ref}
\oplus
\mathcal F_{edge}^{red}
}
$$

$\mathcal F_{6DOF}^{ref}$ is the physical reference model and $\mathcal F_{edge}^{red}$ is the reduced planner model.

## 1.3. Basic assumptions compatible with Phoenix

1. The base mission mass is $m=0.65\,\mathrm{kg}$, and the payload changes only up to the YAML bound [P].
2. The only physical actuators are two motors and two elevators; there is no independent rudder, independent aileron or tilt-servo.
3. The thrust direction and axes of the official Phoenix model are mapped to the canonical body framework with a fixed, pre-validated transformation; this transformation is not estimated in runtime.
4. `jsbsim_forward_flight_estimates` coefficients are low-trust and are used only for wing-borne surrogate [A].
5. Stall and coordinated-turn restraints are only active in wing-borne and do not apply to hover as physical adverbs.
6. Phoenix's official propwash model is considered valid for the low-speed/hover diet and is soft-gated with wing-borne weight gain [S,A].
7. The map and barrier are still 2.5D, and no graphical requirements enter formalism.
8. The actual energy, in case of battery telemetry, is calculated from $V_BI_B$; the predicted energy is obtained from surrogate of the 11 segment.
9. No “flight validated full Phoenix” claim is made solely from estimated derivatives of YAML.

## 1.4. Phoenix Hardware Contract

The main parameters used directly in this version are:

| the Group | Contract quantity |
|---|---|
| Crime | $m=0.65\,\mathrm{kg}$ |
| Wing | $S=0.12\,\mathrm{m^2}$, $b=0.64\,\mathrm m$, $\bar c=0.19\,\mathrm m$ |
| inertia | $I_{xx}=0.0147563$, $I_{yy}=0.00638929$, $I_{zz}=0.0177\,\mathrm{kg\,m^2}$ |
| Engine | Double engine, $\omega_{max}=800\,\mathrm{rad/s}$, $k_T=7.864\times10^{-6}\,\mathrm{N/(rad/s)^2}$ |
| Engine Response | $\tau_\uparrow=0.016\,\mathrm s$, $\tau_\downarrow=0.020\,\mathrm s$ |
| thrust | $T_{max,i}=5.03296\,\mathrm N$ and $T_{max,\Sigma}=10.06592\,\mathrm N$ |
| elevon | $|\delta_L|,|\delta_R|\le0.53\,\mathrm{rad}$ |
| Speeds | $V_{stall}=9.1$, $V_{cmd,min}=12$, $V_{cr}=13$, $V_{max}=18\,\mathrm{m/s}$ |
| Battery | 3S LiPo, $V_{nom}=11.1\,\mathrm V$, $Q_B=2.2\,\mathrm{Ah}$, $E_{use}=20.5\,\mathrm{Wh}$ |
| the Power | $P_{hover}=80\,\mathrm W$, $P_{cont}=240\,\mathrm W$, $P_{peak}=350\,\mathrm W$ |
| Propwash coefficients | $k_L=3.48\times10^{-6}$, $k_D=1.75\times10^{-6}$, $k_M=-3.44\times10^{-7}$ |

Each table-top value comes from `phoenix_drone_v3.yaml` and its change must be done through configuration, not hard-code dispersed in FMU.

# 2. Coordinates, elevation and map of 2.5D

## 2.1. Coordinate device

The canonical navigation framework is NED:

$$
\mathcal N=\{N,E,D\},\qquad
\mathbf r^n=[p_N,p_E,p_D]^T.
$$

The canonical body framework is FRD:

$$
\mathcal B=\{x_b\!:\mathrm{Forward},\ y_b\!:\mathrm{Right},\ z_b\!:\mathrm{Down}\}.
$$

The $\mathbf R_b^n(\mathbf q)$ matrix takes the body vector to the NED and the unit quaternion $\mathbf q_b^n$ displays the body attitude relative to the NED.

The official Gazebo Phoenix model has different historical axes; therefore, a fixed $\mathbf C_S^b\in SO(3)$ matrix is defined to convert the SDF axis to FRD in the integration layer and validated once with the formal model. $\mathbf C_S^b$ is a fixed geometric parameter and is not a sensor or estimated state.

To maintain compatibility with previous versions map relationships, the following aliases are defined:

$$
x\equiv p_E,\qquad y\equiv p_N,\qquad h\equiv h_{MSL}=h_0-p_D.
$$

## 2.2. Ground Function

The ground elevation function remains unchanged:

$$
\boxed{h_T(x,y)}
$$

and must be obtained from the DEM of the same region and the specified datum.

## 2.3. MSL and AGL height separation

$$
\boxed{h_{AGL}=h_{MSL}-h_T(x,y)}
$$

and equal clearance adverb

$$
\boxed{h_{AGL}\ge h_{clr}}
$$

It is.

## 2.4. The inherent limitation of 2.5Next

The 2.5D representation is suitable for route planning and collision, but does not model rigid-body orientation; the attitude is maintained only in the dynamic state of 6-DOF.

# 3. Inputs and Outputs of the Issue

## 3.1. Peripheral Inputs

$$
\mathcal E=\{h_T,\mathcal O,\mathbf w^n(\mathbf r,t),\rho(\mathbf r,t),T_a(\mathbf r,t),P_a(\mathbf r,t)\}.
$$

Wind can enter from Climate Twin or from the valid MESA-NAV output; `JSBSim truth` and `MAVLink WIND estimate` in validation must have separate semantic and not be replaced by independent sensors.

## 3.2. Drone Inputs

$$
\mathcal P=\{m,\mathbf I,S,b,\bar c,C_{L,max},C_{L,min},C_{D0},k_D,\alpha_{stall},\Theta_{motor},\Theta_{battery},\Theta_{pw},\Theta_{lim}\}.
$$

This set consists only of `phoenix_drone_v3.yaml` and constant geometric transformations.

## 3.3. Mission Input

$$
\mathcal G=\{\mathbf r_0,\mathbf q_0,\mathbf r_f,h_{clr},t_0,\mathcal W,\text{mode constraints}\}.
$$

In the GNSS-denied mission, $\mathbf r_0$ can be the known coordinates of the origin, and there is no need for online GPS for WingMPET.

## 3.4. Outputs

The official output of this version is

$$
\boxed{
\mathcal Y=
\{\mathbf r(t),\mathbf v(t),\mathbf q(t),\boldsymbol\omega(t),
\mathbf u(t),\mathcal M_F(t),L,t_f,E_B,J,\mathrm{feasible},\mathcal Q\}
}
$$

where $\mathcal Q$ reports the quality/credit level of the route and the active model.

No non-realistic actuator output is generated like the independent rudder.

# 4. state vector and control vector

## 4.1. Mechanical mode Reference 6-DOF

The Phoenix state vector is defined as:

$$
\boxed{
\mathbf x=
\begin{bmatrix}
(\mathbf r^n)^T&
(\mathbf v^n)^T&
(\mathbf q_b^n)^T&
(\boldsymbol\omega^b)^T&
\omega_L&\omega_R&
SoC
\end{bmatrix}^{T}
}
$$

where $\boldsymbol\omega^b=[p,q,r]^T$ is the angular rate of the body. The quaternion is held with the $\|\mathbf q_b^n\|=1$ constraint, so the minimal mode for solver can have three-component attitude-error if needed.

## 4.2. physical control canonical

Only four real Phoenix actuators enter formalism:

$$
\boxed{
\mathbf u=
[u_L,u_R,\delta_L,\delta_R]^T
}
$$

With restraint

$$
0\le u_L,u_R\le1,
\qquad
|\delta_L|,|\delta_R|\le0.53\ \mathrm{rad}.
$$

To be compatible with the current `pt_lib` API, the `roll,pitch,throttle,yaw` pilot-domain commands can be converted to the same four actuators by the ArduPilot mixer; formalism uses the actual post-mixer values for physical calculation and does not define a new actuator.

The collective/expansive coordinates are merely algebraic variables:

$$
u_\Sigma=\frac{u_L+u_R}{2},\qquad
u_\Delta=\frac{u_R-u_L}{2},
$$

$$
\delta_\Sigma=\frac{\delta_L+\delta_R}{2},\qquad
\delta_\Delta=\frac{\delta_R-\delta_L}{2}.
$$

## 4.3. Reduced edge mode for transition

For reference generation on edge hardware, the following longitudinal reductions are allowed:

$$
\boxed{
\mathbf x_{red}=[V_x,V_z,\theta,q,\omega_\Sigma,SoC]^T,
\qquad
\mathbf u_{red}=[u_\Sigma,\delta_\Sigma]^T
}
$$

Provided that roll/yaw are kept stable in trim or internal control.The use of 3-DOF/longitudinal transition model as constraint has been empirically reported in tail-sitter optimization [12]; in this release, reduced model does not take the place of reference model 6-DOF for validation.

## 4.4. Flying modes and soft weight

Wing-borne weights are only made from Phoenix contract speeds:

$$
\xi_V=\operatorname{clip}\!\left(
\frac{V_a-V_{stall}}{V_{cmd,min}-V_{stall}},0,1
\right),
$$

$$
\boxed{\lambda_W=3\xi_V^2-2\xi_V^3}
$$

And so $\lambda_W=0$ is in the hover/under-stall area and $\lambda_W=1$ is from the forward-flight command limit upwards. This blending is an engineering approximation [A] to prevent a discontinuous switch; the formal mode is received from the controller's state machine or deduced from the same weight for planning.

# 5. Model of atmosphere and air density in terms of altitude

## 5.1. Standard troposphere model

For normal drone altitudes and within the troposphere range:

\[
T_a(h)=T_0-\mathcal L h,
\]

\[
p_a(h)=
p_0
\left(
\frac{T_a(h)}{T_0}
\right)^{\frac{g}{R_d\mathcal L}},
\]

\[
\boxed{
\rho(h)=
\frac{p_a(h)}{R_dT_a(h)}
=
\rho_0
\left(
1-\frac{\mathcal L h}{T_0}
\right)^{
\frac{g}{R_d\mathcal L}-1
}
}
\]

With standard values:

\[
T_0=288.15\ {\rm K},
\quad
p_0=101325\ {\rm Pa},
\quad
\rho_0\simeq1.225\ {\rm kg\,m^{-3}},
\]

\[
\mathcal L=0.0065\ {\rm K\,m^{-1}},
\quad
R_d=287.04\ {\rm J\,kg^{-1}K^{-1}},
\quad
g=9.80665\ {\rm m\,s^{-2}}.
\]

Aiello, Valavanis and Rizzo The explicit relationship \(\rho(h)=p(h)/(RT(h))\), Temperature drop rates and standard constants have been used for the energy cost of a fixed-wing drone [[2]](https://doi.org/10.1007/s10846-022-01608-1). Settele and Bittner They also used altitude-dependent atmospheres in flight and electric propulsion models [[4]](https://doi.org/10.1007/s13272-019-00398-x).

## 5.2. Atmospheric Axis Data Model

If measured pressure and temperature or meteorological data are available, the standard model is replaced by:

\[
\rho(x,y,h,t)=
\frac{p_a(x,y,h,t)}
{R_dT_v(x,y,h,t)},
\]

that \(T_v\) is the virtual temperature. In the dry air model, \(T_v=T_a\).

## 5.3. Transmission path of height effect

The height effect in the full model is conveyed as follows:

\[
h_{\rm MSL}
\longrightarrow
\rho(h)
\longrightarrow
q_\infty
\longrightarrow
\{\mathbf F_A,\mathbf F_T\}
\longrightarrow
P_{pred}
\longrightarrow
E_B,SoC.
\]

Therefore, air density is not just an aerodynamic coefficient; it also affects lift/drag wing-borne, power induced in hover, and projected electrical energy.

---

# 6. Wind, air speed and ground speed

## 6.1. Spatial–temporal wind field

Wind is defined in the NED:

$$
\boxed{\mathbf w^n=\mathbf w^n(\mathbf r^n,t)}.
$$

## 6.2. The exact relationship of speeds

The airspeed of the fuselage without the assumed fixed-wing is equal to

$$
\boxed{
\mathbf v_a^b=\mathbf R_n^b(\mathbf q_b^n)\big(\mathbf v^n-\mathbf w^n\big)
}
$$

And

$$
\boxed{V_a=\|\mathbf v_a^b\|}.
$$

This relationship is not singular in $V_a\rightarrow0$, because the unit-vector direction is not required to define thrust.

## 6.3. Angle of attack and lateral wing-borne slip

Only when $V_a>V_\epsilon$ and $\lambda_W>0$ are we in FRD framework

$$
\alpha=\operatorname{atan2}(v_{a,z}^b,v_{a,x}^b),
\qquad
\beta_a=\operatorname{atan2}\!\left(v_{a,y}^b,\sqrt{(v_{a,x}^b)^2+(v_{a,z}^b)^2}\right).
$$

In hover, $\alpha$ and $\beta_a$ are not used for mandatory constraint.

## 6.4. Material derivative of wind

If required, the full wind-gradient model, the environmental acceleration on the track is equal to

$$
\boxed{
\mathbf a_w^n=\frac{\partial\mathbf w^n}{\partial t}
+\left(\nabla\mathbf w^n\right)\mathbf v^n
}
$$

whose basis is reported in wind-shear and time-varying ambient wind modeling [9], [10]. At edge, if valid gradients are not available, this term is not assumed to be zero unless its uncertainty is passed to margin/quality.

## 6.5. Constant wind mode

If $\partial_t\mathbf w=0$ and $\nabla\mathbf w=0$ are $\mathbf a_w=0$ and the speed relationship are reduced to the standard vector wind triangle.

# 7. 3D kinematics and attitude

Transitional kinematics:

$$
\boxed{\dot{\mathbf r}^n=\mathbf v^n}.
$$

The cinematic attitude:

$$
\boxed{
\dot{\mathbf q}_b^n=\frac12\,\boldsymbol\Omega(\boldsymbol\omega^b)\mathbf q_b^n
}
$$

where $\boldsymbol\Omega(\boldsymbol\omega)$ is the standard quaternion-rate matrix. At the end of each numerical step, the quaternion is normalized.

For the next 2.5 path, $x=p_E$, $y=p_N$ and $h=h_0-p_D$ are geometric aliases and should not be replaced by state attitude.

# 8. Mechanical Dynamics 6-DOF Phoenix in all flight envelope

## 8.1. Transitional Equations

Unlike the previous point-mass version, thrust is no longer assumed to be in line with airspeed.

$$
\boxed{
m\dot{\mathbf v}^n
=m\mathbf g^n
+\mathbf R_b^n
\left(
\mathbf F_A^b+\mathbf F_T^b
\right)
}
$$

which is $\mathbf g^n=[0,0,g]^T$ in NED. This rigid-body structure is compatible with the nonlinear 6-DOF tail-sitter full-envelope model [11], [14].

## 8.2. Periodic Equations

$$
\boxed{
\mathbf I\dot{\boldsymbol\omega}^b
=\mathbf M_A^b+\mathbf M_T^b
-\boldsymbol\omega^b\times(\mathbf I\boldsymbol\omega^b)
}
$$

that Phoenix inertia matrix of YAML is equal to

$$
\mathbf I=
\operatorname{diag}(0.0147563,0.00638929,0.0177)\ \mathrm{kg\,m^2}
$$

The cross-terms in configuration are zero; if the formal future model gives a non-zero value, the same equation accepts without changing its structure.

## 8.3. Total force and torque

$$
\mathbf F_T^b=\mathbf F_{T,L}^b+\mathbf F_{T,R}^b,
$$

$$
\mathbf M_T^b=
\sum_{i\in\{L,R\}}
\left(
\mathbf r_{T,i}^b\times\mathbf F_{T,i}^b
+\mathbf M_{Q,i}^b
\right).
$$

Aerodynamics is written as a component sum:

$$
\mathbf F_A^b=\lambda_W\mathbf F_{FW}^b+(1-\lambda_W)\mathbf F_{PW}^b,
$$

$$
\mathbf M_A^b=\lambda_W\mathbf M_{FW}^b+(1-\lambda_W)\mathbf M_{PW}^b.
$$

This blending is for edge [A]. high-fidelity/validation model should be compared to the official Phoenix model that has calibrated aerodynamic model [16].

## 8.4. model-fidelity limitation

The above relationships are formal dynamic forms, but the forward-flight coefficients in YAML are "engineering estimate, confidence low", so transition/cruise trajectories must be calibrated with flight/wind-tunnel data or the official Phoenix model before making an operational claim.

# 9. Aerodynamic model compatible with hover–transition–cruise

## 9.1. wing-borne dynamic pressure

$$
\boxed{q_\infty=\tfrac12\rho V_a^2}.
$$

## 9.2. low trust forward-flight coefficients Phoenix

For $V_a>V_\epsilon$ and $\lambda_W$ weight, with $\hat p=p b/(2V_a)$, $\hat q=q\bar c/(2V_a)$ and $\hat r=r b/(2V_a)$ we have:

$$
C_L=\operatorname{sat}_{[C_{L,min},C_{L,max}]}
\left(C_{L0}+C_{L\alpha}\alpha+C_{Lq}\hat q+C_{L\delta}\delta_\Sigma\right),
$$

$$
\boxed{C_D=C_{D0}+k_D C_L^2},
$$

$$
C_m=C_{m0}+C_{m\alpha}\alpha+C_{mq}\hat q+C_{m\delta}\delta_\Sigma,
$$

$$
C_Y=C_{Y\beta}\beta_a,
\qquad
C_l=C_{l\beta}\beta_a+C_{lp}\hat p+C_{l\delta}\delta_\Delta,
$$

$$
C_n=C_{n\beta}\beta_a+C_{nr}\hat r.
$$

The `CY_dr` and `Cn_dr` semesters included in the YAML Estimated Bank are not intentionally used in this version, as Phoenix does not have an independent physical rudder. Yaw caused by differential thrust in the $\mathbf M_T$ and true aerodynamic coupling is taken into account.

Wing-borne forces/retroverts are constructed in aerodynamic/body axes with standard conversions from $L=q_\infty SC_L$, $D=q_\infty SC_D$ and moment coefficients. $C_{L0},C_{L\alpha},\ldots$ values are only low-trust `jsbsim_forward_flight_estimates` surrogates [P,A].

## 9.3. model propwash official Phoenix

For each side of the $i\in\{L,R\}$, the Phoenix calibrated plugin model that has YAML provenance is used at a low cost:

$$
\boxed{L_{pw,i}=k_L\omega_i^2\delta_i},
$$

$$
\boxed{D_{pw,i}=k_D^{pw}\omega_i^2\delta_i^2},
$$

$$
\boxed{M_{pw,i}=k_M^{pw}\omega_i^2\delta_i}.
$$

The official values are

$$
k_L=3.48\times10^{-6},\quad
k_D^{pw}=1.75\times10^{-6},\quad
k_M^{pw}=-3.44\times10^{-7}.
$$

The force vectors are formed in formal SDF axes with `forward_axis=[0,0,1]` and `upward_axis=[1,0,0]` and then transferred to FRD with $\mathbf C_S^b$. Left and right effect points are $(0,+0.195,0.036)$ and $(0,-0.195,0.036)$ meters in source frame, respectively [S].

The torque of the effect point as well.

$$
\mathbf M_{cp,i}^b=\mathbf r_{cp,i}^b\times\mathbf F_{pw,i}^b
$$

It is.

## 9.4. stall and wing-borne range

The stall adverb is defined only in wing-borne:

$$
\lambda_W\,\max(0,V_{stall}-V_a)=0
$$

In a trajectory whose mode is $W$. In hover, $V_a<V_{stall}$ is fully allowed and the wing lift does not have to hold weight.

The reference stall angles $12^\circ$ and $C_{L,max}=1.05$ are from YAML [P].

# 10. Phoenix VTOL flight capability limits

Hard general provisions:

$$
\boxed{0\le u_L,u_R\le1},
\qquad
\boxed{|\delta_L|,|\delta_R|\le0.53\ \mathrm{rad}},
$$

$$
|p|\le300^\circ/s,\qquad
|q|\le200^\circ/s,\qquad
|r|\le150^\circ/s,
$$

$$
V_a\le18\ \mathrm{m/s},
\qquad
n\le2.5,
$$

And the ground/barrier clauses of 13 are in place.

In the wing-borne:

$$
V_a\ge V_{stall}+\Delta V_{safe},
\qquad
|\beta_a|\le12^\circ,
\qquad
|\phi|\le45^\circ,
\qquad
|\gamma|\le20^\circ.
$$

In hover/vertical, lower-bound stall, coordinated-bank, and sideslip wing-borne are disabled.

$$
\boxed{T_L+T_R\ge m g + T_{margin}}
$$

For station keeping or vertical acceleration positive; with the base mass, Phoenix’s conventional thrust-to-weight ratio is more than one, but the actual margin should be checked with the payload and battery voltage.

In transition, all the actuator and body-rate constraints remain hard, and the wing-borne constraints with $\lambda_W$ are soft-activated so that the $V_a\to0$ singularity is not created.

# 11. Closed electric propulsion branch for Phoenix

## 11.1. Dynamics of each engine

The target speed steering of each motor is obtained from the normalized throttle:

$$
\boxed{\omega_{c,i}=\omega_{max}u_i},\qquad \omega_{max}=800\ \mathrm{rad/s}.
$$

The source-identified first-order response is equal to

$$
\dot\omega_i=\frac{\omega_{c,i}-\omega_i}{\tau_i},
$$

the U S

$$
\tau_i=
\begin{cases}
0.016\ \mathrm s,&\omega_{c,i}\ge\omega_i,\\
0.020\ \mathrm s,&\omega_{c,i}<\omega_i.
\end{cases}
$$

And for edge it is discrete precisely:

$$
\boxed{
\omega_{i,k+1}=\omega_{c,i,k}
+(\omega_{i,k}-\omega_{c,i,k})e^{-\Delta t/\tau_i}
}.
$$

This selection inputs the actuator dynamics effect, reported as important for transition tail-sitter, at a fixed computational cost [13].

## 11.2. thrust and reaction torque double rotor

$$
\boxed{T_i=\min(k_T\omega_i^2,T_{max,i})}
$$

With the

$$
k_T=7.864\times10^{-6}\ \mathrm{N/(rad/s)^2},
\qquad T_{max,i}=5.03296\ \mathrm N.
$$

The Thrust vector:

$$
\mathbf F_{T,i}^b=T_i\mathbf e_{T,i}^b.
$$

Reaction Torque:

$$
\boxed{Q_i=s_i k_QT_i},\qquad k_Q=0.023\ \mathrm m,
$$

that $s_L$ and $s_R$ have opposite sign due to CW/CCW rotation [S].

## 11.3. Lightweight power model for planning

Total disc level of two locusts:

$$
A_\Sigma=2\pi\left(\frac{D_p}{2}\right)^2,
\qquad D_p=0.2032\ \mathrm m.
$$

Ideal Hover Induced Power:

$$
P_{i,h}(T_\Sigma)=\frac{T_\Sigma^{3/2}}{\sqrt{2\rho A_\Sigma}}.
$$

The Phoenix calibration coefficient is made from the official hover anchor:

$$
\boxed{
\kappa_h=\frac{P_{hover}}
{P_{i,h}(mg)}
},\qquad P_{hover}=80\ \mathrm W.
$$

The forward chain returns are YAML values:

$$
\eta_\Sigma=\eta_{prop}\eta_{motor}\eta_{inv}
=0.75\times0.8\times0.95.
$$

The edge power surrogate:

$$
\boxed{
P_{pred}=\operatorname{clip}\!\left[
(1-\lambda_W)\kappa_hP_{i,h}(T_\Sigma)
+\lambda_W\frac{T_\Sigma V_a}{\eta_\Sigma},
0,P_{peak}
\right]
}
$$

where $P_{peak}=350\,\mathrm W$ is [P,A]. In extended operation, the adverb $P_{pred}\le240\,\mathrm W$ is applied; passing up peak is allowed only for a limited time and in accordance with thermal/ESC validation.

This power model is a mission surrogate, not a replacement for the motor/propeller bench-test map.

## 11.4. Energy and SoC from real battery

If a valid battery telemetry is available:

$$
\boxed{P_{B,meas}=V_BI_B},
\qquad
\boxed{E_B(t)=\int_{t_0}^{t}V_BI_B\,dt}.
$$

In prediction without telemetry:

$$
\boxed{\dot{SoC}=-\frac{P_{pred}}{E_{use}}},
\qquad
\boxed{E_B=E_{use}(SoC_0-SoC)},
$$

With the $E_{use}=20.5\,\mathrm{Wh}=73800\,\mathrm J$.

To check the mission-level voltage drop, thevenin model is allowed at least:

$$
V_B\approx V_{nom}-R_B I_B,
\qquad
P_{pred}=V_BI_B,
$$

where $V_{nom}=11.1\,\mathrm V$ and $R_B=0.08\,\Omega$ are estimates [P]. Because the $V_{oc}(SoC)$ curve does not exist in YAML, this version does not invent it; accurate voltage-curve must be added from bench data.

## 11.5. Electric restraint

$$
0\le SoC\le1,
$$

$$
I_i\le18\ \mathrm A\quad\text{(Motor limit)},
\qquad
I_{ESC,i}\le20\ \mathrm A,
$$

$$
I_B\le44\ \mathrm A\quad\text{(Pack estimate)}.
$$

Any unknown thermal limit must be recorded in the quality flag and calibrated with a bench test, rather than making the desired constant.

# 12. Combustion propellant branch — off the Phoenix domain

`phoenix_drone_v3.yaml` defines only the dual-motor electric propulsion and LiPo battery. Therefore all equations of combustion engine, BSFC, fuel mass and tank of the previous version are omitted for **this official profile** and no fuel variable enters the state or Phoenix target function.

To maintain the numbering and integrity of the document, this section remains as the explicit out-of-scope marker:

$$
\boxed{\mathcal P_{combustion}=\varnothing\quad\text{for Phoenix v3}.}
$$

Adding a combustion branch in the future requires another hardware profile and should not be mixed with Phoenix v3.

# 13. Definition of collision barriers and constraints

## 13.1. Workspace

\[
\mathcal W\subset\mathbb R^3.
\]

The set of obstacles:

\[
\mathcal O(t)
=
\bigcup_{j=1}^{N_O}
\mathcal O_j(t).
\]

Free space:

\[
\mathcal W_{\rm free}(t)
=
\mathcal W\setminus\mathcal O(t).
\]

This set definition aligns with the formal definition of free space and path in 2(https://doi.org/10.1007/s10846-022-01608-1).

## 13.2. The 2.5D ejected barrier

For an obstacle with horizontal \(B_j\) footprint and upper \(h_{j,\rm top}(x,y,t)\) height:

\[
\mathcal O_j(t)=
\left\{
(x,y,h):
(x,y)\in B_j(t),
\quad
h_T(x,y)\leq h\leq h_{j,\rm top}(x,y,t)
\right\}.
\]

## 13.3. Safety inflation

UAV dimensions, map error, state estimation error, wind error and control margin are combined with safety radius:

\[
r_{\rm safe}
=
r_{\rm body}
+
r_{\rm nav}
+
r_{\rm map}
+
r_{\rm wind}
+
r_{\rm ctrl}.
\]

Swollen barrier:

\[
\mathcal O_j^+(t)
=
\mathcal O_j(t)
\oplus
\mathbb B(r_{\rm safe}),
\]

\(\oplus\) is the sum of Minkowski and \(\mathbb B(r)\) is the closed sphere of \(r\) radius.

## 13.4. Hard Adverb Non-collision

\[
\boxed{
\mathbf p(t)
\notin
\mathcal O_j^+(t),
\qquad
\forall j,\ \forall t\in[t_0,t_f]
}
\]

Or with the marked distance function:

\[
\boxed{
d_s
\left(
\mathbf p(t),\mathcal O_j(t)
\right)
\geq
r_{\rm safe}
}
\]

The distance from fixed and moving obstacles is proposed in the optimal time problem of 8 (https://doi.org/10.3934/naco.2021023) and not hitting the fixed wing path of 2 (https://doi.org/10.1007/s10846-022-01608-1) and 7 (https://doi.org/10.3390/drones6030069).

## 13.5. Earth Adverb

\[
\boxed{
h(t)
-
h_T(x(t),y(t))
\geq
h_{\rm clr}
}
\]

If you need a ceiling height relative to the ground:

\[
h(t)
-
h_T(x(t),y(t))
\leq
h_{\rm AGL,max}.
\]

and the legal or functional ceiling of MSL:

\[
h_{\min,\rm MSL}
\leq
h(t)
\leq
h_{\max,\rm MSL}.
\]

---

# 14. Route length, part time and cost

## 14.1. Geometric length of track

\[
\boxed{
J_L=
L_{\rm path}
=
\int_{t_0}^{t_f}
\|\dot{\mathbf p}(t)\|_2\,dt
}
\]

Discrete form:

\[
\boxed{
J_L^{(d)}
=
\sum_{i=0}^{N-1}
\|\mathbf p_{i+1}-\mathbf p_i\|_2
}
\]

Length minimization under curvature and collision constraints is used in 7 (https://doi.org/10.3390/drones6030069) and comparison of the shortest path with the optimal energy path in 3 (https://doi.org/10.1007/s13272-023-00666-x).

## 14.2. Time to arrive

\[
\boxed{
J_T=
t_f-t_0
=
\int_{t_0}^{t_f}1\,dt
}
\]

Fragment form:

\[
\Delta s_i=
\|\mathbf p_{i+1}-\mathbf p_i\|_2,
\]

\[
\boxed{
\Delta t_i=
\frac{\Delta s_i}{V_{g,i}}
}
\]

\[
\boxed{
J_T^{(d)}
=
\sum_{i=0}^{N-1}\Delta t_i
}
\]

The relationship between plot time and ground speed is presented in 3 (https://doi.org/10.1007/s13272-023-00666-x) and the optimal time goal in 8 (https://doi.org/10.3934/naco.2021023).

## 14.3. Mechanical energy of the component in the force–power model

\[
\Delta E_{{\rm mech},i}
=
P_{{\rm shaft},i}\Delta t_i.
\]

In the simple model of constant efficiency:

\[
\Delta E_{{\rm bat},i}
=
\left[
\frac{
T_iV_{a,i}
}{
\eta_{p,i}\eta_{{\rm Mot},i}\eta_{{\rm Inv},i}
}
+
P_{{\rm av},i}
+
P_{{\rm aux},i}
\right]
\Delta t_i.
\]

Rienecker and Energy Partners take the piece from the Trust/Pessa, Air speed, Time, The slope of the path and the wind build [[3]](https://doi.org/10.1007/s13272-023-00666-x).

---

# 15. Border and destination conditions

## 15.1. Fixed destination

\[
\mathbf p(t_0)=\mathbf p_s,
\]

\[
\mathbf p(t_f)\in\mathcal G,
\]

where \(\mathcal G\) can be the sphere or bearing box around the destination:

\[
\mathcal G=
\left\{
\mathbf p:
\|\mathbf p-\mathbf p_g\|_2
\leq r_g
\right\}.
\]

If necessary:

\[
V_a(t_0)=V_s,
\quad
V_a(t_f)=V_f,
\]

\[
\psi(t_0)=\psi_s,
\quad
\psi(t_f)\in\Psi_f.
\]

## 15.2. Choose from multiple destinations

\[
\mathcal G_{\rm goal}
=
\bigcup_{k=1}^{N_G}
\mathcal G_k.
\]

Form set:

\[
\mathbf p(t_f)\in
\mathcal G_{\rm goal}.
\]

The correct mixed form:

\[
y_k\in\{0,1\},
\qquad
\sum_{k=1}^{N_G}y_k=1,
\]

\[
\|\mathbf p(t_f)-\mathbf g_k\|_2
\leq
r_k+M(1-y_k).
\]

The selected destination indicator:

\[
k^*=
\arg\max_k y_k.
\]

In the event of a difference in the value of the destinations, the cost or reward of the destination is added to the target function:

\[
J_G=
\sum_{k=1}^{N_G}
c_{G,k}y_k.
\]

---

# 16. Phoenix Unified Target Function

## 16.1. Normalization

The main components are $L$ path length, $t_f$ time, $E_B$ battery energy, and capability/transition penalties.

$$
\bar L=\frac{L}{L_{ref}},\qquad
\bar T=\frac{t_f}{T_{ref}},\qquad
\bar E=\frac{E_B}{E_{ref}}.
$$

## 16.2. General Purpose

$$
\boxed{
J=w_L\bar L+w_T\bar T+w_E\bar E
+w_CJ_C+w_RJ_R+w_QJ_Q
}
$$

where $J_C$ collision/ground penalty, $J_R$ penalty violates the actor/rate limit, and $J_Q$ penalty uses the low model-fidelity area.

## 16.3. priority shorttest-path as needed

If the mission exactly wants the "shortest possible path", it's a two-step problem:

The first stage: *

$$
L^*=\min L\quad\text{s.t. All the restraints Phoenix}.
$$

The second stage: **

$$
\min\;w_T\bar T+w_E\bar E+w_QJ_Q
$$

With the adverb

$$
L\le(1+\varepsilon_L)L^*.
$$

There are no fuel targets in Phoenix.

# 17. Phoenix VTOL Final Optimal Control Problem

The problem of reference:

$$
\boxed{
\begin{aligned}
\min_{\mathbf x(\cdot),\mathbf u(\cdot),t_f}\quad
&J\\
\mathrm{s.t.}\quad
&\dot{\mathbf r}^n=\mathbf v^n,\\
&m\dot{\mathbf v}^n=m\mathbf g^n+\mathbf R_b^n(\mathbf F_A^b+\mathbf F_T^b),\\
&\dot{\mathbf q}=\tfrac12\Omega(\boldsymbol\omega)\mathbf q,\\
&\mathbf I\dot{\boldsymbol\omega}=\mathbf M_A^b+\mathbf M_T^b-\boldsymbol\omega\times\mathbf I\boldsymbol\omega,\\
&\dot\omega_i=(\omega_{c,i}-\omega_i)/\tau_i,\\
&\dot{SoC}=-P_{pred}/E_{use},\\
&E_B=E_{use}(SoC_0-SoC),\\
&\mathbf r(t_0)=\mathbf r_0,\quad \mathbf r(t_f)\in\mathcal G_f,\\
&\mathbf r(t)\in\mathcal W_{free},\\
&h_{AGL}\ge h_{clr},\\
&\mathbf u(t)\in\mathcal U_{Phoenix},\\
&\boldsymbol\omega(t)\in\Omega_{Phoenix},\\
&\text{mode-aware constraints of Section 10.}
\end{aligned}
}
$$

This is the OCP of the full reference model. It is not necessary for edge to be completely solved at each control tick; 18 section surrogate and 20 section specify the solving architecture.

# 18. Reduced transition problem for edge

For transition, the full 6-DOF model is reduced to a longitudinal subsystem with four mechanical states; the principle of longitudinal reduction is derived from the 3-DOF transition model published and flight-tested in [12], but the input for hardware adaptation is made directly from actual Phoenix actuators.

The reduced vector:

$$
\boxed{
\mathbf x_{red}=[V_N,V_D,\theta,q,\omega_L,\omega_R,SoC]^T
}
$$

and physical control reduced:

$$
\boxed{
\mathbf u_{red}=[u_L,u_R,\delta_\Sigma]^T
}
$$

In this reduction, $\delta_\Delta=0$ and roll/yaw are assumed to be stable by the inner loop.

NED compliant longitudinal equations:

$$
\boxed{
\dot V_N=\frac{1}{m}\mathbf e_N^T\mathbf R_b^n
(\mathbf F_A^b+\mathbf F_T^b)
}
$$

$$
\boxed{
\dot V_D=g+\frac{1}{m}\mathbf e_D^T\mathbf R_b^n
(\mathbf F_A^b+\mathbf F_T^b)
}
$$

$$
\boxed{\dot\theta=q},
\qquad
\boxed{I_{yy}\dot q=M_y^b}
$$

$\omega_L,\omega_R$ propagates with the actual first order equation of the 11.1 segment. This structure retains the same dimension reduction advantage in [12], but instead of the abstract thrust/pitch command, it holds the actual Phoenix two motor and collective elevator.

The purpose of the transition:

$$
\boxed{
J_T=w_t t_T+w_h|\Delta h_T|+w_EE_T+w_sJ_{smooth}
}
$$

With the

$$
J_{smooth}=\int
(\dot u_L^2+\dot u_R^2+\dot\delta_\Sigma^2)dt.
$$

This trajectory can be built offline with direct collocation and stored as lookup/reference; online only interpolation, limited scaling and feasibility check is performed. The importance of actuator dynamics and time delay in the two-rotor tail-sitter transition analysis is reported in [13].

$V_N$ north speed reduced, $V_D$ low speed reduced, $\theta$ pitch angle, $q$ pitch rate, $M_y^b$ total pitch torque and $\mathbf e_N,\mathbf e_D$ are the base vectors of NED.

# 19. Discrete form implementable on edge

## 19.1. Time network

The `pt_lib` boundary in the current profile is the latest-value-hold with the $10\,\mathrm{Hz}$ control tick; so the planner can

$$
\boxed{\Delta t_p=0.1\ \mathrm s}
$$

IMU/autopilot inner loop maintains its native rate.

## 19.2. Precise engine emissions

For each engine, the exact exponential relation of the 11.1 section is used, and the $1\,\mathrm{ms}$ subhead is not required.

## 19.3. rigid-body release

For edge, RK2/semi-implicit translational update and exponential quaternion are allowed:

$$
\mathbf v_{k+1}=\mathbf v_k+\mathbf a_{k+1/2}\Delta t_p,
$$

$$
\mathbf r_{k+1}=\mathbf r_k+\tfrac12(\mathbf v_k+\mathbf v_{k+1})\Delta t_p,
$$

$$
\mathbf q_{k+1}=\mathbf q_k\otimes\operatorname{Exp}_q\!\left(\tfrac12\boldsymbol\omega_{k+1/2}\Delta t_p\right).
$$

## 19.4. Energy

$$
E_{B,k+1}=E_{B,k}+\frac{P_k+P_{k+1}}{2}\Delta t_p.
$$

If battery telemetry is valid, $P_k=V_{B,k}I_{B,k}$; in prediction, $P_{pred}$ is used.

## 19.5. Collision and Ground

Collision control and clarity are maintained on each segment of the previous version, and only its location state is taken from $\mathbf r^n$.

## 19.6. Prohibited computing in online style path

- full nonlinear collocation per tick;
- High volume CFD/lookup;
- optimization on low-trust aerodynamic parameters;
- Simulation of several hundred parallel 6-DOF scenarios.

These items must be run offline or in the validation layer.

# 20. Solution Options

## 20.1. Solved Offline Reference

For validation/transition design, direct collocation or multiple shooting is allowed on the 6-DOF/3-DOF model. Transition design with collocation and reference trajectory in tail-sitter is reported as flight-tested [12].

## 20.2. Solve online edge

Recommended arrangement:

1. route/waypoint planning on the next 2.5 map;
2. Select the mode and reference transition from the offline table;
3. short-horizon propagation with reduced model;
4. Check the strict condition of the actuator/body-rate/terrain;
5. fallback to conservative reference if model-quality drops.

This architecture uses constant-dimensional state and finite linearization; the successful linearization approach for tail-sitter in real-time flight test has also been reported [15].

## 20.3. Computational budget

The online model should not grow with mission length. Transition and coefficient table lookups are fixed size, propagation of each step $O(1)$ is relative to mission length, and planner matrix resolution is limited to reduced state.

# 21. Independence from graphics

Formalism simply requires the following numerical data:

| The component | Computational display |
|---|---|
| The Earth | Altitude Array and Georeference Conversion |
| The Building | Footprint and Height |
| The Three Dimensional Barrier | Geometric set or distance function |
| Wind | Array or vector function |
| Atmospheric atmosphere | Pressure, temperature and density |
| Drone | Parameters of mass, wing, post and flight limits |
| The Phoenix Propulsion | constant motor, first order response, thrust law, two rotors and two elevon |
| Battery | Voltage, Current, SoC, Power and Electrical Energy |
| Mission Mission | Origin, Destination and Restrictions |

The following are not required for calculation:

- The three-dimensional representation;
- satellite image;
- Rendering of the DEM;
- the camera;
- The engine of the game;
- graphical interface;
- Graphic GPU.

GeoTIFF or COG in this application is just a storage container of altitude array and coordinate information.

---

# 22. Necessary guarantees and conditions

## 22.1. They did not collide.

If the DEM/obstacle map is valid and all segments with an explicit margin remain within $\mathcal W_{free}$, the collision guarantee is only valid relative to the representation and uncertainty margin.

## 22.2. Dynamic Capability

Feasible is declared only when the actuator bounds, body-rate bounds, power/energy bounds, and mode-aware constraints are passed on the active model.

## 22.3. Energy

If battery telemetry is available, the energy consumed from the integral is $VI$. If telemetry is not present, $E_B$ is the prediction of surrogate and its quality should be reported with calibrated error bound.

## 22.4. Phoenix claim bound

This formalism is consistent in terms of the hover/transition/cruise structure, but until the forward-flight derivatives and frame conversions are identified with the valid Phoenix data, the claim of the "full-flight validated Phoenix model" is not allowed.

# 23. Scientific and practical limitations

1. `jsbsim_forward_flight_estimates` is low-trust in YAML and must be replaced/calibrated with measured data.
2. The official Phoenix propwash model is calibrated according to source for the hover regime; blending it with cruise is an engineering approximation.
3. The exact conversion of axes SDF to FRD/JSBSim must be consolidated in unitary and tested in integration layer.
4. ArduPilot's current profile in YAML is `forward_flight_only=true` and `tailsitter_hover_transition_validated=false`; the new formalism alone does not address this implementation limitation.
5. The differential-thrust yaw in the current profile has not been validated with `RUDD_DT_GAIN=0`; however the physical two-rotor reaction torque remains in the reference model.
6. Battery $R_B=0.08\Omega$ and some performance numbers are estimated and require a bench test.
7. The 2.5D model of barriers is not enough for overhang/bridge/cave.
8. All uncertainties outside the model should be moved to the margin and quality flag, not hidden by arbitrary constants.



# 23-A. WingMPET compatibility agreement with Layer 2 Dynamic N-Twin network

This section is an *architecture completion* on the mechanical formalism of 1 to 23 and does not replace any of the VTOL equations, actuators or Phoenix hardware constraint. The basis of this section is the `TDDT_Dynamic_NTwin_Layer2_details_FA_v2.md` document; so WingMPET in Layer 2 remains an independent Twin, and STD construction, coupling, topology, Center of Consistency and final network weights are not performed in this Twin.

## 23-A.1. Twin identity and scientific contract

The official identity of the mechanical–path–energy Twin is:

$$
\boxed{DT_W=\left\langle M_W,\mathcal E_W^U,\mathcal E_W^Q,\mathcal E_W^V,\mathcal E_W^R,TEP_W,\mathcal I_W,\mathcal O_W\right\rangle}
$$

The WingMPET scientific contract is equal to:

$$
\boxed{\mathcal C_W=\left\{X_W,U_W^{in},\Theta_W,\mathcal D_W,\mathcal G_W,\epsilon_W\right\}.}
$$

Layer 2's published state must provide a constant dimensional and alignable projection while maintaining the full internal state of 6-DOF:

$$
\boxed{
X_W^{L2}=\left[
\mathbf r^n,\mathbf v^n,\mathbf q_b^n,\boldsymbol\omega^b,
V_a,\gamma,\psi,\dot h,E_{rem},P_{pred},n,h_{AGL},m_F
\right]^T .}
$$

This definition retains the classic Layer 2 instance $[V_a,\gamma,\psi,\dot h,E,P,n,\ldots]^T$, but also emits variables necessary for the Phoenix hover/transition without merging with the MESA state navigation in the same mechanical Twin.

The formalism runtime entry closes as follows:

$$
\boxed{
U_W^{in}=\{\mathbf w^n,\rho,DEM,\mathcal O_{map},\mathcal M_{mission},u_L,u_R,\delta_L,\delta_R,t,stage\_id\}.}
$$

The parameters of the model are:

$$
\boxed{\Theta_W=\{m,\mathbf I,S,b,\bar c,k_T,k_Q,\tau_\uparrow,\tau_\downarrow,\omega_{max},\Theta_A,\Theta_B\}.}
$$

The valid $\mathcal D_W$ domain contains the specified envelope for hover, transition, and wing-borne, and $\mathcal G_W$ is the mode-aware set of 10, 13 and 17; $\epsilon_W$ also holds versioned numerical/physical tolerances for residuals, clarity, energy, and solver health.

## 23-A.2. Critical Output Vector and Uncertainty Released

To prevent large covariance propagation of 6-DOF at any fast tick, the following constant critical vector is defined for the interface:

$$
\boxed{
y_W^{crit}=[V_a,h_{AGL},E_{rem},P_{pred},t_{go},d_{clr,min}]^T .}
$$

Prior uncertainty is read from the TEP, and uncertainty runtime is conservatively constructed with a stylistic input/numerical correction:

$$
\boxed{
U_{W,k}=\operatorname{diag}(\Sigma_{W,k}^{pub})
=\operatorname{diag}(\Sigma_{W,k}^{TEP})+\Delta U_{W,k}^{input}+\Delta U_{W,k}^{num}.}
$$

If full covariance is required for a specific consumer, $\Sigma_{W,k}^{pub}$ can be released with a separate FMI interface; the default edge path only passes the covariance diameter.

## 23-A.3. Quality, Validity and Reliability

The four epistemic concepts of Layer 2 are kept independent, and none are replaced by generic `confidence`.

The quality runtime is made up of the prior TEP cell and inexpensive current tests:

$$
\boxed{
Q_{W,k}=\operatorname{clip}_{[0,1]}
\left(Q^0_{W,k}\,q_{fresh}\,q_{complete}\,q_{phys}\,q_{num}\,q_{support}\right).}
$$

Validity should include both envelope and mode:

$$
\boxed{
V_{W,k}=V^0_{W,k}\,
\mathbf1[\chi_{W,k}\in\mathcal D_W^{valid}]\,
\mathbf1[\mathcal G_W(X_{W,k},U_{W,k}^{in},\Theta_W)\le0].}
$$

Reliability is not re-estimated in fast loop:

$$
\boxed{
R_{W,k}=\begin{cases}
R_{W,k}^{post},&\text{If posterior Do you know versioned from Layer 7 It is in existence},\\
R_{W,k}^{0},&\text{If not}.
\end{cases}}
$$

The evidence tag must be one of `simulation_prior`, `hybrid` or `operational`, and the simulation result should not be called operational reliability.

## 23-A.4. TEP for WingMPET and lookup style

TEP This Twin is built outside the flight loop with DOE/perturbation/sensitivity and physical tests, and only the summary cells are kept in the edge:

$$
\boxed{
TEP_{W,e}=\{id_W,E_e,\mu_{W,e},\Sigma_{W,e},Q_{W,e},V_{W,e},R_{W,e},N_{W,e},S_{W,e}\}.}
$$

The operating condition vector is composed of existing and derived quantities and does not create a new sensor or actuator:

$$
\boxed{
z_{W,k}=[m_F,V_a,h_{AGL},\|\mathbf w^n\|,SoC,\rho,stage\_code]^T .}
$$

lookup runtime:

$$
\boxed{e^*_{W,k}=\arg\min_{e\in TEP_W}d_W(z_{W,k},\mu_{W,e})}
$$

And then:

$$
\boxed{(U^0_{W,k},Q^0_{W,k},V^0_{W,k},R^0_{W,k})=Lookup(TEP_W,e^*_{W,k}).}
$$

Each TEP must hold at least `coverage`, `cell_count`, `min_evidence_per_cell`, `generation_method`, `parameter_ranges`, `simulation_version`, `formalism_version` and `created_at`, and always observe the concept relationship $TEP_W^{sim}\neq TEP_W^{field}$.

For edge, $d_W$ must run on normalized features with pre-calculated diagonal covariance/scales; thus, lookup does not require any matrix inversion online.

The novelty is reported as follows:

$$
\boxed{N_{W,k}=\min\!\left(1,\frac{d_W(z_{W,k},\mu_{W,e^*})}{d_{W,max}}\right).}
$$

If $N_{W,k}$ passes $\theta_{N,W}$, uncertainty increases, quality/validity/reliability decreases and `quality_flag=EXTRAPOLATED` or `DEGRADED`; TEP is not overwritten at the same fast tick.

## 23-A.5. context, stage and provenance

The local context of WingMPET is maintained as a structure constant:

$$
\boxed{
\chi_{W,k}=\{context\_id,stage\_id,m_F,region\_id,map\_version,climate\_version,airframe\_config\_version\}.}
$$

The output provenance includes at least the following:

$$
\boxed{
\mathsf{Prov}_{W,k}=\{model\_version,formalism\_version,tep\_version,config\_hash,source\_set,evidence\_type\}.}
$$

`stage_id` is only the mission stage identifier and is not assumed to be the same as $m_F$'s physical mode; for example, `delivery`'s mission stage can run in `wing_borne`'s physical mode.

## 23-A.6. official packet Layer 2 to Layer 3.3

In the fast tick number $k$, the official output of WingMPET is:

$$
\boxed{
P_{W,k}=\{X_{W,k}^{L2},U_{W,k},Q_{W,k},V_{W,k},R_{W,k},t_{W,k},\chi_{W,k},\mathsf{Prov}_{W,k}\}.}
$$

The official order of runtime is the following combination operator:

$$
\boxed{
P_{W,k}=\mathcal O_W\circ\mathcal E_W\circ Lookup_{TEP_W}\circ M_W
\left(U_{W,k}^{in},\Theta_W,\chi_{W,k}\right).}
$$

In this respect, $\mathcal E_W$ is the set of $U,Q,V,R$ and novelty evaluators, and no coupling between Twins is performed in this chain.

The executable schema should keep at least the following fields for critical outputs:

```text
TwinOutput/WingMPET
{
    value/state
    unit
    frame
    timestamp
    source
    context_id
    stage_id
    uncertainty
    uncertainty_type
    uncertainty_source
    quality_score
    quality_flag
    quality_reason
    validity_score
    validity_reason
    reliability_prior
    reliability_posterior
    reliability_evidence_count
    provenance
    model_version
    tep_version
}
```

WingMPET states in Layer 2 are not directly averaged with MESA or Climate; mapping, alignment, coupling, and trust weighting belong to Layer 3.

## 23-A.7. CRP/SARG boundary and feedback

`CRP` only provides context reference for build/select prior, and `SARG` only provides stage-aware reference for validation/reliability prior; none are part of the new WingMPET mechanical state or sensor.

The field feedback for model/state/TEP only applies from the slow, versioned, rollback-capable, and provenance Layer 7 path:

$$
\boxed{TEP_W^{post}(q+1)=Update(TEP_W^{prior},\mathcal E_{W,q}^{field})}
$$

If there is no new field evidence:

$$
\boxed{TEP_W^{post}=TEP_W^{prior}.}
$$

## 23-A.8. edge execution profile

In the online path, only the following operations are allowed: constant dynamic/energy dimension propagation, lookup a TEP cell, algebraic multi-residual/flag calculation, metadata update and packet formation. Monte-Carlo, DOE, sensitivity sweep, building cellular covariance, retraining reliability, CRP/SARG construction, and TEP rewrite are all offline/slow.

The added complexity of the Layer 2 convention relative to the mechanical model itself is $O(K_{pub}+K_{check})$ per tick and independent of the mission length; $K_{pub}$ is the number of constant critical outputs and $K_{check}$ is the number of constant validity/quality tests.

## 23-A.9. Layer 2 Acceptance Benchmark for WingMPET

WingMPET is `Layer2-ready=true` only when: the critical output unit/frame/timestamp are specified; uncertainty and source exist; quality score/flag and reason for degradation are published; validity envelope versioned; reliability has evidence label and evidence count; TEP coverage/version specified; novelty policy enabled; proof includes model/TEP/config version; and Twin remains verification/validation independent of Layer 3.

## 23-A.10. Culture of Added Variables for Layer 2 convention

| Symbol/field | Unit Unit | Explicit definition of a sentence. |
|---|---|---|
| $DT_W$ | — | $DT_W$ is the independent twin identity of WingMPET in Layer 2. |
| $M_W$ | — | $M_W$ is the mechanical–path–energy domain model of WingMPET. |
| $\mathcal E_W^U$ | — | $\mathcal E_W^U$ is the uncertainty evaluator of WingMPET output. |
| $\mathcal E_W^Q$ | — | $\mathcal E_W^Q$ is the current WingMPET quality assessor. |
| $\mathcal E_W^V$ | — | $\mathcal E_W^V$ is the output validity rater in the current context. |
| $\mathcal E_W^R$ | — | The $\mathcal E_W^R$ is the reliability evaluator based on versioned evidence. |
| $\mathcal I_W$ | — | $\mathcal I_W$ is WingMPET’s official entry contract. |
| $\mathcal O_W$ | — | $\mathcal O_W$ is WingMPET’s official outlet packaging contract. |
| $\mathcal C_W$ | — | $\mathcal C_W$ is the complete scientific contract of WingMPET including state, input, parameter, domain, constraint and tolerance. |
| $X_W^{L2}$ | mixed | $X_W^{L2}$ projection is the mechanical state dimension constant of WingMPET to propagate to Layer 3. |
| $U_W^{in}$ | mixed | $U_W^{in}$ is the set of WingMPET runtime inputs and is different from $U_W$'s uncertainty. |
| $\Theta_W$ | mixed | $\Theta_W$ is the Phoenix model versioned parameter set used in WingMPET. |
| $\mathcal D_W$ | — | $\mathcal D_W$ is the defined range of hover–transition–wing–borne WingMPET. |
| $\mathcal G_W$ | — | $\mathcal G_W$ is the set of physical, safety and numerical constraints of WingMPET. |
| $\epsilon_W$ | mixed | $\epsilon_W$ is a set of versioned tolerances accepting residuals and numerical solutions. |
| $y_W^{crit}$ | mixed | $y_W^{crit}$ is the constant vector of critical outputs for uncertainty publishing style. |
| $E_{rem}$ | J | The $E_{rem}$ is the electrical energy remaining in the mission. |
| $t_{go}$ | s | $t_{go}$ is the predicted time remaining until the destination/end of the stage. |
| $d_{clr,min}$ | m | $d_{clr,min}$ is the least anticipated clearance of terrain or barrier on the active horizon. |
| $\Sigma_{W,k}^{pub}$ | mixed | The $\Sigma_{W,k}^{pub}$ covariance is the emission of critical WingMPET outputs at tick $k$. |
| $\Sigma_{W,k}^{TEP}$ | mixed | $\Sigma_{W,k}^{TEP}$ prior covariance is the selected TEP cell of WingMPET. |
| $U_{W,k}$ | mixed | $U_{W,k}$ Uncertainty is the official Layer 2 for WingMPET critical outputs. |
| $\Delta U_{W,k}^{input}$ | mixed | $\Delta U_{W,k}^{input}$ is an increase in uncertainty conservative caused by current uncertain inputs. |
| $\Delta U_{W,k}^{num}$ | mixed | $\Delta U_{W,k}^{num}$ is the uncertainty increase caused by the numerical health/deduction of the current model. |
| $Q_{W,k}$ | — | $Q_{W,k}\in[0,1]$ is the current WingMPET quality. |
| $Q^0_{W,k}$ | — | $Q^0_{W,k}$ quality prior read from TEP is current for operating cell. |
| $q_{fresh}$ | — | $q_{fresh}$ Newness score timestamp necessary inputs. |
| $q_{complete}$ | — | The $q_{complete}$ scores completeness of mandatory inputs and outputs. |
| $q_{phys}$ | — | $q_{phys}$ is output compatibility rating with physical mode-aware residuals. |
| $q_{num}$ | — | $q_{num}$ is the integration/solver numerical health score. |
| $q_{support}$ | — | $q_{support}$ is the operating point in the TEP/model coverage area. |
| $V_{W,k}$ | — | $V_{W,k}\in[0,1]$ validity Use WingMPET output in current context and mode. |
| $V^0_{W,k}$ | — | $V^0_{W,k}$ validation prior is the selected TEP cell. |
| $R_{W,k}$ | — | $R_{W,k}\in[0,1]$ reliability versioned WingMPET is current in context. |
| $R^0_{W,k}$ | — | $R^0_{W,k}$ reliability prior is based on simulation/verification in TEP. |
| $R_{W,k}^{post}$ | — | $R_{W,k}^{post}$ posterior reliability is only after receiving valid field evidence from Layer 7. |
| $TEP_W$ | — | The $TEP_W$ is the lightweight, per-twin WingMPET epistemic profile. |
| $TEP_{W,e}$ | — | $TEP_{W,e}$ is the record operating cell number $e$ in TEP WingMPET. |
| $E_e$ | — | $E_e$ is the operating cell identifier for $e$. |
| $\mu_{W,e}$ | mixed | $\mu_{W,e}$ is the operating cell feature center of $e$. |
| $\Sigma_{W,e}$ | mixed | $\Sigma_{W,e}$ covariance prior offline operating cell number $e$. |
| $N_{W,e}$ | — | $N_{W,e}$ is the number of offline evidences used for the $e$ cell. |
| $S_{W,e}$ | — | $S_{W,e}$ is the source/method of the $e$ cell evidence generation. |
| $z_{W,k}$ | mixed | $z_{W,k}$ is the current operating condition vector for TEP lookup. |
| $stage\_code$ | — | $stage\_code$ is the stage constant numeric code for low cost lookup. |
| $e^*_{W,k}$ | — | $e^*_{W,k}$ is the identifier of the nearest valid TEP cell at tick $k$. |
| $d_W$ | — | $d_W$ is the low-cost normalized distance between operating condition and cell center. |
| $d_{W,max}$ | — | $d_{W,max}$ is the maximum valid lookup distance before the novelty is announced. |
| $N_{W,k}$ | — | $N_{W,k}\in[0,1]$ is WingMPET novelty rating relative to TEP coverage. |
| $\theta_{N,W}$ | — | $\theta_{N,W}$ is the novelty threshold for entering the degraded/extrapolated policy. |
| $\chi_{W,k}$ | — | $\chi_{W,k}$ local context WingMPET includes stage, mode, and environment/map versions. |
| $context\_id$ | — | `context_id` is the current context identifier provided/designated for Layer 2. |
| $stage\_id$ | — | `stage_id` is the mission stage identifier and is not the same as the physical mode. |
| $region\_id$ | — | `region_id` is the geographic range/map identifier of the mission. |
| $map\_version$ | — | The `map_version` version of the DEM/obstacle representation has been consumed. |
| $climate\_version$ | — | `climate_version` is the version of the data/climate model providing the WingMPET environment. |
| $airframe\_config\_version$ | — | `airframe_config_version` is the Phoenix configuration version used for Twin parameterization. |
| $\mathsf{Prov}_{W,k}$ | — | $\mathsf{Prov}_{W,k}$ provenance is the official WingMPET output at tick $k$. |
| $model\_version$ | — | `model_version` is the implementation/FMU version of WingMPET. |
| $formalism\_version$ | — | `formalism_version` is the mathematical version of implementation. |
| $tep\_version$ | — | `tep_version` is the active TEP version for lookup. |
| $config\_hash$ | — | `config_hash` is the configuration content fingerprint for accurate provenance tracking. |
| $source\_set$ | — | `source_set` is the list of data sources/parameters used for current output. |
| $evidence\_type$ | — | `evidence_type` restricts the type of reliability evidence to simulation_prior, hybrid or operational. |
| $P_{W,k}$ | — | $P_{W,k}$ is the full Layer 2 →3.3 packet for WingMPET on tick $k$. |
| $t_{W,k}$ | s | $t_{W,k}$ is the common timestamp of the WingMPET packet. |
| $\mathcal E_{W,q}^{field}$ | mixed | $\mathcal E_{W,q}^{field}$ is the actual WingMPET evidence set in the slow period of $q$. |
| $K_{pub}$ | — | $K_{pub}$ is the constant number of critical outputs emitted at the fast tick. |
| $K_{check}$ | — | $K_{check}$ is the fixed number of quality/validity tests at fast tick. |
| `value/state` | mixed | `value/state` is the specialized value or state released for an output key. |
| `unit` | — | `unit` is the canonical physical unit of output. |
| `frame` | — | `frame` specifies the coordinate/semantic reference framework of the same output. |
| `timestamp` | s | `timestamp` is the common time of production or validation output. |
| `source` | — | `source` specifies the direct source of data or the computing path of output. |
| `uncertainty_type` | — | `uncertainty_type` specifies the type of uncertainty such as variation, diagonal covariance, or full covariance. |
| `uncertainty_source` | — | `uncertainty_source` records uncertainty origin such as TEP, input propagation, or numerical margin. |
| `quality_score` | — | `quality_score` is the $Q_{W,k}$ executable representation in the range from 0 to 1. |
| `quality_flag` | — | `quality_flag` records the status of GOOD/DEGRADED/INTERPOLATED/EXTRAPOLATED/STALE/MISSING/INVALID. |
| `quality_reason` | — | The `quality_reason` captures the short, traceable reason for declining quality. |
| `validity_score` | — | `validity_score` is the $V_{W,k}$ executable representation for current applicability. |
| `validity_reason` | — | `validity_reason` records the valid or invalid cause of output in the current context. |
| `reliability_prior` | — | `reliability_prior` reliability prior is based on TEP/simulation evidence. |
| `reliability_posterior` | — | `reliability_posterior` posterior reliability versioned is based on field evidence. |
| `reliability_evidence_count` | — | `reliability_evidence_count` is the number of evidence used for reliability. |
| `provenance` | — | `provenance` is the traceable record of the source, versions and output generation method. |


# 24. Comprehensive culture of variables and parameters in this version

Each row of this table provides an explicit one-nomial definition for the main variable/parameter used in the modified relationships; the purely geometric symbols of the previous version's map also retain their definition in the sections 13 to 15.

| Symbol | Unit Unit | Explicit definition of a sentence. |
|---|---|---|
| $t$ | s | $t$ is the continuous mission time. |
| $t_f$ | s | $t_f$ is the trajectory end time. |
| $\Delta t_p$ | s | $\Delta t_p$ is the time step of the planner over the 10 Hz boundary. |
| $\mathbf r^n$ | m | $\mathbf r^n$ is the position of the center of mass within the NED framework. |
| $p_N,p_E,p_D$ | m | $p_N,p_E,p_D$ are the north, east and lower components of the NED position. |
| $x,y$ | m | $x$ and $y$ are map aliases east and north for compatibility with the 2.5dimensional segment. |
| $h_{MSL}$ | m | $h_{MSL}$ is the height of the center of mass relative to the average sea level datum. |
| $h_T$ | m | $h_T(x,y)$ The height of the DEM ground is given in horizontal coordinates. |
| $h_{AGL}$ | m | $h_{AGL}$ is the height of the center of mass relative to the local terrain. |
| $h_{clr}$ | m | $h_{clr}$ is the minimum mission clearance from the ground/barrier. |
| $\mathbf v^n$ | m/s | $\mathbf v^n$ is the ground speed of the center of mass in the NED. |
| $\mathbf w^n$ | m/s | $\mathbf w^n$ is the peripheral wind vector in the NED. |
| $\mathbf v_a^b$ | m/s | The $\mathbf v_a^b$ is the air speed relative to the aircraft in the frame of the FRD body. |
| $V_a$ | m/s | $V_a$ is the size of the air velocity vector. |
| $V_{stall}$ | m/s | The $V_{stall}=9.1$ is the stall reference speed for Phoenix's wing-borne regime. |
| $V_{cmd,min}$ | m/s | The $V_{cmd,min}=12$ is the minimum forward-flight command speed in the Phoenix profile. |
| $V_{cr}$ | m/s | $V_{cr}=13$ speed cruise reference profile Phoenix. |
| $V_{max}$ | m/s | The $V_{max}=18$ is the maximum contractual speed of the Phoenix profile. |
| $\mathbf q_b^n$ | — | The $\mathbf q_b^n$ quaternion is the body's attitude unit relative to the NED. |
| $\mathbf R_b^n$ | — | $\mathbf R_b^n$ is the era matrix from the FRD body to the NED. |
| $\mathbf C_S^b$ | — | The $\mathbf C_S^b$ is the constant conversion from SDF Phoenix source axes to body canonical axes. |
| $\boldsymbol\omega^b$ | rad/s | $\boldsymbol\omega^b=[p,q,r]^T$ is the angular rate vector of the hull. |
| $p,q,r$ | rad/s | $p,q,r$ are roll, pitch and yaw hull rates. |
| $m$ | kg | $m$ is the instantaneous mass of the aircraft and payload, and its mission base value is $0.65$ kg. |
| $\mathbf I$ | kg·m² | The $\mathbf I$ is Phoenix's center of mass inertia tensor in the fuselage framework. |
| $g$ | m/s² | $g=9.80665$ is the contractual gravity acceleration profile. |
| $S$ | m² | $S=0.12$ is the Phoenix wing reference area. |
| $b$ | m | The $b=0.64$ span is the Phoenix wing reference. |
| $\bar c$ | m | The $\bar c=0.19$ is the aerodynamic chord of the Phoenix average. |
| $\rho$ | kg/m³ | $\rho$ is the local air density from the Climate/atmosphere model. |
| $q_\infty$ | Pa | The $q_\infty$ wing-borne dynamic pressure is half that of the $\rho V_a^2$. |
| $\alpha$ | rad | The $\alpha$ is an angle of attack used only when airspeed is sufficient. |
| $\beta_a$ | rad | The $\beta_a$ is the wing-borne side slip angle near the hover gate. |
| $C_L$ | — | $C_L$ is the lift surrogate forward-flight Phoenix coefficient. |
| $C_D$ | — | $C_D$ is Phoenix’s drag surrogate forward-flight coefficient. |
| $C_m,C_l,C_n,C_Y$ | — | These moment/side-force coefficients are the low trust wing-borne model. |
| $C_{L,max},C_{L,min}$ | — | $C_{L,max}=1.05$ and $C_{L,min}=-1.05$ are about the lift profile coefficient. |
| $C_{D0}$ | — | $C_{D0}=0.045$ drag coefficient is the basis in the profile. |
| $k_D$ | — | $k_D=0.134$ is the induced-drag coefficient of the Phoenix parabolic pole. |
| $u_L,u_R$ | — | The $u_L,u_R$ normalized throttle steering left and right engines in a range of 0 to 1. |
| $\delta_L,\delta_R$ | rad | $\delta_L,\delta_R$ is the left and right physical elevon angles with the absolute value limit of $0.53$ rad. |
| $u_\Sigma,u_\Delta$ | — | $u_\Sigma,u_\Delta$ are the collective and differential components of the two throttle and are not the new actuator. |
| $\delta_\Sigma,\delta_\Delta$ | rad | $\delta_\Sigma,\delta_\Delta$ are the collective and differential components of the two elevon and are not the new actuator. |
| $\omega_i$ | rad/s | $\omega_i$ is the angular speed of the $i$ side rotor. |
| $\omega_{c,i}$ | rad/s | $\omega_{c,i}$ is the target rotor speed derived from normalized throttle. |
| $\omega_{max}$ | rad/s | $\omega_{max}=800$ is the rotor speed limit source-identified. |
| $\tau_\uparrow,\tau_\downarrow$ | s | These two engine incremental and reduction response time constants are $0.016$ and $0.020$ seconds, respectively. |
| $k_T$ | N/(rad/s)² | The $k_T=7.864\times10^{-6}$ fixed thrust quadratic is Phoenix's official engine. |
| $T_i$ | N | The $T_i$ thrust is produced by the $i$ side rotor. |
| $T_\Sigma$ | N | The $T_\Sigma=T_L+T_R$ thrust is the total two rotors. |
| $T_{max,i}$ | N | The $T_{max,i}=5.03296$ is the maximum contractual thrust of each rotor. |
| $k_Q$ | m | $k_Q=0.023$ is the reaction torque to thrust ratio in the source motor model. |
| $Q_i$ | N·m | $Q_i$ reaction torque rotor is the $i$ side with CW/CCW dependent mark. |
| $\mathbf r_{T,i}^b$ | m | $\mathbf r_{T,i}^b$ is the center of mass vector up to the thrust rotor axis of the $i$ side. |
| $\mathbf F_T^b$ | N | The $\mathbf F_T^b$ is the thrust vector addition of two rotors in the hull. |
| $\mathbf M_T^b$ | N·m | $\mathbf M_T^b$ is the sum of the two rotor lever-arm and reaction torque moments. |
| $\mathbf F_A^b$ | N | The $\mathbf F_A^b$ is the total blended aerodynamic force in the hull. |
| $\mathbf M_A^b$ | N·m | The $\mathbf M_A^b$ is the total blended aerodynamic torque in the bodywork. |
| $k_L$ | — | $k_L=3.48\times10^{-6}$ is the source-identified propwash lift plugin Phoenix multiplier. |
| $k_D^{pw}$ | — | $k_D^{pw}=1.75\times10^{-6}$ is the source-identified propwash drag coefficient. |
| $k_M^{pw}$ | — | $k_M^{pw}=-3.44\times10^{-7}$ is the source-identified propwash pitch moment multiplier. |
| $L_{pw,i}$ | N-like plugin force | $L_{pw,i}$ is the $i$ side lift propwash component according to the official plugin. |
| $D_{pw,i}$ | N-like plugin force | $D_{pw,i}$ is the drag propwash component of the $i$ side, according to the official plugin. |
| $M_{pw,i}$ | N·m-like plugin moment | $M_{pw,i}$ moment pitch propwash side $i$ is official as per plugin. |
| $V_N,V_D$ | m/s | $V_N$ and $V_D$ are the north and low speed components in the reduced transition model. |
| $\theta$ | rad | $\theta$ is the pitch angle in the reduced transition model. |
| $M_y^b$ | N·m | The $M_y^b$ is the pitch component of the total body torque in the reduced model. |
| $\mathbf e_N,\mathbf e_D$ | — | $\mathbf e_N$ and $\mathbf e_D$ are unit base vectors of the North and Down axes. |
| $\xi_V$ | — | $\xi_V$ is the normalized speed coordinate between stall and minimum-command. |
| $\lambda_W$ | — | The $\lambda_W$ is a wing-borne soft weight in the range from 0 to 1. |
| $A_\Sigma$ | m² | $A_\Sigma$ is the sum of the disc level of the two locusts. |
| $D_p$ | m | The $D_p=0.2032$ is the diameter of each Phoenix locust. |
| $P_{i,h}$ | W | $P_{i,h}$ is the ideal induced power hover for the given total thrust. |
| $\kappa_h$ | — | $\kappa_h$ is the hover power calibration coefficient that reproduces the 80 W anchor exactly. |
| $\eta_\Sigma$ | — | The $\eta_\Sigma$ is the product of the locust, motor and inverter efficiency multiplied by YAML. |
| $P_{pred}$ | W | The $P_{pred}$ is the surrogate electrical power for planning. |
| $P_{hover}$ | W | The $P_{hover}=80$ is the contractual hover power of the profile. |
| $P_{cont}$ | W | The $P_{cont}=240$ is the continuous power limit of the sum of two engines. |
| $P_{peak}$ | W | The $P_{peak}=350$ is the peak power limit of the sum of the two motors. |
| $V_B$ | V | $V_B$ Battery voltage measured or predicted. |
| $I_B$ | A | $I_B$ Battery Pack Current is measured or predicted. |
| $R_B$ | Ω | $R_B=0.08$ is the estimated internal resistance of the profile battery. |
| $E_B$ | J | The $E_B$ is the electrical energy consumed from the start of the mission. |
| $E_{use}$ | J | The $E_{use}=20.5$ Wh is the contractually usable energy pack. |
| $SoC$ | — | The $SoC$ is the ratio of the battery's remaining energy in the range from 0 to 1. |
| $L$ | m | $L$ is the geometric length of the trajectory. |
| $J$ | — | $J$ is the total normalized target function. |
| $J_C$ | — | $J_C$ is collision penalty and clearance. |
| $J_R$ | — | $J_R$ penalty is an actuator/body-rate violation. |
| $J_Q$ | — | The $J_Q$ penalty is the movement in the low-credit model area. |
| $J_T$ | — | The $J_T$ objective has been reduced for transition design. |
| $\mathcal M_F$ | — | The $\mathcal M_F$ is a set of three flight modes: hover, transition, and wing-borne. |
| $\mathcal Q$ | — | $\mathcal Q$ is the vector/structure of quality and provenance of the active model. |

### 24.1. Retained variables Map, Route, Atmosphere and Optimization

| Symbol | Unit Unit | Explicit definition of a sentence. |
|---|---|---|
| $t_0$ | s | $t_0$ is the start time of the trajectory. |
| $\mathbf p_s,\mathbf p_g$ | m | $\mathbf p_s$ and $\mathbf p_g$ are the source and destination positions in the map representation. |
| $\mathcal G_k$ | — | $\mathcal G_k$ is the destination region of the candidate $k$. |
| $\Delta s_i$ | m | $\Delta s_i$ is the geometric length of the $i$ path segment. |
| $\Delta t_i$ | s | $\Delta t_i$ is the traversal time of the $i$ path segment. |
| $V_g$ | m/s | $V_g$ is the ground speed measurement on the trajectory. |
| $\mathbf a_w$ | m/s² | The $\mathbf a_w$ is the material derivative of the wind field along the aircraft path. |
| $\nabla\mathbf w$ | s$^{-1}$ | $\nabla\mathbf w$ Jacobin is a three-dimensional location of the wind field. |
| $w_\parallel$ | m/s | $w_\parallel$ is the wind component aligned with the tangent of the track. |
| $\mathbf w_\perp$ | m/s | $\mathbf w_\perp$ is the wind component perpendicular to the tangent of the track. |
| $\gamma$ | rad | $\gamma$ is the angle of flight path in the reduction wing-borne. |
| $\phi$ | rad | $\phi$ is the bank angle in the wing-borne reduction. |
| $n$ | — | The $n$ load factor is the aerodynamic wing-borne. |
| $R_{min}$ | m | $R_{min}$ is the minimum radius of rotation allowed in wing-borne reduction. |
| $\kappa$ | m$^{-1}$ | $\kappa$ is the geometric curvature of the trajectory. |
| $AR$ | — | $AR=3.41$ is the Phoenix wing profile. |
| $e$ | — | $e=0.7$ is the returns of Oswald profile Phoenix. |
| $T_a$ | K | $T_a$ is the absolute temperature of the local air. |
| $p_a$ | Pa | $p_a$ is the static pressure of local air. |
| $T_0,p_0,\rho_0$ | mixed | $T_0,p_0,\rho_0$ are the atmospheric reference values in the selected datum. |
| $\mathcal L$ | K/m | The $\mathcal L$ pulse rate is the standard temperature in the atmospheric model. |
| $R_d$ | J/(kg·K) | $R_d$ is a special gas constant for dry air. |
| $H[i,j]$ | m | $H[i,j]$ is the height of the DEM in the $(i,j)$ cell. |
| $\mathcal G$ | — | $\mathcal G$ is the georeference conversion between grid and geographic/local coordinates. |
| $\mathcal W$ | — | $\mathcal W$ is the authorized geographic workspace of the mission. |
| $\mathcal O_j$ | — | $\mathcal O_j$ is the barrier volume of the $j$ number in the 2.5D model. |
| $d_s$ | m | $d_s$ is the marked distance from the point to the barrier boundary. |
| $r_{safe}$ | m | The $r_{safe}$ is the safety inflatable radius for aircraft/map uncertainty. |
| $\mathbb B(r)$ | — | $\mathbb B(r)$ is the closed sphere with $r$ radius for Minkowski inflation. |
| $w_L,w_T,w_E,w_C,w_R,w_Q$ | — | These symbols are dimensionless weights of the Phoenix objective function components. |
| $L_{ref},T_{ref},E_{ref}$ | mixed | These three quantities are positive normalization scales of length, time and energy. |
| $L^*$ | m | $L^*$ is the shortest feasible length in the first stage of the $\varepsilon$-constraint problem. |
| $\varepsilon_L$ | — | $\varepsilon_L$ is the allowable relative increase in length relative to $L^*$ in the second stage. |
| $y_k$ | binary | $y_k$ is the binary variable of choosing the destination of the candidate $k$. |
| $M$ | mixed | $M$ is the sufficiently-large constant in the mixed-integer adverb of the destination and must be selected with the physical bound. |

> With these two tables, all new active symbols and preserved path/map/optimization symbols have an explicit one-sentence definition; the combustion branch symbols of the previous version have been deliberately removed from the active culture since they were disabled in Phoenix.

# 25. Mapping each component to official reference

| The component | The basis of formula | Reference | Surface of use |
|---|---|---|---|
| Dynamics nonlinear 6-DOF and full-angle tail-sitter | rigid-body + component breakdown | [11] | The main basis of VTOL [J] |
| Low cost transition | 3-DOF longitudinal + collocation/reference | [12] | reduced edge/offline [J] |
| Actuator Dynamics in Transition | Time delay and actuator dynamics | [13] | Base on importance of engine response [J] |
| hover 6-DOF and onboard/HIL implementation | nonlinear model + real-time implementation | [14] | Real-time backup [J] |
| Low cost success-linearization | low-fidelity aero + propulsion in flight test | [15] | Support edge [J] |
| Model and coefficients of Phoenix | repository/SDF/calibrated aerodynamic source | [16], [17] | hardware provenance [S] |
| Map and path 2.5Next | Pathway / Energy Planning | [1]–[3] | Preserved from the previous version |
| Atmosphere and Wing-borne Energy | density/energy airplane | [4] | Submodel Cruise |
| Variable Time Wind | wind shear/material derivative | [9], [10] | Environmental submodel |
| blending $\lambda_W$ | Smoothstep based on Phoenix speeds | This documentary | Engineering Approximation [A] |
| surrogate power hover/cruise | momentum hover + Phoenix anchors | This documentary + YAML | The edge approximation [A/P] |

# 26. Final roundup

The new mechanical chain:

$$
\boxed{
\mathbf u_{L/R},\delta_{L/R}
\rightarrow
\omega_{L/R}
\rightarrow
\{\mathbf F_T,\mathbf M_T,\mathbf F_{PW},\mathbf M_{PW}\}
\oplus
\{\mathbf F_{FW},\mathbf M_{FW}\}
\rightarrow
6DOF
\rightarrow
\mathbf r(t)
}
$$

The route chain:

$$
\mathbf r(t),h_T,\mathcal O
\rightarrow
h_{AGL},\mathcal W_{free}
\rightarrow
L,t_f,\mathrm{feasible}.
$$

The Energy Chain:

$$
T_\Sigma,V_a,\rho,\lambda_W
\rightarrow
P_{pred}
\rightarrow
E_B,SoC
$$

And in the presence of telemetry:

$$
V_B,I_B\rightarrow P_{B,meas}\rightarrow E_{B,meas}.
$$

This version no longer incompatible hover with stall or thrust-along-airspeed, does not define non-existent actuators, and separates the transition model into a reduced model executable edge. At the same time, Phoenix's current forward-flight derivative validity limit remains explicit, and formalism is more independent of the current implementation of FMU and testable for later development.

# 27. Official Sources

## [1]

**M. Bagherian and A. Alos.**  
**“3D UAV Trajectory Planning Using Evolutionary Algorithms: A Comparison Study.”**  
*The Aeronautical Journal*, Vol. 119, Issue 1220, pp. 1271–1285, 2015/2016.  
DOI: [https://doi.org/10.1017/S0001924000011246](https://doi.org/10.1017/S0001924000011246)  
Publisher Page: [Cambridge University Press](https://www.cambridge.org/core/journals/aeronautical-journal/article/3d-uav-trajectory-planning-using-evolutionary-algorithms-a-comparison-study/AB746BCD48C5D95D0ADA5EA5ED1D37F0)

## [2]

**Giuseppe Aiello, Kimon P. Valavanis, and Alessandro Rizzo.**  
**“Fixed-Wing UAV Energy Efficient 3D Path Planning in Cluttered Environments.”**  
*Journal of Intelligent & Robotic Systems*, Vol. 105, Article 60, 2022.  
DOI: [https://doi.org/10.1007/s10846-022-01608-1](https://doi.org/10.1007/s10846-022-01608-1)  
Publisher Page: [Springer Nature](https://link.springer.com/article/10.1007/s10846-022-01608-1)

## [3]

**Hannes Rienecker, Veit Hildebrand, and Harald Pfifer.**  
**“Energy Optimal 3D Flight Path Planning for Unmanned Aerial Vehicle in Urban Environments.”**  
*CEAS Aeronautical Journal*, Vol. 14, pp. 621–636, 2023.  
DOI: [https://doi.org/10.1007/s13272-023-00666-x](https://doi.org/10.1007/s13272-023-00666-x)  
Publisher Page: [Springer Nature](https://link.springer.com/article/10.1007/s13272-023-00666-x)

## [4]

**Ferdinand Settele and Matthias Bittner.**  
**“Energy-Optimal Guidance of a Battery-Electrically Driven Airplane.”**  
*CEAS Aeronautical Journal*, Vol. 11, pp. 111–124, 2020; published online 2019.  
DOI: [https://doi.org/10.1007/s13272-019-00398-x](https://doi.org/10.1007/s13272-019-00398-x)  
Publisher Page: [Springer Nature](https://link.springer.com/article/10.1007/s13272-019-00398-x)

## [5]

**Yong Zeng and Rui Zhang.**  
**“Energy-Efficient UAV Communication With Trajectory Optimization.”**  
*IEEE Transactions on Wireless Communications*, Vol. 16, No. 6, pp. 3747–3760, 2017.  
DOI: [https://doi.org/10.1109/TWC.2017.2688328](https://doi.org/10.1109/TWC.2017.2688328)  
Author's Version: [arXiv:1608.01828](https://arxiv.org/abs/1608.01828)

## [6]

**Vincent Roberge, Gilles Labonté, and Mohammed Tarbouchi.**  
**“Minimizing Fuel Consumption for Surveillance Unmanned Aerial Vehicles Using Parallel Particle Swarm Optimization.”**  
*Sensors*, Vol. 24, No. 2, Article 408, 2024.  
DOI: [https://doi.org/10.3390/s24020408](https://doi.org/10.3390/s24020408)  
Publisher Page: [MDPI Sensors] (https://www.mdpi.com/1424-8220/24/2/408)

## [7]

**Affiani Machmudah, Madhavan Shanmugavel, Setyamartana Parman, Teh Sabariah Abd Manan, Denys Dutykh, Salmia Beddu, and Armin Rajabi.**  
**“Flight Trajectories Optimization of Fixed-Wing UAV by Bank-Turn Mechanism.”**  
*Drones*, Vol. 6, No. 3, Article 69, 2022.  
DOI: [https://doi.org/10.3390/drones6030069](https://doi.org/10.3390/drones6030069)  
Publisher Page: [MDPI Drones] (https://www.mdpi.com/2504-446X/6/3/69)

## [8]

**M. H. Shavakh and B. Bidabad.**  
**“Time-Optimal of Fixed Wing UAV Aircraft with Input and Output Constraints.”**  
*Numerical Algebra, Control and Optimization*, Vol. 12, No. 3, pp. 583–599, 2022.  
DOI: [https://doi.org/10.3934/naco.2021023](https://doi.org/10.3934/naco.2021023)  
Publisher Page: [AIMS Press] (https://www.aimsciences.org/article/doi/10.3934/naco.2021023)


## [9]

**Walter Frost and Roland L. Bowles.**  
**“Wind Shear Terms in the Equations of Aircraft Motion.”**  
*Journal of Aircraft*, Vol. 21, No. 11, pp. 866–872, 1984.  
DOI: [https://doi.org/10.2514/3.45056](https://doi.org/10.2514/3.45056)  
Publisher Page: [AIAA Aerospace Research Central] (https://arc.aiaa.org/doi/10.2514/3.45056)  
Official Record: [NASA Technical Reports Server](https://ntrs.nasa.gov/citations/19850029830)

## [10]

**Yongjun Seo and Youdan Kim.**  
**“Flight Dynamics of Aerial Vehicle Considering Time-Varying Ambient Wind.”**  
*Aerospace Science and Technology*, Vol. 126, Article 107601, 2022.  
DOI: [https://doi.org/10.1016/j.ast.2022.107601](https://doi.org/10.1016/j.ast.2022.107601)  
Publisher Page: [Elsevier ScienceDirect](https://www.sciencedirect.com/science/article/pii/S1270963822002759)

## [11]

**Jingxuan Sun, Boyang Li, Chih-Yung Wen, Chih-Keng Chen.**  
“Design and implementation of a real-time hardware-in-the-loop testing platform for a dual-rotor tail-sitter unmanned aerial vehicle.”  
*Mechatronics*, Vol. 56, pp. 1–15, 2018.  
DOI: 10.1016/j.mechatronics.2018.10.001.  
Application: Journal basis of nonlinear 6-DOF model, component breakdown, full angle-of-attack and validation of hover–transition–cruise–back-transition cycle.

## [12]

**Boyang Li, Jingxuan Sun, Weifeng Zhou, Chih-Yung Wen, Kin Huat Low, Chih-Keng Chen.**  
“Transition Optimization for a VTOL Tail-Sitter UAV.”  
*IEEE/ASME Transactions on Mechatronics*, Vol. 25, No. 5, pp. 2534–2545, 2020.  
DOI: 10.1109/TMECH.2020.2983255.  
Application in this document: the basis of the 3-DOF longitudinal transition model, trajectory optimization and offline reference generation to reduce online load.

## [13]

**Jingyang Zhong, Chen Wang.**  
“Transition characteristics for a small tail-sitter unmanned aerial vehicle.”  
*Chinese Journal of Aeronautics*, Vol. 34, No. 10, pp. 220–236, 2021.  
DOI: 10.1016/j.cja.2020.12.021.  
Application in this document: The basis for the necessity of inputting actuator dynamics and input time delay in two-rotor tail-sitter transition analysis.

## [14]

**Boyang Li, Weifeng Zhou, Jingxuan Sun, Chih-Yung Wen, Chih-Keng Chen.**  
“Development of Model Predictive Controller for a Tail-Sitter VTOL UAV in Hover Flight.”  
*Sensors*, Vol. 18, No. 9, Article 2859, 2018.  
DOI: 10.3390/s18092859.  
Application: Support for 6-DOF nonlinear hover model and real-time execution on flight computer/HIL.

## [15]

**Weifeng Zhou, Boyang Li, Jingxuan Sun, Chih-Yung Wen, Chih-Keng Chen.**  
“Position control of a tail-sitter UAV using successive linearization based model predictive control.”  
*Control Engineering Practice*, Vol. 91, Article 104125, 2019.  
DOI: 10.1016/j.conengprac.2019.104125.  
Application in this document: Supports the use of a low-order/low-fidelity model with successful linearization in real-time tail-sitter execution.

## [16]

**Yilun Wu, Xintong Du, Rikky Duivenvoorden, Jonathan Kelly.**  
“The Phoenix Drone: An Open-Source Dual-Rotor Tail-Sitter Platform for Research and Education.”  
*IEEE ICRA*, pp. 5330–5336, 2019.  
DOI: 10.1109/ICRA.2019.8794433.  
It is not a journal resource and has only been used for the Phoenix airframe’s own provenance, not to replace journal formalism.

## [17]

**UTIAS STARS Laboratory, PhoenixDrone official source release.**  
Repository includes the complete Gazebo model, calibrated aerodynamic model and high-fidelity Simulink model.  
Application: provenance of source-identified coefficients previously recorded in `phoenix_drone_v3.yaml`; this source is hardware and does not replace the VTOL PR journal reference.

---

## Validation Note

This document is an updated *formalism* and does not change the `WingMPET.fmu` binaries included in the package alone. To adapt implementation to this document, `src/wingmpet/model.cpp`, FMI contract and `vertical_takeoff/hover/transition/cruise/transition_back/vertical_landing` tests must be updated at the next implementation stage.
