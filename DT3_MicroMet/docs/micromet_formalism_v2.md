# MicroMetTwin's Revised Formalism

## Status of this document

This document sets the two layers apart explicitly:

1. The original MicroMet formalism of reference paper** consists of numbered relationships (1) to (33) preserved without scientific change.
2. **Operational formalism developed in the `climate_twin_v20260806_1628`** package; includes projected pressure-based transmission, transparent calibration of outputs and optional anchoring of short-wave radiation.

Therefore, article relations have not been "corrected" or replaced; rather, to increase the practical compatibility of the FMU output with the reference data, an extended and deactivable layer has been added after the original relations.

---


This estimator is not an independent weather forecasting model; it takes spot or low-resolution meteorological data and converts them into perfect weather fields on a map with the help of topography. The process of this formalism is summarized as follows: 

1. **Get input data:** Gets temperature, relative humidity, wind speed, wind direction and precipitation from the station, forecast network or weather model.

2. **Data Quality Control:** Detects out-of-bounds values, abnormal changes, and fixed or missing data.

3. **Complete missing data:** Complements short gaps with time averaging and longer gaps with methods such as the autoregressive model.

4. **Measuring height:** Transfers data from different sources to a common reference height, such as 2 or 10 meters.

5. **Interpolation on the map:** Distributes low-resolution or point data over the regular map grid by Barnes' objective analysis method.

6. **Topographic reading:** Extracts the height, slope, tilt direction and curvature of each cell from the digital model of height.

7. **Temperature correction:** Calculates the temperature of each cell proportional to its height difference relative to the reference height.

8. **moisture correction:** Converts relative humidity to vapor pressure and dew point, applies elevation changes and then regains local humidity.

9. **Wind correction:** Converts the underlying wind to horizontal components and corrects its speed and direction based on slope, tilt direction and curvature of the earth.

10. **Level pressure calculation:** Estimates the pressure of each cell based on its height relative to sea level.

11. **Calculate Cloud Cover:** Estimated temperature, dew point and humidity at the level of 700 millibars estimate the cloud cover fraction.

12. **Calculates solar radiation:** Calculates direct and diffuse radiation according to time, sun position, latitude, slope and amplitude direction.

13. **Longwave radiation calculation:** Longwave radiation obtains the atmosphere from temperature, steam pressure, cloud cover and altitude.

14. **Precipitation correction:** If there is precipitation data, it adjusts its value based on the height difference of each cell.

15. **Final Output Production:** For each position and time, local fields produce temperature, humidity, wind speed and direction, pressure, short-wave radiation, long-wave radiation and precipitation.

As a result, its primary function is:

> **Convert low-resolution meteorological data to local and unique atmospheric conditions on the map, using simple, topographic-driven relationships.**

This model does not solve perfect 3D flow, turbulence, gusts, or dynamic equations of the atmosphere.

-----------------------------------------------------------------------------------------------------------------------------

## 1. MicroMet's exact position in offline scenario 24 watch

In this scenario, the 24 low-resolution forecast file of the next hour provides meteorological values for one or more grid coordinates and multiple time steps. MicroMet does not *repredict* these data; rather, at any time (t), it interpolates them on the DEM's perfect grid with topographic relations.

So the main map is:

[
\text{Forecast}_{24h}(x_i,y_i,t)
+
DEM(x,y)
\longrightarrow
\text{MicroMet fields}(x,y,t)
]

The MicroMet article distributes eight main fields:

1. the temperature of the air;
2. the relative humidity;
3. the speed of the wind;
4. the direction of the wind;
5. short incoming wave radiation;
6. the incoming longwave radiation;
7. surface pressure;
8. Rainfall.

MicroMet requires at least one input value per time step for temperature, humidity, wind and precipitation. Shortwave and longwave pressure and radiation can be calculated in the absence of observational data by MicroMet's own submodels. 

---

# 2. Calculations doable for each map coordinate

For each DEM cell with coordinates

[
(x,y,z)
]

And each time step of the 24 hourly forecast, MicroMet can calculate the following.

## 2.1. Spatial and Topographic Calculations

1. distance weight of each prediction point relative to the map cell;
2. Barnes horizontal interpolation for all input variables;
3. the height of the cell from the DEM;
4. the slope of the topography;
5. azimuth or tilt direction;
6. curvature of the topography;
7. Effective slope in the direction of wind;
8. The coefficient of strengthening or weakening of the wind due to slope and curvature;
9. The angle of the sun's radiation relative to the ramp.

## 2.2. Temperature and Humidity

10. air temperature at reference height;
11. local air temperature at the height of each DEM cell;
12. saturation vapor pressure;
13. the actual steam pressure;
14. the temperature of the dew point;
15. dew point reduction rate with altitude;
16. local dew point at cell height;
17. Local relative humidity.

## 2.3. Wind

