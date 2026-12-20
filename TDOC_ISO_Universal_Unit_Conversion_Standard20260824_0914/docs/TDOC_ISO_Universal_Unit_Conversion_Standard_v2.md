# ISO-based global standard for normalization and transformation of units in TDDT and engineering systems

ISO-Based Universal Unit Normalization and Conversion Standard for TDDT and Engineering Systems  
**Version:** 1.0  
**Date:** 2026-08-14  
**Status:** Project/Executive Standard based on international standards; this document itself is not an official ISO/IEC/BIPM standard.  
**Target domain:** Digital twins, simulators, FMU/FMI, navigation systems, climate, flight mechanics, CRP/SARG data and data exchange among disparate software.

---

## 0. Target

The purpose of this document is to define a single global converter that converts each input quantity into a canonical representation based on SI/ISQ and ISO/IEC 80000* before entering the common TDDT mode. 
It is clear in this scope that the current TDOC is Normalization/Adapter layer, not Layer-3 Orchestration Core.

The principle of implementation:

\[
\boxed{
(value,\ unit,\ quantity,\ semantics)
\rightarrow
Unit\ Normalizer
\rightarrow
(value_{SI},\ unit_{SI},\ quantity,\ semantics)
}
\]

- \(value\): The numerical value is input.
- \(unit\): is the unit with which the input value is reported.
- \(quantity\) is a type of physical quantity such as length, pressure, temperature or energy.
- \(semantics\): Semantic information is outside the unit such as frame, datum, reference, and direction contract.
- \(value_{SI}\): The normalized value per unit is canonical.
- \(unit_{SI}\): The selected canonical unit is based on SI/ISO.

**Key Rule:** A unit converter is only allowed to be converted when two units belong to **A type of quantity and a compatible dimension**. The difference between frame, CRS, datum, wind direction, MSL/AGL or variable meaning is not "unit conversion" and should be referred to its own specialized converter.

---

# 1. Standard Reference Hierarchy

This document uses the following hierarchy:

1. **BIPM SI Brochure, 9th edition, updated 2026** to define SI, base units, derivative units, prefixes and SI relationship to non-SI units.
2. **ISO 80000-1:2022** for general rules of quantity, dimension, unit, symbol and International System of Quantities (ISQ).
3. **ISO/IEC 80000 series** for specialized quantities and units.
4. **ISO 8601-1:2019** to display date, time and UTC in data exchange.
5. **ISO 19111:2019** for CRS and referencing by coordinates.
6. **ISO 6709:2022** to geographically display the coordinates of points.
7. **IEC 80000-13:2025** for quantities and IT units and binary prefixes.
8. **UCUM** for unambiguous coding of units in machine exchange.
9. **NIST Handbook 44/NIST Guide to SI** For conversion of common U.S. Customary/Imperial factors to SI.

---

## 1.1 Set ISO/IEC 80000

| the Division | Current Reference Used | the Field |
|---|---|---|
| General | ISO 80000-1:2022 | General rules of quantity and unit |
| Mathematics | ISO 80000-2:2019 | Mathematical symbols |
| Space and time | ISO 80000-3:2019 | Space and Time |
| Mechanics | ISO 80000-4:2019 + Amd 1:2025 | Mechanics |
| Thermodynamics | ISO 80000-5:2019 + Amd 1:2025 | Thermodynamics |
| Electromagnetism | IEC 80000-6:2022 | Electromagnetic electromagnetism |
| Light and radiation | ISO 80000-7:2019 + Amd 1:2025 | Light and Radiance |
| Acoustics | ISO 80000-8:2020 + Amd 1:2025 | Acoustic acoustics |
| Physical chemistry and molecular physics | ISO 80000-9:2019 + Amd 1:2025 | Chemistry of Physics |
| Atomic and nuclear physics | ISO 80000-10:2019 + Amd 1:2025 | Atomic and Nuclear Physics |
| Characteristic numbers | ISO 80000-11:2019 + Amd 1:2025 | Characteristic numbers |
| Condensed matter physics | ISO 80000-12:2019 + Amd 1:2025 | Condensed matter |
| Information science and technology | IEC 80000-13:2025 | Information Technology |

Versions `ISO 31` and `ISO 1000` are historical/withdrawn documents and should not be used as new canonical references; mapping them to ISO/IEC 80000.

---

# 2. canonical base units

According to SI/ISQ, the seven basic units are:

| Base quantity | Dimensional symbol | Canonical Unit | Unit Symbol |
|---|---:|---|---:|
| Length | \(L\) | metre | m |
| Crime | \(M\) | kilogram | kg |
| Time | \(T\) | second | s |
| Electric current | \(I\) | ampere | A |
| Thermodynamic temperature | \(\Theta\) | kelvin | K |
| The quantity of matter | \(N\) | mole | mol |
| Light intensity | \(J\) | candela | cd |

Public Dimensional Display:

\[
\boxed{
\dim Q=L^\alpha M^\beta T^\gamma I^\delta \Theta^\epsilon N^\zeta J^\eta
}
\]

- \(Q\): Physical quantity is examined.
- \(L,M,T,I,\Theta,N,J\): Base dimensions are ISQ.
- \(\alpha,\beta,\gamma,\delta,\epsilon,\zeta,\eta\): The power of each base dimension is desired in quantity.

**Rule:** Only units with the same dimensional vector are allowed to be directly converted.

---

# 3. Important canonical derivative units

| Quantitative | Canonical Unit | Symbol | Then |
|---|---|---:|---|
| Plate angle | radian | rad | 1 |
| Space angle | steradian | sr | 1 |
| Frequency | hertz | Hz | \(T^{-1}\) |
| Speed | metre per second | m/s | \(LT^{-1}\) |
| Acceleration | metre per second squared | m/s² | \(LT^{-2}\) |
| Angular speed | radian per second | rad/s | \(T^{-1}\) |
| Force of Power | newton | N | \(LMT^{-2}\) |
| Pressure | pascal | Pa | \(L^{-1}MT^{-2}\) |
| Energy/Work | joule | J | \(L^2MT^{-2}\) |
| the Power | watt | W | \(L^2MT^{-3}\) |
| Density | kilogram per cubic metre | kg/m³ | \(L^{-3}M\) |
| Torque | newton metre | N·m | \(L^2MT^{-2}\) |
| Electric load | coulomb | C | \(TI\) |
| Voltage | volt | V | \(L^2MT^{-3}I^{-1}\) |
| Resistance | ohm | Ω | \(L^2MT^{-3}I^{-2}\) |
| Conductivity | siemens | S | \(L^{-2}M^{-1}T^3I^2\) |
| Capacity | farad | F | \(L^{-2}M^{-1}T^4I^2\) |
| Magnetic flux | weber | Wb | \(L^2MT^{-2}I^{-1}\) |
| Magnetic flux density | tesla | T | \(MT^{-2}I^{-1}\) |
| Endoctanes | henry | H | \(L^2MT^{-2}I^{-2}\) |
| Optical flux | lumen | lm | cd·sr |
| Lighting | lux | lx | lm/m² |
| Radiation Activity | becquerel | Bq | s⁻¹ |
| Absorbed dose | gray | Gy | J/kg |
| Equivalent dose | sievert | Sv | J/kg |
| Catalytic activity | katal | kat | mol/s |

---

# 4. proposed canonical profile for TDDT

Within Layer 3 and the common state, the following units must be canonical:

```text
length                    m
area                      m2
volume                    m3
mass                      kg
time_duration             s
timestamp                 ISO-8601 UTC string
angle                     rad
angular_rate              rad/s
temperature_absolute      K
temperature_difference    K
pressure                  Pa
density                   kg/m3
speed                     m/s
acceleration              m/s2
force                     N
torque                    N.m
energy                    J
power                     W
electric_current          A
voltage                   V
resistance                ohm
magnetic_flux_density     T
frequency                 Hz
relative_fraction         1
```

Storage exceptions: * Data like SARG can hold for readability of `deg` or `Wh`, but at the Layer boundary 3 must be converted to `rad` and `J`.

---

# 5. Forced Data Model Converter

Each input value must have at least this metadata:

```json
{
  "value": 90.0,
  "unit": "km/h",
  "quantity_kind": "speed",
  "canonical_unit": "m/s",
  "dimension": "L T^-1",
  "frame": null,
  "reference": null,
  "timestamp": "2026-08-14T13:48:00Z",
  "uncertainty": null,
  "source": "WingMPET",
  "validity": "valid"
}
```

For spatial/vector quantities, the following fields are also mandatory:

```text
frame
axis_order
vertical_positive
crs
datum
vertical_reference
direction_convention
```

---

# 6. Public floors converted

## 6.1 Multiplicative Conversion

\[
\boxed{
y=a\,x
}
\]

- \(x\): The value is per unit of origin.
- \(y\): The value is per destination unit.
- \(a\) is the multiplicative conversion factor between two units of the same dimension.

Example:

\[
v_{m/s}=\frac{1000}{3600}v_{km/h}.
\]

- \(v_{km/h}\): Speed is in km/h.
- \(v_{m/s}\): Speed is in meters per second.

---

## 6.2 conversion affine

\[
\boxed{
y=a\,x+b
}
\]

- \(x\): The value is in the origin scale.
- \(y\): The value is on the destination scale.
- \(a\): The multiplier is the scale.
- \(b\): offset between the sources of two scales.

This class is important for Celsius/Fahrenheit/Kelvin temperatures.

---

## 6.3 Nonlinear Transformation

\[
\boxed{
y=f(x)
}
\]

- \(x\): The value is input.
- \(y\): The value is output.
- \(f\): The nonlinear transformation function defined for that is quantity.

Typical examples: dB linear ratio, fuel economy and reference-dependent conversions.

---

## 6.4 Vector Conversion

\[
\boxed{
\mathbf y=a\,\mathbf x
}
\]

- \(\mathbf x\): The input vector is in the same frame.
- \(\mathbf y\): The output vector is in the same frame.
- \(a\): The scalar unit coefficient is common to components.

If the frame changes, it is no longer just Unit Conversion.

---

# 7. SI prefixes

SI prefixes must be case-sensitive.

| Prefix | Symbol | Multiplier coefficient |
|---|---:|---:|
| quetta | Q | \(10^{30}\) |
| ronna | R | \(10^{27}\) |
| yotta | Y | \(10^{24}\) |
| zetta | Z | \(10^{21}\) |
| exa | E | \(10^{18}\) |
| peta | P | \(10^{15}\) |
| tera | T | \(10^{12}\) |
| giga | G | \(10^{9}\) |
| mega | M | \(10^{6}\) |
| kilo | k | \(10^{3}\) |
| hecto | h | \(10^{2}\) |
| deca | da | \(10^{1}\) |
| deci | d | \(10^{-1}\) |
| centi | c | \(10^{-2}\) |
| milli | m | \(10^{-3}\) |
| micro | µ | \(10^{-6}\) |
| nano | n | \(10^{-9}\) |
| pico | p | \(10^{-12}\) |
| femto | f | \(10^{-15}\) |
| atto | a | \(10^{-18}\) |
| zepto | z | \(10^{-21}\) |
| yocto | y | \(10^{-24}\) |
| ronto | r | \(10^{-27}\) |
| quecto | q | \(10^{-30}\) |

The rule:

\[
\boxed{
x_{base}=10^n x_{prefixed}
}
\]

- \(x_{prefixed}\): The numerical value associated with the prefixed unit.
- \(x_{base}\): The equivalent value per unit is without a prefix.
- \(n\): The power of ten corresponds to the prefix SI.

Example: \(1~\mathrm{kPa}=10^3~\mathrm{Pa}\).

---

# 8. Length

Canonical unit: `m`

| Unit of Origin | Symbol | The value in m | Type of type |
|---|---:|---:|---|
| kilometre | km | 1000 | exact |
| centimetre | cm | 0.01 | exact |
| millimetre | mm | 0.001 | exact |
| micrometre | µm | 1e-6 | exact |
| nanometre | nm | 1e-9 | exact |
| inch | in | 0.0254 | exact |
| international foot | ft | 0.3048 | exact |
| yard | yd | 0.9144 | exact |
| international mile | mi | 1609.344 | exact |
| nautical mile | nmi | 1852 | exact |

