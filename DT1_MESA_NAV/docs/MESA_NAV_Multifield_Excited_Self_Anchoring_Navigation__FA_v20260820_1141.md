# MESA-NAV — FA version compatible with Phoenix dual-rotor tailsitter VTOL
## Closed and lightweight formalism multifield self-propelled navigation with mode-aware constraints

**Layer alignment version 2:** `20260820_1141` — compatible with `TDDT_Dynamic_NTwin_Layer2_details_FA_v2.md`

Multi-field Excited Self-Anchoring Navigation  
**Short Name:** MESA-NAV Phoenix-FA  
** Model Type:** Computational navigation, multisensory, GNSS-denied and edge-oriented estimator  
**Phoenix dual-rotor tailsitter VTOL according to `phoenix_drone_v3.yaml`  
**Reference Solution Method:** Event-based Incremental ESKF with Robust Weighing, 2D Local Correction and RLS Tonk  
*Authorized operating sensors:** IMU, pitot/airspeed, magnetometer, barometer and `ULTRASONIC_WIND` physical sensor in case of actual sample presence  
**Actuator input allowed for compensation:** Only two motors and two actual Phoenix elevon from valid post-mixer/telemetry output  
**Prohibited signals as observation navigation GNSS-denied:** `POSITION` truth, `VELOCITY` truth, `ATTITUDE` simulator-AHRS, `JSBSim wind truth` and `MAVLink WIND estimate` as independent truth  
**GPS:** Only bootstrap/SITL initialization and should be disabled in GNSS-denied test after bootstrap.  

> `ultrasonic_wind` is registered in YAML as a physically installed but non-original Phoenix sensor; therefore, its use is permitted, but the absence of a sample in SITL must remain explicitly "missing" and not be made of JSBSim truth.

---

## 0. Purpose, scope and nature of computing

The goal of MESA-NAV Phoenix-FA is to maintain position/speed/attitude, wind, bias, and environmental anchors in the entire hover–transition–cruise envelope, without inserting fixed-wing pseudo-constraints into the region where tailsitter physics contradicts them. The nonlinear full-envelope tail-sitter model in journal sources shows that hover, transition, and cruise are a single plant with different modes [M2]; thus, aerodynamic constraints are only mode-aware, and core inertial navigation does not fundamentally change.

Closed formalism:

$$
\boxed{
\mathcal F_{MESA-PHX}=
\{\mathcal X_c,\mathcal V,\mathcal U_A,\mathcal Z_{PHX},\mathcal M,
 f_d,h_s,Q,R,\mathcal C_{mode},\mathcal G,\mathcal E,\mathcal A\}
}
$$

All sets are finite-dimensional and bound-sized.

### List of authorized sensors

$$
\boxed{
\mathcal Z_{PHX}=
\{z_{IMU},z_{pitot},z_{mag},z_{baro},z_{uw}\}
}
$$

$z_{uw}$ is only present in the case of the actual `ULTRASONIC_WIND` sample.

### A set of authorized operators

$$
\boxed{
\mathcal U_A=\{u_L,u_R,\delta_L,\delta_R\}
}
$$

These quantities are used only for the magnetic interference/stimulation model and event registration, and are not spatial observation.

### Validation-only signals

`POSITION`, `VELOCITY`, `ATTITUDE` simulator primary-AHRS, `JSBSim truth wind` and `MAVLink WIND` can be registered for external RMSE/NIS calculation but are not included in MESA operational update measurement. This separation prevents double-counting simulator truth.

### The Principle of Style

The error-state dimension is kept the same as $d_c=29$; no new state is added to the covariance for the rotor, flight mode, or sensor bandwidth. The wind model is updated with incremental ESKF and $3\times3$ max matrices, an approach that is consistent with the low requirement of EKF calculations for wind estimation in UAS [M1].

## 0.1. Computational Load Classification

The main components of IMU propagation, scalar/three-dimensional updates, NIS/Student-t, and limited RLS maintain the same style classification as the previous version. Fixed-lag nonlinear optimization, IRLS-LM, Schur long horizon, and boundless hypothesis bank remain off the online path.

## 0.2. Phoenix-FA style alternatives

1. The separate IIR mode of the 3D relative current sensor is removed and the direct ultrasonic wind measurement is replaced with age-aware covariance.
2. Fixed-wing pseudo-constraints are enabled by the continuous gate $\lambda_W(V_a)$.
3. The actuator-interference basis is made of only two motors and two elevators.
4. GPS is only optional initializer and has no online residual.
5. In the absence of ultrasonic wind, the estimator does not use a fake sensor or truth simulator and only grows the wind uncertainty.

## 0.3. Principle of non-reducing integrity

No mode-aware constraint has the right to reduce covariance simply because there is no actual measurement. Each update must have a valid source, timestamp, age, frame, covariance and gate.

# 1. Basic Assumptions and Fundamental Limits

## 1.1. Basic Assumptions

1. The origin of the $\mathbf r_0$ mission and the altitude datum are known; this data can come from mission definition and does not require GPS online.
2. YAML-compliant IMU and barometer are mandatory for readiness; airspeed, magnetometer and ultrasonic wind only provide updates when sample valid.
3. The only direct 3D wind observation allowed, `ULTRASONIC_WIND` is physical and should not be synthesized from JSBSim truth.
4. `MAVLink WIND` is the ArduPilot estimate and is used solely for comparison/telemetry.
5. Phoenix is a dual-rotor tailsitter; so stall, coordinated turn and sideslip bounds are valid only on wing-borne, not hover.
6. DEM, magnetic field, and pressure antecedents are defined frame/datum and uncertainty.
7. No actuators other than left/right motors and left/right elevons are entered in compensation.
8. No true simulator signal is entered as independent measurement in ESKF.
9. The absolute-position correction claim is allowed only in accordance with the conditional information rating of section 19.

## 1.2. Limitation of transitional immutability

The principle of the previous version remains unchanged: if all valid measurements in an interval have zero jacobine relative to $[p_N,p_E]$, no local filter can retrieve absolute horizontal transfers from the same data. The VTOL mode does not remove this observability limitation; it only changes the set of valid constraints.

# 2. Coordinate devices, contracts and units

## 2.1. $\mathcal N$ navigation framework

The local NED framework applies to:

$$
\mathcal N=\{N,E,D\}.
$$

Its axes:

- $N$: North, unit meter;
- $E$: East, Unit Meter;
- $D$: Down, unit meter.

Position vector:

$$
\mathbf r^n=
\begin{bmatrix}
p_N&p_E&p_D
\end{bmatrix}^{T}.
$$

Height from average sea level:

$$
h=h_0-p_D.
$$

Ground speed vector:

$$
\mathbf v^n=
\begin{bmatrix}
v_N&v_E&v_D
\end{bmatrix}^{T}.
$$

Gravity vector in limited area of mission:

$$
\mathbf g^n=
\begin{bmatrix}
0&0&g
\end{bmatrix}^{T},
\qquad g>0.
$$

## 2.2. $\mathcal B$ body framework

The frame of the FRD body is:

$$
\mathcal B=\{x_F,y_R,z_D\},
$$

Which are forward, right and down respectively.

Era matrix:

$$
\mathbf R_b^n\in SO(3)
$$

Converts the vector from the body to navigation:

$$
\mathbf a^n=\mathbf R_b^n\mathbf a^b.
$$

The corresponding quaternion:

$$
\mathbf q_b^n=
\begin{bmatrix}
q_w&q_x&q_y&q_z
\end{bmatrix}^{T},
\qquad \|\mathbf q_b^n\|=1.
$$

## 2.3. Map framework

All maps are resampled to the local $\mathcal N$ framework before running. Ground height function:

$$
H_T(p_N,p_E)\quad[\mathrm m]\;\text{MSL}.
$$

Low Earth Coordinates in the NED Framework:

$$
p_{D,T}(p_N,p_E)=h_0-H_T(p_N,p_E).
$$

Vertical distance from the ground:

$$
h_{\mathrm{AGL}}=h-H_T(p_N,p_E).
$$

## 2.4. Basic Symbols

- $[\mathbf a]_\times$: antisymmetric matrix of vector multiplication;
- $\operatorname{Exp}:\mathbb R^3\to SO(3)$: exponential mapping of the era;
- $\operatorname{Log}:SO(3)\to\mathbb R^3$: logarithmic mapping of the era;
- $\|\mathbf r\|_{\mathbf W}^2=\mathbf r^T\mathbf W\mathbf r$;
- $\dagger$: Moore–Penrose reversal with rank threshold;
- $\chi^2_{d,1-\alpha}$: percentile of Kai-two distribution with $d$ degree of freedom;
- $\Pi_{[a,b]}(x)=\min(b,\max(a,x))$: Numerical saturation.

---

# 3. Time, Events and Multidimensional Data

MESA-NAV v3 is event-driven and has no class naming for time. Each data is processed with the common timestamp:

$$
\mathcal T=
\mathcal T_I\cup\mathcal T_Q\cup\mathcal T_A\cup
\mathcal T_M\cup\mathcal T_P\cup\mathcal T_U.
$$

For occurrence in time $t_k$:

1. state from the last processed time until $t_k$ is propagated with IMU instances;
2. Only the model becomes the same linear measurement;
3. NIS test and anchor validity runs;
4. If accepted, an incremental update is made.

There is no need to create a state node for each sensor, interpolate on a graph, or maintain a time horizon. If the event arrives with a limited delay, the measurement will be transferred to the current time by increasing the time covariance:

$$
\mathbf R_s^{\mathrm{late}}
=
\mathbf R_s+
\mathbf H_s\mathbf Q_{\Delta t}\mathbf H_s^T.
$$

The occurrence of $T_{\mathrm{late,max}}$ is rejected. A small ring buffer is kept only for wind derivation and re-visit signature and is not a component of the optimization mode.

# 4. Closed state vector and parameters bank

## 4.1. Navigation core mode

Current state:

$$
\boxed{
\mathbf x_{c,k}=
\left(
\mathbf r_k^n,
\mathbf v_k^n,
\mathbf q_{b,k}^n,
\mathbf b_{g,k},
\mathbf b_{f,k},
\mathbf b_{m,k},
\mathbf b_{u,k},
 b_{q,k},
 \ell_{s_q,k},
 b_{P,k},
\mathbf w_k^n,
\beta_k,
\dot\beta_k
\right)
}
$$

In this version, $\mathbf b_u$ is sensor bias **ultrasonic wind at NED** and replaces $\mathbf b_a$ with the previous version's relative airflow sensor, so the state dimension does not change.

| Variable variable | Then | Unit Unit | Definition of a sentence |
|---|---:|---|---|
| $\mathbf r^n$ | 3 | m | $\mathbf r^n$ is the estimated position of the center of mass in the NED. |
| $\mathbf v^n$ | 3 | m/s | $\mathbf v^n$ is the estimated ground speed at NED. |
| $\mathbf q_b^n$ | 4 | — | The $\mathbf q_b^n$ quaternion is the body's attitude unit relative to the NED. |
| $\mathbf b_g$ | 3 | rad/s | The $\mathbf b_g$ is the bias of the IMU gyroscope. |
| $\mathbf b_f$ | 3 | m/s² | The $\mathbf b_f$ is the bias of the IMU accelerometer. |
| $\mathbf b_m$ | 3 | T | The $\mathbf b_m$ bias is the triaxial magnetometer. |
| $\mathbf b_u$ | 3 | m/s | $\mathbf b_u$ is a triaxial ultrasonic wind measurement in NED. |
| $b_q$ | 1 | Pa | $b_q$ bias is equivalent to pitot dynamic pressure. |
| $\ell_{s_q}$ | 1 | — | $\ell_{s_q}$ is the logarithm of the pitot positive scale coefficient. |
| $b_P$ | 1 | — | The $b_P$ is additive bias on the $\ln P$ model barometer. |
| $\mathbf w^n$ | 3 | m/s | $\mathbf w^n$ is estimated local total wind at NED. |
| $\beta$ | 1 | — | $\beta$ is the logarithm of the current atmospheric reference pressure. |
| $\dot\beta$ | 1 | s$^{-1}$ | $\dot\beta$ is the slow rate of change of reference pressure in time. |

At least error-state

$$
\boxed{d_c=29}
$$

It is.

The corresponding error mode:

$$
\delta\mathbf x_c=
[\delta\mathbf r,\delta\mathbf v,\delta\boldsymbol\theta,
\delta\mathbf b_g,\delta\mathbf b_f,\delta\mathbf b_m,
\delta\mathbf b_u,\delta b_q,\delta\ell_{s_q},\delta b_P,
\delta\mathbf w,\delta\beta,\delta\dot\beta]^T.
$$

## 4.2. Bank of Environmental Parameters Limited

Environmental parameters are common to all times:

$$
\boxed{
\boldsymbol\vartheta_k=
\begin{bmatrix}
\mathbf c_{T,k}^T&
\boldsymbol\theta_{R,k}^T&
\ell_{H,k}
\end{bmatrix}^{T}
}
$$

Which:

- $n_c\le n_{c,\max}$;
- Only the remaining base $m_R\le m_{R,\max}$ near the position are activated;
- $\mathcal H_P=\exp(\ell_H)$ is the height of the pressure scale.

The gradient and horizontal pressure hessine come from the finite map/previous:

$$
\bar{\mathbf g}_P(\mathbf p,t),\qquad
\bar{\mathbf H}_P(\mathbf p,t),
$$

And they come in with the covariance $\Sigma_{P,\mathrm{map}}$; they are not estimated as free at each occurrence.

The parameter bank has limited covariance of $\mathbf P_{\vartheta}$ and is only updated with RLS when passing the rules of 17 section.

## 4.3. Wind statistics out of state

To maintain physical segregation without increasing dimension, the underlying wind is calculated with IIR:

$$
\hat{\mathbf w}_{B,k}
=a_B\hat{\mathbf w}_{B,k-1}
+(1-a_B)
\left[
\hat{\mathbf w}_k-
\mathbf W_T(\hat{\mathbf r}_k;\hat{\mathbf c}_{T,k})-
\mathbf W_R(\hat{\mathbf r}_k;\hat{\boldsymbol\theta}_{R,k})
\right],
$$

$$
a_B=\exp(-\Delta t/\tau_B).
$$

Diagnostic confusion:

$$
\hat{\mathbf g}_{w,k}
=
\hat{\mathbf w}_k-
\mathbf W_T-
\mathbf W_R-
\hat{\mathbf w}_{B,k}.
$$

These two quantities are used for weighting and reporting and do not enter core covariance.

## 4.4. Error mode

$$
\delta\mathbf x_c=
\begin{bmatrix}
\delta\mathbf r&
\delta\mathbf v&
\delta\boldsymbol\theta&
\delta\mathbf b_g&
\delta\mathbf b_f&
\delta\mathbf b_m&
\delta\mathbf b_u&
\delta b_q&
\delta\ell_{s_q}&
\delta b_P&
\delta\mathbf w&
\delta\beta&
\delta\dot\beta
\end{bmatrix}^{T}.
$$

Update on Attitude:

$$
\mathbf R^{+}=\mathbf R^{-}\operatorname{Exp}(\delta\boldsymbol\theta),
$$

And the other parts are collective.

# 5. Inputs and Offline Fields

## 5.1. Input actuator known

Only real Phoenix actuators are recorded as known entries:

$$
\boxed{
\mathbf u_{A,k}=
[u_{L,k},u_{R,k},\delta_{L,k},\delta_{R,k}]^T
}
$$

$u_L,u_R$ normalized throttle two motors and $\delta_L,\delta_R$ are angle two elevon. These quantities are not sensor measurement and are only used to remove magnetic interference, mechanical stimulation and consistency check.