18. East–West component of wind (u);
19. North–South component of wind (v);
20. the underlying wind speed after interpolation;
21. the direction of the underlying wind;
22. the earth in the wind;
23. weight coefficient of wind topography;
24. Wind speed corrected with topography;
25. deflection of the wind direction caused by the topography;
26. the final wind direction corrected;
27. The final components (u_t,v_t).

## 2.4. Cloud and Radiation

28. approximate relative humidity at the surface 700 millibars;
29. Cloud cover deduction;
30. the angle of the sun;
31. the angle of the solar clock;
32. The desire of the sun;
33. the angle of radiation on the ramp;
34. the azimuth of the sun;
35. Effective direct radiation passage;
36. effective passivity of diffuse radiation;
37. short incoming wave radiation on each cell;
38. Effective emission of atmosphere;
39. Long beam of incoming waves.

## 2.5. Pressure and precipitation

40. surface pressure dependent on height;
41. correcting precipitation relative to the height difference;
42. Locally distributed precipitation on the DEM, subject to the amount of precipitation in the forecast.

## 2.6. things essay formalism does not do

MicroMet Article does not directly calculate the following:

* density of air;
* the vertical wind;
* the three-dimensional wind field;
* mess and gust;
* the back of the mountain;
* the separation of the stream;
* Solve the Navier–Stokes equations;
* Independent air forecast beyond 24 hour data;
* Ground surface feedback effect on the atmosphere.

---

# 3. MicroMet Official Formalism

The following are only numbered relationships that are presented in the article itself.

---

## 3.1. Barnes spatial interpolation

### Equation (1): Interval Weight

[
\boxed{
w=
\exp
\left[
-\frac{r^2}{f(d_n)}
\right]
}
\tag{1}
]

### Definition of variables

* (w): The contribution weight is an observation or prediction point in the network cell value.
* (r) is the distance between the data point and the cell being calculated.
* (d_n): Specify the distance and distribution of available data points.
* (f(d_n)): The parameter is the Barnes filter that determines the level of smoothing of the interpolated field.

The paper uses two Barnes passes; the first pass creates the initial field and the second pass creates the residual field and corrects it. The paper itself does not provide a separate numbered equation for the final combination of weights. 

---

# 4. Air temperature

## Equation (2): Transitioning the input point temperature to the reference height

[
\boxed{
T_0=
T_{\mathrm{stn}}
----------------

\Gamma
\left(
z_0-z_{\mathrm{stn}}
\right)
}
\tag{2}
]

### Definition of variables

* (T_0): Air temperature is at reference height.
* (T_{\mathrm{stn}}): The air temperature is at the station location or forecast point.
* (\Gamma): The rate of decrease in air temperature with altitude in terms of ({^\circ\mathrm C,m^{-1}}).
* (z_0): The height is the reference, which in article implementation is usually considered sea level.
* (z_{\mathrm{stn}}): The height of the station or meteorological data point.

In your scenario, the subtitle “stn” can refer to the point of the offline prediction network, without changing the structure of the relationship.

## Equation (3): Transfer reference grid temperature to DEM height

[
\boxed{
T=
T_0-
\Gamma
\left(
z-z_0
\right)
}
\tag{3}
]

### Definition of variables

* (T): Local air temperature is at the actual height of the DEM cell.
* (T_0): The interpolated temperature is at the reference height.
* (\Gamma): The rate of temperature decline with altitude.
* (z): The current cell height is the DEM.
* (z_0): The height is the reference.

---

# 5. Relative humidity and dew point

## Equation (4): Saturated vapor pressure

[
\boxed{
e_s=
a
\exp
\left(
\frac{bT}{c+T}
\right)
}
\tag{4}
]

### Official coefficients of the article

For liquid water:

[
a=611.21\ \mathrm{Pa},
\qquad
b=17.502,
\qquad
c=240.97^\circ\mathrm C
]

For the ice:

[
a=611.15\ \mathrm{Pa},
\qquad
b=22.452,
\qquad
c=272.55^\circ\mathrm C
]

### Definition of variables

* (e_s): The vapor pressure is saturated at temperature (T).
* (T): The temperature is in degrees Celsius.
* (a): The reference pressure coefficient is in the saturation vapor pressure relationship.
* (b) The dimensionless coefficient is dependent on the phase of water or ice.
* (c): The temperature constant is the relationship of saturated vapor pressure.
* (\exp): The exponential function is normal.

## Equation (5): Relative Humidity

[
\boxed{
RH=
100
\frac{e}{e_s}
}
\tag{5}
]

### Definition of variables

* (RH): The relative humidity of the air is in percentage.
* (e) The actual water vapor pressure in the air is in Pascal.
* (e_s): The saturation vapor pressure corresponds to the air temperature in Pascal.

From this equation, the actual incoming steam pressure is obtained:

[
e=\frac{RH}{100}e_s
]

But this rearrangement does not have an independent equation number in the article.