General formula:

\[
\boxed{
L_m=k_L L_u
}
\]

- \(L_u\): The length is in unit of origin.
- \(L_m\): The length is in meters.
- \(k_L\): The conversion coefficient of the source unit to the meter.

**Warning:** U.S. survey foot was a different historical unit; for old data it should have explicit metadata and should not be mixed with international foot.

---

# 9. Area of Area

Canonical unit: `m²`

| Unit Unit | The value in m2 |
|---|---:|
| km² | \(10^6\) |
| cm² | \(10^{-4}\) |
| hectare (ha) | 10000 |
| international acre | 4046.8564224 |
| ft² | 0.09290304 |
| in² | 0.00064516 |

\[
\boxed{
A_{m^2}=k_L^2 A_u
}
\]

- \(A_u\): The area is per unit of origin.
- \(A_{m^2}\): The area is in square meters.
- \(k_L\): The corresponding length conversion factor to the meter.

---

# 10. Volume

Canonical unit: `m³`

| Unit Unit | The value in m3 |
|---|---:|
| litre (L) | 0.001 |
| millilitre (mL) | 1e-6 |
| cubic centimetre (cm³) | 1e-6 |
| ft³ | 0.028316846592 |
| in³ | 0.000016387064 |
| US liquid gallon | 0.003785411784 |
| imperial gallon | 0.00454609 |

\[
\boxed{
V_{m^3}=k_V V_u
}
\]

- \(V_u\): The volume is per unit of origin.
- \(V_{m^3}\): Volume is in cubic meters.
- \(k_V\): The conversion factor is the volume.

---

# 11. Mass

Canonical unit: `kg`

| Unit Unit | Amount in kg |
|---|---:|
| tonne (t) | 1000 |
| gram (g) | 0.001 |
| milligram (mg) | 1e-6 |
| microgram (µg) | 1e-9 |
| avoirdupois pound (lb) | 0.45359237 |
| avoirdupois ounce (oz) | 0.028349523125 |
| stone | 6.35029318 |

\[
\boxed{
m_{kg}=k_m m_u
}
\]

- \(m_u\): The mass is per unit of origin.
- \(m_{kg}\): The mass is in kilograms.
- \(k_m\): The conversion factor is mass.

---

# 12. Time and Duration

canonical unit Duration: `s`

| Unit Unit | The value in s |
|---|---:|
| ns | 1e-9 |
| µs | 1e-6 |
| ms | 1e-3 |
| minute | 60 |
| hour | 3600 |
| day | 86400 |

\[
\boxed{
t_s=k_t t_u
}
\]

- \(t_u\): Term is per unit of origin.
- \(t_s\): Duration is in seconds.
- \(k_t\): The conversion factor is time.

**Absolute Date/Time:** The timestamp should be stored in the form of ISO 8601 with offset or `Z`.

Canonical sample:

```text
2026-08-14T13:48:00Z
```

**Rule:** UTC↔Local timezone is not unit conversion; time-reference conversion is.

---

# 13. Angle

Canonical unit: `rad`

\[
\boxed{
\theta_{rad}=\theta_{deg}\frac{\pi}{180}
}
\]

- \(\theta_{deg}\): The angle is in degree.
- \(\theta_{rad}\): The angle is radial.
- \(\pi\): The mathematical constant is pi.

\[
\boxed{
\theta_{deg}=\theta_{rad}\frac{180}{\pi}
}
\]

- \(\theta_{rad}\): The input angle is in radian.
- \(\theta_{deg}\): The output angle is in degree.

Relationships:

```text
1 revolution = 2π rad = 360°
1°           = π/180 rad
1 arcmin     = 1/60°
1 arcsec     = 1/3600°
```

---

# 14. Linear speed

Canonical unit: `m/s`

| Unit Unit | The value in m/s |
|---|---:|
| km/h | 0.277777777777... |
| mph | 0.44704 |
| knot | 0.514444444444... |
| ft/s | 0.3048 |

\[
\boxed{
v_{m/s}=k_v v_u
}
\]

- \(v_u\): Speed is per unit of origin.
- \(v_{m/s}\): Speed is in meters per second.
- \(k_v\): The conversion factor is speed.

---

# 15. Accelerate

Canonical unit: `m/s²`

| Unit Unit | Value in m/s2 |
|---|---:|
| Gal | 0.01 |
| ft/s² | 0.3048 |
| standard gravity \(g_0\) | 9.80665 |

\[
\boxed{
a_{SI}=k_a a_u
}
\]

- \(a_u\): Acceleration is per unit of origin.
- \(a_{SI}\): Acceleration is m/s2.
- \(k_a\): The conversion factor is acceleration.

---

# 16. Angular speed and frequency

Canonical unit angular velocity: `rad/s`  
Canonical Unit Frequency: `Hz`

\[
\boxed{
\omega=\frac{2\pi N}{60}
}
\]

- \(\omega\): The angular velocity is in rad/s.
- \(N\): rpm, rpm, is.

\[
\boxed{
f=\frac{N}{60}
}
\]

- \(f\): The rotational frequency is in Hz.
- \(N\): The rotation speed is in rpm.

---

# 17. Force

Canonical unit: `N`

| Unit Unit | Amount in N |
|---|---:|
| kilogram-force (kgf) | 9.80665 |
| pound-force (lbf) | 4.4482216152605 |
| dyne | 1e-5 |

\[
\boxed{
F_N=k_F F_u
}
\]

- \(F_u\): The force is in the unit of origin.
- \(F_N\): Force is in newton.
- \(k_F\): is the force conversion factor.

---

# 18. Pressure

Canonical unit: `Pa`

| Unit Unit | Amount in Pa |
|---|---:|
| hPa | 100 |
| kPa | 1000 |
| MPa | 1e6 |
| bar | 100000 |
| standard atmosphere (atm) | 101325 |
| torr | \(101325/760\) ≈ 133.322368421 |
| psi | 6894.757293168361 |
| mbar | 100 |

\[
\boxed{
p_{Pa}=k_p p_u
}
\]

- \(p_u\): Pressure is in unit of origin.
- \(p_{Pa}\): The pressure is in pascal.
- \(k_p\): The conversion factor is pressure.

**Warning:** `mmHg`, `inHg` and column-based pressures may have condition-dependent contractual definitions; implementation must specify the exact unit variant in the registry.

---

# 19. Temperature

Absolute temperature canonical unit: `K`

## 19.1 Celsius ↔ Kelvin

\[
\boxed{
T_K=T_C+273.15
}
\]

- \(T_C\): The temperature is in °C.
- \(T_K\): Thermodynamic temperature is K.

\[
\boxed{
T_C=T_K-273.15
}
\]

- \(T_K\): The absolute temperature is Kelvin.
- \(T_C\): The temperature is Celsius.

## 19.2 Fahrenheit ↔ Celsius

\[
\boxed{
T_C=(T_F-32)\frac{5}{9}
}
\]

- \(T_F\): The temperature is in °F.
- \(T_C\): The temperature is in °C.

\[
\boxed{
T_F=T_C\frac{9}{5}+32
}
\]

- \(T_C\): The temperature is in °C.
- \(T_F\): The temperature is in °F.

## 19.3 Fahrenheit ↔ Kelvin

\[
\boxed{
T_K=(T_F+459.67)\frac{5}{9}
}
\]

- \(T_F\): The temperature is in °F.
- \(T_K\): Temperature is in K.

## 19.4 Rankine

\[
\boxed{
T_K=T_R\frac{5}{9}
}
\]

- \(T_R\): The temperature is Rankine.
- \(T_K\): The temperature is Kelvin.

## 19.5 Temperature Difference

\[
\boxed{
\Delta T_K=\Delta T_C
}
\]

- \(\Delta T_K\): The temperature difference is kelvin.
- \(\Delta T_C\): The temperature difference is in degree Celsius.

\[
\boxed{
\Delta T_K=\frac{5}{9}\Delta T_F
}
\]

- \(\Delta T_F\): Temperature difference in Fahrenheit degree.
- \(\Delta T_K\): The temperature difference is kelvin.

**Important rule:** Absolute temperature and quantity-kind temperature difference are different; offset does not apply to temperature difference.

---

# 20. Energy and Work

Canonical unit: `J`

| Unit Unit | Amount in J |
|---|---:|
| kJ | 1000 |
| MJ | 1e6 |
| Wh | 3600 |
| kWh | 3.6e6 |
| thermochemical calorie | 4.184 |
| thermochemical kcal | 4184 |
| electronvolt (eV) | \(1.602176634\times10^{-19}\) |
| ft·lbf | 1.3558179483314004 |

\[
\boxed{
E_J=k_E E_u
}
\]

- \(E_u\): Energy is per unit of origin.
- \(E_J\): Energy is in joule.
- \(k_E\): The conversion factor is energy.

For the SARG:

\[
\boxed{
E_{Wh}=\frac{E_J}{3600}
}
\]

- \(E_J\): Energy is in joule.
- \(E_{Wh}\): Energy is watt-hour.

---

# 21. The power

Canonical unit: `W`

| Unit Unit | Amount in W |
|---|---:|
| kW | 1000 |
| MW | 1e6 |
| mechanical horsepower | 745.69987158227022 |
| metric horsepower (PS) | 735.49875 |
| BTU/h (IT) | About 0.29307107 |

\[
\boxed{
P_W=k_P P_u
}
\]

- \(P_u\): The power is per unit of origin.
- \(P_W\): The power is in watts.
- \(k_P\): is the power conversion factor.

---

# 22. Torque

Canonical unit: `N·m`

| Unit Unit | Value in N·m |
|---|---:|
| lbf·ft | 1.3558179483314004 |
| lbf·in | 0.1129848290276167 |
| kgf·m | 9.80665 |

\[
\boxed{
\tau_{SI}=k_\tau \tau_u
}
\]

- \(\tau_u\): Torque is per unit of origin.
- \(\tau_{SI}\): Torque is in N·m.
- \(k_\tau\): The conversion factor is torque.

**Warning:** N·m is dimensionally equal to J, but has a different quantity-kind; the converter should not convert torque to energy simply because of the next equality.

---

# 23. Density

Canonical unit: `kg/m³`

| Unit Unit | Value in kg/m3 |
|---|---:|
| g/cm³ | 1000 |
| kg/L | 1000 |
| g/L | 1 |
| lb/ft³ | 16.01846337396014 |

\[
\boxed{
\rho_{SI}=k_\rho \rho_u
}
\]

- \(\rho_u\): The density is per unit of origin.
- \(\rho_{SI}\): Density is in kg/m3.
- \(k_\rho\): The conversion factor is density.

---

# 24. Volumetric Dubai

Canonical unit: `m³/s`

| Unit Unit | Value in m3/s |
|---|---:|
| L/s | 0.001 |
| L/min | \(1/60000\) |
| m³/h | \(1/3600\) |
| ft³/min (cfm) | 0.0004719474432 |
| US gal/min | 0.0000630901964 |

\[
\boxed{
\dot V_{SI}=k_{\dot V}\dot V_u
}
\]

- \(\dot V_u\): The volume flow per unit of origin.
- \(\dot V_{SI}\): The volume flow is m3/s.
- \(k_{\dot V}\): The conversion coefficient is volumetric.

---

# 25. Debbie Jeremy

Canonical unit: `kg/s`

\[
\boxed{
\dot m_{SI}=k_{\dot m}\dot m_u
}
\]

- \(\dot m_u\): Debby is a mass per unit of origin.
- \(\dot m_{SI}\): The mass flow is kg/s.
- \(k_{\dot m}\): The conversion coefficient is mass.

Example: `kg/h → kg/s` by dividing by 3600.

---

# 26. Viscosity

## 26.1 Dynamic Viscosity

Canonical unit: `Pa·s`