If the upstream API only provides `roll/pitch/throttle/yaw` pilot-domain, MESA needs the actual post-mixer output for compensation; the pilot-domain command alone is not assumed to be the place of the actual state actor.

## 5.2. DEM

$$
\mathcal M_T=
\{H_T,\nabla H_T,\nabla^2H_T,\Sigma_H\}.
$$

The $\Sigma_H(p_N,p_E)$ is uncertainty the height of the ground.

## 5.3. Ground dependent mechanical wind model

Base Model:

$$
\mathbf W_T(\mathbf r,t;\mathbf c_T)
=
\mathbf W_{T,0}(\mathbf r,t)
+
\mathbf B_T(\mathbf r,t)\mathbf c_T,
$$

where $\mathbf B_T\in\mathbb R^{3\times n_c}$ is the predefined base matrix. The necessary derivatives:

$$
\mathbf J_T(\mathbf r,t)=
\frac{\partial\mathbf W_T}{\partial\mathbf r},
\qquad
\mathbf W_{T,t}=
\frac{\partial\mathbf W_T}{\partial t}.
$$

## 5.4. Spatial residual field

$$
\mathbf W_R(\mathbf r;\boldsymbol\theta_R)
=
\mathbf B_R(\mathbf r)\boldsymbol\theta_R,
$$

$\mathbf B_R$ is built from local foundations with limited support:

$$
K_j(\mathbf r)=
\begin{cases}
\left(1-\frac{\|\mathbf r_h-\boldsymbol\kappa_j\|}{\ell_R}\right)^4
\left(4\frac{\|\mathbf r_h-\boldsymbol\kappa_j\|}{\ell_R}+1\right),
&\|\cdot\|<\ell_R,\\
0,&\text{Except for that}.
\end{cases}
$$

This choice limits the tonk field and calculations.

## 5.5. Magnetic field

$$
\mathbf B_G(\mathbf r,t)
=
\mathbf B_{\mathrm{main}}(\mathbf r,t)
+
\mathbf B_{\mathrm{anom}}(\mathbf r).
$$

Along with the map:

$$
\mathcal M_B=
\{\mathbf B_G,\mathbf J_B,\Sigma_B,\chi_B\},
$$

$\chi_B\in\{0,1\}$ indicates that the local anomaly map is available or that only the coarse-field model is available.

## 5.6. Prev Pressure

$$
\mathcal M_P=
\left\{
\bar\beta_0,\;\sigma_{\beta,0}^2,\;
\bar{\dot\beta}_0,\;\sigma_{\dot\beta,0}^2,\;
\bar\ell_{H,0},\;P_{H,0},\;
\bar{\mathbf g}_P,\;\bar{\mathbf H}_P,\;
\Sigma_{P,\mathrm{map}}
\right\}.
$$

This antecedent is made from initial pressure, atmospheric report, or offline map. Gradient and horizontal hessine are not entered as free parameters in the kernel, and their uncertainty appears in $R_P^{\mathrm{eff}}$.

---

# 6. Discrete dynamics and covariance propagation

## 6.1. inertial mechanization

$$
\hat{\boldsymbol\omega}_k
=\boldsymbol\omega_{m,k}-\mathbf b_{g,k},
\qquad
\hat{\mathbf f}_k
=\mathbf f_{m,k}-\mathbf b_{f,k}.
$$

$$
\mathbf R_{k+1}
=\mathbf R_k\operatorname{Exp}(\hat{\boldsymbol\omega}_k\Delta t_k),
$$

$$
\mathbf a_k^n=\mathbf R_k\hat{\mathbf f}_k+\mathbf g^n,
$$

$$
\mathbf v_{k+1}^n
=\mathbf v_k^n+\mathbf a_k^n\Delta t_k,
$$

$$
\mathbf r_{k+1}^n
=\mathbf r_k^n+\mathbf v_k^n\Delta t_k
+\frac12\mathbf a_k^n\Delta t_k^2.
$$

These relationships run directly in each IMU instance, and preintegration or batch solving is not required.

## 6.2. Dynamics of bias

For the $\mathbf b_g,\mathbf b_f,\mathbf b_m,\mathbf b_u,b_q,b_P$:

$$
\mathbf b_{k+1}=\phi_b\mathbf b_k+\boldsymbol\eta_{b,k},
\qquad
\phi_b=\exp(-\Delta t_k/\tau_b),
$$

$$
\mathbf Q_b(\Delta t_k)=
\sigma_b^2(1-\phi_b^2)\mathbf I.
$$

For the pitot coefficient:

$$
\ell_{s_q,k+1}=\ell_{s_q,k}+\eta_{s_q,k},
\qquad s_{q,k}=e^{\ell_{s_q,k}}>0.
$$

## 6.3. Total wind dynamics

To avoid artificial wind bias towards zero, the total wind mode is propagated by local random walk:

$$
\boxed{
\mathbf w_{k+1}^n=\mathbf w_k^n+\boldsymbol\eta_{w,k}
}
$$

the U S

$$
\boldsymbol\eta_{w,k}\sim\mathcal N(\mathbf0,\mathbf Q_{w,k}^{\star}\Delta t_k).
$$

Wind covariance increases with gust index:

$$
\boxed{
\mathbf Q_{w,k}^{\star}
=\mathbf Q_{w,0}
+q_g\min(\|\hat{\mathbf g}_{w,k}\|^2,g_{max}^2)\mathbf I
}.
$$

The `wind_filter_tau_s=10` time filter is only used to report $\hat{\mathbf w}_B$ out-of-state and does not create hidden measurement or prior to dragging $\mathbf w$ to zero. This choice keeps the state model both lightweight and compatible with direct ultrasonic measurement.

## 6.4. Reference pressure dynamics

$$
\beta_{k+1}=\beta_k+\dot\beta_k\Delta t_k+\eta_{\beta,k},
$$

$$
\dot\beta_{k+1}
=\phi_{\dot\beta}\dot\beta_k+\eta_{\dot\beta,k}.
$$

The $\ell_H$ scale height is in the parameter bank and is only corrected at valid excitation intervals with a limited scalar update.

## 6.5. Transmitting ultrasonic wind sensor with no additional state

In the Phoenix profile, `ULTRASONIC_WIND` measurement is NED independent and maintains its producer rate; the `pt_lib` boundary only performs latest-value-hold at the ten Hz tick. Thus, the sensor's synthetic IIR dynamics are removed from the previous version.

If the last valid sample was registered in $t_u$, its age at update is equal to

$$
\boxed{\Delta t_u=t_k-t_u}.
$$

measurement is only used if $0\le\Delta t_u\le T_{u,max}$. For older sample, update is removed.

Covariance age-aware:

$$
\boxed{
\mathbf R_{u,k}^{eff}
=\mathbf R_u+\mathbf Q_w\Delta t_u
}
$$

So holding sample never reduces uncertainty artificially.

If there is no ultrasonic sample:

$$
\boxed{\gamma_{u,k}=0}
$$

And no measurements of `JSBSim wind truth` or `MAVLink WIND` are made to fill in.

## 6.6. Error Transmission Matrix

With a first-order approximation:

$$
\delta\mathbf x_{k+1}
=\mathbf F_k\delta\mathbf x_k+
\mathbf G_k\mathbf n_k.
$$

The main non-zero blocks:

$$
\mathbf F_{rv}=\mathbf I\Delta t,
$$

$$
\mathbf F_{v\theta}
=-\mathbf R[\hat{\mathbf f}]_\times\Delta t,
\qquad
\mathbf F_{v b_f}=-\mathbf R\Delta t,
$$

$$
\mathbf F_{\theta\theta}
=\mathbf I-[\hat{\boldsymbol\omega}]_\times\Delta t,
\qquad
\mathbf F_{\theta b_g}=-\mathbf I\Delta t,
$$

$$
\mathbf F_{ww}=\mathbf I,
\qquad
\mathbf F_{\beta\dot\beta}=\Delta t,
\qquad
F_{\dot\beta\dot\beta}=\phi_{\dot\beta}.
$$

Release of covariance:

$$
\boxed{
\mathbf P_{k+1}^{-}
=\mathbf F_k\mathbf P_k^{+}\mathbf F_k^T
+\mathbf G_k\mathbf Q_k\mathbf G_k^T
}
$$

The implementation uses $\mathbf F_k$ tonk blocks; full dense matrix formation is not necessary.

## 6.7. Compact model

$$
\boxed{
\mathbf x_{c,k+1}=f_d(\mathbf x_{c,k},\mathbf z_{I,k},\Delta t_k)
\boxplus\boldsymbol\nu_k,
\qquad
\boldsymbol\nu_k\sim\mathcal N(0,\mathbf Q_k)
}
$$

And the bank of parameters is changed only by the RLS equations of the 13 section.

# 7. Noise model and covariance

## 7.1. Noise IMU

$$
\mathbf n_g\sim\mathcal N(\mathbf0,\sigma_g^2\mathbf I),
\qquad
\mathbf n_f\sim\mathcal N(\mathbf0,\sigma_f^2\mathbf I).
$$

Parameters are extracted from allan variation or stasis data.

## 7.2. Noise of Air Sensors

The pitot model:

$$
n_q\sim\mathcal N(0,\sigma_q^2).
$$

The ultrasonic wind model:

$$
\boxed{\mathbf n_u\sim\mathcal N(\mathbf 0,\mathbf R_u)}.
$$

If the manufacturer/calibration uncertainty is not available for ultrasonic wind, `navigation.default_sensor_variance` is used only as the primary conservative prior and then replaced with bench calibration.

There are no $\tau_a$ or $\kappa_a$ parameters related to sensor airflow IIR in Phoenix-FA.

## 7.3. Noise of maps

For each spatial factor, the total covariance is:

$$
\mathbf R_{\mathrm{total}}
=
\mathbf R_{\mathrm{sensor}}
+
\mathbf R_{\mathrm{map}}
+
\mathbf R_{\mathrm{model}}.
$$

This sum prevents overconfidence in DEM, wind model, magnetic map and pressure.

## 7.4. Resistant Weighing Without IRLS

For the remainder with:

$$
s=\mathbf r^T\mathbf S^{-1}\mathbf r,
$$

Weight of Huber:

$$
\omega_H(s)=
\min\left(1,\frac{\delta_H}{\sqrt{s+\epsilon}}\right),
$$

and the Student-$t$ weight:

$$
\omega_t(s)=
\frac{\nu+d}{\nu+s}.
$$

Without repeating IRLS, covariance swells as follows:

$$
\boxed{
\mathbf R^{\star}
=\frac{\mathbf R}{\max(\omega,\omega_{\min})}
}
$$

And only one ESKF update is done. The NIS test is always done with the original $\mathbf R$ so that the outlier data does not pass through the gate simply by reducing weight.

# 8. Full model of sensors

## 8.1. Gyroscope

$$
\boxed{
\boldsymbol\omega_{m,k}
=\boldsymbol\omega_{ib,k}^b
+\mathbf b_{g,k}
+\mathbf n_{g,k}
}
$$

This measurement is used directly in 6.1 segment propagation and 6.6 segment error model. In short local mission, Earth era can be factored in $\boldsymbol\omega_{ib}^b$ or eliminated by increasing $Q$; selection must be fixed and documented.

## 8.2. Accelerometer

$$
\boxed{
\mathbf f_{m,k}
=
\mathbf R_{n,k}^{b}
\left(
\dot{\mathbf v}_k^n-\mathbf g^n
\right)
+
\mathbf b_{f,k}
+
\mathbf n_{f,k}
}
$$

## 8.3. pitot/airspeed available in Phoenix

The fundamental model continues to use equivalent dynamic pressure:

$$
q_c=\frac12\rho V_a^2,
\qquad
V_a=\|\mathbf R_n^b(\mathbf v^n-\mathbf w^n)\|.
$$

If the backend gives raw differential pressure:

$$
\boxed{z_q=b_q+s_q q_c+n_q},\qquad s_q=e^{\ell_{s_q}}.
$$

If the backend gives only TAS/CAS integration signal $z_V$, it becomes pseudo dynamic pressure in the interface:

$$
\boxed{z_q^{eq}=\tfrac12\rho z_V^2}
$$

And its variance is released with the one-dimensional Jacobian:

$$
\boxed{\sigma_{q,eq}^2\simeq(\rho z_V)^2\sigma_V^2+J_\rho^2\sigma_\rho^2}.
$$

This way, for a different signal type pitot, no new bias/scale state is added.

The density of $\rho$ comes from the valid atmosphere/climate prior; if its uncertainty is high, it is entered directly into $R_q^{eff}$.

## 8.4. 3D ultrasonic wind physical sensor

According to `phoenix_drone_v3.yaml`, the official measurement of this sensor is three components of the NED:

$$
\boxed{
\mathbf z_{u,k}^n
=\mathbf w_k^n+\mathbf b_{u,k}+\mathbf n_{u,k}
}
$$

and the residual:

$$
\boxed{
\mathbf r_{u,k}=\mathbf z_{u,k}^n-\hat{\mathbf w}_k^{n,-}-\hat{\mathbf b}_{u,k}^{-}
}
$$

It is.

Effective covariance uses the 6.5 section:

$$
\mathbf R_{u,k}^{eff}=\mathbf R_u+\mathbf Q_w\Delta t_u.
$$

The measurement transport in the current profile is `UWIND_N/UWIND_E/UWIND_D` triplets with m/s units. If all three components present or timestamp/frame are not valid, the entire 3D factor is rejected so that mixing frame or partial stale update does not occur.

The model measures the NED* ambient wind and replaces the previous “relative airflow body sensor” model; the pitot continues to provide a scaler relative airspeed.

## 8.5. Magnetometer and Interference Actuator Actual Phoenix

Only physical actuators included in YAML enter the basis. Algebra variables:

$$
u_\Sigma=\frac{u_L+u_R}{2},\quad
u_\Delta=\frac{u_R-u_L}{2},\quad
\delta_\Sigma=\frac{\delta_L+\delta_R}{2},\quad
\delta_\Delta=\frac{\delta_R-\delta_L}{2}.
$$

Low base later:

$$
\boxed{
\boldsymbol\psi_A=
[1,u_\Sigma,u_\Delta,u_\Sigma^2,u_\Delta^2,\delta_\Sigma,\delta_\Delta]^T
}
$$

Therefore, the independent `aileron/elevator/rudder` from the previous version are removed.

Model:

$$
\boxed{
\mathbf z_m^b
=\mathbf S_m\mathbf R_n^b\mathbf B_G(\bar{\mathbf r},t)
+\mathbf b_m+\mathbf K_A\boldsymbol\psi_A+\mathbf n_m
}
$$

where $\mathbf K_A\in\mathbb R^{3\times7}$ is calibrated in ground test by changing two motor/elevon.

If only the pilot-domain command is available but the actual post-mixer output is not available, the compensation actuator should not be enabled assuming the exact mixer; in that case $\mathbf K_A\boldsymbol\psi_A$ is removed and $R_m$ is increased.

## 8.6. Absolute barometer

$$
z_{P,k}=P_{m,k}>0,
\qquad
\ell_{P,k}=\ln z_{P,k}.
$$

Pressure Style Model:

$$
\boxed{
\begin{aligned}
h_P(\mathbf x_{c,k},\boldsymbol\vartheta_k)=
&\;\beta_k+b_{P,k}
-\frac{h_k-h_0}{\mathcal H_{P,k}}\\
&+\gamma_{P,h,k}
\left[
\bar{\mathbf g}_P^T\Delta\mathbf p_h
+\frac12\Delta\mathbf p_h^T
\bar{\mathbf H}_P\Delta\mathbf p_h
\right]
\end{aligned}
}
$$