## Equation (6): Dew Point Temperature

[
\boxed{
T_d=
\frac{
c\ln(e/a)
}{
b-\ln(e/a)
}
}
\tag{6}
]

### Definition of variables

* (T_d): The dew point temperature is in degrees Celsius.
* (e): The actual vapor pressure is the air.
* (a), (b) and (c): The coefficients of the saturation vapor pressure relationship are in the equation (4).
* (\ln): The logarithm is normal.

## Equation (7): Decreasing rate of dew point temperature

[
\boxed{
\Gamma_d=
\lambda
\frac{c}{b}
}
\tag{7}
]

### Definition of variables

* (\Gamma_d): The rate of change of dew point temperature with altitude in terms of ({^\circ\mathrm C,m^{-1}}).
* (\lambda): The coefficient of vapor pressure is dependent on the moon in terms of (\mathrm{m^{-1}}).
* (c): The temperature constant is the saturation vapor pressure equation.
* (b): The dimensionless coefficient of the equation is the saturation vapor pressure.

After the calculation (\Gamma_d), the paper uses a structure similar to the equations (2) and (3) to transfer (T_d) to the reference height and then to the DEM cell height; for these two steps no new numbered equations are provided.

---

# 6. Wind and Field Components

## Equation (8): Wind Zonal Component

[
\boxed{
u=
-W\sin(\theta)
}
\tag{8}
]

### Definition of variables

* (u): The zonal or east–west component of the wind is in terms of (\mathrm{m,s^{-1}}).
* (W): The size of the wind speed is (\mathrm{m,s^{-1}}).
* (\theta): Wind direction that is north defined as zero angle.
* (\sin): The function is sine.

## Equation (9): Wind Meridian Component

[
\boxed{
v=
-W\cos(\theta)
}
\tag{9}
]

### Definition of variables

* (v): The meridian or north–south component of the wind is in terms of (\mathrm{m,s^{-1}}).
* (W): It is the size of the wind speed.
* (\theta): Wind direction with reference is north.
* (\cos): The function is cosine.

## Equation (10): Wind speed reconstruction

[
\boxed{
W=
\left(
u^2+v^2
\right)^{1/2}
}
\tag{10}
]

### Definition of variables

* (W): Wind speed sizes have been restored.
* (u): The zonal component is wind.
* (v): The meridian component is wind.

## Equation (11): Wind direction reconstruction

[
\boxed{
\theta=
\frac{3\pi}{2}
--------------

\tan^{-1}
\left(
\frac{v}{u}
\right)
}
\tag{11}
]

### Definition of variables

* (\theta): Restored wind direction with north equals zero.
* (u): The zonal component is wind.
* (v): The meridian component is wind.
* (\pi): The numerical constant is pi.
* (\tan^{-1}): The tangent function is inverse.

In numerical implementations, the quadrant of the angle must be maintained, although the article wrote the relationship as such.

---

# 7. Topographic Features

## Equation (12): Ground slope

[
\boxed{
\beta=
\tan^{-1}
\left[
\left(
\frac{\partial z}{\partial x}
\right)^2
+
\left(
\frac{\partial z}{\partial y}
\right)^2
\right]^{1/2}
}
\tag{12}
]

### Definition of variables

* (\beta): The angle of the pitch slope is in the map cell.
* (z): The topographical height is in meters.
* (x): The horizontal coordinates in the first direction of the grid are in meters.
* (y): The horizontal coordinates in the second direction of the grid are in meters.
* (\partial z/\partial x): The elevation gradient is in line with (x).
* (\partial z/\partial y): The elevation gradient is in line with (y).

## Equation (13): slope azimuth

[
\boxed{
\xi=
\frac{3\pi}{2}
--------------

\tan^{-1}
\left(
\frac{
\partial z/\partial y
}{
\partial z/\partial x
}
\right)
}
\tag{13}
]

### Definition of variables

* (\xi): The azimuth or direction is the most slope of the earth for which the north is zero.
* (z): The height is topographical.
* (x) and (y): are the horizontal coordinates of the grid.
* (\partial z/\partial x): The change in height is in direction (x).
* (\partial z/\partial y): The elevation change is in direction (y).

## Equation (14): Topographic curvature

[
\boxed{
\begin{aligned}
\Omega_c
========

\frac{1}{4}
\Bigg[
&
\frac{
z-\frac{1}{2}(z_W+z_E)
}{
2\eta
}
+
\frac{
z-\frac{1}{2}(z_S+z_N)
}{
2\eta
}
\
&
+
\frac{
z-\frac{1}{2}(z_{SW}+z_{NE})
}{
2\sqrt{2}\eta
}
+
\frac{
z-\frac{1}{2}(z_{NW}+z_{SE})
}{
2\sqrt{2}\eta
}
\Bigg]
\end{aligned}
}
\tag{14}
]

### Definition of variables