| Unit Unit | Amount in Pa·s |
|---|---:|
| poise (P) | 0.1 |
| centipoise (cP) | 0.001 |

\[
\boxed{
\mu_{SI}=k_\mu\mu_u
}
\]

- \(\mu_u\): Dynamic viscosity is per unit of origin.
- \(\mu_{SI}\): Viscosity is in Pa·s.
- \(k_\mu\): It is the conversion factor.

## 26.2 kinematic viscosity

Canonical unit: `m²/s`

| Unit Unit | Value in m2/s |
|---|---:|
| stokes (St) | 1e-4 |
| centistokes (cSt) | 1e-6 |

---

# 27. Frequency

Canonical unit: `Hz`

| Unit Unit | Value in Hz |
|---|---:|
| kHz | 1e3 |
| MHz | 1e6 |
| GHz | 1e9 |
| rpm | 1/60 for cycle/s |

\[
\boxed{
f_{Hz}=k_f f_u
}
\]

- \(f_u\): The frequency is per unit of origin.
- \(f_{Hz}\): The frequency is hertz.
- \(k_f\): is the frequency conversion factor.

---

# 28. Electrical quantity

SI canonical:

```text
current        A
charge         C
voltage        V
resistance     ohm
conductance    S
capacitance    F
inductance     H
power          W
energy         J
```

The usual conversion is mainly done by SI prefixes:

\[
\boxed{
X_{SI}=10^n X_{prefix}
}
\]

- \(X_{prefix}\): The quantity is electrical with prefix.
- \(X_{SI}\): The value in the base/derivative unit is without a prefix.
- \(n\): The power of ten corresponds to the prefix.

Example: `mA → A`, `kV → V`, `MΩ → Ω`.

---

# 29. Magnetic quantity

Canonical unit of magnetic flux density: `T`

| Unit Unit | Amount in T |
|---|---:|
| µT | 1e-6 |
| nT | 1e-9 |
| gauss (G) | 1e-4 |

\[
\boxed{
B_T=k_B B_u
}
\]

- \(B_u\): is the magnetic flux density per unit of origin.
- \(B_T\): Magnetic flux density in tesla.
- \(k_B\): The conversion coefficient is the flux density.

For MESA-NAV it is recommended that all magnetometer/maps in `T` or in storage layer in `nT` with explicit metadata be maintained and converted to `T` in internal state.

---

# 30. Light and Radiance

Important Canonical Units:

```text
luminous_flux         lm
illuminance           lx
radiant_power         W
irradiance            W/m2
radiant_energy        J
```

Common conversion example:

```text
1 foot-candle = 10.7639104167097 lx
```

\[
\boxed{
E_{lx}=k_E E_u
}
\]

- \(E_u\): illuminance is in the source unit.
- \(E_{lx}\): Illuminance is in lux.
- \(k_E\): The conversion factor is illuminance.

---

# 31. Radiation and Dosage

| Quantitative | canonical | Common conversion |
|---|---|---|
| activity | Bq | 1 Ci = \(3.7\times10^{10}\) Bq |
| absorbed dose | Gy | 1 rad = 0.01 Gy |
| equivalent dose | Sv | 1 rem = 0.01 Sv |
| exposure | C/kg | 1 R = \(2.58\times10^{-4}\) C/kg |

\[
\boxed{
Q_{SI}=k_Q Q_u
}
\]

- \(Q_u\): The beam quantity in the unit is old.
- \(Q_{SI}\): Quantification is specialized in SI unit.
- \(k_Q\): The conversion factor is the same as the quantity-kind.

---

# 32. Acoustics and Logarithmic Quantities

The dB is not linear unit.

For the power ratio:

\[
\boxed{
L_P=10\log_{10}\left(\frac{P}{P_0}\right)
}
\]

- \(L_P\): The power ratio level is in dB.
- \(P\): The throughput is measured.
- \(P_0\): The power is the reference.

Reverse conversion:

\[
\boxed{
\frac{P}{P_0}=10^{L_P/10}
}
\]

- \(P/P_0\): is the linear ratio of the power.
- \(L_P\) is the logarithmic level in dB.

For field quantities with appropriate conditions:

\[
\boxed{
L_x=20\log_{10}\left(\frac{x}{x_0}\right)
}
\]

- \(L_x\): The logarithmic level of the quantity is field.
- \(x\): The quantity value is field.
- \(x_0\): The reference value is the same as the quantity.

**Rule:** Conversion of dB without `reference quantity` is prohibited.

---

# 33. Digital Information

According to IEC 80000-13, there should be a difference between decimal SI prefixes and IEC binary prefixes.

## 33.1 Tender

```text
1 kbit = 1000 bit
1 Mbit = 1000^2 bit
1 Gbit = 1000^3 bit
1 kB   = 1000 byte
1 MB   = 1000^2 byte
1 GB   = 1000^3 byte
```

## 33.2 Binary

```text
1 KiB = 2^10 byte = 1024 byte
1 MiB = 2^20 byte
1 GiB = 2^30 byte
1 TiB = 2^40 byte
1 PiB = 2^50 byte
1 EiB = 2^60 byte
```

\[
\boxed{
N_{byte}=2^n N_{binary}
}
\]

- \(N_{binary}\) is the number of prefixed binary units.
- \(N_{byte}\): The number is byte.
- \(n\): Binary exponent is Ki/Mi/Gi/...

**Rule:** `MB` and `MiB` are never synonymous.

---

# 34. Percentage, ppm and quantities with unit one

Canonical unit: `1`

\[
\boxed{
x_{fraction}=\frac{x_{\%}}{100}
}
\]

- \(x_{\%}\): The value is percent.
- \(x_{fraction}\): The fraction is dimensionless.

\[
\boxed{
x_{fraction}=10^{-6}x_{ppm}
}
\]

- \(x_{ppm}\): The amount of parts per million.
- \(x_{fraction}\): The fraction is corresponding.

\[
\boxed{
x_{fraction}=10^{-9}x_{ppb}
}
\]

- \(x_{ppb}\): The amount of parts per billion.
- \(x_{fraction}\): The fraction is corresponding.

**Warning:** `ppm` must specify mass, molar or volume ratio. Convert ppm to mg/L without sufficient density/composition is not allowed.

---

# 35. Relative humidity

If saved to a percentage:

\[
\boxed{
RH_{fraction}=\frac{RH_{\%}}{100}
}
\]

- \(RH_{\%}\): Relative humidity is in percent.
- \(RH_{fraction}\): Relative humidity is the ratio of 0 to 1.

Converting RH to absolute humidity, specific humidity or mixing ratio **Unit conversion is not simple** and requires thermodynamic model, temperature and pressure.

---

# 36. Wind speed and wind direction

Wind speed becomes `m/s` like any other speed.

For the meteorological direction, the angle represents the direction the wind is coming from**; this is a semantic convention, not simply unit.

If \(\theta_{met}\) is the clockwise meteorological angle from North:

\[
\boxed{
u_E=-V\sin\theta_{met}
}
\]

- \(u_E\): The eastern component is wind speed.
- \(V\): The size is the wind speed.
- \(\theta_{met}\): Weather direction of wind is from the north and clockwise.

\[
\boxed{
v_N=-V\cos\theta_{met}
}
\]

- \(v_N\): The northern component is wind speed.
- \(V\): The size is the wind speed.
- \(\theta_{met}\): The meteorological direction is FROM.

**Rule:** Unit converter can do `deg↔rad` and `knot↔m/s`, but `FROM↔TO` must be done by `WindConventionAdapter`.

---

# 37. Wind derivatives

canonical:

```text
wind velocity                 m/s
spatial wind gradient         1/s
partial time derivative       m/s2
material derivative           m/s2
```

Gradient:

\[
\boxed{
\frac{\partial u}{\partial x}
\sim
\frac{m/s}{m}
=
s^{-1}
}
\]

- \(u\): The component is wind speed.
- \(x\): The coordinates are spatial.
- \(\partial u/\partial x\): The spatial gradient is the wind speed.

The time derivative:

\[
\boxed{
\frac{\partial u}{\partial t}
\sim
\frac{m/s}{s}
=
m/s^2
}
\]

- \(t\): It is time.
- \(\partial u/\partial t\): The temporal derivative is wind speed.

---

# 38. Geographic coordinates and CRS

The degree↔radian conversion is a unit conversion; but:

```text
EPSG:4326 ↔ EPSG:32613
WGS84 ↔ projected CRS
geodetic ↔ local ENU/NED
datum transformation
```

**Unit conversions are not.**

According to ISO 19111, CRS includes the definition of reference system, coordinate system, axis, direction and unit.

The rule of execution:

\[
\boxed{
\mathbf r_{target}
=
\mathcal T_{CRS}
(
\mathbf r_{source};
CRS_s,CRS_t
)
}
\]

- \(\mathbf r_{source}\): The coordinates are in the origin CRS.
- \(\mathbf r_{target}\): The coordinates are in the destination CRS.
- \(CRS_s\) is the source coordinate reference system.
- \(CRS_t\) is the destination coordinate reference system.
- \(\mathcal T_{CRS}\): The geodetic/projection conversion operation is valid.

**Rule:** UnitConverter must reject this request and refer to `CRSAdapter`.

---

# 39. NED and ENU

NED↔ENU is the frame conversion, not the unit.

\[
\boxed{
\mathbf v_{ENU}
=
\begin{bmatrix}
0&1&0\\
1&0&0\\
0&0&-1
\end{bmatrix}
\mathbf v_{NED}
}
\]

- \(\mathbf v_{NED}\): The vector is in the North-East-Down framework.
- \(\mathbf v_{ENU}\): The vector is in the East-North-Up framework.
- Middle Matrix: The axis transformation between two local frames.

**Rule:** The unit converter converts only the unit size of the components; FrameAdapter must apply the above matrix.

---

# 40. MSL, AGL and local elevation

This is reference transformation, not unit conversion.

\[
\boxed{
h_{AGL}=h_{MSL}-h_{ground,MSL}
}
\]

- \(h_{AGL}\): The elevation above ground is local.
- \(h_{MSL}\): The height of the point is relative to the average sea level.
- \(h_{ground,MSL}\): The ground surface elevation of the DEM is relative to the MSL.

For the MESA NED:

\[
\boxed{
h_{MSL}=h_0-p_D
}
\]

- \(h_0\): The source reference height is relative to MSL.
- \(p_D\): The Down component is the position in the NED.
- \(h_{MSL}\): The corresponding height is relative to MSL.

---

# 41. logarithmic pressure and logarithmic ratios

The logarithm of a dimensioned value should not be defined without normalization.

\[
\boxed{
p_{\log}=
\ln\left(\frac{p}{p_{ref}}\right)
}
\]

- \(p\): Physical pressure is in Pa.
- \(p_{ref}\): The reference pressure is with the same unit.
- \(p_{\log}\): The logarithmic ratio is dimensionless.

**rule:** `pressure_map_ln [Pa]` is invalid; the log-ratio output must have unit=`1`.

---

# 42. Air density of pressure and temperature

This is not a unit conversion, but it is necessary to prevent the number conversion error in Climate↔Wing.

\[
\boxed{
\rho=\frac{p}{R_d T_v}
}
\]

- \(\rho\): Air density is in kg/m3.
- \(p\): Pressure is in Pa.
- \(R_d\) is the special constant of dry air in J/(kg·K).
- \(T_v\): The virtual temperature is in K.

**Rule:** Temperature must be converted to K °C before using.

---

# 43. uncertainy in unit conversion

## 43.1 Conversion with Precision Multiplier

If:

\[
y=a x
\]

and \(a\) is exact:

\[
\boxed{
u_y=|a|u_x
}
\]

- \(u_x\): Uncertainty is the standard input value.
- \(u_y\): Uncertainty is the standard output value.
- \(a\): The conversion factor is accurate.

## 43.2 Nonlinear Function

\[
\boxed{
u_y\approx
\left|
\frac{df}{dx}
\right|
u_x
}
\]

- \(f\): The conversion function is nonlinear.
- \(df/dx\): Conversion sensitivity is relative to input.
- \(u_x\): Uncertainty is input.
- \(u_y\): Uncertainty is the approximate output.