Which:

$$
\mathcal H_{P,k}=e^{\ell_{H,k}},
\qquad
\Delta\mathbf p_h=\mathbf p_{h,k}-\mathbf p_{h,0}.
$$

The remainder:

$$
r_{P,k}=\ell_{P,k}-h_P.
$$

Uncertainty of spatial parameters is not released, but rather added to covariance:

$$
R_{P,k}^{\mathrm{eff}}
=\sigma_{\ell P,k}^2
+\mathbf H_{P,\mathrm{map}}
\Sigma_{P,\mathrm{map}}
\mathbf H_{P,\mathrm{map}}^T.
$$

$$
\sigma_{\ell P,k}^2\simeq\frac{\sigma_{P,k}^2}{P_{m,k}^2}.
$$

If $\gamma_{P,h,k}=0$, the horizontal jacobine is exactly zero and the pressure only limits the height, $\beta$, $\dot\beta$, $b_P$ and $\ell_H$.

## 8.7. Clock and Delay

Recorded time of $s$ sensor:

$$
t_{s}^{\mathrm{common}}
=t_s^{\mathrm{raw}}+\delta t_s.
$$

$\delta t_s$ is fixed before flight. If the uncertainty of time is not negligible, its contribution is added to the measurement covariance by propagation of error:

$$
\mathbf R_s^{\mathrm{eff}}
=\mathbf R_s+
\dot h_s\sigma_{t_s}^2\dot h_s^T.
$$

---

# 9. Mode-aware mechanical restraints for Phoenix tailsitter

These are pseudo-measurement or capability factors and do not create new sensors.

## 9.1. wing-borne weight

Two Phoenix profile speeds are used:

$$
\xi_V=\operatorname{clip}\!\left(
\frac{V_a-9.1}{12.0-9.1},0,1
\right),
$$

$$
\boxed{\lambda_W=3\xi_V^2-2\xi_V^3}.
$$

This gate is to avoid applying fixed-wing constraint close hover [A]. Journal tail-sitter models also consider hover/transition/cruise as distinct regimes of a full-envelope plant [M2].

## 9.2. side slip adverb just wing-borne

If $V_a>V_\epsilon$:

$$
\beta_a=\operatorname{atan2}\!\left(v_{a,y}^b,\sqrt{(v_{a,x}^b)^2+(v_{a,z}^b)^2}\right).
$$

Agent only when $\lambda_W\ge\lambda_{min}$ is active and its covariance

$$
\boxed{R_{\beta}^{eff}=R_\beta/\max(\lambda_W,\lambda_{min})}
$$

The wing-borne operating bound is $|\beta_a|\le12^\circ$.

## 9.3. coordinated-turn just wing-borne

Relationship

$$
\dot\chi\simeq\frac{g\tan\phi}{V_g}
$$

Only if $\lambda_W\ge\lambda_{min}$ and $V_g>V_{g,min}$ is allowed to create a residual. In hover this factor is **completely inactive** and no division by speed near zero occurs.

## 9.4. Adverb stat

The lower-bound speed only applies on wing-borne:

$$
\boxed{r_{stall}=\lambda_W\max(0,V_{stall}+\Delta V_{safe}-V_a)}.
$$

In hover, $V_a<V_{stall}$ is normal status and is not interpreted as estimator error.

## 9.5. Restricted rate and general airspeed

The maximum speed of the $V_a\le18\,\mathrm{m/s}$ profile is a safety bound in all modes. The body-rate of the existing IMU is only used for the validity/quality check:

$$
|p|\le300^\circ/s,\quad|q|\le200^\circ/s,\quad|r|\le150^\circ/s.
$$

These measurement bounds are not independent and do not reduce covariance.

## 9.6. Adverb of height from ground

The DEM/AGL adverb of the previous version remains independent of mode:

$$
h_{AGL}=h_{MSL}-h_T(p_N,p_E)\ge h_{clr}.
$$

# 10. Light weight flow–ground anchor

## 10.1. Wind compatibility residue

Environmental Model:

$$
\bar{\mathbf w}_{M,k}
=\mathbf W_T(\mathbf r_k,t_k;\mathbf c_{T,k})
+\mathbf W_R(\mathbf r_k;\boldsymbol\theta_{R,k})
+\hat{\mathbf w}_{B,k}.
$$

Factor:

$$
\boxed{
\mathbf r_{W,k}=\mathbf w_k^n-\bar{\mathbf w}_{M,k}^n
}
$$

The $\hat{\mathbf g}_{w,k}$ commotion is inserted in the model covariance:

$$
\mathbf R_{W,k}^{\mathrm{eff}}
=\mathbf R_{W,0}
+q_g\min(\|\hat{\mathbf g}_{w,k}\|^2,g_{\max}^2)\mathbf I
+\mathbf H_{\vartheta}\mathbf P_{\vartheta}
\mathbf H_{\vartheta}^T.
$$

If $\alpha_{W,k}=0$, this factor is removed and the map has no locational effect on the state.

## 10.2. Spatial derivative signature with finite difference filter

Instead of the matrix BLUE and derivative on multiple estimates, the state wind is filtered directly:

$$
\bar{\mathbf w}_k
=a_d\bar{\mathbf w}_{k-1}+(1-a_d)\hat{\mathbf w}_k,
$$

$$
\dot{\bar{\mathbf w}}_k
=\frac{\bar{\mathbf w}_k-\bar{\mathbf w}_{k-j}}
{t_k-t_{k-j}}.
$$

Prediction of the material derivative:

$$
\dot{\mathbf W}_{M,k}
=\mathbf W_{M,t,k}+\mathbf J_{M,k}\hat{\mathbf v}_k^n.
$$

The remainder:

$$
\boxed{
\mathbf r_{\nabla W,k}
=\dot{\bar{\mathbf w}}_k-\dot{\mathbf W}_{M,k}
}
$$

It only takes two previous vectors and one Jacobin $3\times3$.

## 10.3. Recursive Coherence Index

Instead of adding up to the entire window, the energies are returned:

$$
E_{L,k}=a_cE_{L,k-1}+(1-a_c)\|\operatorname{LPF}(\mathbf r_{W,k})\|^2,
$$

$$
E_{H,k}=a_cE_{H,k-1}+(1-a_c)\|\mathbf r_{W,k}-\operatorname{LPF}(\mathbf r_{W,k})\|^2,
$$

$$
c_{W,k}=\frac{E_{L,k}}{E_{L,k}+E_{H,k}+\epsilon}.
$$

$$
\alpha_{W,k}^{\mathrm{coh}}
=\Pi_{[0,1]}
\left(\frac{c_{W,k}-c_{W,0}}{c_{W,1}-c_{W,0}}\right).
$$

# 11. Magnetic anchor and calibration

## 11.1. Field Features

After removing bias and interference:

$$
\hat{\mathbf B}_k^n
=
\mathbf R_{b,k}^{n}
\mathbf S_m^{-1}
\left(
\mathbf z_{m,k}^b-
\mathbf b_{m,k}-
\mathbf K_A\boldsymbol\psi_A
\right).
$$

Severity:

$$
B_k=\|\hat{\mathbf B}_k^n\|.
$$

Mill:

$$
I_k=
\tan^{-1}
\left(
\frac{B_D}{\sqrt{B_N^2+B_E^2}}
\right).
$$

Deviation:

$$
D_k=\operatorname{atan2}(B_E,B_N).
$$

These features are used to detect compatibility and sign re-visits. location attribute vector:

$$
\mathbf f_B^{\mathrm{obs}}=
\begin{bmatrix}B_k&I_k&D_k\end{bmatrix}^{T},
$$

$$
\mathbf f_B^{\mathrm{map}}(\mathbf r_k,t_k)=
\begin{bmatrix}
\|\mathbf B_G(\mathbf r_k,t_k)\|&
I_G(\mathbf r_k,t_k)&
D_G(\mathbf r_k,t_k)
\end{bmatrix}^{T}.
$$

Remains of an independent place:

$$
\boxed{
\mathbf r_{M,p,k}
=\operatorname{wrap}_B
\left(
\mathbf f_B^{\mathrm{obs}}-
\mathbf f_B^{\mathrm{map}}(\mathbf r_k,t_k)
\right)
}
$$

that $\operatorname{wrap}_B$ takes the angle difference $D$ to $(-\pi,\pi]$. This factor enters the target function only with $\alpha_{M,p,k}>0$. Its covariance is calculated by publishing the error:

$$
\mathbf R_{M,p,k}
=\mathbf J_{f,z}\mathbf R_m\mathbf J_{f,z}^T
+\mathbf J_{f,B}\Sigma_B\mathbf J_{f,B}^T.
$$

## 11.2. Active mechanical calibration with algebraic RLS

Iterative nonlinear calibration v2 becomes a fixed-scale linear elliptical fit. After removing the interference recorded:

$$
\mathbf x_i=\mathbf z_{m,i}-\mathbf K_A\boldsymbol\psi_{A,i}.
$$

Model:

$$
\mathbf x_i^T\mathbf A\mathbf x_i+
\mathbf d^T\mathbf x_i=1,
$$

Which is relative to:

$$
\boldsymbol\theta_m=
\begin{bmatrix}
A_{11}&A_{22}&A_{33}&2A_{12}&2A_{13}&2A_{23}&
 d_1&d_2&d_3
\end{bmatrix}^{T}
$$

It is linear. Regression vector:

$$
\boldsymbol\phi_i=
\begin{bmatrix}
x_1^2&x_2^2&x_3^2&x_1x_2&x_1x_3&x_2x_3&x_1&x_2&x_3
\end{bmatrix}^{T},
$$

and algebraic measurement is $y_i=1$. RLS:

$$
\mathbf k_i=
\frac{\mathbf P_{m,i-1}\boldsymbol\phi_i}
{\lambda_m+\boldsymbol\phi_i^T\mathbf P_{m,i-1}\boldsymbol\phi_i},
$$

$$
\hat{\boldsymbol\theta}_{m,i}
=\hat{\boldsymbol\theta}_{m,i-1}
+\mathbf k_i
\left(1-\boldsymbol\phi_i^T\hat{\boldsymbol\theta}_{m,i-1}\right),
$$

$$
\mathbf P_{m,i}
=\lambda_m^{-1}
(\mathbf I-\mathbf k_i\boldsymbol\phi_i^T)
\mathbf P_{m,i-1}.
$$

After the directional coverage is sufficient, the center of the oval:

$$
\hat{\mathbf b}_m=-\frac12\hat{\mathbf A}^{-1}\hat{\mathbf d}.
$$

By transferring to the center:

$$
\kappa_m=1+\frac14\hat{\mathbf d}^T\hat{\mathbf A}^{-1}\hat{\mathbf d},
\qquad
\mathbf A_n=\hat{\mathbf A}/\kappa_m.
$$

$\mathbf S_m^{-1}$ is extracted from the Cholesky $\mathbf A_n$, with a reference field scale factor. Acceptance conditions are the definite positive $\hat{\mathbf A}$, $\kappa_m>0$ and adequate coverage of the directions. In normal processing only $\mathbf b_m$ is estimated with bound.

## 11.3. Magnetic location anchor limit

If only the coarse model of the main field is available, the magnetic factor for the attitude is active, but its position share is considered to be zero:

$$
\gamma_{M,p}=0
\quad\text{If}\quad
\chi_B=0.
$$

If the local anomaly map is available, the information condition of section 17 must be maintained.

---

# 12. Pressure, Height and Vertical Stimulation Style

## 12.1. Separation of reference pressure and height

The segment model separates 8.6, $h$, $\beta$, $\dot\beta$ and $b_P$. For patented vertical excitation:

$$
h_c(t)=\bar h+A_h\sin(\omega_h t),
$$

The calculation of the complete integral is replaced by the recursive concurrency detector:

$$
C_{h,k}=a_EC_{h,k-1}+(1-a_E)\ell_{P,k}\sin(\omega_ht_k),
$$

$$
S_{h,k}=a_ES_{h,k-1}+(1-a_E)\ell_{P,k}\cos(\omega_ht_k).
$$

$C_h^{\mathrm{pred}},S_h^{\mathrm{pred}}$ predictions are calculated from the same return on $h_P$ and:

$$
\mathbf r_{P,E,k}=
\begin{bmatrix}
C_{h,k}-C_{h,k}^{\mathrm{pred}}\\
S_{h,k}-S_{h,k}^{\mathrm{pred}}
\end{bmatrix}.
$$

Only four memory scalars are required.

## 12.2. Upgrade Scalar Height Scale

If valid stimulation and information is sufficient:

$$
H_{\ell_H,k}=\frac{\partial\mathbf r_{P,E,k}}{\partial\ell_H},
$$

$$
K_H=
\frac{P_HH_{\ell_H}^T}
{H_{\ell_H}P_HH_{\ell_H}^T+\mathbf R_E},
$$

$$
\ell_H^+=\Pi_{[\ell_{H,\min},\ell_{H,\max}]}
(\ell_H^-+K_H\mathbf r_{P,E}),
$$

$$
P_H^+=(1-K_HH_{\ell_H})P_H^-+Q_H.
$$

## 12.3. Horizontal use of pressure

The pressure is only horizontal when the $\bar{\mathbf g}_P,\bar{\mathbf H}_P$ map has limited covariance:

$$
\lambda_{\max}(\Sigma_{P,\mathrm{map}})
\le\sigma_{P,\mathrm{map,max}}^2.
$$

Otherwise, $\gamma_{P,h}=0$.

# 13. Estimation of tone and limit environmental parameters

This section is a linear RLS and has no AI learning concept.

## 13.1. Active base set

Only the foundations that are:

$$
\|\mathbf p_h-\boldsymbol\kappa_j\|<\ell_R
$$

They are activated. The number of them:

$$
m_R\le m_{R,\max}.
$$

Active Parameter Vector:

$$
\boldsymbol\vartheta_a=
\begin{bmatrix}
\mathbf c_T^T&\boldsymbol\theta_{R,a}^T
\end{bmatrix}^{T},
\qquad d_\vartheta\le d_{\vartheta,\max}.
$$

## 13.2. Local separation of position and parameter

After the Whitening:

$$
\bar{\mathbf r}=\mathbf L^{-1}\mathbf r_W,
\quad
\bar{\mathbf H}_p=\mathbf L^{-1}\mathbf H_p,
\quad
\bar{\mathbf H}_\vartheta=\mathbf L^{-1}\mathbf H_\vartheta.
$$

The local projector only needs $2\times2$ inversion:

$$
\boldsymbol\Pi_p^{\perp}
=\mathbf I-
\bar{\mathbf H}_p
(\bar{\mathbf H}_p^T\bar{\mathbf H}_p+\epsilon_p\mathbf I_2)^{-1}
\bar{\mathbf H}_p^T.
$$

$$
\mathbf y_{\vartheta,k}=\boldsymbol\Pi_p^{\perp}\bar{\mathbf r},
\qquad
\boldsymbol\Phi_k=\boldsymbol\Pi_p^{\perp}\bar{\mathbf H}_\vartheta.
$$

## 13.3. RLS Limited

$$
\mathbf S_{\vartheta,k}
=\mathbf R_{\vartheta,k}
+\boldsymbol\Phi_k\mathbf P_{\vartheta,k}^-
\boldsymbol\Phi_k^T,
$$

$$
\mathbf K_{\vartheta,k}
=\mathbf P_{\vartheta,k}^-
\boldsymbol\Phi_k^T\mathbf S_{\vartheta,k}^{-1},
$$