* (\Omega_c): The calculated topographic curvature is for the central cell.
* (z): The height of the cell is central.
* (z_W): The height of the point located at the distance of the curvature scale in the west direction.
* (z_E): The height of the point located at the distance of the curvature scale in the east direction.
* (z_S): The height of the point located at the distance of the curvature scale is in the south direction.
* (z_N): The height of the point located at the distance of the curvature scale in the north direction.
* (z_{SW}): The height of the point located in the south-west direction.
* (z_{NE}): The height of the point located in the north-east direction.
* (z_{NW}): The height of the point located in the north-west direction.
* (z_{SE}): The height of the point located in the south-east direction.
* (\eta): is the length of the scale or radius of curvature, which is approximately half the wavelength of the topographic characteristics of the amplitude selected.

Once calculated, it scales the article (\Omega_c) on the domain to the following interval:

[
-0.5\leq \Omega_c\leq0.5
]

It does not have scaling in the independent numbered equation paper.

---

# 8. Wind topography correction

## Equation (15): Tilt in the Wind Direction

[
\boxed{
\Omega_s=
\beta
\cos(\theta-\xi)
}
\tag{15}
]

### Definition of variables

* (\Omega_s): The component is the slope of the earth in the direction of wind flow.
* (\beta): The angle is the slope of the earth.
* (\theta): Wind direction is underlying.
* (\xi): The azimuth is the slope of the earth.

Scales the article (\Omega_s) to the following interval:

[
-0.5\leq\Omega_s\leq0.5
]

## Equation (16): Wind Weight Factor

[
\boxed{
W_w=
1+
\gamma_s\Omega_s+
\gamma_c\Omega_c
}
\tag{16}
]

### Definition of variables

* (W_W): The coefficient of strengthening or weakening of the wind speed is due to topography.
* (\gamma_s): The weight is the effect of the slope in the wind direction.
* (\Omega_s): The normalized slope is in the wind direction.
* (\gamma_c): Weight is the effect of curvature of the earth.
* (\Omega_c): The normalized curvature is topographical.

The article suggests:

[
0\leq\gamma_s,\gamma_c\leq1
]

And usually:

[
\gamma_s+\gamma_c=1
]

In the pilot study of the paper, the following values were obtained:

[
\gamma_s=0.58,
\qquad
\gamma_c=0.42
]

But these numbers are calibration coefficients of the case study and are not part of the fixed structure of the equation.

## Equation (17): Ground-corrected wind speed

[
\boxed{
W_t=
W_wW
}
\tag{17}
]

### Definition of variables

* (W_t): The wind speed is topographically corrected.
* (W_w): The weight factor is the topographical wind weight.
* (W): The underlying wind speed precedes the topographic correction.

## Equation (18): Wind direction deviation factor

[
\boxed{
\theta_d=
-0.5
\Omega_s
\sin
\left[
2(\xi-\theta)
\right]
}
\tag{18}
]

### Definition of variables

* (\theta_d): The angle of deflection of the wind direction is caused by the topography.
* (\Omega_s): The normalized slope is in the wind direction.
* (\xi): The azimuth is the slope.
* (\theta): Wind direction is underlying.

## Equation (19): Modified wind direction

[
\boxed{
\theta_t=
\theta+\theta_d
}
\tag{19}
]

### Definition of variables

* (\theta_t): The final direction of the wind is after the topographic correction.
* (\theta): Wind direction is underlying.
* (\theta_d): The directional deviation is caused by the ground.

After this step, the paper converts (W_t) and (\theta_t) to components (u) and (v) again with equations (8) and (9).

---

# 9. Cloud Coverage Fraction

## Equation (20): Cloud fraction estimation

[
\boxed{
\sigma_c=
0.832
\exp
\left(
\frac{
RH_{700}-100
}{
41.6
}
\right),
\qquad
0\leq\sigma_c\leq1
}
\tag{20}
]

### Definition of variables

* (\sigma_c): The cloud cover fraction is between zero and one.
* (RH_{700}): The relative humidity calculated at the pressure level 700 is millibars in percentage.
* (0.832): The empirical coefficient is the cloud cover relationship.
* (41.6): The experimental scale constant in the humidity–cloud relationship.

To obtain (RH_{700}), MicroMet stretches the fields (T) and (T_d) at corresponding reduction rates up to the level of 700 millibars and then uses equations (4) and (5).

---

# 10. Solar Wave Short Radiation

## Equation (21): Input-wave short radiation

[
\boxed{
Q_{si}
======

S^*
\left(
\tau_{\mathrm{dir}}\cos i
+
\tau_{\mathrm{dif}}\cos Z
\right)
}
\tag{21}
]

### Definition of variables