## 43.3 vector covariance

\[
\boxed{
P_y=J P_x J^T
}
\]

- \(P_x\): The covariance matrix is input.
- \(P_y\): The covariance matrix is output.
- \(J\): Jacobian is the conversion.
- \(J^T\): Transpose is the Jacobian matrix.

To convert just units with a \(a\) multiplier:

\[
\boxed{
P_y=a^2 P_x
}
\]

- \(a\): The multiplier is the unit.
- \(P_x\): Covariance is in the unit of origin.
- \(P_y\): covariance is in the destination unit.

---

# 44. Rounding up and meaningful figures

1. The exact coefficients must not be truncate before the calculation ends.
2. Conversion should not add dummy accuracy.
3. Rounding should be done at the last serialization stage.
4. Uncertainty should determine the number of meaningful digits output.
5. The raw value and the converted value can be tracked in the audit log.

---

# 45. Unit parser rules

The converter must be:

- Differentiate uppercase and lowercase letters in SI symbols: `m` ≠ `M`.
- Accept `min` for minute; `m` is only metre.
- `K` is defined as Kelvin, not as Degree K.
- `°C` detects Celsius temperature and `C` coulomb.
- `Pa` is pressure and `pA` is picoampere.
- Detect `T` tesla and fix tera only in combination with another unit.
- Keep `N·m` torque and not make it automatic to `J` semantic change.
- Keep `Hz` cycle/s and `rad/s` angular velocity separate as quantity-kind.
- `kg` is the base unit of mass; the prefix on the kilogram is handled specifically.
- Unicode and ASCII normalize valid aliases: `µ` and `u` for micro input if needed, but canonical output must be standard.
- Parse slash, expose and multiplication: `m/s2`, `m/s^2`, `m·s^-2`.
- Reject ambiguous units without metadata.

---

# 46. UCUM for machine coding

ISO/IEC 80000 defines the scientific/engineering language of units; for APIs and JSON/CSV/FMUs files, internal registry is recommended to use syntax and semantics **UCUM**.

Common examples:

```text
m
kg
s
K
Pa
m/s
m/s2
rad
Hz
N
J
W
V
A
T
```

Rule:** Display symbol and machine code are two separate fields:

```json
{
  "display_unit": "m/s²",
  "unit_code": "m/s2"
}
```

---

# 47. Time standard in TDDT

The two times must be separate:

```text
timestamp_utc       ISO-8601
mission_elapsed_s   SI second
```

\[
\boxed{
t_{mission}=t_{UTC}-t_{epoch}
}
\]

- \(t_{UTC}\): The current timestamp is on the UTC time line.
- \(t_{epoch}\): The start time of the mission is on the same timeline.
- \(t_{mission}\): The time elapsed is in s.

**Warning:** timezone, leap-second handling, and calendar representation are the TimeBaseAdapter issue.

---

# 48. Transducer output contract

Sample:

```json
{
  "input": {
    "value": 100.0,
    "unit": "kn",
    "quantity_kind": "speed"
  },
  "output": {
    "value": 51.44444444444444,
    "unit": "m/s",
    "quantity_kind": "speed"
  },
  "conversion": {
    "class": "multiplicative",
    "factor": 0.5144444444444444,
    "offset": 0.0,
    "factor_exact": true,
    "standard_basis": [
      "SI",
      "ISO 80000-3",
      "BIPM SI Brochure"
    ]
  }
}
```

---

# 49. General algorithm of converter

```text
1. The amount and unit  parse Ken.
2. quantity_kind  resolve Ken.
3. unit the Door registry Search.
4. dimension source the Extractor.
5. canonical unit for quantity_kind Find it.
6. dimension Compare the destination.
7. If dimension It is incompatible -> REJECT.
8. If semantic reference It is different -> ROUTE TO SPECIALIZED ADAPTER.
9. conversion class Designate it:
      multiplicative
      affine
      nonlinear/logarithmic
10. Convert the amount.
11. uncertainty/covariance Turn it over.
12. canonical unit and metadata Register a New Domain.
13. audit record Build.
```

---

# 50. Suggested Error Codes

```text
UNIT_UNKNOWN
UNIT_AMBIGUOUS
QUANTITY_UNKNOWN
QUANTITY_MISMATCH
DIMENSION_MISMATCH
OFFSET_UNIT_NOT_ALLOWED
REFERENCE_REQUIRED
FRAME_MISMATCH
CRS_MISMATCH
DATUM_MISMATCH
VERTICAL_REFERENCE_MISMATCH
DIRECTION_CONVENTION_MISMATCH
TIME_REFERENCE_MISMATCH
LOG_REFERENCE_MISSING
OUT_OF_DOMAIN
NONFINITE_VALUE
UNCERTAINTY_INVALID
```

---

# 51. Isolating Unit Converter from Other Adapters

The correct architecture:

\[
\boxed{
Raw\ Data
\rightarrow
UnitConverter
\rightarrow
SemanticAdapters
\rightarrow
Canonical\ Layer3
}
\]

- `UnitConverter`: Convert SI/ISO units.
- `FrameAdapter`: NED↔ENU/body↔navigation.
- `CRSAdapter`: WGS84↔UTM/projected/local.
- `VerticalReferenceAdapter`: MSL↔AGL↔Down.
- `TimeBaseAdapter`: UTC/local/forecast/FMI time.
- `WindConventionAdapter`: FROM↔TO and angle↔ vector.
- `LogQuantityAdapter`: pressure ratio/log levels.
- `DataSemanticAdapter`: Difference between current state, prior, reference and truth.

---

# 52. Direct mapping of known TDDT inconsistencies

| Inconsistency | Correct converter |
|---|---|
| °C Climate ↔ K Wing | UnitConverter |
| deg ↔ rad | UnitConverter |
| J ↔ Wh | UnitConverter |
| knot/km/h ↔ m/s | UnitConverter |
| hPa/bar/psi ↔ Pa | UnitConverter |
| nT/µT/G ↔ T | UnitConverter |
| wind derivative m/s² | Unit/schema validation |
| NED ↔ ENU | FrameAdapter |
| heading NED ↔ Wing ENU ψ | HeadingConventionAdapter |
| WGS84 ↔ EPSG:32613 | CRSAdapter |
| MSL ↔ AGL | VerticalReferenceAdapter |
| meteorological FROM ↔ vector TO | WindConventionAdapter |
| UTC ↔ local/FMI elapsed | TimeBaseAdapter |
| pressure Pa ↔ log ratio | LogQuantityAdapter |

---

# 53. Required Tests

## 53.1 Detailed Tests

```text
1 km             -> 1000 m
1 in             -> 0.0254 m
1 ft             -> 0.3048 m
1 nmi            -> 1852 m
1 lb             -> 0.45359237 kg
1 h              -> 3600 s
180 deg          -> pi rad
90 km/h          -> 25 m/s
100 knot         -> 51.444444444444... m/s
1 bar            -> 100000 Pa
1 atm            -> 101325 Pa
25 degC          -> 298.15 K
32 degF          -> 273.15 K
1 Wh             -> 3600 J
1 kWh            -> 3.6e6 J
1 gauss          -> 1e-4 T
1 cP             -> 1e-3 Pa.s
1 cSt            -> 1e-6 m2/s
1 rpm            -> pi/30 rad/s
1 KiB            -> 1024 byte
1 MB             -> 1000000 byte
```

## 53.2 Test Disadvantage

```text
m -> s                         REJECT
N.m torque -> J energy         REJECT unless semantic conversion explicitly requested
deg geographic -> metre        REJECT; CRS transform required
NED vector -> ENU vector       ROUTE FrameAdapter
MSL -> AGL                     ROUTE VerticalReferenceAdapter
dB -> linear                   REJECT if reference missing
ppm -> mg/L                    REJECT if physical basis/density missing
Cel absolute -> delta Cel      REJECT if quantity_kind not explicit
```

---

# 54. Examples of TDDT

## 54.1 Climate → WingMPET

Input:

```text
temperature_local = 20 degC
surface_pressure  = 900 hPa
wind_speed        = 36 km/h
```

Canonical output:

```text
temperature = 293.15 K
pressure    = 90000 Pa
wind_speed  = 10 m/s
```

## 54.2 WingMPET → SARG

The canonical Layer 3 input:

```text
energy_used = 720000 J
heading     = 1.57079632679 rad
```

storage SARG:

```text
energy_used_wh   = 200 Wh
heading_deg      = 90 deg
```

## 54.3 Magnetometer

Input:

```text
B = 50 microtesla
```

Output:

```text
B = 5e-5 T
```

---

# 55. Requirements of FMI/FMU

For each variable in `modelDescription.xml`:

1. `unit` must be compatible with the physical meaning of the variable.
2. `displayUnit` canonical canonical, but `unit` canonical must be specified.
3. The derivative must have the correct derived unit.
4. The log variable must be unit=`1` unless there is another explicit definition.
5. The frame is recorded in the contract name/annotation.
6. UnitConverter is implemented in the wrapper Layer 3, not in the form of a hidden change of the FMU’s internal state.
7. Validation should check dimension and quantity-kind.

---

# 56. Variable naming policy

The unit extension is only useful when it reduces ambiguity:

```text
altitude_msl_m
altitude_agl_m
temperature_k
pressure_pa
energy_j
energy_wh
heading_rad
heading_deg
wind_speed_ms
wind_acc_ms2
magnetic_flux_density_t
```

But metadata unit is still required; the column name does not take the place of unit metadata.

---

# 57. canonical policy for CRP/SARG files

CRP/SARG may have readable units for portability, but metadata must include:

```json
{
  "unit_system": "SI/ISO-80000",
  "distance_unit": "m",
  "speed_unit": "m/s",
  "pressure_unit": "Pa",
  "temperature_unit": "K",
  "angle_unit": "rad",
  "energy_unit": "J"
}
```

If maintained due to backward compatibility `deg` or `Wh`:

```json
{
  "storage_angle_unit": "deg",
  "canonical_angle_unit": "rad",
  "storage_energy_unit": "Wh",
  "canonical_energy_unit": "J"
}
```

---

# 58. Internal Registry of Units

Each entry must have at least one such structure:

```json
{
  "symbol": "km/h",
  "quantity_kind": "speed",
  "dimension": [1, 0, -1, 0, 0, 0, 0],
  "canonical_unit": "m/s",
  "conversion_class": "multiplicative",
  "scale": 0.2777777777777778,
  "offset": 0.0,
  "exact": true,
  "aliases": ["kmph", "kph"],
  "status": "accepted_input"
}
```

The dimension vector is in order:

```text
[L, M, T, I, Θ, N, J]
```

---

# 59. Data security and integrity rules

1. The unknown conversion should not be guessed.
2. The empty unit for the dimensioned quantity must be invalid.
3. The value of `NaN/Inf` must be managed as per the FMU/DataSet contract.
4. The conversion factors defined in exact must be maintained as rational/decimal exact.
5. Each conversion must be auditable.
6. The source unit and canonical unit are both stored in provenance.
7. Changing the unit should not cause the frame/reference/semantics to change.
8. Schema version is mandatory for registry.

---

# 60. Final Proposed Contract

\[
\boxed{
\mathcal U(x,u,q)
=
(x_{SI},u_{SI},q)
}
\]

- \(\mathcal U\): The unit converter function is universal.
- \(x\): The value is input.
- \(u\): The unit is input.
- \(q\): The quantity type is physical.
- \(x_{SI}\): The normalized value is in SI.
- \(u_{SI}\): The canonical unit corresponds.

Credit bet:

\[
\boxed{
\dim(u)=\dim(u_{SI})
\quad\land\quad
kind(u)=kind(u_{SI})
}
\]

- \(\dim(u)\): The physical dimension is the unit of origin.
- \(\dim(u_{SI})\): The physical dimension is the destination unit.
- \(kind(u)\): The quantity type is the unit of origin.
- \(kind(u_{SI})\): Quantity type is the destination unit.

