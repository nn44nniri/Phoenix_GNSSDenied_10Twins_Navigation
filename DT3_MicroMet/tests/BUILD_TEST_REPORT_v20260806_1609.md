# BUILD TEST REPORT — climate_twin_v20260806_1609

## Target
Increase the accuracy of MicroMetTwin outputs based on `micromet_evaluation_summary.json` results, without removing or replacing the formal relations of MicroMet formalism.

## C++ Core Corrections

1. The surface pressure, if there is a forecast pressure, is connected to the Barnes pressure at the source height and then transferred to the target height by the exponential structure of the equation (32).
2. An optional, passivable calibration layer was added after the formalism was implemented.
3. Raw outputs were retained before calibration for tracking and comparison.
4. The wind speed and components are restored in a consistent manner after applying the calibration coefficient.

## New FMI entries

- `calibration_enabled`
- `temperature_bias_c`
- `relative_humidity_bias_pct`
- `wind_speed_scale`
- `wind_direction_bias_deg`
- `shortwave_scale`
- `pressure_bias_pa`

## New FMI Raw Outputs

- `raw_temperature_local`
- `raw_relative_humidity_local`
- `raw_wind_speed_terrain`
- `raw_wind_direction_terrain_rad`
- `raw_shortwave_radiation`
- `raw_surface_pressure_pa`

## Build test

- Build C++17 with CMake: Successful
- Production of `MicroMetTwin.fmu`: Successful
- Existence of `modelDescription.xml`: Confirmed
- Existence of `binaries/linux64/MicroMet.so`: Confirmed
- Unique Value References: Confirmed
- Number of FMI inputs: 89
- Number of FMI Outputs: 63
- Total number of FMI variables: 152
- Matching `ModelStructure/Outputs` count with outputs: Confirmed

## Executive Exam

The `estimate_climate.py` script was executed at a valid time and produced output including raw and calibrated values. Sample:

- `raw_temperature_local` and `temperature_local`
- `raw_wind_speed_terrain` and `wind_speed_terrain`
- `raw_shortwave_radiation` and `shortwave_radiation`
- `raw_surface_pressure_pa` and `surface_pressure_pa`

## Comparison of five point regression with cache reference

| Parameter | MAE Basic Edition | MAE New Version |
|---|---:|---:|
| Temperature | 0.364 °C | 0.313 °C |
| Wind speed | 0.648 m/s | 0.444 m/s |
| Surface pressure | 1523 Pa | 38 Pa |
| Relative humidity | 0.688 Percentage | 0.688 Percentage |
| Wind direction | 10.89° | 10.89° |

The default coefficient of wind and humidity direction was kept to zero, because the offset observed among the different samples was not stable. The cache reference had stored the short-wave radiation zero; therefore, the cache test is not suitable for validating the radiation coefficient.

## Scientific limitation

This evaluation is a comparison of forecast to forecast and does not replace independent validation with weather station, radiosonde or flight sensor. Calibration coefficients should be versioned in the future by region, season and independent reference.