* (Q_{si}): The short radiation of the incoming solar wave to the surface is in terms of (\mathrm{W,m^{-2}}).
* (S^*): The solar radiation above the atmosphere on the surface is perpendicular to the beam, which the article captures (1370\ \mathrm{W,m^{-2}}).
* (\tau_{\mathrm{dir}}): Effective net passivity for direct radiation.
* (\tau_{\mathrm{dif}}): Effective net passivity for diffuse radiation.
* (i) is the angle between the direct sun beam and the inclined surface.
* (Z) is the angle of the sun.

## Equation (22): The angle of the Sun's direction

[
\boxed{
\cos Z
======

\sin\phi\sin\delta
+
\cos\phi\cos\delta\cos\tau
}
\tag{22}
]

### Definition of variables

* (Z) is the angle of the sun.
* (\phi): Latitude is the location of the map.
* (\delta): The angle of the inclination is solar.
* (\tau): The angle of the solar clock is local relative to noon.

## Equation (23): Solar Clock Angle

[
\boxed{
\tau=
\pi
\left(
\frac{h}{12}-1
\right)
}
\tag{23}
]

### Definition of variables

* (\tau): The angle of the clock is solar.
* (h): The hour of the day is in terms of the local solar clock.
* (\pi): The numerical constant is pi.

## Equation (24): Solar Desire

[
\boxed{
\delta=
\phi_T
\cos
\left[
2\pi
\left(
\frac{d-d_r}{d_y}
\right)
\right]
}
\tag{24}
]

### Definition of variables

* (\delta): The angle of the inclination is solar.
* (\phi_T): Latitude is the apex orbit of Cancer.
* (d) is the current day number in the year.
* (d_r): The day number is the summer solstice.
* (d_y): The average number of days in a year.

## Equation (25): Radiation angle on the ramp

[
\boxed{
\cos i
======

\cos\beta\cos Z
+
\sin\beta\sin Z
\cos(\mu-\xi_s)
}
\tag{25}
]

### Definition of variables

* (i): The angle between the direct radiation of the sun and the vector is perpendicular to the ramp.
* (\beta): The pitch slope angle of the equation is (12).
* (Z) is the angle of the sun.
* (\mu): The azimuth of the sun with the south as zero.
* (\xi_s): The azimuth is the slope of the earth with the south as zero.

In solar calculations, the azimuth paper redefines the slope with the southern reference; so the equation shape (13) is used with the first sentence (\pi/2) instead of (3\pi/2).

## Equation (26): Sun azimuth

[
\boxed{
\mu=
\sin^{-1}
\left(
\frac{
\cos\delta\sin\tau
}{
\sin Z
}
\right)
}
\tag{26}
]

### Definition of variables

* (\mu): The azimuth of the sun with the south equals zero.
* (\delta): The desire is solar.
* (\tau): The angle of the clock is solar.
* (Z) is the angle of the sun.

## Equation (27): Effective Direct Radiation Passage

[
\boxed{
\tau_{\mathrm{dir}}
===================

\left(
0.6-0.2\cos Z
\right)
\left(
1-\sigma_c
\right)
}
\tag{27}
]

### Definition of variables

* (\tau_{\mathrm{dir}}): The effective diffusion coefficient of direct radiation to the surface of the Earth.
* (Z) is the angle of the sun.
* (\sigma_c): The cloud cover fraction from the equation is (20).
* (0.6) and (0.2): The experimental coefficients are the direct radiation relationship.

## Equation (28): Effective Passage of Scattered Radiation

[
\boxed{
\tau_{\mathrm{dif}}
===================

\left(
0.3-0.1\cos Z
\right)
\sigma_c
}
\tag{28}
]

### Definition of variables

* (\tau_{\mathrm{dif}}): The effective passivity coefficient of radiation scattered to the surface of the earth.
* (Z) is the angle of the sun.
* (\sigma_c): The fraction is cloud cover.
* (0.3) and (0.1): The experimental coefficients of the radiation relationship are diffuse.

---

# 11. Input Longwave Radiation

## Equation (29): Longwave radiation

[
\boxed{
Q_{li}
======

\epsilon
\sigma
T^4
}
\tag{29}
]

### Definition of variables

* (Q_{li}): Longwave radiation entering the surface is in terms of (\mathrm{W,m^{-2}}).
* (\epsilon): It is the effective emission of atmosphere.
* (\sigma): The Stefan–Boltzmann constant is.
* (T): The absolute temperature of the air is Kelvin.

## Equation (30): Effective atmospheric emission

[
\boxed{
\epsilon
========

\kappa
\left(
1+
Z_s\sigma_c^2
\right)
\left[
1-
X_s
\exp
\left(
-Y_se/T
\right)
\right]
}
\tag{30}
]

### Definition of variables

* (\epsilon): It is the effective emission of atmosphere.
* (\kappa): The calibration coefficient is the emission relation that reports the value article (1.083).
* (Z_s): The coefficient is height dependent for the cloud effect.
* (\sigma_c): The fraction is cloud cover.
* (X_s): The coefficient is height-dependent in the flat air sentence.
* (Y_s): The coefficient is height dependent for sensitivity to vapor pressure and temperature.
* (e): The actual vapor pressure of the atmosphere is in Pascal.
* (T): The temperature of the air is Kelvin.