If the condition is not met:

\[
\boxed{
Conversion=REJECT
}
\]

---

# 61. Official Sources

> This document does not reproduce the text of copyrighted standards; it only provides an independent execution contract on the basis of scope, general principles, accepted units, and conversion factors of the public/defined.

1. BIPM, **The International System of Units (SI), 9th edition, updated 2026**  
   https://www.bipm.org/en/publications/si-brochure

2. BIPM, **SI Prefixes**  
   https://www.bipm.org/en/measurement-units/si-prefixes

3. ISO, **ISO 80000-1:2022 — Quantities and units — Part 1: General**  
   https://www.iso.org/standard/76921.html

4. ISO, **ISO 80000-2:2019 — Part 2: Mathematics**  
   https://www.iso.org/standard/64973.html

5. ISO, **ISO 80000-3:2019 — Part 3: Space and time**  
   https://www.iso.org/standard/64974.html

6. ISO, **ISO 80000-4:2019 — Part 4: Mechanics**  
   https://www.iso.org/standard/64975.html

7. ISO, **ISO 80000-5:2019 — Part 5: Thermodynamics**  
   https://www.iso.org/standard/64976.html

8. IEC, **IEC 80000-6:2022 — Part 6: Electromagnetism**  
   https://webstore.iec.ch/en/publication/60010

9. ISO, **ISO 80000-7:2019 — Part 7: Light and radiation**  
   https://www.iso.org/standard/64977.html

10. ISO, **ISO 80000-8:2020 — Part 8: Acoustics**  
    https://www.iso.org/standard/64978.html

11. ISO, **ISO 80000-9:2019 — Part 9: Physical chemistry and molecular physics**  
    https://www.iso.org/standard/64979.html

12. ISO, **ISO 80000-10:2019 — Part 10: Atomic and nuclear physics**  
    https://www.iso.org/standard/64980.html

13. ISO, **ISO 80000-11:2019 — Part 11: Characteristic numbers**  
    https://www.iso.org/standard/64982.html

14. ISO, **ISO 80000-12:2019 — Part 12: Condensed matter physics**  
    https://www.iso.org/standard/63480.html

15. IEC, **IEC 80000-13:2025 — Part 13: Information science and technology**  
    https://products.iec.ch/view/pub/87379

16. ISO, **ISO 8601-1:2019 — Date and time — Representations for information interchange**  
    https://www.iso.org/standard/70907.html

17. ISO, **ISO 19111:2019 — Geographic information — Referencing by coordinates**  
    https://www.iso.org/standard/74039.html

18. ISO, **ISO 6709:2022 — Standard representation of geographic point location by coordinates**  
    https://www.iso.org/standard/75147.html

19. OGC, **Well-known text representation of coordinate reference systems**  
    https://docs.ogc.org/is/18-010r7/18-010r7.html

20. UCUM, **The Unified Code for Units of Measure**  
    https://ucum.org/ucum

21. NIST, **Guide to SI — Conversion Factors**  
    https://www.nist.gov/pml/special-publication-811

22. NIST, **Handbook 44 — Appendix C, General Tables of Units of Measurement, 2026**  
    https://www.nist.gov/document/2026-nist-handbook-44-appendix-c

---

# 62. Final result

For TDDT, the unit standard must have a single reference:

\[
\boxed{
ISO/IEC\ 80000
+
SI(BIPM)
\rightarrow
Canonical\ Unit\ Registry
\rightarrow
UnitConverter
}
\]

And the overall pipeline:

\[
\boxed{
Raw\ Twin/Data\ Values
\rightarrow
Unit\ Normalization
\rightarrow
Frame/CRS/Reference\ Adaptation
\rightarrow
Canonical\ Layer3\ State
}
\]

This separation prevents errors such as `°C↔K`, `deg↔rad`, `J↔Wh`, `m/s↔m/s²`, `Pa↔log-ratio`, `NED↔ENU`, or `WGS84↔UTM` from being incorrectly placed in a single class of "conversion".

** The Final Principle:**  
Each quantity must have `value + quantity_kind + unit + semantics + provenance`; the unit transformation only changes `value/unit` and should not disguise the meaning or physical reference of the data.

---

# Version 2.0 plugin — Aeronautical Normalization and Conversions

> **Version Retention Rule:** All content of the 1.0 version is kept above without deletion. This plugin only adds specialized aviation, navigation, coordinate frameworks, altitude reference, Air Data, wind, attitude and navigation time to the previous contract.

> **Architectural Rule:** Items such as `NED↔ENU`, `FRD↔FLU`, `WGS84↔ECEF/UTM`, `MSL↔AGL`, `True↔Magnetic`, `IAS↔CAS↔EAS↔TAS` and `QNH/QFE/QNE` are not all simple "unit conversions". They must be implemented after UnitConverter and in their specialized adapter.

---

# 63. Aeronautical scope and reference hierarchy

For aviation application, the following executive hierarchy is added to the document:

```text
SI / ISQ / ISO-IEC 80000       -> Unit Unit canonical
ICAO Annex 5                   -> Aviation Accepted Operating Units
ISO 2533 / ICAO Doc 7488       -> Standard atmosphere and Air Data
ISO 19111 / ISO 6709           -> CRS and display geographical coordinates
ISO 1151 family                -> Flight Dynamics Concepts and Vocabulary
WGS 84 + EPSG definitions      -> datum/ellipsoid/coordinate operations
Project Twin Contract          -> frame, sign, datum, vertical reference, provenance
```

**Rule:** If the aeronautical operating standard accepts a non-SI unit such as `ft`, `NM` or `kt`, its storage or display is permitted; however, the internal canonical Layer 3 remains SI unless there is another explicit contract.

---

# 64. canonical semantic package for an aeronautical quantity

Any aeronautical value in addition to `value` and `unit` should have sufficient semantic metadata:

```json
{
  "value": 120.0,
  "unit": "kt",
  "quantity_kind": "true_airspeed",
  "canonical_unit": "m/s",
  "frame": "ENU",
  "axis_order": ["E", "N", "U"],
  "vertical_positive": "up",
  "crs": null,
  "horizontal_datum": "WGS84",
  "vertical_reference": "MSL",
  "angle_reference": "true_north",
  "angle_positive": "clockwise",
  "direction_convention": "TO",
  "time_reference": "UTC",
  "timestamp": "2026-08-14T14:24:00Z",
  "source": "TwinName",
  "uncertainty": null,
  "validity": "valid"
}
```

Rule: * A specialized adapter is only allowed to convert if the metadata necessary for the same conversion exists.

---

# 65. Common aviation operating units

This table is an aviation profile on the public registry of version 1.

| Quantitative | Common Entrance Unit | Canonical Interior | Conversion |
|---|---|---|---|
| Height / Length | ft | m | `1 ft = 0.3048 m` exact |
| Horizontal distance | NM/nmi | m | `1 NM = 1852 m` exact |
| Speed | kt/kn | m/s | `1 kt = 1852/3600 m/s` exact |
| Rate of Climbing/Nazul | ft/min | m/s | `1 ft/min = 0.00508 m/s` exact |
| Altimeter pressure | hPa | Pa | `1 hPa = 100 Pa` exact |
| Altimeter pressure | inHg conventional | Pa | `1 inHg ≈ 3386.389 Pa` |
| Angle | deg | rad | `rad = deg × π/180` |
| Rate of angle | deg/s | rad/s | `rad/s = deg/s × π/180` |
| Force of thrust | lbf | N | the General Force Registry |
| the Power | hp | W | the Public Registry |
| Crime | lb | kg | the General Crime Registry |
| Fuel Volume | US gal / L | m³ | General Registry Volume |
| Mach | 1 | 1 | Dimensionless quantity; dependent on the speed of sound |

For the climbing rate:

\[
\boxed{
V_{z,m/s}=0.00508\,V_{z,ft/min}
}
\]

- \(V_{z,ft/min}\): Vertical rate is in feet per minute.
- \(V_{z,m/s}\): The vertical rate is in meters per second.
- `0.00508`: The exact coefficient derived from `0.3048/60`.

**Rule:** `Mach` is not a unit of speed; it is a dimensionless ratio and should not be converted to `m/s` with a fixed coefficient.

---

# 66. Full NED conversion ↔ ENU for aeronautical data

The 39 section of the 1 version is retained and is completed for aviation use as follows.

Conversion Matrix:

\[
\boxed{
\mathbf T_{ENU\leftarrow NED}=
\begin{bmatrix}
0&1&0\\
1&0&0\\
0&0&-1
\end{bmatrix}
}
\]

For each polar vector such as local position, velocity, acceleration and wind:

\[
\boxed{
\mathbf x_{ENU}=\mathbf T_{ENU\leftarrow NED}\mathbf x_{NED}
}
\]

- \(\mathbf x_{NED}\): Vector is on North-East-Down axes.
- \(\mathbf x_{ENU}\): Same physical vector on East-North-Up axes.
- \(\mathbf T_{ENU\leftarrow NED}\): The matrix is the constant era between two local frames.

In the form of a component:

```text
E = E_NED
N = N_NED
U = -D
```

Or by explicitly ordering the `[N,E,D]` input:

```text
[N,E,D] -> [E,N,-D]
```

The reverse transformation has the same matrix:

\[
\boxed{
\mathbf T_{NED\leftarrow ENU}=\mathbf T_{ENU\leftarrow NED}^{T}
=\mathbf T_{ENU\leftarrow NED}
}
\]

## 66.1 Conversion covariance

\[
\boxed{
\mathbf P_{ENU}
=
\mathbf T\mathbf P_{NED}\mathbf T^T
}
\]

- \(\mathbf P_{NED}\): Covariance is vector in NED.
- \(\mathbf P_{ENU}\): The corresponding covariance is in ENU.
- \(\mathbf T\): The transformation matrix is NED↔ENU.

## 66.2 Wind Gradient Tensor Conversion

If:

\[
G_{ij}=\frac{\partial v_i}{\partial x_j}
\]

Then it will be:

\[
\boxed{
\mathbf G_{ENU}=\mathbf T\mathbf G_{NED}\mathbf T^T
}
\]

- \(\mathbf G_{NED}\): The velocity gradient tensor is in the NED.
- \(\mathbf G_{ENU}\): The tensor is the velocity gradient in ENU.
- \(\mathbf T\): is the frame conversion.

## 66.3 transforms attitude by changing navigation frame

If the body frame remains constant:

\[
\boxed{
\mathbf R_b^{ENU}=\mathbf T_{ENU\leftarrow NED}\mathbf R_b^{NED}
}
\]

- \(\mathbf R_b^{NED}\): The era is from body to NED.
- \(\mathbf R_b^{ENU}\): The era is from the same body to ENU.

**Critical Rule:** Quaternion is not converted by simply switching `x/y/z` components; first the rotation matrix/frame composition is performed and then the quaternion is extracted by destination convention.

---

# 67. Body Frame Aeronautical FRD ↔ FLU

In many flight models, the body frame is `FRD = Forward-Right-Down`. In many robotic systems, `FLU = Forward-Left-Up` is used.

\[
\boxed{
\mathbf T_{FLU\leftarrow FRD}
=
\begin{bmatrix}
1&0&0\\
0&-1&0\\
0&0&-1
\end{bmatrix}
}
\]

\[
\boxed{
\mathbf v_{FLU}
=
\mathbf T_{FLU\leftarrow FRD}\mathbf v_{FRD}
}
\]

- \(\mathbf v_{FRD}\): Vector is in body frame with Forward-Right-Down axes.
- \(\mathbf v_{FLU}\): Same vector as in Forward-Left-Up.

For the covariance:

\[
\boxed{
\mathbf P_{FLU}=\mathbf T\mathbf P_{FRD}\mathbf T^T
}
\]

**Rule:** `FRD↔FLU` should apply to IMU, force, acceleration, relative airspeed, gyroscope rates and moments as the same frame convention.

---

# 68. Geodetic WGS84 ↔ ECEF ↔ Local ENU/NED

These conversions are CRS/frame transformation and are not implemented in UnitConverter.