$$
\hat{\boldsymbol\vartheta}_{a,k}^{+}
=\Pi_{\mathcal C_\vartheta}
\left(
\hat{\boldsymbol\vartheta}_{a,k}^{-}
+\gamma_{\vartheta,k}
\mathbf K_{\vartheta,k}\mathbf y_{\vartheta,k}
\right),
$$

$$
\mathbf P_{\vartheta,k}^{+}
=\frac{1}{\lambda_\vartheta}
\left[
\mathbf P_{\vartheta,k}^{-}
-\gamma_{\vartheta,k}
\mathbf K_{\vartheta,k}
\boldsymbol\Phi_k
\mathbf P_{\vartheta,k}^{-}
\right]
+\mathbf Q_\vartheta.
$$

Inversion is performed only in the remaining dimension, at most $3\times3$. Excluded bases with the last value and covariance are stored in the tonk culture.

## 13.4. Prevent the absorption of position error

Update only if:

$$
\lambda_{\max}(\mathbf P_{p,h})<\sigma_{p,\mathrm{adapt}}^2,
\qquad
O_p>O_{\mathrm{adapt}},
$$

And:

$$
\lambda_{\min}(\boldsymbol\Phi_k^T\boldsymbol\Phi_k)
>\iota_{\vartheta,\min}
$$

Be it runs. Otherwise $\gamma_{\vartheta,k}=0$.

# 14. Mechanical-Experimental Signature and Re-visit Closure Style

## 14.1. Momentary Feature

$$
\boldsymbol\zeta_k=
\begin{bmatrix}
B_k&I_k&D_k&\ell_{P,k}&
\hat{\mathbf w}_k^T&
\dot{\bar{\mathbf w}}_k^T&
\sigma_{w,k}^2&
C_{V,k}&S_{V,k}&
C_{\omega,k}&S_{\omega,k}&
C_{P,k}&S_{P,k}
\end{bmatrix}^{T}.
$$

$C,S$ components are computed with recursive contemporaneous detectors, and FFT or complex sum is not required on the entire window.

## 14.2. piece descriptor

The $L_\zeta$ window is divided into $B_\zeta$ segment. For $b$ segment:

$$
\boldsymbol\mu_b
=\frac1{n_b}\sum_{i\in b}\tilde{\boldsymbol\zeta}_i,
\qquad
\boldsymbol\sigma_b^2
=\frac1{n_b}\sum_{i\in b}
(\tilde{\boldsymbol\zeta}_i-\boldsymbol\mu_b)^2.
$$

Descriptor:

$$
\boxed{
\mathbf d_k=
\begin{bmatrix}
\boldsymbol\mu_1^T&\cdots&\boldsymbol\mu_{B_\zeta}^T&
(\boldsymbol\mu_{B_\zeta}-\boldsymbol\mu_1)^T&
\bar{\boldsymbol\sigma}^{2T}
\end{bmatrix}^{T}
}
$$

It maintains the PAA, coarse chronological order, trend and variance.

## 14.3. Limited keyframe culture

For each keyframe:

$$
\mathcal K_j=
\{\mathbf d_j,\hat{\mathbf p}_{h,j},\mathbf P_{p,j},t_j,\mathbf q_j^{\mathrm{key}}\}.
$$

The quantized key:

$$
\mathbf q_j^{\mathrm{key}}
=\operatorname{round}(\mathbf D_q^{-1}\mathbf U_q^T\mathbf d_j),
$$

where $\mathbf U_q$ and $\mathbf D_q$ are fixed and offline. Searching is done only in the same key and direct neighbors bucket. The number of candidates is limited to $N_{C,\max}$.

## 14.4. Distance and reception

$$
D_{ij}
=(\mathbf d_i-\mathbf d_j)^T
\Sigma_d^{-1}(\mathbf d_i-\mathbf d_j).
$$

Acceptance in need:

$$
D_1<D_{\mathrm{abs}},
\qquad
\frac{D_1}{D_2}<\tau_{12},
\qquad
|t_i-t_j|>T_{\mathrm{sep}},
$$

Bilateral matching and NIS valid.

The style factor only corrects the current state:

$$
\mathbf z_{LC}=\hat{\mathbf p}_{h,j},
\qquad
h_{LC}(\mathbf x_k)=\mathbf p_{h,k},
$$

$$
\mathbf R_{LC,k}^{0}
=\mathbf P_{p,j}
+\mathbf Q_{\mathrm{drift}}|t_k-t_j|
+\mathbf R_{\mathrm{match}},
$$

$$
\boxed{
\mathbf R_{LC,k}
=\kappa_{LC}\mathbf R_{LC,k}^{0},
\qquad \kappa_{LC}\ge2
}
$$

$\kappa_{LC}$ conservatively covers the unknown correlation of the current state with the historical keyframe. The historical state is not re-optimized; therefore loop graphs and annotations are not necessary.

# 15. Multihypothetical style management for repetitive patterns

All assumptions have a common core for speed, attitude, bias, and wind. Only the offset is kept horizontal:

$$
\mathcal H_k=
\left\{
(\delta\mathbf p_k^{(j)},
\mathbf P_{\delta p,k}^{(j)},
\pi_k^{(j)})
\right\}_{j=1}^{M_H},
\qquad M_H\le M_{H,\max}.
$$

The position of each assumption:

$$
\mathbf p_{h,k}^{(j)}
=\hat{\mathbf p}_{h,k}+\delta\mathbf p_k^{(j)}.
$$

Each location anchor is updated with an $2\times2$ step:

$$
\mathbf S_j
=\mathbf H_{p,j}\mathbf P_{\delta p}^{(j)}
\mathbf H_{p,j}^T+\mathbf R_j,
$$

$$
\mathbf K_j
=\mathbf P_{\delta p}^{(j)}\mathbf H_{p,j}^T\mathbf S_j^{-1},
$$

$$
\delta\mathbf p^{(j)+}
=\delta\mathbf p^{(j)-}+\mathbf K_j\mathbf r_j^{(j)}.
$$

Weight:

$$
\tilde\pi_k^{(j)}
=\pi_{k-1}^{(j)}
\exp[-\tfrac12\mathrm{NIS}_j],
\qquad
\pi_k^{(j)}=\frac{\tilde\pi_k^{(j)}}{\sum_l\tilde\pi_k^{(l)}}.
$$

If the entropy:

$$
H_\pi=-\sum_j\pi_j\ln\pi_j
$$

be less than $H_{\max}$, combined offset:

$$
\bar{\delta\mathbf p}=
\sum_j\pi_j\delta\mathbf p^{(j)},
$$

$$
\mathbf P_{\mathrm{mix}}
=\sum_j\pi_j
\left[
\mathbf P_{\delta p}^{(j)}+
(\delta\mathbf p^{(j)}-\bar{\delta\mathbf p})
(\delta\mathbf p^{(j)}-\bar{\delta\mathbf p})^T
\right]
$$

Enters into the core as a conservative false measure:

$$
\mathbf z_H=\hat{\mathbf p}_{h,k}^{-}+\bar{\delta\mathbf p},
\qquad
h_H(\mathbf x_k)=\mathbf p_{h,k},
\qquad
\mathbf R_H=\kappa_H\mathbf P_{\mathrm{mix}},
\quad \kappa_H\ge1.
$$

Therefore covariance is updated with the same formula as Joseph and there is no direct injection without covariance. If entropy is high, absolute correction does not apply and assumptions are only reported.

Seeds are made from a few minimums of the map cost on a fixed number of $N_S$ samples of the confidence ellipse environment; dense network scanning and independent complete resolution are eliminated.

# 16. Mechanical stimulation and light information mapping

## 16.1. predefined excitations

$$
\phi_c(t)=\bar\phi+A_\phi\sin(\omega_\phi t),
$$

$$
V_{a,c}(t)=\bar V_a+A_V\sin(\omega_V t),
$$

$$
h_c(t)=\bar h+A_h\sin(\omega_h t).
$$

MESA-NAV only calculates the response given to the registered profile; execution of the command is outside the estimator.

## 16.2. Limited Assessment of Candidates

For each $u^{(j)}$ authorized profile, the $\mathbf G_s^{(j)}$ offline sensitivity matrix is stored. Online:

$$
\Delta\boldsymbol\Lambda_p^{(j)}
=\sum_{s\in\mathcal S_j}
\mathbf H_{p,s}^T
\left(
\mathbf R_s+
\mathbf G_s^{(j)}\Sigma_{G,s}\mathbf G_s^{(j)T}
\right)^{-1}
\mathbf H_{p,s}.
$$

Score:

$$
S_E^{(j)}
=\lambda_{\min}
(\boldsymbol\Lambda_{p,k}+\Delta\boldsymbol\Lambda_p^{(j)})
-\lambda_EE^{(j)}-\lambda_CC^{(j)}.
$$

Since $|\mathcal U_E|$ is fixed and small and all matrices are $2\times2$ or at most $3\times3$, parallel scenario propagation is eliminated. The output is only a numerical index.

## 16.3. Map of pre-computed information

The diagnostic layer:

$$
\mathcal O_{\mathrm{map}}(p_N,p_E)
$$

Pre-flight is made of $\nabla H_T$, $\nabla^2H_T$, $\mathbf J_T$, $\mathbf J_B$ and push antecedents and stored as tile. Online only four-point interpolation is performed:

$$
\mathcal O_k
=\operatorname{bilinear}
(\mathcal O_{\mathrm{map}},\hat p_{N,k},\hat p_{E,k}).
$$

No route planning is done inside the MESA-NAV.

# 17. Validity Rules and Style Switch

For each factor $j$, $\gamma_j\in\{0,1\}$ and $\alpha_j\in[0,1]$ are defined.

## 17.1. Innovation test

$$
\mathbf S_j
=\mathbf H_j\mathbf P^-\mathbf H_j^T+\mathbf R_j,
$$

$$
\mathrm{NIS}_j=\mathbf r_j^T\mathbf S_j^{-1}\mathbf r_j,
$$

$$
\gamma_{\mathrm{NIS},j}
=\mathbb I[
\mathrm{NIS}_j\le\chi^2_{d_j,1-\alpha_j^{\mathrm{FA}}}
].
$$

Inversion is performed at most in the dimension of measurement.

## 17.2. Local Location Information

Single anchor conditional information $\boldsymbol\Lambda_{p,j}$ is calculated from 19 section:

$$
\gamma_{\mathrm{info},j}
=\mathbb I[\operatorname{rank}_{\epsilon_r}(\boldsymbol\Lambda_{p,j})\ge r_{j,\min}]
\mathbb I[\lambda_{\max}(\boldsymbol\Lambda_{p,j})\ge\iota_{j,\min}].
$$

## 17.3. Anchor current–ground

$$
\gamma_{W,k}
=\gamma_{\mathrm{NIS},W,k}
\gamma_{\mathrm{info},W,k}
\mathbb I[V_{a,k}>V_{a,\min}]
\mathbb I[c_{W,k}>c_{W,0}]
\mathbb I[\sigma_{\mathrm{map},W}<\sigma_{W,\max}].
$$

$$
\gamma_{\nabla W,k}
=\gamma_{W,k}
\mathbb I[t_k-t_{k-j}\ge T_{a,\min}]
\mathbb I[\|\Delta\mathbf p_h\|\ge d_W]
\mathbb I[\operatorname{rank}(\mathbf J_M)\ge r_{\nabla W,\min}].
$$

## 17.4. Magnetism, Push and Revisit

$$
\gamma_{M,p,k}
=\chi_B\gamma_{\mathrm{NIS},M,k}
\gamma_{\mathrm{info},M,k}
\mathbb I[\sigma_{B,\mathrm{map}}<\sigma_{B,\max}]
\mathbb I[c_{\mathrm{EMI}}<c_{\max}],
$$

$$
\gamma_{P,h,k}
=\gamma_{\mathrm{NIS},P,k}
\gamma_{\mathrm{info},P,k}
\mathbb I[\lambda_{\max}(\Sigma_{P,\mathrm{map}})<\sigma_{P,\max}^2],
$$

$$
\gamma_{LC}
=\mathbb I[D_1<D_{\mathrm{abs}}]
\mathbb I[D_1/D_2<\tau_{12}]
\mathbb I[\mathrm{NIS}_{LC}<\chi^2]
\mathbb I[\text{Bilateral matching}].
$$

## 17.5. Liberalization of the peripheral bank

$$
\gamma_{\vartheta,k}=1
$$

Only if:

$$
\lambda_{\max}(\mathbf P_{p,h})<\sigma_{p,\mathrm{adapt}}^2,
\quad O_p>O_{\mathrm{adapt}},
\quad
\lambda_{\min}(\boldsymbol\Phi_k^T\boldsymbol\Phi_k)>
\iota_{\vartheta,\min}.
$$

Otherwise the bank is fixed.

## 17.6. Final Weight

$$
\alpha_j
=\gamma_j\alpha_{\mathrm{coh},j}
\Pi_{[0,1]}
\left[
\frac{1}{1+
\operatorname{tr}(\mathbf R_{\mathrm{model},j})/
\operatorname{tr}(\mathbf R_{\mathrm{sensor},j})}
\right].
$$

For factors lacking coherence index, $\alpha_{\mathrm{coh},j}=1$.

# 18. Separation of position style and environmental parameters

For local measurement:

$$
\mathbf r\simeq
\mathbf H_p\delta\mathbf p_h+
\mathbf H_\eta\delta\boldsymbol\eta+
\mathbf H_\vartheta\delta\boldsymbol\vartheta+
\mathbf n.
$$

$\boldsymbol\eta$ is the intra-core nuisance modes and $\boldsymbol\vartheta$ peripheral bank.

## 18.1. Update state with parameter uncertainty

In core correction, the uncertainty of the bank is transferred to the noise:

$$
\boxed{
\mathbf R_{x}^{\mathrm{eff}}
=\mathbf R+
\mathbf H_\vartheta\mathbf P_\vartheta
\mathbf H_\vartheta^T
}
$$

Therefore, the uncertain parameter cannot make an anchor too strong.

## 18.2. Update parameter by removing position

For RLS Parameter, the local projection of 13 segment is used:

$$
\boldsymbol\Pi_p^\perp
=\mathbf I-
\bar{\mathbf H}_p
(\bar{\mathbf H}_p^T\bar{\mathbf H}_p+
\epsilon_p\mathbf I_2)^{-1}
\bar{\mathbf H}_p^T.
$$

This relationship has only one $2\times2$ inversion and retains the same property of preventing the absorption of the positional component.

## 18.3. Independent Adverbs

$$
\|\mathbf c_T-\mathbf c_{T,0}\|_{\Sigma_c^{-1}}^2\le C_{T,\max}^2,
$$

$$
\|\boldsymbol\theta_R\|_\infty\le\theta_{R,\max},
$$

$$
\ell_{H,\min}\le\ell_H\le\ell_{H,\max}.
$$

# 19. Lightweight conditional observability criterion

## 19.1. remove local nuisance states

The kernel error vector is divided into horizontal position and other components. Previous covariance blocks:

$$
\mathbf P=
\begin{bmatrix}
\mathbf P_{pp}&\mathbf P_{p\eta}\\
\mathbf P_{\eta p}&\mathbf P_{\eta\eta}
\end{bmatrix}.
$$

Nuisance conditioning relative to position:

$$
\mathbf A_{\eta p}
=\mathbf P_{\eta p}
(\mathbf P_{pp}+\epsilon_p\mathbf I_2)^{-1},
$$