## Equation (31): Changing coefficients with height

[
\boxed{
C_s=
\begin{cases}
C_1,
& z<200
[4pt]
C_1+
(z-z_1)
\dfrac{C_2-C_1}{z_2-z_1},
& 200\leq z\leq3000
[10pt]
C_2,
& z>3000
\end{cases}
}
\tag{31}
]

### Definition of variables

* (C_s): is the dependent height factor that can be representative of (X_s), (Y_s), or (Z_s).
* (C_1): The multiplier value is at low altitude.
* (C_2): The multiplier value is at high altitude.
* (z): The height of the Earth's surface is in meters.
* (z_1): The reference height is low which is equal to (200\ \mathrm m).
* (z_2): High reference height which is equal to (3000\ \mathrm m).

### Official values of coefficients

[
X_1=0.35,
\qquad
X_2=0.51
]

[
Y_1=0.100\ \mathrm{K,Pa^{-1}},
\qquad
Y_2=0.130\ \mathrm{K,Pa^{-1}}
]

[
Z_1=0.224,
\qquad
Z_2=1.100
]

[
z_1=200\ \mathrm m,
\qquad
z_2=3000\ \mathrm m
]

---

# 12. Surface pressure

## Equation (32): Height dependent pressure

[
\boxed{
p=
p_0
\exp
\left(
-\frac{z}{H}
\right)
}
\tag{32}
]

### Definition of variables

* (p): The surface pressure at the height of the DEM cell is in Pascal.
* (p_0): The reference pressure is the sea level that employs the value article (101300\ \mathrm{Pa}).
* (z): The height of the Earth cell is above sea level in meters.
* (H): The height is the scale of the atmosphere, which is considered in the paper approximately (8000\\\mathrm m).

This relationship in the article version, in the absence of pressure observation, produces a dependent but time-invariant elevation field. If the pressure prediction file is available, the article allows merging the observation or model data with the submodel field, but does not provide an independent numbered formula for the integration shape.

---

# 13. Precipitation

## Equation (33): Correction of precipitation with altitude

[
\boxed{
P=
P_0
\left[
\frac{
1+\chi(z-z_0)
}{
1-\chi(z-z_0)
}
\right]
}
\tag{33}
]

### Definition of variables

* (P): The corrected liquid precipitation rate in the DEM cell is in terms of (\mathrm{mm,h^{-1}}).
* (P_0): The precipitation rate is interpolated from the data points.
* (z): The actual height of the cell is the DEM.
* (z_0): The resulting elevational level is the interpolation of the height of the observation or prediction points.
* (\chi): The seasonal coefficient of precipitation is adjusted by altitude in terms of (\mathrm{km^{-1}}).

The paper emphasizes that in order to generate the precipitation field, the incoming precipitation is first interpolated with Barnes and then the equation (33) is applied; therefore, the DEM alone does not produce an absolute amount of precipitation.

---

# 14. Calculation chain for offline prediction 24 clock

For each time step (t_k) in the prediction file, the formal order of the implementable computation is:

### Step 1: Preparation of Field Fields

For each prediction point:

[
T_{\mathrm{src}},
\quad
RH_{\mathrm{src}},
\quad
W_{\mathrm{src}},
\quad
\theta_{\mathrm{src}},
\quad
P_{\mathrm{src}}
]

They are read.

### Step 2: Spatial interpolation

* Weights are calculated by equation (1).
* The temperature is interpolated on the grid after being transferred to the reference height with the equation (2).
* Wind is converted to (u,v) by equations (8) and (9) and then interpolated.
* The dewpoint is interpolated after equations (4) to (7).
* The incoming precipitation is interpolated.

### Step 3: Temperature and humidity correction for each cell

[
T(x,y,t_k)
]

It is calculated by equation (3).

Then:

[
e_s,\quad e,\quad T_d,\quad RH
]

are obtained by equations (4) to (7).

### Step 4: Wind correction with DEM

[
\beta,\quad\xi,\quad\Omega_c
]

Calculated by equations (12) to (14).

Then:

[
\Omega_s,\quad W_w,\quad W_t,\quad\theta_d,\quad\theta_t
]

are obtained by equations (15) to (19).

### Stage 5: Cloud and Radiation

[
\sigma_c
]

It is calculated by equation (20).

The position of the sun and short-wave radiation are then calculated by equations (21) to (28) and longwave radiation by equations (29) to (31).

### Stage 6: Pressure and precipitation

[
p(x,y)
]

With the equation (32) and:

[
P(x,y,t_k)
]

They are calculated by equation (33).

---

# 15. Official output package for each cell and clock