## 68.1 WGS84 geodetic → ECEF

For \(\varphi\) geodetic latitude, \(\lambda\) longitude, \(h\) ellipsoidal height, \(a\) large half axis and \(e^2\) center exit square:

\[
\boxed{
N(\varphi)=
\frac{a}{\sqrt{1-e^2\sin^2\varphi}}
}
\]

- \(N(\varphi)\): The radius of curvature is prime vertical.
- \(a\): The large half axis is ellipsoid.
- \(e^2\): The exit square is from the center of the ellipsoid.
- \(\varphi\): The width is geodetic.

\[
\boxed{
X=(N+h)\cos\varphi\cos\lambda
}
\]

\[
\boxed{
Y=(N+h)\cos\varphi\sin\lambda
}
\]

\[
\boxed{
Z=\left[N(1-e^2)+h\right]\sin\varphi
}
\]

- \(X,Y,Z\): Earth-Centered Earth-Fixed coordinates are in meters.
- \(h\): Ellipsoidal height is in meters.
- \(\lambda\): It is longitude.

**Rule:** \(\varphi\) and \(\lambda\) must be converted to rad before being used in trigonometric functions.

## 68.2 ECEF difference → ENU in an origin

For origin with \((\varphi_0,\lambda_0)\):

\[
\boxed{
\begin{bmatrix}
E\\N\\U
\end{bmatrix}
=
\mathbf R_{ENU\leftarrow ECEF}
\begin{bmatrix}
\Delta X\\\Delta Y\\\Delta Z
\end{bmatrix}
}
\]

Which:

\[
\boxed{
\mathbf R_{ENU\leftarrow ECEF}
=
\begin{bmatrix}
-\sin\lambda_0 & \cos\lambda_0 & 0\\
-\sin\varphi_0\cos\lambda_0 & -\sin\varphi_0\sin\lambda_0 & \cos\varphi_0\\
\cos\varphi_0\cos\lambda_0 & \cos\varphi_0\sin\lambda_0 & \sin\varphi_0
\end{bmatrix}
}
\]

- \(\Delta X,\Delta Y,\Delta Z\): The ECEF difference is the point relative to origin.
- \(E,N,U\): Local coordinates are tangent frame.
- \(\varphi_0,\lambda_0\): Width and length are origin.

The NED is then constructed from the ENU with the 66 segment matrix.

Rule:** The WGS84↔UTM transformation must be performed by a geodetic engine valid with a specified CRS and operation; its transformation must not be approximated by multiplying a constant coefficient.

---

# 69. Height References: Ellipsoidal ↔ Orthometric/MSL ↔ AGL ↔ Down

The 40 section of the 1 version is retained and the following fuller chain is added to it.

## 69.1 Ellipsoidal height ↔ orthometric height

With the common convention of geoid undulation:

\[
\boxed{
H=h-N_g
}
\]

And the reverse:

\[
\boxed{
h=H+N_g
}
\]

- \(h\): Ellipsoidal height relative to the reference ellipsoid.
- \(H\): orthometric height is relative to geoid/vertical datum.
- \(N_g\): geoid undulation with convention is \(N_g=h-H\).

*rule:** The expression `MSL` must be mapped to a specified vertical datum/geoid model in metadata; `MSL` without datum/model is not enough for an accurate conversion.

## 69.2 MSL/orthometric ↔ AGL

\[
\boxed{
H_{AGL}=H_{aircraft}-H_{terrain}
}
\]

- \(H_{AGL}\): Airplane height above local ground.
- \(H_{aircraft}\) is the orthometric/MSL height of the aircraft.
- \(H_{terrain}\): The height of the ground is of the same vertical datum.

The aircraft and the DEM must share a vertical reference, otherwise the vertical datum transformation must be performed first.

## 69.3 NED Down ↔ altitude

If origin has a height \(H_0\) and `Down` is positive downward:

\[
\boxed{
H=H_0-p_D
}
\]

- \(H_0\): The origin height is selected in the vertical reference.
- \(p_D\): Displacement Down relative to origin.
- \(H\): The point height is at the same vertical reference.

## 69.4 Height Barrier

If the height of the building/barrier is stored as AGL:

\[
\boxed{
H_{top,MSL}=H_{ground,MSL}+h_{obstacle,AGL}
}
\]

- \(H_{top,MSL}\): Height is the highest barrier point relative to MSL/vertical datum.
- \(H_{ground,MSL}\): The height of the ground is below the barrier.
- \(h_{obstacle,AGL}\): The height of the barrier is relative to the ground level.

---

# 70. Height pressure, QNH/QFE/QNE and Flight Level

This is the AirData/VerticalReferenceAdapter section, not UnitConverter.

## 70.1 Three common reference altimeter

```text
QNH  -> pressure setting that altimeter the U S altitude In relation to MSL It draws near.
QFE  -> pressure setting Local aerodrome/reference datum; altimeter in datum It reads almost zero.
QNE  -> standard pressure 1013.25 hPa = 101325 Pa; The basis of pressure altitude / flight level.
```

`QNH↔QFE↔QNE` conversion is possible only by knowing the elevation, atmospheric model and reference datum; changing the pressure unit number alone does not do this conversion.

## 70.2 hPa ↔ inHg

\[
\boxed{
p_{Pa}=100\,p_{hPa}
}
\]

- \(p_{hPa}\): Pressure is in hPa.
- \(p_{Pa}\): Pressure is in Pa.

For the `inHg conventional`:

\[
\boxed{
p_{Pa}\approx3386.389\,p_{inHg}
}
\]

- \(p_{inHg}\): The pressure is the conventional inch of mercury.
- \(p_{Pa}\): The corresponding pressure is in Pa.

## 70.3 Pressure Altitude in the Lower Lapse-rate ISA Layer

For the layer whose constant temperature drop rate is \(L\):

\[
\boxed{
H_p=
\frac{T_0}{L}
\left[
1-
\left(\frac{p}{p_0}\right)^{R_dL/g_0}
\right]
}
\]

- \(H_p\): Pressure Altitude/Geopotential Height is the corresponding height in the same layer.
- \(T_0\): The base temperature of the layer is.
- \(L\): Size is the rate of temperature decrease with height.
- \(p\): Static pressure measured.
- \(p_0\): The pressure is the base of the layer.
- \(R_d\): Special constant is dry air.
- \(g_0\): Gravity acceleration is standard.

**Rule:** This formula is valid only on the corresponding standard layer; for the entire height range, ISO 2533/ICAO Standard Atmosphere model should be used.

## 70.4 Flight Level

After calculating the pressure altitude and converting it to feet:

\[
\boxed{
FL=\frac{H_{p,ft}}{100}
}
\]

- \(FL\) is the flight level number.
- \(H_{p,ft}\): Pressure Altitude is ft under standard pressure.

Conceptual Example: `FL100` corresponds to the nominal `10000 ft` pressure altitude in standard pressure reference; this value is not necessarily the actual MSL altitude.

## 70.5 Density altitude

Density altitude is defined as the height of the ISA, whose standard density is equal to the current density:

\[
\boxed{
\rho_{ISA}(H_\rho)=\rho_{actual}
}
\]

- \(H_\rho\) is the density attribute.
- \(\rho_{ISA}(H)\): Atmosphere density function is standard.
- \(\rho_{actual}\): True density is air.

**Rule:** `density altitude` is not a unit conversion and must be calculated by solving the inverse of the atmospheric model.

---

# 71. Heading, Track, Course and Angle Reference

These quantities all have angular dimensions, but their semantics are different.

```text
heading -> Direction of the longitudinal axis/Category: Aircraft direction
track   -> Ground speed vector direction
course  -> Pathway/Optimal direction of navigation
bearing -> Line of sight direction to a point
```

**Rule:** UnitConverter can do `deg↔rad`, but should not convert `heading` to `track` or `course`.

## 71.1 Navigation heading clockwise-from-North ↔ mathematical ENU angle

If \(\psi_N\) is the navigation angle from North as clockwise and \(\psi_E\) is the ENU mathematical angle from East as counter-clockwise:

\[
\boxed{
\psi_E=
wrap_{2\pi}
\left(
\frac{\pi}{2}-\psi_N
\right)
}
\]

And the reverse:

\[
\boxed{
\psi_N=
wrap_{2\pi}
\left(
\frac{\pi}{2}-\psi_E
\right)
}
\]

- \(\psi_N\): Heading/bearing navigation is from North clockwise.
- \(\psi_E\): The ENU mathematical angle is from East counter-clockwise.
- \(wrap_{2\pi}\): Normalization of angle in selected interval.

## 71.2 True ↔ Magnetic

By defining the magnetic declination of \(D\) as **East-positive**:

\[
\boxed{
\psi_{true}=wrap_{2\pi}(\psi_{mag}+D)
}
\]

\[
\boxed{
\psi_{mag}=wrap_{2\pi}(\psi_{true}-D)
}
\]

- \(\psi_{true}\): The angle is relative to True North.
- \(\psi_{mag}\): The angle is relative to Magnetic North.
- \(D\): Magnetic declination is positive with Eastern convention.

**Rule:** The declaration must have `epoch`, `location`, `model/source`; there is no global constant value for it.

## 71.3 Grid ↔ True

If \(\gamma_G\) is defined as “clockwise angle from True North to Grid North”:

\[
\boxed{
\psi_{true}=wrap_{2\pi}(\psi_{grid}+\gamma_G)
}
\]

- \(\psi_{grid}\): bearing is relative to Grid North.
- \(\gamma_G\): Grid Convergence is based on the above convention.
- \(\psi_{true}\): bearing is relative to True North.

**Rule:** If GIS software has another convention for convergence, the sign must be recorded in metadata and normalize before converting.

---

# 72. Wind FROM ↔ Vector TO and Aeronautical Components

The 36 section of the 1 version is retained and the following vertical and inverted relationships are added.

For wind speed \(V\) and meteorological direction FROM, clockwise from North:

\[
\boxed{
w_E=-V\sin\theta_{met}
}
\]

\[
\boxed{
w_N=-V\cos\theta_{met}
}
\]

- \(w_E\): The wind component is eastward.
- \(w_N\): The wind component is northward.
- \(\theta_{met}\): is the direction the wind is coming from.

Size Recovery:

\[
\boxed{
V=\sqrt{w_E^2+w_N^2}
}
\]

Recover the direction from:

\[
\boxed{
\theta_{met}
=
wrap_{2\pi}
\left[
atan2(-w_E,-w_N)
\right]
}
\]

- `atan2(y,x)` should be implemented with the specified argument order.

## 72.1 Vertical Component

If Climate/ENU uses `Up-positive` and MESA/NED uses `Down-positive`:

\[
\boxed{
w_D=-w_U
}
\]

- \(w_U\): The vertical component of the wind is positive upward.
- \(w_D\): The corresponding vertical component is positive downward.

## 72.2 CALM Mode

If \(V\) is below the directional quality threshold, `wind_direction` should become `invalid/null/CALM` and `0°` should not be interpreted as north wind.

---

# 73. Wind Triangle and Ground/Air Velocity

For vectors in the same frame and unit:

\[
\boxed{
\mathbf V_g=\mathbf V_a+\mathbf W
}
\]

- \(\mathbf V_g\): The speed of the aircraft is relative to the ground.
- \(\mathbf V_a\): The speed of the aircraft is relative to the mass of the air.
- \(\mathbf W\): The mass velocity of the air relative to the ground.

Rule:** Before applying this relationship, all three vectors must be the same in frame, sign convention, timestamp, and interpolation point.

Horizontal Ground speed in ENU:

\[
\boxed{
V_{GS}=\sqrt{V_{g,E}^2+V_{g,N}^2}
}
\]

- \(V_{GS}\): Ground speed is horizontal.
- \(V_{g,E},V_{g,N}\): Horizontal components are ground speed.

---

# 74. IAS, CAS, EAS, TAS and Mach

These have different quantity/measurement semantics, and their conversions are not just unit conversions.