$$
\mathbf P_{\eta\mid p}
=\mathbf P_{\eta\eta}
-\mathbf A_{\eta p}\mathbf P_{p\eta}.
$$

Jacobin and conditional covariance:

$$
\mathbf H_{p,c}
=\mathbf H_p+\mathbf H_\eta\mathbf A_{\eta p},
$$

$$
\mathbf R_c
=\mathbf R+
\mathbf H_\eta\mathbf P_{\eta\mid p}\mathbf H_\eta^T
+\mathbf H_\vartheta\mathbf P_\vartheta\mathbf H_\vartheta^T.
$$

Single Anchor Information:

$$
\boxed{
\boldsymbol\Lambda_{p,j}
=\mathbf H_{p,c}^T\mathbf R_c^{-1}\mathbf H_{p,c}
\in\mathbb R^{2\times2}
}
$$

This relationship is equivalent to local Gaussian nullification of nuisance states and requires only $2\times2$ inversion and maximum $3\times3$.

## 19.2. Limited accumulation of information

$$
\boxed{
\boldsymbol\Lambda_{p,k}
=\lambda_O\boldsymbol\Lambda_{p,k-1}
+\sum_{j\in\mathcal A_k}
\alpha_{j,k}\boldsymbol\Lambda_{p,j,k}
}
$$

where $0<\lambda_O\le1$ is the forgetting factor and $\mathcal A_k$ is the set of valid anchors of the current event.

Normalization:

$$
\tilde{\boldsymbol\Lambda}_{p,k}
=\mathbf S_p^T\boldsymbol\Lambda_{p,k}\mathbf S_p,
\qquad
\mathbf S_p=\operatorname{diag}(L_N,L_E).
$$

## 19.3. Indicators

$$
O_p=\lambda_{\min}(\tilde{\boldsymbol\Lambda}_p),
$$

$$
\kappa_p=
\frac{\lambda_{\max}(\tilde{\boldsymbol\Lambda}_p)}
{\max(\lambda_{\min}(\tilde{\boldsymbol\Lambda}_p),\epsilon_I)},
$$

$$
r_p=\operatorname{rank}_{\epsilon_r}
(\tilde{\boldsymbol\Lambda}_p).
$$

Eigenvalues of $2\times2$ symmetric matrix without general decomposition:

$$
\lambda_{1,2}
=\frac{\operatorname{tr}\Lambda
\pm\sqrt{(\Lambda_{11}-\Lambda_{22})^2+4\Lambda_{12}^2}}{2}.
$$

## 19.4. Location status

- $r_p=2$, $O_p\ge O_{2D}$ and $\kappa_p\le\kappa_{\max}$: valid two-dimensional correction;
- $r_p=1$: Only non-zero eigenvector extension can be corrected;
- $r_p=0$ or $O_p<O_{\min}$: No artificial reduction of horizontal covariance is allowed.

Relation of Objective Accuracy:

$$
O_{2D}\ge\frac{L_p^2}{\sigma_{p,\mathrm{target}}^2}.
$$

# 20. Equivalent and solvable target function MESA-NAV v3

## 20.1. Local target of each occurrence

In the $k$ event, the previous state of $\hat{\mathbf x}_k^-,\mathbf P_k^-$ and the accepted measurements of $\mathcal A_k$ are available. Local purpose:

$$
\boxed{
\begin{aligned}
J_k(\delta\mathbf x_c)=
&\;\|\delta\mathbf x_c\|_{(\mathbf P_k^-)^{-1}}^2\\
&+\sum_{j\in\mathcal A_k}
\alpha_{j,k}
\rho_j\left(
\|\mathbf r_{j,k}-\mathbf H_{j,k}\delta\mathbf x_c\|_{(\mathbf R_{j,k}^{\mathrm{eff}})^{-1}}^2
\right)\\
&+\lambda_T\rho_H(r_{T,k}^2)
+\alpha_\beta\|r_{\beta,k}\|_{R_\beta^{-1}}^2
+\alpha_\chi\|r_{\chi,k}\|_{R_\chi^{-1}}^2.
\end{aligned}
}
$$

v3 solves this goal with a robust sequential update, not with batch minimization.

## 20.2. Peripheral Bank Target

When $\gamma_{\vartheta,k}=1$:

$$
\boxed{
J_{\vartheta,k}
=\|\mathbf y_{\vartheta,k}-
\boldsymbol\Phi_k\delta\boldsymbol\vartheta\|_{\mathbf R_\vartheta^{-1}}^2
+\lambda_\vartheta
\|\delta\boldsymbol\vartheta\|_{\mathbf P_\vartheta^{-1}}^2
}
$$

which is solved with the RLS of the 13 segment.

## 20.3 is a key component.

$$
\mathbf q\in S^3,
\quad s_q=e^{\ell_{s_q}}>0,
\quad\mathcal H_P=e^{\ell_H}>0,
$$

$$
V_{a,\min}\le V_a\le V_{a,\max},
$$

$$
h-H_T(p_N,p_E)\ge h_{\mathrm{clr},\min},
$$

$$
\boldsymbol\vartheta\in\mathcal C_\vartheta.
$$

Positive adverbs with logarithmic parameterization and other adverbs are applied with projection or measurement rejection.

## 20.4. Statistical Equivalence

For the Gaussian linear model and $\rho(s)=s$, the sequential solver ESKF and the objective minimizer are the same weighted sum of squares. Robust weight only inflates $\mathbf R_j$; so the model remains closed and has a definite computational response.

# 21. Style numerical solution method

## 21.1. Linearization of measurement

$$
\mathbf r_k
=\mathbf z_k-h(\hat{\mathbf x}_k^-,\hat{\boldsymbol\vartheta}_k),
$$

$$
\mathbf H_k
=\left.\frac{\partial h}{\partial\delta\mathbf x_c}\right|_{\hat{\mathbf x}_k^-}.
$$

Uncertainty of the Bank:

$$
\mathbf R_k^{\mathrm{eff}}
=\mathbf R_k+
\mathbf H_{\vartheta,k}\mathbf P_{\vartheta,k}
\mathbf H_{\vartheta,k}^T.
$$

## 21.2. gate and resistant weight

First of all:

$$
\mathbf S_k^0
=\mathbf H_k\mathbf P_k^-\mathbf H_k^T+
\mathbf R_k^{\mathrm{eff}}.
$$

If the NIS is rejected, the agent is removed. Otherwise $\omega_k$ from the 7.4 section and:

$$
\mathbf R_k^\star
=\frac{\mathbf R_k^{\mathrm{eff}}}
{\max(\omega_k,\omega_{\min})}.
$$

## 21.3. ESKF Update

$$
\mathbf S_k
=\mathbf H_k\mathbf P_k^-\mathbf H_k^T+
\mathbf R_k^\star,
$$

$$
\mathbf K_k
=\mathbf P_k^-\mathbf H_k^T\mathbf S_k^{-1},
$$

$$
\delta\hat{\mathbf x}_k=\mathbf K_k\mathbf r_k.
$$

Injection:

$$
\hat{\mathbf x}_k^+
=\hat{\mathbf x}_k^-\boxplus
\operatorname{clip}(\delta\hat{\mathbf x}_k,\Delta\mathbf x_{\max}).
$$

The form of Joseph:

$$
\boxed{
\mathbf P_k^+
=(\mathbf I-\mathbf K_k\mathbf H_k)
\mathbf P_k^-
(\mathbf I-\mathbf K_k\mathbf H_k)^T
+\mathbf K_k\mathbf R_k^\star\mathbf K_k^T
}
$$

After the attitude injection, covariance with Jacobian reset becomes ESKF standard.

## 21.4. Limited redeployment of location anchor

For nonlinear mapping, a maximum of $N_{p,\max}=2$ steps are allowed only on the horizontal position:

$$
\delta\mathbf p_h
=(\mathbf H_p^T\mathbf R_c^{-1}\mathbf H_p+
\lambda_p\mathbf I_2)^{-1}
\mathbf H_p^T\mathbf R_c^{-1}\mathbf r.
$$

$$
\delta\mathbf p_h
\leftarrow
\operatorname{clip}_{\Delta p_{\max}}(\delta\mathbf p_h).
$$

The factor is then linearized once in the new temporary position. $\delta\mathbf p_h$ is only offset linearization at this point and is not injected as an independent correction; after the last linearization, the same agent will generate exactly one ESKF update and one covariance update. No replication is performed on the entire state.

## 21.5. Arrangement of Contemporaneous Factors

To reduce the ordinal sensitivity, the factors of a timestamp are processed in the order of increasing $\operatorname{tr}(\mathbf R_j^{\mathrm{eff}})$. If needed, the same set is processed once again by reverse order; this option is a maximum of two passes and no batch solving.

## 21.6. Numerical stability

- Varunization uses the Cholesky Innovation Matrix;
- If Cholesky fails, $\epsilon_R\mathbf I$ is added;
- covariance becomes symmetrical after each update:

$$
\mathbf P\leftarrow\tfrac12(\mathbf P+\mathbf P^T);
$$

- Small negative eigenvalues are corrected with $P_{\min}$ floor.

# 22. Light event-oriented multilayer algorithm

## 22.1. Limiting parameters

- $T_{\mathrm{late,max}}$: Maximum acceptable latency;
- $N_{C,\max}$: Maximum number of re-visited candidates;
- $N_{K,\max}$: Capacity of the keyframe culture;
- $M_{H,\max}$: The maximum of the offsets;
- $m_{R,\max}$: Maximum local bases;
- $N_{p,\max}\le2$: Spatial redrawing;
- $\lambda_O$: Horizontal information forgetting factor.

## 22.2. Arrangement of computation

1. the timing of the event;
2. state propagation and covariance with IMU up to timestamp;
3. Residue and Jacobin Sensor Formation;
4. the NIS test;
5. $\mathbf R^{\mathrm{eff}}$ formation and resistant weight;
6. Update to ESKF;
7. Anchor availability: validity test and calculation of $\boldsymbol\Lambda_{p,j}$;
8. Local correction of maximum bi-gaming for valid spatial anchoring;
9. Accumulation of $2\times2$ observability;
10. If authorized, RLS of the peripheral bank;
11. Complete the signature window: limited bucket search and pseudo-update revisit;
12. Update common location offsets;
13. Output mode, covariance, observability and flags.

## 22.3. pseudo code

```text
Input:
  tiled maps M_T, M_W, M_B, M_P, M_O
  timestamped sensors Z_I, Z_Q, Z_A, Z_M, Z_P
  recorded actuator commands U
  x0, P0, environmental bank theta0, Ptheta0

Initialize current ESKF state (x, P)
Initialize bounded environmental bank (theta, Ptheta)
Initialize 2x2 horizontal information Lambda_p = 0
Initialize descriptor ring buffer and bounded keyframe dictionary
Initialize shared-core position-offset hypotheses

for each timestamped event e_k:
    propagate_ESKF_to(e_k.time)

    if e_k is a sensor measurement:
        build_residual_jacobian_and_effective_covariance(e_k)
        if NIS_gate_passes:
            robustly_inflate_covariance()
            sequential_ESKF_update()

    evaluate_available_anchor_validity()

    for each valid spatial anchor j:
        compute_local_conditional_2x2_information(j)
        if anchor_is_nonlinear:
            refine_only_the_position_linearization_at_most_twice(j)
        apply_exactly_one_sequential_ESKF_update(j)
        Lambda_p = lambda_O * Lambda_p + alpha_j * Lambda_p_j

    if environmental_parameter_update_is_allowed:
        project_residual_orthogonal_to_position()
        sparse_bounded_RLS_update()

    update_recursive_flow_coherence_and_lock_in_statistics()

    if descriptor_window_is_complete:
        form_PAA_descriptor()
        retrieve_at_most_NCmax_bucket_candidates()
        if bidirectional_match_and_NIS_pass:
            current_pose_revisit_pseudo_update()
        maintain_bounded_keyframe_dictionary()

    update_shared_core_position_offsets()
    classify_observability_from_2x2_information()
    output_state_covariance_parameters_observability_and_flags()
end for
```

There is no state horizon, LM solver, duplicate IRLS, Schur annotation or a few parallel full estimators.

# 23. Initialization and Calibration

## 23.1. Position and Speed

The origin of the $\mathbf r_0$ mission must be known from the mission definition. `gps_bootstrap` is optional only in SITL/initiation:

- If GPS bootstrap is enabled, it will only initialize $\mathbf r_0$ and $\mathbf v_0$ if trusted;
- Immediately after bootstrap in GNSS-denied test, GPS measurement is removed from filter;
- `POSITION`/`VELOCITY` true simulator is then only allowed for validation log;
- If GPS bootstrap is not available, the mission's known origin and static-start mode are used for initialization and the initial uncertainty of explicit velocity is set.

There is no online update of the position from GPS defined in MESA-NAV Phoenix-FA.

## 23.2. attitude

Roll and pitch are determined from the gravity vector and yaw from the calibrated magnetometer. yaw covariance must include local field uncertainty and hull interference.

## 23.3. bias IMU

In the rest interval $\mathcal S_0$:

$$
\hat{\mathbf b}_{g,0}
=\frac1{N_0}\sum_{i\in\mathcal S_0}\boldsymbol\omega_{m,i},
$$

$$
\hat{\mathbf b}_{f,0}
=\frac1{N_0}\sum_{i\in\mathcal S_0}\mathbf f_{m,i}
-
\hat{\mathbf R}_{n}^{b}\mathbf g^n.
$$

## 23.4. Pressure

$$
\hat{\beta}_0
=\ln P_{m,0}+\frac{h_0-h_{\mathrm{ref}}}{\hat{\mathcal H}_{P,0}}-\hat b_{P,0}.
$$

$$
\dot\beta_0=0
$$

with covariance greater than zero.

## 23.5. pitot and ultrasonic wind

pitot scale is initialized with test bench/flight calibration, and $\ell_{s_q,0}=\ln s_{q,0}$ with `pitot_scale_initial=1` can be initialized prior.

For ultrasonic wind:

1. zero-wind/known-flow test determines $\mathbf b_{u,0}$ and $\mathbf R_u$;
2. The output frame must be NED;
3. The absence of sample in SITL remains explicitly missing;
4. `JSBSim truth` or `MAVLink WIND` are not used to construct ultrasonic artificial measurement.

These semantic rules maintain the independence of the three wind sources.

## 23.6. Wind and Peripheral Bank

$$
\hat{\mathbf w}_{0}=\mathbf w_{\mathrm{prior},0},
$$

$$
\hat{\mathbf w}_{B,0}
=\mathbf w_{\mathrm{prior},0}
-\mathbf W_T(\hat{\mathbf r}_0;\mathbf c_{T,0}),
$$

$$
\hat{\mathbf c}_{T,0}=\mathbf c_{T,\mathrm{map}},
\qquad
\hat{\boldsymbol\theta}_{R,0}=\mathbf0,
$$

$$
\hat\ell_{H,0}=\ln\hat{\mathcal H}_{P,0}.
$$

$\mathbf P_{\vartheta,0}$ is built from offline model credentials. The remaining base culture is empty at the start, and only the bases near the track are activated.

# 24. Official Outlets

Output of MESA-NAV Phoenix-FA:

$$
\boxed{
\mathcal Y_M=
\{\hat{\mathbf r}^n,\hat{\mathbf v}^n,\hat{\mathbf q}_b^n,
\hat{\mathbf w}^n,\hat{\mathbf b}_g,\hat{\mathbf b}_f,
\hat{\mathbf b}_m,\hat{\mathbf b}_u,\hat b_q,\hat s_q,\hat b_P,
\mathbf P,\hat{\boldsymbol\vartheta},\mathbf P_\vartheta,
\boldsymbol\Lambda_p,O_p,\boldsymbol\gamma,\mathcal Q_M\}
}
$$