Based on the formalism of the article, for each coordinate (x,y) and time (t_k), the main output packet can be:

[
\boxed{
\mathcal M(x,y,t_k)=
\left[
T,\ RH,\ W_t,\ \theta_t,\ Q_{si},\ Q_{li},\ p,\ P
\right]
}
]

Storing intermediate variables are also:

[
\boxed{
T_d,\ e,\ e_s,\ u_t,\ v_t,\ \beta,\ \xi,\
\Omega_c,\ \Omega_s,\ W_w,\ \sigma_c
}
]

But **air density (\rho)** does not exist in this package, as no formal numbered equation for density is presented in the MicroMet article. Adding it would require a relationship outside the formalism of the article.



---

# 16. Operational Developments of `climate_twin_v20260806_1628` Version

## 16.1. Principle of separation of raw output and operating output

For each main variable, the raw value of the paper formalism is first calculated. Then, only if the input is active:

\[
	exttt{calibration\_enabled}=1
\]

The calibration layer is applied. With a value of zero, the original outputs return to the raw values of the formalism.

The raw outputs in FMU are:

- `raw_temperature_local`
- `raw_relative_humidity_local`
- `raw_wind_speed_terrain`
- `raw_wind_direction_terrain_rad`
- `raw_shortwave_radiation`
- `raw_surface_pressure_pa`

This separation keeps traceability to the original relationships of the article.

---

## 16.2. Predicted pressure transfer to target height

The equation (32) of the article remains as the fallback model:

\[
p=p_0\exp\left(-rac{z}{H}
ight)
\]

However, if the predicted surface pressure is present at the source points, the pressure and height of the source are first transferred to the target point by Barnes analysis:

\[
p_f(x,y,t),\qquad z_f(x,y,t)
\]

The pressure at the target height is then calculated by the following extended relation:

\[
oxed{
p_{\mathrm{raw}}(x,y,z,t)=
p_f(x,y,t)
\exp\left[-rac{z-z_f(x,y,t)}{H}
ight]
}
	ag{34}
\]

### Definition of variables

- \(p_{\mathrm{raw}}\): Crude pressure calculated at target height, ahead of incremental calibration.
- \(p_f\): Barnesed surface pressure from forecast source points.
- \(z_f\): The height of the Barnes source points.
- \(z\): MSL height of target point.
- \(H\): Height of the scale of the atmosphere; in the implementation of the approximate 8000 meter.

If \(p_f\) is not valid, the same equation (32) is used.

---

## 16.3. Incremental temperature calibration

After calculating the raw temperature with equations (2) and (3):

\[
oxed{
T_{\mathrm{op}}=T_{\mathrm{raw}}+b_T
}
	ag{35}
\]

- \(T_{\mathrm{raw}}\): MicroMet raw temperature.
- \(T_{\mathrm{op}}\): FMU output operating temperature.
- \(b_T\): Incremental correction of temperature.

Default value of version 1628:

\[
b_T=0.3613073477\ ^\circ\mathrm C
\]

---

## 16.4. Relative humidity calibration

After calculating the raw humidity with equations (4) to (7):

\[
oxed{
RH_{\mathrm{op}}=
\operatorname{clip}
\left(RH_{\mathrm{raw}}+b_{RH},0,100
ight)
}
	ag{36}
\]

- \(RH_{\mathrm{raw}}\): Raw relative humidity in percentage.
- \(RH_{\mathrm{op}}\): Operational relative humidity.
- \(b_{RH}\): Incremental correction in percentage units.

Default value:

\[
b_{RH}=-0.1191216869
\]

---

## 16.5. Wind speed calibration

After modifying the wind speed topography with the equation 17:

\[
oxed{
W_{\mathrm{op}}=
\max\left(0,s_W W_{t,\mathrm{raw}}
ight)
}
	ag{37}
\]

- \(W_{t,\mathrm{raw}}\): Topographically modified raw wind speed.
- \(W_{\mathrm{op}}\): Operational wind speed.
- \(s_W\): Wind speed scale coefficient.

Default value:

\[
s_W=1.11095
\]

---

## 16.6. Wind direction circular calibration

After calculating the direction of the topographic wind with the equation (19):

\[
oxed{
	heta_{\mathrm{op}}=
\operatorname{wrap}_{[0,2\pi)}
\left(	heta_{t,\mathrm{raw}}+b_	heta
ight)
}
	ag{38}
\]

- \(	heta_{t,\mathrm{raw}}\): Raw wind direction after topographic correction.
- \(	heta_{\mathrm{op}}\): Operational wind direction.
- \(b_	heta\): Correcting the angle circle.

Default value:

\[
b_	heta=7.522612264^\circ
\]

After this step, the final wind components are again constructed from the relationships (8) and (9):

\[
u_{\mathrm{op}}=-W_{\mathrm{op}}\sin	heta_{\mathrm{op}}
\]