```text
IAS -> indicated airspeed; Include errors instrument/installation
CAS -> IAS Corrected for errors instrument/position
EAS -> CAS With effect correction compressibility, Equivalent to dynamic pressure sea-level density
TAS -> The actual speed of the air
Mach -> TAS / local speed of sound
```

## 74.1 Mach ↔ TAS

\[
\boxed{
M=\frac{V_{TAS}}{a}
}
\]

\[
\boxed{
V_{TAS}=M a
}
\]

- \(M\): Mach number is dimensionless.
- \(V_{TAS}\) is true airspeed.
- \(a\): The speed of sound is local.

For the ideal gas:

\[
\boxed{
a=\sqrt{\gamma R T}
}
\]

- \(\gamma\): The heat ratio is special.
- \(R\): Special constant is gas.
- \(T\): The absolute temperature is K.

## 74.2 TAS ↔ EAS

\[
\boxed{
V_{EAS}=V_{TAS}\sqrt{\frac{\rho}{\rho_0}}
}
\]

And:

\[
\boxed{
V_{TAS}=V_{EAS}\sqrt{\frac{\rho_0}{\rho}}
}
\]

- \(V_{EAS}\): Equivalent is airspeed.
- \(V_{TAS}\) is true airspeed.
- \(\rho\): The density is local air.
- \(\rho_0\): Standard reference density is sea level.

## 74.3 Impact Pressure and Mach for Ideal Subsonic Flow

\[
\boxed{
q_c=p_t-p_s
}
\]

- \(q_c\) is impact pressure.
- \(p_t\) is total/stagnation pressure.
- \(p_s\) is static pressure.

For subsonic isentropic flow:

\[
\boxed{
M=
\sqrt{
\frac{2}{\gamma-1}
\left[
\left(1+\frac{q_c}{p_s}\right)^{(\gamma-1)/\gamma}-1
\right]
}
}
\]

- \(M\) is the Mach number.
- \(q_c\) is impact pressure.
- \(p_s\) is static pressure.
- \(\gamma\): The heat ratio is special.

## 74.4 CAS of impact pressure in sea-level reference

For the same subsonic model:

\[
\boxed{
V_{CAS}=a_0
\sqrt{
\frac{2}{\gamma-1}
\left[
\left(1+\frac{q_c}{p_0}\right)^{(\gamma-1)/\gamma}-1
\right]
}
}
\]

- \(V_{CAS}\): Calibrated is airspeed.
- \(a_0\): The speed of sound is at sea level reference terms.
- \(p_0\): Standard pressure is the reference sea level.
- \(q_c\) is impact pressure.

**Warning:** For the supersonic diet, shock and Rayleigh pitot relationship should be taken into account; the above subsonic formula should not be used off-domain.

**Rule:** `IAS→CAS` is dependent on the calibration/position-error model and without the calibration data should not be guessed.

---

# 75. Do not mix Static pressure, Dynamic pressure and Impact pressure

Three different quantities:

\[
\boxed{
q=\frac{1}{2}\rho V_{TAS}^2
}
\]

- \(q\): Dynamic pressure is aerodynamic.
- \(\rho\): The density is air.
- \(V_{TAS}\) is true airspeed.

\[
\boxed{
q_c=p_t-p_s
}
\]

- \(q_c\): Impact pressure is pitot.
- \(p_t\) is total pressure.
- \(p_s\) is static pressure.

At low speeds and incompressible approximations it may be \(q_c\approx q\), but the two semantically should not be considered a single field.

Suggested naming:

```text
static_pressure_pa
total_pressure_pa
impact_pressure_pa
dynamic_pressure_pa
```

---

# 76. Angle of attack, lateral slip and air-relative velocity

In the `FRD` body frame, if the components of airspeed relative to air/airspeed relative to air are registered as \((u,v,w)\) according to the velocity vector convention:

\[
\boxed{
V_a=\sqrt{u^2+v^2+w^2}
}
\]

- \(V_a\): The size is airspeed.
- \(u,v,w\): The air-relative velocity components are in the body frame.

\[
\boxed{
\alpha=atan2(w,u)
}
\]

- \(\alpha\): Angle of attack is selected according to the FRD Convention.

\[
\boxed{
\beta=\arcsin\left(\frac{v}{V_a}\right)
}
\]

- \(\beta\): Sideslip angle selected according to convention.

Rule:** The sign convention for `aircraft-relative-to-air` versus `air-relative-to-aircraft` should be specified in the contract; the two vectors are negative and should not be replaced without metadata.

---

# 77. Flight-path angle and climb/unsole rate

In ENU with `Up-positive`:

\[
\boxed{
\gamma=
atan2
\left(
V_U,
\sqrt{V_E^2+V_N^2}
\right)
}
\]

- \(\gamma\): flight-path angle; is positive for climbing.
- \(V_U\): The vertical component is positive upward.
- \(V_E,V_N\): Horizontal components are velocity.

In the NED:

\[
\boxed{
\gamma=
atan2
\left(
-V_D,
\sqrt{V_N^2+V_E^2}
\right)
}
\]

- \(V_D\): Down component is speed.

**Rule:** `vertical_speed` must be stored with `vertical_positive=up|down`.

---

# 78. Attitude, Euler angles and Quaternion conventions

Attitude is a frame conversion, not unit conversion.

## 78.1 vector conversion with rotation matrix

\[
\boxed{
\mathbf v^n=\mathbf R_b^n\mathbf v^b
}
\]

- \(\mathbf v^b\): The vector is in the body frame.
- \(\mathbf v^n\): Same vector in navigation frame.
- \(\mathbf R_b^n\) is the body → navigation period matrix.

## 78.2 metadata mandatory quaternion

```text
quaternion_order       = wxyz | xyzw
quaternion_algebra     = Hamilton | declared_alternative
rotation_direction     = body_to_nav | nav_to_body
active_or_passive      = active | passive
body_frame             = FRD | FLU | ...
navigation_frame       = NED | ENU | ECEF | ...
```

**Rule:** Without this metadata, the quaternion transformation must become `REJECT`.

## 78.3 body angular rates ↔ Euler rates

For common Euler sequence 3-2-1 and body rates \((p,q,r)\):

\[
\boxed{
\begin{bmatrix}
\dot\phi\\
\dot\theta\\
\dot\psi
\end{bmatrix}
=
\begin{bmatrix}
1 & \sin\phi\tan\theta & \cos\phi\tan\theta\\
0 & \cos\phi & -\sin\phi\\
0 & \sin\phi/\cos\theta & \cos\phi/\cos\theta
\end{bmatrix}
\begin{bmatrix}
p\\q\\r
\end{bmatrix}
}
\]

- \(p,q,r\): The body-axis rates are.
- \(\phi,\theta,\psi\): roll, pitch, yaw/heading Euler angles are characteristic in convention.
- \(\dot\phi,\dot\theta,\dot\psi\): The derivative of Euler angles are.

**Warning:** `p,q,r` are not direct synonyms of `roll_rate,pitch_rate,yaw_rate` meaning Euler derivative; high conversion and era convention are necessary and become singular in \(\cos\theta=0\).

---

# 79. IMU: acceleration ↔ specific force ↔ g-load

Inertia accelerometers usually measure specific force, not raw kinematic acceleration.

In a consistent vector convention:

\[
\boxed{
\mathbf f=\mathbf a-\mathbf g
}
\]

- \(\mathbf f\) is a specific force.
- \(\mathbf a\): kinematic acceleration in frame selected.
- \(\mathbf g\): Gravity acceleration vector is in the same frame.

Convert the value in `g` to SI:

\[
\boxed{
a_{m/s^2}=n_g\,g_0
}
\]

- \(n_g\) is standard gravity.
- \(g_0=9.80665\,m/s^2\) is the standard acceleration of gravity.
- \(a_{m/s^2}\): The corresponding value is SI.

Rule: * Unit `g↔m/s²` conversion is allowed, but `specific_force↔kinematic_acceleration` conversion is semantic/physics conversion and requires a gravity model.

---

# 80. Crosswind, Headwind and Tailwind relative to the track/Runway

First the wind must be converted to the `TO` vector in the common frame.

If \(\hat{\mathbf t}\) is the unit vector in the movement/band direction and \(\hat{\mathbf n}\) is the horizontal perpendicular unit vector:

\[
\boxed{
W_{tail}=\mathbf W\cdot\hat{\mathbf t}
}
\]

- \(W_{tail}\): tailwind component; positive in direction of movement.
- \(\mathbf W\): The wind vector is TO.
- \(\hat{\mathbf t}\): The vector is the unit of the path.

\[
\boxed{
W_{head}=-W_{tail}
}
\]

- \(W_{head}\): The headwind component; positive is in the opposite direction of movement.

\[
\boxed{
W_{cross}=\mathbf W\cdot\hat{\mathbf n}
}
\]

- \(W_{cross}\): The crosswind is marked.
- \(\hat{\mathbf n}\): Unit vector perpendicular to the path is declared with sign convention.

Rule:** Crosswind should not be calculated from the raw FROM angle unless its convention is normalized first.

---

# 81. Runway/trajectory slope and path angle

If slope is defined as rise/run ratio:

\[
\boxed{
s=\frac{\Delta h}{\Delta x}
}
\]

- \(s\): The slope is dimensionless.
- \(\Delta h\): The change is height.
- \(\Delta x\): The distance is horizontal.

Percentage of slope:

\[
\boxed{
s_{\%}=100s
}
\]

Tilt Angle:

\[
\boxed{
\theta=\arctan(s)
}
\]

- \(s_{\%}\): The slope is in percentage terms.
- \(\theta\): The angle is tilt.

**Rule:** `5% slope` is not equal to `5 deg`.

---

# 82. Fuel, Mass, Volume and Fuel Flow in Aviation

## 82.1 Volume ↔ Fuel Mass

\[
\boxed{
m_f=\rho_f V_f
}
\]

- \(m_f\): Mass is fuel.
- \(\rho_f\): Fuel density is known at temperature/reference conditions.
- \(V_f\): The volume of fuel is.

**Rule:** `US gal↔kg` or `L↔lb` are not direct conversion units; density and fuel reference temperature are necessary.

## 82.2 mass flow

If the fuel flow is `lb/h`:

\[
\boxed{
\dot m_{kg/s}
=
\dot m_{lb/h}
\frac{0.45359237}{3600}
}
\]

- \(\dot m_{lb/h}\): Fuel mass rate is pound per hour.
- \(\dot m_{kg/s}\): The mass rate is canonical.

## 82.3 volumetric flow

The `gal/h↔m³/s` conversion is only unit conversion volume/time; converting it to `kg/s` then requires \(\rho_f\).

---

# 83. Force, power and aerodynamic coefficients

Aerodynamic forces are produced from coefficients, and this is not unit conversion.

\[
\boxed{
L=qSC_L
}
\]

\[
\boxed{
D=qSC_D
}
\]

- \(L\): Lift is in N.
- \(D\): Drag is in N.
- \(q\): Dynamic pressure is Pa.
- \(S\): The reference area is m2.
- \(C_L,C_D\): The coefficients are dimensionless.

Rule:** Dimensionless coefficient should not be converted to force unless \(q\), \(S\) and definition coefficient are known.

---

# 84. Aeronautical time: UTC, GPS time, TAI and mission time

The 47 portion of the 1 version is retained and developed for GNSS/aviation.

```text
timestamp_utc       -> ISO-8601 UTC
mission_elapsed_s   -> SI second from mission epoch
GNSS/GPS time       -> continuous navigation time scale with declared epoch/week/TOW
TAI                  -> atomic time scale
```

**Rule:** `UTC↔GPS↔TAI` is not a unit conversion; it is a time scale conversion.

Because of the leap second, offset between UTC and continuous time scales should not be hard-coded in a constant manner. The adapter should use the valid leap-second and explicit epoch table.

For the mission time:

\[
\boxed{
t_{mission}=t_{common}-t_{mission,0}
}
\]

- \(t_{common}\): The current time after conversion is a common time scale.
- \(t_{mission,0}\): epoch starts the mission at the same time scale.
- \(t_{mission}\): The elapsed period is in s.