Each output must be published together with `timestamp`, `frame`, `unit`, `source`, `quality`, `uncertainty` and `validity` in the 2 layer contract.

`wind_source_status` must differentiate at least three independent semantics: `MESA_ESTIMATE`, `ULTRASONIC_OBSERVATION`, and `SIMULATOR/ARDUPILOT_VALIDATION_ONLY`.

No truth signal simulator in the main output estimator is labeled as measurement-fused state.

# 25. Category and Computational Load Limit Phoenix-FA

## 25.1. The components online

- IMU propagation: $100\,\mathrm{Hz}$ according to `imu_dt_s=0.01` in profile;
- sensor updates: event-driven at the producer's native rate;
- PT_LIB/control boundary: latest-value-hold in $10\,\mathrm{Hz}$ without down-clock producer;
- ESKF update: scalar or max $3\times3$;
- Observability certificate: $2\times2$ matrix;
- RLS: Fixed and Limited Bank.

## 25.2. Memory

Memory does not grow with mission time; only current state, constant later covariance, finite parameter bank, short ring buffer and bounded dictionary keyframe are kept.

## 25.3. Remove unnecessary load

Sensor-bandwidth, rotor state, and mode state are not added to covariance; mode gate is algebraic, and the actuators are only regressors. This choice is compatible with the purpose of low EKF computation for UAS and real-time tail-sitter implementation [M1], [M4].

## 25.4. Executive bound

If the budget tick is filled, optional updates such as the revision candidate will not be evaluated first; IMU propagation, covariance consistency, barometer, and any safety-priority measurement should not be silently dropped.

# 26. Management of failure conditions

| The situation | Official Phoenix-FA Conduct |
|---|---|
| hover with $V_a<V_{stall}$ | The stall/sideslip/coordinated-turn factors are disabled and the estimator does not consider it to be failure. |
| transition | Fixed-wing factors are activated with gradual $\lambda_W$ and no division by near-zero speed is allowed. |
| Ultrasonic Wind Absent | Update direct wind remove and $P_w$ only grows with propagation/other anchors. |
| ultrasonic wind stale | $R_u^{eff}$ is rejected with age increasing and after $T_{u,max}$ factor. |
| JSBSim truth available but sensor absent | Truth is logged for evaluation only and measurement is not made. |
| MAVLink WIND Available | Reported as independent estimate ArduPilot and truth/observation is not MESA. |
| invalid pitot in hover | pitot update gate and core IMU/barometer continues. |
| Magnetometer under motor interference | Only the calibrated compensation of the four actual actuators is used, otherwise $R_m$ is increased. |
| The Earth is almost flat. | The spatial contribution of the terrain-flow becomes zero/low and the artificial horizontal covariance is not reduced. |
| Wind smooth or weak | The location information of the wind anchor is maintained low and uncertainty appropriate. |
| Weak horizontal pressure | Pressure only limits altitude/atmospheric states. |
| All invalid location anchors | Relative dead-reckoning continues and explicit rank/quality drops. |

# 27. Formal propositions and claims bound

## Proposition 1: Necessary condition of horizontal correction

If:

$$
\operatorname{rank}(\boldsymbol\Lambda_p)=2
$$

and the conditional information matrix is well-positioned, both horizontal components can be corrected locally.

## Proposition 2: One Direction Correction

If:

$$
\operatorname{rank}(\boldsymbol\Lambda_p)=1,
$$

Only the position error image on the non-zero eigenvector can be corrected.

## 3: Absolute impossibility

If:

$$
\operatorname{rank}(\boldsymbol\Lambda_p)=0,
$$

No solving algorithm can recover from existing data the absolute horizontal position.

## Proposition 4: Prevent parametric absorption

If updating environmental parameters only from:

$$
\boldsymbol\Pi_p^{\perp}\bar{\mathbf r}
$$

If done, the remaining linear segment located in the position subspace does not directly enter $\mathbf c_T$ or $\boldsymbol\theta_R$ correction.

## Proposition 5: Authorized Claim

Authorized scientific claim for v3:

> Horizontal drift under statistical validity of anchors and adequate rating of conditional information, is limited and locally corrected.

Unauthorised Claim:

> Ensures absolute near-zero position on any ground type and atmospheric condition.

---

# 28. Setting parameters and how to determine them

| Parameter | Method of Determination |
|---|---|
| $\sigma_g,\sigma_f,\tau_{b_g},\tau_{b_f}$ | Allan variation is set to the actual Phoenix IMU. |
| $\mathbf R_u,\mathbf b_{u,0}$ | The zero/known-wind test determines the ultrasonic sensor. |
| $T_{u,max}$ | The actual transport rate/latency of `ULTRASONIC_WIND` and the mission budget are determined. |
| $\sigma_q,s_q,b_q$ | Calibration of pitot/airspeed determines. |
| $\mathbf S_m,\mathbf K_A$ | The ground magnetic test determines by sweep the left/right motor and left/right elevon. |
| $\Sigma_H$ | DEM specifications and resampling determine. |
| $\mathbf R_{W,0},q_g,\tau_B$ | Independent wind data determines valid and gusts. |
| $\Sigma_B$ | Determines the magnetic model/map error. |
| $\Sigma_{P,map},P_H,Q_H$ | Determines atmospheric antecedent and vertical excitation. |
| $\nu$ | The student-t value of YAML is 4 prior of the official starter. |
| gate NIS | The value of `navigation.nis_gate=6` is the priority profile and is verified by consistency test. |
| $\lambda_{RLS}$ | The initial forging factor of YAML is 0.99. |
| $\lambda_{min},V_{g,min},V_\epsilon$ | Thresholds are purely numerical to prevent singularity and should be determined from sensor noise floor, not from aerodynamic guesses. |
| $B_\zeta,N_{C,max},N_{K,max}$ | Memory and ROC budgets set re-visits. |
| $\Delta p_{max},N_{p,max}$ | The local linearization convergence test determines. |

No sensor/actuator parameters outside of `phoenix_drone_v3.yaml` have been added to this table.

# 29. Required Validation Protocol Phoenix VTOL

Validation should cover at least six actual VTOL phases separately and then continuous:

1. `vertical_takeoff`;
2. `hover`;
3. `transition_forward`;
4. `cruise`;
5. `transition_back`;
6. `vertical_landing`.

In all GNSS-denied tests, GPS is disabled after bootstrap and `POSITION/VELOCITY/ATTITUDE` simulator are just ground truth evaluations.

Three wind currents must be separated in log:

- simulator truth;
- ArduPilot `WIND` estimate;
- physical/emulated-realistic `ULTRASONIC_WIND` observation.

Compulsory statistical tests include Monte Carlo, NEES, NIS each sensor/factor, rank/condition horizontal information, ablation each anchor, stale/missing ultrasonic, pitot dropout, magnetometer interference, weak DEM, weak wind/wind and timing jitter.

Criteria:

$$
RMSE_p,\ CEP_{50},\ CEP_{95},\max_t\|e_p\|,\mathrm{drift\ rate},\mathrm{coverage}_{95\%},\mathrm{CPU}_{p95},\mathrm{RAM}_{max}.
$$

A single test on cruise is not enough to claim VTOL-complete.

# 30. Package and lightweight architecture summing up

Official Phoenix-FA chain:

$$
\boxed{
\begin{aligned}
&\text{IMU + Pitot/Airspeed + Magnetometer + Barometer}\
&\quad +\ \text{ULTRASONIC_WIND only when real sample exists}\\
&\Downarrow\\
&\text{Current-state propagation + fixed-size covariance}\\
&\Downarrow\\
&\text{Sequential robust ESKF updates}\\
&\Downarrow\\
&\text{Mode-aware VTOL constraints }\lambda_W(V_a)\\
&\Downarrow\\
&\text{Validated terrain-flow, magnetic, pressure, revisit anchors}\\
&\Downarrow\\
&\text{2D conditional observability certificate}\\
&\Downarrow\\
&\hat{\mathbf r},\hat{\mathbf v},\hat{\mathbf q},\hat{\mathbf w},\mathbf P,\mathcal Q_M
\end{aligned}
}
$$

The fundamental change from fixed-wing v3 is that the core estimator is maintained, but the constraints and sensor semantics are adapted to the Phoenix tailsitter. No online GPS simulator, truth pseudo-sensor, independent rudder, or hypothetical 3D airflow sensor remains.

For edge, 29 error-state dimension is fixed, updates are at most three-dimensional, and mode logic is algebraic; thus, the cost does not grow with the mission length.



# 30-A. MESA-NAV compatibility agreement with Layer 2 Dynamic N-Twin network

This section connects the estimator formalism of the 0 to 30 segments to the official Layer 2 contract and does not create any new sensor, actor, or pseudo-measurement. MESA-NAV in Layer 2 remains an independent Twin; fusion between Twins, STD, topology, coupling, Center of Consistency and the final network weight belong to Layer 3.

## 30-A.1. Twin identity and scientific contract

Official identity of MESA-NAV in Layer 2:

$$
\boxed{DT_M=\left\langle M_M,\mathcal E_M^U,\mathcal E_M^Q,\mathcal E_M^V,\mathcal E_M^R,TEP_M,\mathcal I_M,\mathcal O_M\right\rangle.}
$$

Scientific Contract:

$$
\boxed{\mathcal C_M=\left\{X_M,U_M^{in},\Theta_M,\mathcal D_M,\mathcal G_M,\epsilon_M\right\}.}
$$

To align with the specialization of the Layer 2 document, the projecting state is defined as:

$$
\boxed{
X_M^{L2}=[p_N,p_E,h,V_g,\chi,b_{IMU},d_{drift},\hat{\mathbf w}^n,O_p,m_F]^T .}
$$

This projection is extracted from the kernel state and does not replace the 29D error-state or internal covariance of $\mathbf P$.

The runtime entry will only be composed of licensed Phoenix sensor/actuators and valid offline maps:

$$
\boxed{
U_M^{in}=\{IMU,airspeed,magnetometer,barometer,ULTRASONIC\_WIND^*,u_L,u_R,\delta_L,\delta_R,DEM,\mathcal M_{env},t,stage\_id\},}
$$

`ULTRASONIC_WIND` only enters the update if there is a real/valid sample, and the absence of it does not create a fake measurement.

Parameters:

$$
\boxed{\Theta_M=\{Q_c,R_s,\Theta_{map},\Theta_{gate},\Theta_{RLS},\Theta_{PHX}\}.}
$$

$\mathcal D_M$ envelope valid sensor/timing/mode/environment, $\mathcal G_M$ set constraints and gates are 7 to 19, and $\epsilon_M$ tolerances versioned NIS, timing, map residual, observability and numerical health.

## 30-A.2. Uncertainty Official Layer 2

The published critical vector is selected for the next constant uncertainty:

$$
\boxed{y_M^{crit}=[p_N,p_E,h,V_g,\chi,w_N,w_E,w_D]^T.}
$$

The online covariance of ESKF with the constant selector extracted and the prior model-form of TEP is added conservatively:

$$
\boxed{
\Sigma_{M,k}^{pub}=S_M\mathbf P_kS_M^T+\Sigma_{M,k}^{TEP},
\qquad
U_{M,k}=\operatorname{diag}(\Sigma_{M,k}^{pub}).}
$$

If the cross-correlation between offline prior and online covariance is not known, the above sum is a conservative policy and must be registered in `uncertainty_source`; full covariance is published only in the optional interface and the edge path uses its diameter.

## 30-A.3. Quality, Validity and Reliability

The current sample quality is generated from prior TEP and constant number checks:

$$
\boxed{
Q_{M,k}=\operatorname{clip}_{[0,1]}
\left(Q^0_{M,k}\,q_{fresh}\,q_{complete}\,q_{innov}\,q_{numeric}\,q_{anchor}\right).}
$$

Validity is independent of quality and states the use of the estimator in the current envelope:

$$
\boxed{
V_{M,k}=V^0_{M,k}\,
\mathbf1[\chi_{M,k}\in\mathcal D_M^{valid}]\,
\mathbf1[\mathbf P_k\succeq0]\,
\mathbf1[\text{sensor semantics valid}].}
$$

Reducing the observability or loss of an anchor does not necessarily make $V_M=0$; this occurrence first increases uncertainty and reduces quality, unless the estimator exits the defined envelope.

Reliability is not learned in fast tick:

$$
\boxed{
R_{M,k}=\begin{cases}
R_{M,k}^{post},&\text{If posterior Do you know versioned from Layer 7 It is in existence},\\
R^0_{M,k},&\text{If not}.
\end{cases}}
$$

The evidence type must be explicitly `simulation_prior`, `hybrid` or `operational`.

## 30-A.4. TEP for MESA-NAV and operating cells

The TEP is made up of formalism, sensor uncertainty, parameter perturbation, map/model sensitivity, Monte-Carlo, and six-step validation of the VTOL on the offline route:

$$
\boxed{
TEP_{M,e}=\{id_M,E_e,\mu_{M,e},\Sigma_{M,e},Q_{M,e},V_{M,e},R_{M,e},N_{M,e},S_{M,e}\}.}
$$

The lookup vector is composed of existing/derived quantities only:

$$
\boxed{
z_{M,k}=[m_F,V_a,h_{AGL},\|\hat{\mathbf w}^n\|,O_p,a_{baro},a_{mag},a_{pitot},a_{uw},stage\_code]^T .}
$$

lookup:

$$
\boxed{e^*_{M,k}=\arg\min_{e\in TEP_M}d_M(z_{M,k},\mu_{M,e})}
$$

And:

$$
\boxed{(U^0_{M,k},Q^0_{M,k},V^0_{M,k},R^0_{M,k})=Lookup(TEP_M,e^*_{M,k}).}
$$

Each TEP must hold at least `coverage`, `cell_count`, `min_evidence_per_cell`, `generation_method`, `parameter_ranges`, `simulation_version`, `formalism_version` and `created_at`, and always observe the concept relationship $TEP_M^{sim}\neq TEP_M^{field}$.

For edge, attributes are stored at the time of making normal TEP and scales; therefore $d_M$ has only difference, multiplication and addition of the dimension constant, and the matrix inversion online is not performed.

novelty:

$$
\boxed{N_{M,k}=\min\!\left(1,\frac{d_M(z_{M,k},\mu_{M,e^*})}{d_{M,max}}\right).}
$$

If $N_{M,k}>\theta_{N,M}$, the estimator can continue dead-reckoning, but uncertainty is increased and quality/reliability/validity are degraded according to conservative policy; TEP is not rewritten in fast tick.

## 30-A.5. context and provenance

Local context:

$$
\boxed{
\chi_{M,k}=\{context\_id,stage\_id,m_F,region\_id,map\_version,mag\_map\_version,airframe\_config\_version,sensor\_profile\_version\}.}
$$

provenance:

$$
\boxed{
\mathsf{Prov}_{M,k}=\{model\_version,formalism\_version,tep\_version,config\_hash,map\_hash,sensor\_calibration\_version,evidence\_type\}.}
$$

## 30-A.6. official packet Layer 2 →3.3

In the tick number $k$:

$$
\boxed{
P_{M,k}=\{X_{M,k}^{L2},U_{M,k},Q_{M,k},V_{M,k},R_{M,k},t_{M,k},\chi_{M,k},\mathsf{Prov}_{M,k}\}.}
$$

The official order of runtime is the following combination operator:

$$
\boxed{
P_{M,k}=\mathcal O_M\circ\mathcal E_M\circ Lookup_{TEP_M}\circ M_M
\left(U_{M,k}^{in},\Theta_M,\chi_{M,k}\right).}
$$

In this respect, $\mathcal E_M$ is the set of $U,Q,V,R$ and novelty evaluators, and no fusion between Twins takes place inside MESA-NAV.

Executive schema for critical outputs:

```text
TwinOutput/MESA_NAV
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

This packet only emits specialized evidence and state; MESA-NAV in Layer 2 does not calculate its final weight or other Twins.

## 30-A.7. CRP, SARG and Magnetic Anomaly

`CRP` is context reference only, and `SARG` is just stage-aware reference for validation/reliability prior; neither creates new observation navigation. Magnetic anomaly remains the internal evidence of MESA-NAV and can only be considered separate Twin if it has independent state/model/lifecycle/TEP/UQVR.

## 30-A.8. Slow feedback Layer 7

Knowledge update is done only in slow and versioned path:

$$
\boxed{TEP_M^{post}(q+1)=Update(TEP_M^{prior},\mathcal E_{M,q}^{field})}
$$

And without field evidence:

$$
\boxed{TEP_M^{post}=TEP_M^{prior}.}
$$

The update must have provenance, rollback and version activation policy; Layer 3.3 does not have the right to overwrite TEP at any fast tick.

## 30-A.9. edge execution profile

MESA fast path includes ESKF constant-dimensional propagation, 3D max updates, lookup a TEP cell, compute constant number checks, and packet formation. DOE, Monte-Carlo, NEES ensmble, sensitivity sweep, TEP cell construction, Bayesian reliability training, CRP/SARG generation, and knowledge update are all offline/slow.

The added complexity of the Layer 2 convention is $O(K_{pub}+K_{check})$ independent of mission length; lookup is performed with a fixed cell table or pre-built index, and unlimited history is not stored.

## 30-A.10. Layer 2 adoption criterion for MESA-NAV

MESA-NAV is `Layer2-ready=true` when the original unit/frame/timestamp states are on; uncertainty and source are published; quality score/flag and reason for degradation are available; validity envelope versioned; reliability evidence label/count; TEP coverage/version and novelty policy are specified; proof includes model/TEP/map/config/calibration version; and estimator remains independent of Layer 3 validating.

## 30-A.11. Culture of Added Variables for Layer 2 convention

| Symbol/field | Unit Unit | Explicit definition of a sentence. |
|---|---|---|
| $DT_M$ | — | $DT_M$ is the independent twin identity of MESA-NAV in Layer 2. |
| $M_M$ | — | $M_M$ is the computational model of the MESA-NAV estimator. |
| $\mathcal E_M^U$ | — | $\mathcal E_M^U$ is the uncertainty published MESA-NAV evaluator. |
| $\mathcal E_M^Q$ | — | $\mathcal E_M^Q$ is the current estimator. |
| $\mathcal E_M^V$ | — | $\mathcal E_M^V$ is the validity rater of using state in the current context. |
| $\mathcal E_M^R$ | — | The $\mathcal E_M^R$ is the reliability evaluator based on versioned evidence. |
| $\mathcal I_M$ | — | $\mathcal I_M$ The entry contract is limited to licensed Phoenix sensor/actuators. |
| $\mathcal O_M$ | — | $\mathcal O_M$ is the MESA-NAV output package contract for Layer 3.3. |
| $\mathcal C_M$ | — | $\mathcal C_M$ is a scientific convention that includes state, input, parameter, domain, constraint, and tolerance. |
| $X_M^{L2}$ | mixed | $X_M^{L2}$ projection is the state dimension constant MESA-NAV for Layer 2 propagation. |
| $b_{IMU}$ | mixed | $b_{IMU}$ is the compact representation of the IMU bias required in the 2 projection layer. |
| $d_{drift}$ | m | $d_{drift}$ is the compact index/estimation of the spatial drift estimator in the 2 projection layer. |
| $U_M^{in}$ | mixed | $U_M^{in}$ is the set of MESA-NAV runtime inputs and is different from $U_M$'s uncertainty. |
| $\Theta_M$ | mixed | $\Theta_M$ is a set of versioned estimation, map, gate and calibration parameters. |
| $Q_c$ | mixed | $Q_c$ is the process-noise parameters of the estimator core in the scientific convention. |
| $R_s$ | mixed | $R_s$ is the set of covariances of measurement sensors allowed. |
| $\Theta_{map}$ | mixed | $\Theta_{map}$ are parameters and versions of offline maps used by MESA. |
| $\Theta_{gate}$ | mixed | $\Theta_{gate}$ The thresholds and gate parameters are statistical/physical estimator. |
| $\Theta_{RLS}$ | mixed | $\Theta_{RLS}$ are the RLS bound parameters for calibration/parameter update. |
| $\Theta_{PHX}$ | mixed | $\Theta_{PHX}$ are Phoenix parameters necessary for compensation and mode semantics. |
| $\mathcal D_M$ | — | $\mathcal D_M$ is the valid sensor, timing, map, environment and flight mode. |
| $\mathcal G_M$ | — | $\mathcal G_M$ is the set of constraints, gates, and consistency checks MESA-NAV. |
| $\epsilon_M$ | mixed | $\epsilon_M$ is a versioned tolerance for innovation, timing, map residential and numerical health. |
| $y_M^{crit}$ | mixed | $y_M^{crit}$ is the constant vector of critical outputs for light uncertainty propagation. |
| $w_N,w_E,w_D$ | m/s | $w_N,w_E,w_D$ are MESA estimated wind components in the NED. |
| $S_M$ | — | $S_M$ is the fixed selector matrix for extracting the covariance of critical outputs from error-state. |
| $\Sigma_{M,k}^{pub}$ | mixed | $\Sigma_{M,k}^{pub}$ covariance is the official release of critical outputs in tick $k$. |
| $\Sigma_{M,k}^{TEP}$ | mixed | $\Sigma_{M,k}^{TEP}$ prior model-form uncertainty is the selected TEP cell. |
| $U_{M,k}$ | mixed | $U_{M,k}$ Uncertainty is the official Layer 2 for critical MESA-NAV outputs. |
| $Q_{M,k}$ | — | $Q_{M,k}\in[0,1]$ is the current sample quality estimator. |
| $Q^0_{M,k}$ | — | $Q^0_{M,k}$ quality prior is the selected MESA-NAV TEP cell. |
| $q_{fresh}$ | — | The $q_{fresh}$ is the novelty score of the timestamp sensors and actuator feedbacks necessary. |
| $q_{complete}$ | — | $q_{complete}$ is the completeness score of mandatory measurement/outputs. |
| $q_{innov}$ | — | $q_{innov}$ is the statistical consistency score of active innovations. |
| $q_{numeric}$ | — | $q_{numeric}$ is the PSD/conditioning health score and ESKF calculations. |
| $q_{anchor}$ | — | $q_{anchor}$ scores the quality and availability of active peripheral anchors. |
| $V_{M,k}$ | — | $V_{M,k}\in[0,1]$ validation is the use of state MESA in the current context. |
| $V^0_{M,k}$ | — | $V^0_{M,k}$ validation prior operating cell is selected. |
| $R_{M,k}$ | — | $R_{M,k}\in[0,1]$ reliability versioned MESA-NAV is current in context. |
| $R^0_{M,k}$ | — | $R^0_{M,k}$ reliability prior is based on simulation/verification. |
| $R_{M,k}^{post}$ | — | $R_{M,k}^{post}$ posterior reliability is based on valid field evidence. |
| $TEP_M$ | — | The $TEP_M$ is the lightweight, per-twin MESA-NAV epistemic profile. |
| $TEP_{M,e}$ | — | $TEP_{M,e}$ is the record of operating cell number $e$ in TEP MESA-NAV. |
| $E_e$ | — | $E_e$ is the operating cell identifier in TEP. |
| $\mu_{M,e}$ | mixed | $\mu_{M,e}$ is the operating cell feature center of $e$. |
| $\Sigma_{M,e}$ | mixed | $\Sigma_{M,e}$ covariance prior offline operating cell number $e$. |
| $N_{M,e}$ | — | $N_{M,e}$ is the number of evidences used to operate a cell. |
| $S_{M,e}$ | — | $S_{M,e}$ is the source/method of generating evidence operating cell. |
| $z_{M,k}$ | mixed | $z_{M,k}$ operating condition is the current for lookup TEP. |
| $a_{baro}$ | s | $a_{baro}$ is the age of the last valid barometer measurement. |
| $a_{mag}$ | s | $a_{mag}$ is the age of the latest measurement valid magnetometer. |
| $a_{pitot}$ | s | $a_{pitot}$ is the age of the last valid pitot/airspeed measurement. |
| $a_{uw}$ | s | $a_{uw}$ is the age of the last true ultrasonic wind measurement and is missing in the absence of a sample. |
| $stage\_code$ | — | $stage\_code$ is the stage constant numeric code for low cost lookup. |
| $e^*_{M,k}$ | — | $e^*_{M,k}$ is the identifier of the nearest MESA valid operating cell at tick $k$. |
| $d_M$ | — | $d_M$ is the constant dimension normalized interval for the TEP MESA lookup. |
| $d_{M,max}$ | — | $d_{M,max}$ is the maximum lookup distance before the novelty announcement. |
| $N_{M,k}$ | — | $N_{M,k}\in[0,1]$ rated novelty operating condition current. |
| $\theta_{N,M}$ | — | $\theta_{N,M}$ is the novelty threshold for degraded/out-of-support policy. |
| $\chi_{M,k}$ | — | MESA's local $\chi_{M,k}$ context includes stage, mode, region, and map/config versions. |
| $context\_id$ | — | `context_id` is the current context identifier used for the profile and routing layer 2. |
| $stage\_id$ | — | `stage_id` is the mission stage identifier and is not a direct measurement sensor. |
| $region\_id$ | — | `region_id` is the geographic area identifier of active maps. |
| $map\_version$ | — | The `map_version` is a version of the DEM/terrain map used by MESA. |
| $mag\_map\_version$ | — | The `mag_map_version` version of the magnetic map/feature reference is enabled. |
| $airframe\_config\_version$ | — | `airframe_config_version` is the version of `phoenix_drone_v3.yaml` or its versioned successor. |
| $sensor\_profile\_version$ | — | `sensor_profile_version` is the specification version of the noise/calibration sensors. |
| $\mathsf{Prov}_{M,k}$ | — | $\mathsf{Prov}_{M,k}$ provenance is the official packet MESA on tick $k$. |
| $model\_version$ | — | `model_version` is the implementation/FMU version of MESA-NAV. |
| $formalism\_version$ | — | `formalism_version` is the mathematical version of implementation. |
| $tep\_version$ | — | `tep_version` is the active TEP version for lookup. |
| $config\_hash$ | — | `config_hash` Phoenix configuration fingerprint is consumed. |
| $map\_hash$ | — | The `map_hash` fingerprint of the offline map collection is enabled. |
| $sensor\_calibration\_version$ | — | `sensor_calibration_version` is the calibration version of the active estimator sensors. |
| $evidence\_type$ | — | `evidence_type` restricts the type of reliability evidence to simulation_prior, hybrid or operational. |
| $P_{M,k}$ | — | $P_{M,k}$ is the full Layer 2 →3.3 packet for MESA-NAV on tick $k$. |
| $t_{M,k}$ | s | $t_{M,k}$ is the common timestamp of packet MESA-NAV. |
| $\mathcal E_{M,q}^{field}$ | mixed | $\mathcal E_{M,q}^{field}$ field evidence is the actual MESA in the slow period of $q$. |
| $K_{pub}$ | — | $K_{pub}$ is the constant number of critical outputs emitted. |
| $K_{check}$ | — | $K_{check}$ is the fixed number of quality/validity checks at the fast tick. |
| `value/state` | mixed | `value/state` is the specialized value or state released for an output key. |
| `unit` | — | `unit` is the canonical physical unit of output. |
| `frame` | — | `frame` specifies the coordinate/semantic reference framework of the same output. |
| `timestamp` | s | `timestamp` is the common time of production or validation output. |
| `source` | — | `source` specifies the direct source of data or the computing path of output. |
| `uncertainty_type` | — | `uncertainty_type` specifies the type of uncertainty such as variation, diagonal covariance, or full covariance. |
| `uncertainty_source` | — | `uncertainty_source` records uncertainty origin such as TEP, input propagation, or numerical margin. |
| `quality_score` | — | `quality_score` is the $Q_{M,k}$ executable representation in the range from 0 to 1. |
| `quality_flag` | — | `quality_flag` records the status of GOOD/DEGRADED/INTERPOLATED/EXTRAPOLATED/STALE/MISSING/INVALID. |
| `quality_reason` | — | The `quality_reason` captures the short, traceable reason for declining quality. |
| `validity_score` | — | `validity_score` is the $V_{M,k}$ executable representation for current applicability. |
| `validity_reason` | — | `validity_reason` records the valid or invalid cause of output in the current context. |
| `reliability_prior` | — | `reliability_prior` reliability prior is based on TEP/simulation evidence. |
| `reliability_posterior` | — | `reliability_posterior` posterior reliability versioned is based on field evidence. |
| `reliability_evidence_count` | — | `reliability_evidence_count` is the number of evidence used for reliability. |
| `provenance` | — | `provenance` is the traceable record of the source, versions and output generation method. |


# 31. culture of Phoenix-FA variables and sources of formalism

## 31.1. Culture of Variables

Each new or altered variable in Phoenix-FA has an explicit one-nomial definition in the table below; the memorized map/anchor variables also retain their one-nomial definition in the first part of their use.

| Symbol | Unit Unit | Explicit definition of a sentence. |
|---|---|---|
| $k$ | — | $k$ is the discrete event/step estimator index. |
| $t_k$ | s | $t_k$ is the common time of the current occurrence. |
| $\mathbf r^n$ | m | $\mathbf r^n$ is the center of mass position in the NED. |
| $\mathbf v^n$ | m/s | $\mathbf v^n$ is the ground speed of the center of mass in the NED. |
| $\mathbf q_b^n$ | — | The $\mathbf q_b^n$ quaternion is the hull attitude relative to the NED. |
| $\mathbf R_b^n$ | — | $\mathbf R_b^n$ is the hull era matrix to NED. |
| $\boldsymbol\omega_{ib}^b$ | rad/s | $\boldsymbol\omega_{ib}^b$ is the actual angular rate of the body relative to the inertial frame expressed in the body. |
| $\mathbf f_m$ | m/s² | $\mathbf f_m$ is specific-force measured by accelerationrometer. |
| $\boldsymbol\omega_m$ | rad/s | $\boldsymbol\omega_m$ is the angular rate measured by the gyroscope. |
| $\mathbf b_g$ | rad/s | $\mathbf b_g$ is the bias of the gyroscope. |
| $\mathbf b_f$ | m/s² | $\mathbf b_f$ is the bias of the acceleratorrometer. |
| $\mathbf b_m$ | T | The $\mathbf b_m$ is the bias magnetometer. |
| $\mathbf b_u$ | m/s | The $\mathbf b_u$ is the bias ultrasonic wind sensor in the NED. |
| $b_q$ | Pa | $b_q$ bias is dynamic-pressure pitot. |
| $s_q$ | — | $s_q=e^{\ell_{s_q}}$ is the pitot positive scale coefficient. |
| $\ell_{s_q}$ | — | $\ell_{s_q}$ is the logarithm of scale factor pitot. |
| $b_P$ | — | The $b_P$ is additive bias model log-pressure. |
| $\mathbf w^n$ | m/s | $\mathbf w^n$ is the estimated local total wind in the NED. |
| $\beta$ | — | $\beta$ log-reference-pressure is slow variable. |
| $\dot\beta$ | s$^{-1}$ | $\dot\beta$ is the rate of change log-reference-pressure. |
| $\mathbf P$ | mixed | $\mathbf P$ covariance error-state is the kernel. |
| $\boldsymbol\vartheta$ | mixed | $\boldsymbol\vartheta$ is a bank of active and limited environmental parameters. |
| $\mathbf P_\vartheta$ | mixed | $\mathbf P_\vartheta$ covariance is the bank of environmental parameters. |
| $\mathbf w_B$ | m/s | $\mathbf w_B$ is the underlying component of the wind calculated out of state. |
| $\mathbf W_T$ | m/s | The $\mathbf W_T$ is a terrain-coupled wind forecast from the offline model. |
| $\mathbf W_R$ | m/s | $\mathbf W_R$ is the remaining spatial field of the wind tank. |
| $q_c$ | Pa | $q_c$ is the real dynamic pressure corresponding to airspeed. |
| $z_q$ | Pa | $z_q$ measurement is the raw dynamic pressure/pitot equivalent. |
| $z_V$ | m/s | $z_V$ is the airspeed signal received from the pitot backend. |
| $z_q^{eq}$ | Pa | $z_q^{eq}$ pseudo dynamic pressure derived from airspeed signal. |
| $\rho$ | kg/m³ | The $\rho$ is the air density used in the pitot conversion. |
| $\mathbf z_u^n$ | m/s | $\mathbf z_u^n$ is a three-component ultrasonic wind physical measurement in NED. |
| $\mathbf r_u$ | m/s | The $\mathbf r_u$ is the residual measurement ultrasonic wind. |
| $\mathbf R_u$ | (m/s)² | The $\mathbf R_u$ covariance is a calibrated sensor ultrasonic wind. |
| $\mathbf R_u^{eff}$ | (m/s)² | $\mathbf R_u^{eff}$ is ultrasonic covariance after the rise caused by age. |
| $\Delta t_u$ | s | The $\Delta t_u$ is the age of the last sample ultrasonic wind. |
| $T_{u,max}$ | s | $T_{u,max}$ is the maximum acceptable age of ultrasonic measurement. |
| $\gamma_u$ | — | $\gamma_u$ gate is zero/one credit ultrasonic wind update. |
| $u_L,u_R$ | — | $u_L,u_R$ normalized throttle are the left and right motors. |
| $\delta_L,\delta_R$ | rad | $\delta_L,\delta_R$ true reflections are left and right elbows. |
| $u_\Sigma,u_\Delta$ | — | The $u_\Sigma,u_\Delta$ is a two-motor command. |
| $\delta_\Sigma,\delta_\Delta$ | rad | $\delta_\Sigma,\delta_\Delta$ are the plural/interface components of the two elevons. |
| $\boldsymbol\psi_A$ | — | The $\boldsymbol\psi_A$ is the seven-component algebraic regulator interference magnetometer. |
| $\mathbf K_A$ | T | $\mathbf K_A$ is the matrix of the magnetic interference coefficients of the four actual actuators. |
| $\mathbf S_m$ | — | $\mathbf S_m$ is the scale/nonorthogonality matrix magnetometer. |
| $\mathbf B_G$ | T | $\mathbf B_G$ is the reference magnetic field at the linearization position/time. |
| $P_m$ | Pa | $P_m$ is the absolute pressure measured by the barometer. |
| $\ell_P$ | — | $\ell_P=\ln P_m$ log-pressure is measured. |
| $\mathcal H_P$ | m | The $\mathcal H_P$ pressure scale is effective. |
| $V_a$ | m/s | The $V_a$ is a measure of air speed relative to air. |
| $V_g$ | m/s | $V_g$ is the magnitude of the ground speed in the coordinated-turn relationship. |
| $\beta_a$ | rad | The $\beta_a$ is wing-borne sideslip and gets close to hover gate. |
| $\phi$ | rad | $\phi$ is bank angle that only enters in factor coordinated-turn wing-borne. |
| $\chi$ | rad | The $\chi$ is ground-track angle wing-borne. |
| $\xi_V$ | — | $\xi_V$ is the normalized speed between 9.1 and 12 m/s for gate mode. |
| $\lambda_W$ | — | $\lambda_W$ is the valid soft weight of the pseudo-constraints of wing-borne. |
| $\lambda_{min}$ | — | $\lambda_{min}$ is the numerical limit of gate activation to prevent ill-conditioning. |
| $V_\epsilon$ | m/s | $V_\epsilon$ is the numerical floor of airspeed to define air angles. |
| $V_{g,min}$ | m/s | $V_{g,min}$ is the numerical floor of ground speed for coordinated-turn residual. |
| $r_{stall}$ | m/s | The $r_{stall}$ soft residual violates lower-bound speed just in wing-borne. |
| $\boldsymbol\Lambda_p$ | m$^{-2}$-like | $\boldsymbol\Lambda_p$ is the horizontal position 2D conditional information matrix. |
| $O_p$ | — | $O_p$ is the scalar index/current spatial observability category. |
| $\boldsymbol\gamma$ | — | $\boldsymbol\gamma$ is the gate/quality set of active environmental factors. |
| $\mathcal Q_M$ | — | $\mathcal Q_M$ metadata is the output estimator’s quality, source and validity. |

### 31.1.1. Timing, map, ESKF, anchor and RLS variables preserved

| Symbol | Unit Unit | Explicit definition of a sentence. |
|---|---|---|
| $\Delta t_k$ | s | $\Delta t_k$ is the propagation time interval between two consecutive occurrences. |
| $t_s^{raw}$ | s | $t_s^{raw}$ is the raw timestamp manufacturer of the $s$ sensor. |
| $\delta t_s$ | s | The $\delta t_s$ offset is the calibrated time constant of the $s$ sensor relative to the common clock. |
| $T_{late,max}$ | s | $T_{late,max}$ is the maximum acceptable delay for processing a late event. |
| $\mathbf R_s^{eff}$ | mixed | $\mathbf R_s^{eff}$ covariance is effective measurement $s$ after inputting Timing/model uncertainty. |
| $H_T$ | m | $H_T(p_N,p_E)$ is the height of the DEM in the desired horizontal position. |
| $\nabla H_T$ | — | $\nabla H_T$ is the horizontal gradient of the DEM in the same framework. |
| $\nabla^2H_T$ | m$^{-1}$ | $\nabla^2H_T$ is the local DEM for the curve feature. |
| $\Sigma_H$ | m² | The $\Sigma_H$ covariance is uncertain height/resampling of the DEM. |
| $\mathbf c_T$ | mixed | $\mathbf c_T$ is the finite vector of the coefficients of the land-coupled wind-enabled model. |
| $\boldsymbol\theta_R$ | mixed | $\boldsymbol\theta_R$ is the vector of the spatial residual field coefficients of the wind. |
| $\ell_H$ | — | $\ell_H$ is a positive pressure scale log. |
| $\bar{\mathbf g}_P$ | m$^{-1}$ | $\bar{\mathbf g}_P$ is the horizontal gradient log-pressure map at the linearization point. |
| $\bar{\mathbf H}_P$ | m$^{-2}$ | $\bar{\mathbf H}_P$ is the horizontal log-pressure map at the linearization point. |
| $\Sigma_{P,map}$ | mixed | $\Sigma_{P,map}$ covariance uncertainty is the spatial parameters of pressure prior. |
| $\mathbf Q_k$ | mixed | $\mathbf Q_k$ covariance process-noise is the core in $k$ step. |
| $\mathbf R_k$ | mixed | $\mathbf R_k$ covariance measurement/factor active in $k$ step. |
| $\mathbf F_k$ | — | $\mathbf F_k$ is the error-state linearized transmission matrix. |
| $\mathbf G_k$ | — | $\mathbf G_k$ is the process-noise injection matrix to error-state. |
| $\mathbf H_k$ | mixed | $\mathbf H_k$ is Jacobin measurement/factor relative to error-state. |
| $\mathbf S_k$ | mixed | $\mathbf S_k$ innovation covariance is in ESKF update. |
| $\mathbf K_k$ | mixed | $\mathbf K_k$ Kalman gain calculated for measurement is enabled. |
| $\mathbf r_k$ | mixed | $\mathbf r_k$ is the current residual or innovation measurement/factor. |
| $NIS_k$ | — | $NIS_k$ is the normalized innovation statistic for statistical gate. |
| $\nu$ | — | $\nu=4$ is the student-t prior degree of freedom according to the Phoenix profile. |
| $\gamma_s$ | — | $\gamma_s$ gate is the validity of the $s$ sensor in the range from 0 to 1. |
| $\mathbf r_W$ | m/s | $\mathbf r_W$ residual is estimated wind compatibility with the terrain-wind model. |
| $\mathbf J_T$ | mixed | $\mathbf J_T$ Jacobin terrain-wind residual relative to horizontal position. |
| $E_L,E_H$ | mixed | $E_L$ and $E_H$ are low/high-frequency residual return energies for coherence. |
| $c_W$ | — | $c_W$ is the recursive terrain-flow anchor coherence indicator. |
| $\alpha_W^{coh}$ | — | $\alpha_W^{coh}$ is the normalized coherence weight of the wind-terrain factor. |
| $B_k$ | T | $B_k$ is the size of the magnetic field observed after calibration/compensation. |
| $I_k$ | rad | $I_k$ magnetic field inclination observed. |
| $D_k$ | rad | $D_k$ magnetic field declination is observed. |
| $\mathbf f_B^{obs}$ | mixed | $\mathbf f_B^{obs}$ feature vector magnitude/inclination/declination observed. |
| $\mathbf f_B^{map}$ | mixed | $\mathbf f_B^{map}$ is the corresponding feature vector of magnetic map. |
| $\mathbf r_{M,p}$ | mixed | $\mathbf r_{M,p}$ is a magnetic-feature anchor. |
| $\Sigma_B$ | mixed | $\Sigma_B$ covariance is uncertain magnetic map/model. |
| $\mathbf A,\mathbf d$ | mixed | $\mathbf A$ and $\mathbf d$ are the algebraic ellipsoid calibration coefficients of the magnetometer. |
| $\boldsymbol\theta_m$ | mixed | $\boldsymbol\theta_m$ is the vector of ellipsoid calibration linearized coefficients. |
| $\boldsymbol\phi_i$ | mixed | The $\boldsymbol\phi_i$ regulator is an example of the $i$ in RLS calibration. |
| $\lambda_m$ | — | The $\lambda_m$ forgetting factor RLS calibration is the magnetometer. |
| $\mathbf P_{m,i}$ | mixed | The $\mathbf P_{m,i}$ covariance/information inverse is magnetic RLS parameters. |
| $\mathbf k_i$ | mixed | $\mathbf k_i$ is the RLS vector gain in the $i$ sample. |
| $\boldsymbol\vartheta_a$ | mixed | $\boldsymbol\vartheta_a$ is an active subset of environmental parameters for local RLS. |
| $m_R$ | — | $m_R$ is the number of active spatial bases in the current neighborhood. |
| $\ell_R$ | m | $\ell_R$ is the support/activation radius of the remaining spatial bases. |
| $\boldsymbol\Pi_p^\perp$ | — | $\boldsymbol\Pi_p^\perp$ is the orthogonal projection on the position error subspace to prevent error absorption in the peripheral parameter. |
| $\boldsymbol\zeta$ | mixed | $\boldsymbol\zeta$ is a compact one-piece description for revisit matchmaking. |
| $D_{abs}$ | — | $D_{abs}$ is the threshold for accepting absolute description distance in a visit closure. |
| $N_{K,max}$ | — | $N_{K,max}$ is the maximum number of keyframes held in memory. |
| $N_{C,max}$ | — | $N_{C,max}$ is the maximum number of candidate visits. |
| $\boldsymbol\Lambda_p$ | mixed | $\boldsymbol\Lambda_p$ is the horizontal two-dimensional conditional information after removing the uncertainty nuisance. |
| $\kappa_{max}$ | — | $\kappa_{max}$ is the limit of the condition number to accept the local solution. |
| $\mathrm{NEES}$ | — | $\mathrm{NEES}$ is the state consistency statistic relative to ground truth only in validation. |
| $RMSE_p$ | m | $RMSE_p$ is the root of the mean squares of position error in validation. |
| $CEP_{50},CEP_{95}$ | m | $CEP_{50}$ and $CEP_{95}$ are circular error radii in the 50 and 95 percentiles. |

## 31.2. Journal resources used to modify VTOL

### [M1]
**Caterina Grillo, Fernando Montano.** “Wind component estimation for UAS flying in turbulent air.” *Aerospace Science and Technology*, Vol. 93, 105317, 2019. DOI: 10.1016/j.ast.2019.105317.  
Application: The basis for selecting an EKF recursive estimate with low computational power for UAS; measurement set Article is not entered into MESA exactly and GPS of that article is not used in this formalism.

### [M2]
**Jingxuan Sun, Boyang Li, Chih-Yung Wen, Chih-Keng Chen.** “Design and implementation of a real-time hardware-in-the-loop testing platform for a dual-rotor tail-sitter unmanned aerial vehicle.” *Mechatronics*, Vol. 56, pp. 1–15, 2018. DOI: 10.1016/j.mechatronics.2018.10.001.  
Application: The scientific basis of mode-aware constraints for hover-transition-cruise in a dual-rotor tail-sitter full-envelope.

### [M3]
**Boyang Li, Weifeng Zhou, Jingxuan Sun, Chih-Yung Wen, Chih-Keng Chen.** “Development of Model Predictive Controller for a Tail-Sitter VTOL UAV in Hover Flight.” *Sensors*, Vol. 18, No. 9, 2859, 2018. DOI: 10.3390/s18092859.  
Application: Supports nonlinear 6-DOF hover model and enables real-time onboard/HIL for tail-sitter.

### [M4]
**Weifeng Zhou, Boyang Li, Jingxuan Sun, Chih-Yung Wen, Chih-Keng Chen.** “Position control of a tail-sitter UAV using successive linearization based model predictive control.” *Control Engineering Practice*, Vol. 91, 104125, 2019. DOI: 10.1016/j.conengprac.2019.104125.  
Application: Supports low fidelity/limited linearization model for real-time execution and edge-oriented design.

### [M5]
**Jingyang Zhong, Chen Wang.** “Transition characteristics for a small tail-sitter unmanned aerial vehicle.” *Chinese Journal of Aeronautics*, Vol. 34, No. 10, pp. 220–236, 2021. DOI: 10.1016/j.cja.2020.12.021.  
Application: Emphasis on the importance of the actuator dynamics/time delay in transition; MESA actuators do not become mechanical state, but their timestamp and regulator must be valid.

### [M6] provenance Phoenix
**Yilun Wu, Xintong Du, Rikky Duivenvoorden, Jonathan Kelly.** “The Phoenix Drone: An Open-Source Dual-Rotor Tail-Sitter Platform for Research and Education.” *IEEE ICRA*, 2019. DOI: 10.1109/ICRA.2019.8794433.  
This conference resource is only for provenance airframe and open-source platform; estimator relationships with high journal resources are justified.

---

## Implementation Note

This file corrects formalism and does not automatically change the current `MESA_NAV.fmu` binary. The next implementation should convert the current state index corresponding to $\mathbf b_a$ to semantic $\mathbf b_u$, add ultrasonic NED update, delete/disable previous airflow-relative pseudo-sensor, add mode-aware 9 section constraints, and add six-step VTOL tests.