\[
v_{\mathrm{op}}=-W_{\mathrm{op}}\cos	heta_{\mathrm{op}}
\]

---

## 16.7. Raw Short Wave Radiation Scaling

Raw radiation is first calculated by equations (20) to (28) of the paper. Then:

\[
oxed{
Q_{si,\mathrm{scaled}}=
\max\left(0,s_Q Q_{si,\mathrm{raw}}
ight)
}
	ag{39}
\]

- \(Q_{si,\mathrm{raw}}\): MicroMet raw shortwave radiation.
- \(Q_{si,\mathrm{scaled}}\): Radiation after scaling.
- \(s_Q\): Radiation Scale Coefficient.

Default value:

\[
s_Q=1.69731
\]

---

## 16.8. Optional anchoring of short-wave radiation to reference prediction

If the reference separation low radiation value is available at the desired point and time, the radiation output is combined as follows:

\[
oxed{
Q_{si,\mathrm{op}}=
(1-lpha_Q)Q_{si,\mathrm{scaled}}
+
lpha_Q Q_{si,\mathrm{ref}}
}
	ag{40}
\]

With an adverb:

\[
0\leqlpha_Q\leq1
\]

- \(Q_{si,\mathrm{ref}}\): Barnes referenced short-wave radiation from the prediction file.
- \(lpha_Q\): The coefficient of composition.
- \(Q_{si,\mathrm{op}}\): Operational short-wave radiation.

Default value:

\[
lpha_Q=0.75
\]

If the reference value is negative, anchoring is disabled. If the reference is zero at night, the final output is also kept explicitly zero.

---

## 16.9. Pressure calibration

After calculating the raw pressure with the equation (34) or the fallback of the equation (32):

\[
oxed{
p_{\mathrm{op}}=p_{\mathrm{raw}}+b_p
}
	ag{41}
\]

- \(b_p\): Incremental correction of pressure in Pascal.

Default value of version 1628:

\[
b_p=0\ \mathrm{Pa}
\]

---

# 17. Extended output package FMU

Raw Paper Output Package:

\[
\mathcal M_{\mathrm{raw}}(x,y,t)=
\left[
T_{\mathrm{raw}},RH_{\mathrm{raw}},W_{t,\mathrm{raw}},
	heta_{t,\mathrm{raw}},Q_{si,\mathrm{raw}},Q_{li},
p_{\mathrm{raw}},P

ight]
\]

Operation Output Package:

\[
oxed{
\mathcal M_{\mathrm{op}}(x,y,t)=
\left[
T_{\mathrm{op}},RH_{\mathrm{op}},W_{\mathrm{op}},
	heta_{\mathrm{op}},Q_{si,\mathrm{op}},Q_{li},
p_{\mathrm{op}},P

ight]
}
	ag{42}
\]

Longwave radiation and precipitation in version 1628 do not receive new calibration after formalism.

---

# 18. FMI Extended Parameters Table

| FMI Input | Role | Default value of version 1628 |
|---|---|---:|
| `calibration_enabled` | Operational Layer Activation | 1 |
| `temperature_bias_c` | \(b_T\) | 0.3613073477 °C |
| `relative_humidity_bias_pct` | \(b_{RH}\) | -0.1191216869 % |
| `wind_speed_scale` | \(s_W\) | 1.11095 |
| `wind_direction_bias_deg` | \(b_	heta\) | 7.522612264° |
| `shortwave_scale` | \(s_Q\) | 1.69731 |
| `pressure_bias_pa` | \(b_p\) | 0 Pa |
| `shortwave_reference_wm2` | \(Q_{si,\mathrm{ref}}\) | Negative value: Inactive |
| `shortwave_reference_blend` | \(lpha_Q\) | 0.75 |

---

# 19. Scientific limitation of calibration coefficients

The above coefficients are extracted from the evaluation of MicroMet's predictive compatibility with Open-Meteo for a given region and timeframe.

- are not part of the main relationships of the MicroMet article;
- do not have guaranteed universal, seasonal or climate credit;
- must be recalibrated for other regions and chapters with independent data;
- They should not replace assessments with weather stations, drone sensors or radiosounds.

Therefore, for scientific application, raw and operational results must always be stored together and the version of calibration coefficients must be recorded in the provenance of the dataset.

---

# 20. Final Revision Result

The basic formalism of relations (1) to (33) has not changed. The `climate_twin_v20260806_1628` version has an *extended operational formalism* with relations (34) to (42) including:

1. transmit the predicted pressure to the target height;
2. Transparent calibration of temperature and humidity;
3. Scalable calibration of wind speed;
4. Circular calibration of wind direction;
5. scaling and anchoring of short-wave radiation;
6. maintaining the raw and operational outputs at the same time;
7. Ability to fully disable the calibration layer via FMI.

This separation maintains both fidelity to the reference article and fully documents the actual behavior of the FMU version of 1628.