**Rule:** GPS week rollover, leap seconds, timezone and FMI elapsed time must be recorded in metadata/audit.

---

# 85. Uncertainty and covariance conversion in aeronautical adapters

For linear frame conversion:

\[
\boxed{
P_y=T P_x T^T
}
\]

- \(P_x\): Covariance is in the origin frame.
- \(P_y\): Covariance is in the destination frame.
- \(T\): The era/transformation matrix is linear.

For nonlinear transformations such as geodetic →ECEF or AirData:

\[
\boxed{
P_y\approx J_f P_x J_f^T
}
\]

- \(J_f\): Jacobian is the conversion function at the current point.
- \(P_x\): Covariance is input.
- \(P_y\): Linearized covariance is output.

**Rule:** If the datum/geoid/atmosphere model has uncertainty, that uncertainty must also be included in the propagation, and only covariance of the input number is not sufficient.

---

# 86. Adaptor Specialized Aviation Registry

```text
AviationUnitAdapter
    ft <-> m
    NM <-> m
    kt <-> m/s
    ft/min <-> m/s
    hPa/inHg <-> Pa
    deg <-> rad
    deg/s <-> rad/s
    lb <-> kg
    lbf <-> N
    hp <-> W

NavigationFrameAdapter
    NED <-> ENU
    FRD <-> FLU
    Body <-> Navigation
    ECEF <-> local tangent frame

GeodesyAdapter
    WGS84 geodetic <-> ECEF
    WGS84 <-> projected CRS/UTM
    datum transformations

VerticalReferenceAdapter
    ellipsoidal <-> orthometric/MSL
    MSL <-> AGL
    MSL <-> local Down
    obstacle AGL <-> obstacle-top MSL

BaroAltitudeAdapter
    QNH / QFE / QNE semantics
    static pressure -> pressure altitude
    pressure altitude -> Flight Level
    actual density -> density altitude

HeadingConventionAdapter
    North-clockwise <-> East-CCW
    True <-> Magnetic
    True <-> Grid

WindConventionAdapter
    meteorological FROM <-> vector TO
    ENU Up <-> NED Down
    head/cross/tailwind decomposition

AirDataAdapter
    IAS -> CAS using calibration
    CAS/EAS/TAS/Mach
    static/total/impact/dynamic pressure

AttitudeAdapter
    quaternion conventions
    Euler sequence conventions
    FRD/FLU + NED/ENU attitude composition
    body rates <-> Euler rates

TimeScaleAdapter
    UTC / GPS / TAI
    mission elapsed / FMI time
```

---

# 87. Aviation Supplemental Error Codes

The following codes are added to the 50 section:

```text
AVIATION_UNIT_PROFILE_MISMATCH
BODY_FRAME_MISMATCH
NAV_FRAME_MISMATCH
QUATERNION_CONVENTION_MISSING
EULER_SEQUENCE_MISSING
ANGLE_REFERENCE_MISMATCH
TRUE_MAGNETIC_REFERENCE_MISSING
MAGNETIC_DECLINATION_MISSING
GRID_CONVERGENCE_MISSING
GEOID_MODEL_MISSING
VERTICAL_DATUM_MISSING
DEM_VERTICAL_REFERENCE_MISMATCH
ALTIMETER_REFERENCE_MISSING
QNH_QFE_QNE_MISMATCH
ISA_LAYER_OUT_OF_RANGE
AIRDATA_CALIBRATION_MISSING
AIRDATA_REGIME_UNSUPPORTED
IAS_CAS_CONVERSION_UNAVAILABLE
PRESSURE_TYPE_MISMATCH
WIND_FROM_TO_MISMATCH
WIND_VERTICAL_SIGN_MISMATCH
AIRSPEED_TYPE_MISMATCH
TIME_SCALE_MISMATCH
LEAP_SECOND_TABLE_MISSING
GPS_WEEK_AMBIGUOUS
FUEL_DENSITY_REQUIRED
```

---

# 88. Complimentary Aeronautical Tests

## 88.1 Unit tests

```text
10000 ft           -> 3048 m
1 NM               -> 1852 m
100 kt             -> 51.444444444444... m/s
1000 ft/min        -> 5.08 m/s
1013.25 hPa        -> 101325 Pa
1 inHg             -> approximately 3386.389 Pa
180 deg            -> pi rad
90 deg/s           -> pi/2 rad/s
```

## 88.2 Frame tests

```text
NED [1,2,3]        -> ENU [2,1,-3]
ENU [2,1,-3]       -> NED [1,2,3]
FRD [1,2,3]        -> FLU [1,-2,-3]
```

## 88.3 Vertical reference tests

```text
Aircraft MSL = 2000 m
Terrain MSL  = 1800 m
AGL          = 200 m
```

```text
ellipsoidal h = 1710 m
geoid N       = 30 m
orthometric H = 1680 m
```

## 88.4 Heading tests

```text
North-clockwise heading 0 deg   -> ENU mathematical pi/2 rad
North-clockwise heading 90 deg  -> ENU mathematical 0 rad
```

## 88.5 Wind tests

```text
10 m/s FROM North -> ENU wind TO [E=0, N=-10]
10 m/s FROM East  -> ENU wind TO [E=-10, N=0]
```

## 88.6 Reject/route tests

```text
MSL -> AGL without terrain elevation                 REJECT
ellipsoidal -> MSL without geoid/vertical datum      REJECT
True -> Magnetic without declination                  REJECT
IAS -> TAS without air-data/calibration context       REJECT/ROUTE
Mach -> m/s without temperature/speed of sound        REJECT
fuel gallon -> kg without fuel density                REJECT
quaternion NED -> ENU without quaternion convention   REJECT
GPS time -> UTC without time-scale/leap data           REJECT
```

---

# 89. Proposed Naming Contract for Aeronautical Data

```text
latitude_deg
longitude_deg
ellipsoidal_height_m
orthometric_height_msl_m
altitude_agl_m
ground_elevation_msl_m
pressure_altitude_m
flight_level

position_ned_m
position_enu_m
velocity_ned_ms
velocity_enu_ms
wind_ned_ms
wind_enu_ms

heading_true_rad
heading_magnetic_rad
track_true_rad
course_true_rad
magnetic_declination_rad

roll_rad
pitch_rad
yaw_rad
body_rate_p_rad_s
body_rate_q_rad_s
body_rate_r_rad_s

ias_ms
cas_ms
eas_ms
tas_ms
groundspeed_ms
mach

static_pressure_pa
total_pressure_pa
impact_pressure_pa
dynamic_pressure_pa
qnh_pa
qfe_pa

climb_rate_ms
flight_path_angle_rad
angle_of_attack_rad
sideslip_rad
```

**Rule:** suffix is readability assistance only; official metadata is still required.

---

# 90. Schema Proposed Aviation Conversion Contract

```json
{
  "schema": "TDOC-Aviation-Conversion-Contract",
  "version": "2.0",
  "canonical": {
    "unit_system": "SI/ISO-80000",
    "navigation_frame": "ENU",
    "body_frame": "FRD",
    "horizontal_datum": "WGS84",
    "projected_crs": "declared-per-mission",
    "vertical_reference": "declared-geoid/vertical-datum",
    "angle_unit": "rad",
    "angle_reference": "true_north-or-declared",
    "timestamp_scale": "UTC",
    "duration_unit": "s"
  },
  "required_semantics": [
    "quantity_kind",
    "unit",
    "frame",
    "axis_order",
    "vertical_positive",
    "crs",
    "horizontal_datum",
    "vertical_reference",
    "direction_convention",
    "angle_reference",
    "time_reference",
    "source",
    "validity"
  ]
}
```

**Note:** Selecting ENU as canonical in this instance is a project profile suitable for the current TDDT; this selection does not imply a global aeronautical requirement to ENU. Another project can select NED canonical, provided that the contract is the same across all interfaces.

---

# 91. Complete proposed pipeline for aviation TDDT

\[
\boxed{
Raw\ Aviation\ Data
\rightarrow
Unit\ Normalization
\rightarrow
Time\ Alignment
\rightarrow
CRS/Datum\ Adaptation
\rightarrow
Frame\ Adaptation
\rightarrow
Vertical\ Reference\ Adaptation
\rightarrow
Direction/Heading\ Adaptation
\rightarrow
AirData/Semantic\ Adaptation
\rightarrow
Canonical\ Layer3\ State
}
\]

Proposed Executive Order:

```text
1. quantity_kind and unit  validate Ken.
2. unit the U S SI canonical Transform.
3. timestampthe Ha time scale Subscribe to Mapping.
4. horizontal datum/CRS Make it the same.
5. vertical datum/reference Make it the same.
6. position/vector frames Make it the same.
7. attitude/quaternion convention  normalize Ken.
8. heading/wind FROM-TO conventions  normalize Ken.
9. AirData semantics Such as IAS/CAS/EAS/TAS  resolve Ken.
10. uncertainty/covariance the U S Jacobian/frame transform Transfer it.
11. provenance Record all the conversions.
12. Only after that residual/coupling Calculate between the twins.
```

---

# 92. Official aviation supplemental resource for 2 version

> This section only adds name and scope of sources for traceability and does not reproduce the text of copyrighted standards. The status/edit of the standard should be re-controlled when final implementation from the official publisher.

23. ICAO, **Annex 5 — Units of Measurement to be Used in Air and Ground Operations**.  
    https://www.icao.int/sites/default/files/postalhistory/annex_5_units_of_measurement_to_be_used_in_air_and_ground_operations.htm

24. ICAO, **Doc 7488 — Manual of the ICAO Standard Atmosphere — extended to 80 kilometres (262,500 feet)**.  
    https://store.icao.int/en/manual-of-the-icao-standard-atmosphere-extended-to-80-kilometres-262500-feet-doc-7488

25. ISO, **ISO 2533:1975 — Standard Atmosphere**, released with addenda.  
    https://www.iso.org/standard/7472.html

26. ISO, **ISO 1151 family — Flight dynamics — Concepts/quantities/symbols and vocabulary**; edition Each part must be controlled separately.  
    https://www.iso.org/ics/49.020.html

27. ISO, **ISO 1151-3:1989 — Flight dynamics — Concepts, quantities and symbols — Part 3: Derivatives of forces, moments and their coefficients**.  
    https://www.iso.org/standard/5707.html

28. ISO, **ISO 1151-7:2023 — Flight dynamics — Vocabulary — Part 7: Flight points and flight envelopes**.  
    https://www.iso.org/standard/84231.html

29. ISO, **ISO 1151-8:2022 — Flight dynamics — Vocabulary — Part 8: Concepts and quantities used in the study of the dynamic behaviour of the aircraft**.  
    https://www.iso.org/standard/81983.html

30. NIST, **Pressure and Gas Flow Unit Conversions** — Includes conventional inch of mercury.  
    https://www.nist.gov/pml/owm/metric-si/unit-conversion/pressure-and-gas-flow-unit-conversions

31. ISO, **ISO 19111:2019 — Geographic information — Referencing by coordinates**; same reference as section 61 and semantic basis CRS/coordinate operation.  
    https://www.iso.org/standard/74039.html

32. ISO, **ISO 6709:2022 — Standard representation of geographic point location by coordinates**; same reference as section 61.  
    https://www.iso.org/standard/75147.html

---

# 93. Complimentary result of 2 version for aviation

Version 2 extends the 1 version contract to a **Normalization + Semantic Adaptation Standard** for aeronautical twinsi connection:

\[
\boxed{
UnitConverter
+
NavigationFrameAdapter
+
GeodesyAdapter
+
VerticalReferenceAdapter
+
HeadingConventionAdapter
+
WindConventionAdapter
+
AirDataAdapter
+
AttitudeAdapter
+
TimeScaleAdapter
}
\]

**Final aviation principle:** Two numbers cannot be compared just because of the same unit. Before coupling, all `quantity_kind + unit + frame + datum + vertical_reference + direction_convention + time_reference + provenance` must be compatible.

