# A comprehensive guide to exploiting MicroMetTwin's climate twini

## 1. Introduction

This package is a lightweight climate twini based on the formalism **MicroMet**, implemented as an independent native **FMU** for the standard **FMI 2.0 Co-Simulation**. The compute core is written in C++17, compiled with CMake, and the final `MicroMetTwin.fmu` file contains the native binary Linux x86-64.

Python has the role of "execute manager" in this package and is used to receive Open-Meteo prediction, build spatial network, prepare temporal and geographic inputs, call FMU via FMI, generate CSV, and build interactive reports. MicroMet formalism numbered physical and spatial relationships run in the native FMU kernel.

twin **does not generate independent meteorological forecast**. Gets low-resolution forecast data and calculates local climatic field for each coordinate, time and altitude with spatial interpolation and topographic corrections.

---

## 2. Main Capabilities

The package can be:

- Get hourly forecast data for the center and vertices of a geographic range from Open-Meteo;
- After the download ends, perform all the processing without an internet connection;
- build a network of all cells within the polygon of the region;
- For each cell, time and height, call FMU through the standard FMI interface;
- calculate temperature, humidity, wind, pressure, precipitation, cloud and radiation;
- Intermediate quantities of formalism, such as Barnes weight, also restore the dew point, effective slope and wind coefficient;
- Generates instantaneous estimation of the climate of a drone in the form of a JSON dictionary;
- the height of the land and the height of the sea;
- reject the underground elevation request by structured error;
- Produce a two-dimensional interactive report at constant altitude and at all level of the polygon of the region.

---

## 3. Structure of folders

```text
climate_twin_vYYYYMMDD_HHmm/
├── CMakeLists.txt
├── README.md
├── README_FA.md
├── requirements.txt
├── modelDescription.xml
├── include/
│   ├── fmi2Functions.h
│   └── micromet.hpp
├── src/
│   ├── fmi2_wrapper.cpp
│   └── micromet.cpp
├── fmu/
│   └── MicroMetTwin.fmu
├── python/
│   ├── fmu_client.py
│   ├── fmi_variables.py
│   ├── climate_io.py
│   ├── climate_errors.py
│   ├── estimate_climate.py
│   └── run_fmu_dataset.py
├── scripts/
│   ├── build_fmu.sh
│   ├── download_openmeteo.py
│   └── generate_plotly_3d_report.py
├── config/
│   ├── region.json
│   └── guid.txt
├── climate_dataset/
├── reports/
├── docs/
│   ├── micromet_formalism.md
│   ├── FMI_CONFORMANCE.md
│   ├── FMI_VARIABLES.md
│   └── FORMULA_COVERAGE.md
└── tests/
```

Role of the main components:

- `src/micromet.cpp`: The computational core of MicroMet formalism;
- `src/fmi2_wrapper.cpp`: exported functions and FMI 2.0 mode machine;
- `modelDescription.xml`: Define variables, value references and FMU specifications;
- `python/fmu_client.py`: FMI importer and FMU binary recall from Python;
- `region/region_v1.geojson`: GeoJSON standard range based on WGS 84, including polygon border, center, origin and destination;
- `climate_dataset/`: offline data input, network cells and FMU outputs;
- `reports/`: HTML reports;
- `docs/FORMULA_COVERAGE.md`: Mapping relationships (1) to (33) to FMU implementation;
- `docs/FMI_CONFORMANCE.md`: Details of interface compliance with FMI 2.0.

---

## 4. Prerequisites

### 4.1. Build Tools

- Linux x86-64;
- CMake version 3.16 or newer;
- Compiler with C++17 support, such as GCC or Clang;
- the `zip` tool;
- Python 3.9 or newer.

### 4.2. Python Packages

```bash
python3 -m pip install -r requirements.txt
```

The main dependencies:

- `pandas>=2.0`
- `plotly>=5.18`

The FMI call script uses the Python standard `ctypes` and is not dependent on FMPy.

---

## 5. Build the FMU

Run from the closed root:

```bash
chmod +x scripts/build_fmu.sh
./scripts/build_fmu.sh
```

This command:

1. Configures the CMake project in Release mode;
2. Creates the native `MicroMet.so` file;
3. establishes the standard structure of the FMU;
4. It generates the following file:

```text
fmu/MicroMetTwin.fmu
```

Internal Structure of FMU:

```text
MicroMetTwin.fmu
├── modelDescription.xml
├── binaries/
│   └── linux64/
│       └── MicroMet.so
└── resources/
    └── micromet_formalism.md
```

The current binary is specific to `linux64`. For Windows, macOS or ARM, the same code must be compiled with the target tool and placed in the corresponding binary folder.

---

## 6. FMI Standard Interface

The actual FMI interface is implemented inside the FMU binary, not inside the Python script. The `src/fmi2_wrapper.cpp` file exports standard Co-Simulation functions, and `python/fmu_client.py` has the role of importer and master only.

Run cycle:

```text
fmi2Instantiate
    ↓
fmi2SetupExperiment
    ↓
fmi2EnterInitializationMode
    ↓
fmi2SetReal
    ↓
fmi2ExitInitializationMode
    ↓
fmi2SetReal → fmi2DoStep → fmi2GetReal
    ↓
fmi2Terminate
    ↓
fmi2FreeInstance
```

The interface controls the following:

- GUID and type of Co-Simulation;
- correct order of life cycle modes;
- Prevent `fmi2DoStep` from running before initialization;
- Avoid writing on the outputs;
- reset the default values;
- Status of last time successful FMU implementation.

The details are in the `docs/FMI_CONFORMANCE.md`.

---

## 7. Compliance with MicroMet formalism

All numbered relationships (1) to (33) are implemented in the native kernel, including:

- Double-pass weighting and correction Barnes;
- Modification of temperature elevation;
- saturation vapor pressure, humidity and dew point;
- Conversion of wind components;
- slope, tilt direction and topographic curvature;
- correct the speed and direction of the wind with the ground;
- Cloud fractionation;
- Solar geometry and short-wave radiation;
- and a long wave of radiation;
- surface pressure;
- Correction of precipitation with altitude.

Data acquisition, file quality control, time selection, grid construction, AGL/MSL validation and report generation remain in Python because these are orchestration operations and are not part of physical numbered relationships.

The full mapping is documented in `docs/FORMULA_COVERAGE.md`.

---

## 8. Definition of geographical area

Region is defined in `region/region_v1.geojson`:

```json
{
  "name": "sample_728km2_region",
  "center": {
    "latitude": 47.525190299169076,
    "longitude": 44.29738495970912
  },
  "vertices": [
    {"name": "V1", "latitude": 47.35396910622598, "longitude": 44.28084595209614},
    {"name": "V2", "latitude": 47.51372452708679, "longitude": 44.5508911097493},
    {"name": "V3", "latitude": 47.69641029737404, "longitude": 44.314005121798886},
    {"name": "V4", "latitude": 47.53609718702575, "longitude": 44.04377066488155}
  ]
}
```

The center and vertices can be replaced with the coordinates of the region. The grid script generates all the cells inside the vertices polygon, not just the five center points and vertices.

---

## 9. Get Open-Meteo Predictions

### 9.1. Get 24 watch from current time

```bash
python3 scripts/download_openmeteo.py \
  --region region/region_v1.geojson \
  --hours 24
```

The default start time, the current clock is rounded.

### 9.2. Determine the output file

```bash
python3 scripts/download_openmeteo.py \
  --region region/region_v1.geojson \
  --output climate_dataset/openmeteo_24h.csv \
  --hours 24
```

### 9.3. Receive the desired interval

Example: 17 clock specified day until 24 next hour:

```bash
python3 scripts/download_openmeteo.py \
  --region region/region_v1.geojson \
  --start "2026-08-04T17:00:00-04:00" \
  --hours 24 \
  --output climate_dataset/openmeteo_custom.csv
```

### 9.4. Time zone

```bash
python3 scripts/download_openmeteo.py \
  --timezone auto \
  --hours 24
```

After saving the file, building the grid, running the FMU, instant estimation and reporting do not need the Internet.

---

## 10. Build a network data set with FMU

The `python/run_fmu_dataset.py` script:

1. The polygon reads the area;
2. The network creates a location with selective segregation;
3. Determines or estimates the height of each cell’s pitch;
4. For each time, the cell and elevational alignment calls FMU through FMI;
5. The file saves cells and the complete dataset.

### 10.1. Build height layers from ground level

```bash
python3 python/run_fmu_dataset.py \
  --fmu fmu/MicroMetTwin.fmu \
  --input climate_dataset/example_offline_input_spatial.csv \
  --region region/region_v1.geojson \
  --resolution-m 5000 \
  --elevation-ground-level-levels 100,500,1000 \
  --grid-output climate_dataset/grid_cells.csv \
  --output climate_dataset/micromet_grid_24h.csv
```

### 10.2. Construction of absolute height layers from sea level

```bash
python3 python/run_fmu_dataset.py \
  --input climate_dataset/example_offline_input_spatial.csv \
  --resolution-m 1000 \
  --elevation-sea-level-levels 300,500,600,700,800,1200 \
  --output climate_dataset/micromet_grid_msl.csv
```

### 10.3. Manual Topographic Settings

In the absence of direct DEM connection, experimental constant values can be determined:

```bash
python3 python/run_fmu_dataset.py \
  --elevation-ground-level-levels 100 \
  --slope-deg 8 \
  --aspect-deg 210 \
  --curvature 0.1
```

For operational application, ground elevation, DEM derivatives, and curvature should be read for each cell of the DEM or COG.

### 10.4. Barnes Radius Adjustment

```bash
python3 python/run_fmu_dataset.py \
  --barnes-filter-km 25
```

Lower segregation increases the number of cells and the number of FMU calls.

---

## 11. Height reference: AGL and MSL

Two elevation references are explicitly supported:

- **AGL**: elevation from local ground level;
- **MSL**: Absolute elevation from mean sea level.

`--elevation` ambiguous interface has been removed. Conversion relationship:

```text
altitude_msl_m = ground_elevation_m + altitude_agl_m
```

Important columns of the dataset:

```text
ground_elevation_m
altitude_agl_m
altitude_msl_m
vertical_reference
```

Sample: If the ground height of 120 is MSL meter and 100 drone is AGL meter, the absolute height of 220 drone will be MSL meter.

In the absence of actual DEM, the height of the Earth is estimated from the height of the meteorological source points with Barnes and is a proxy. For actual operation, the value of DEM must be replaced.

---

## 12. Instant estimation of UAV climate status

The `python/estimate_climate.py` script receives a time, position, and height, and prints all available FMU outputs into a JSON dictionary.

### 12.1. Estimated at 1000 meters above ground

```bash
python3 python/estimate_climate.py \
  --fmu fmu/MicroMetTwin.fmu \
  --input climate_dataset/example_offline_input_spatial.csv \
  --time "2026-08-04T17:00:00" \
  --latitude 47.525190299169076 \
  --longitude 44.29738495970912 \
  --elevation-ground-level 1000
```

### 12.2. Estimates at absolute altitude of sea level

```bash
python3 python/estimate_climate.py \
  --input climate_dataset/example_offline_input_spatial.csv \
  --time "2026-08-04T17:00:00" \
  --latitude 47.525190299169076 \
  --longitude 44.29738495970912 \
  --elevation-sea-level 300
```

### 12.3. Determination of ground elevation from DEM

```bash
python3 python/estimate_climate.py \
  --time "2026-08-04T17:00:00" \
  --latitude 47.525190299169076 \
  --longitude 44.29738495970912 \
  --elevation-ground-level 100 \
  --ground-elevation-m 125.4
```

### 12.4. Compressed output

```bash
python3 python/estimate_climate.py ... --compact
```

The output includes reference status of altitude, temperature, humidity, dew point, wind, pressure, precipitation, cloud, radiation and intermediate quantities of formalism.

---

## 13. Structured errors

Invalid requests generate JSON dictionaries instead of raw traceback.

### 13.1. Height below ground level

If:

```text
requested_altitude_msl_m < ground_elevation_msl_m
```

OK, FMU is not called and the following error is returned:

```json
{
  "ok": false,
  "error": {
    "code": "CLIMATE_ALTITUDE_BELOW_GROUND",
    "message": "Requested MSL altitude is below local ground.",
    "details": {
      "requested_altitude_msl_m": 100.0,
      "ground_elevation_msl_m": 120.05,
      "computed_altitude_agl_m": -20.05
    }
  }
}
```

The tool ends with the exit code `2`.

### 13.2. Internal state of formalism

FMU Diagnostic Outputs:

```text
formula_valid
formula_error_code
enabled_source_count
barnes_second_pass_applied
fmi_time_s
```

Codes for `formula_error_code`:

```text
0 = Valid calculation
1 = No weather source is active
2 = Infinitive or Invalid Output Generated
```

---

## 14. Two-dimensional interactive report generation

Despite the historical name of the `generate_plotly_3d_report.py` file, its current output is a **2D report at a fixed height**.

Report:

- Displays all polygon level `vertices`;
- The horizontal axis is longitude and the vertical axis is latitude;
- color, indicate the value of the parameter;
- The time bar displays hourly changes;
- Data is masked with IDW on the surface of the interpolation zone and outside the polygon.

### 14.1. Report on height 100 meter AGL

```bash
python3 scripts/generate_plotly_3d_report.py \
  --input climate_dataset/micromet_grid_24h.csv \
  --output-dir reports/parameters_3d \
  --elevation-ground-level 100
```

### 14.2. Report on height 300 msl

```bash
python3 scripts/generate_plotly_3d_report.py \
  --input climate_dataset/micromet_grid_24h.csv \
  --output-dir reports/parameters_3d \
  --elevation-sea-level 300
```

### 14.3. Selection of parameters

```bash
python3 scripts/generate_plotly_3d_report.py \
  --input climate_dataset/micromet_grid_24h.csv \
  --output-dir reports/parameters_3d \
  --elevation-ground-level 100 \
  --parameters temperature_local,relative_humidity_local,wind_speed_terrain
```

For all parameters:

```bash
--parameters all
```

### 14.4. Quality of interpolation level

```bash
--raster-size 120 --idw-power 2
```

Height values can be entered with `100`, `100m` or `0.1km` templates.

---

## 15. Climatic outputs

The main outputs are:

- local air temperature;
- Local relative humidity;
- the speed and direction of the underlying wind;
- Wind speed and direction corrected with topography;
- Horizontal components of wind;
- surface pressure;
- The precipitation is corrected;
- Cloud fractionation;
- Short wave radiation;
- Long wave radiation.

Important intermediate outputs:

- Distance and weight of Barnes;
- the reference temperature;
- saturated and real vapor pressure;
- the dew point;
- dew point reduction rate;
- the slope and the direction of the slope;
- raw and scaled curvature;
- tilt in the direction of the wind;
- the weight of the wind;
- the angle of the wind deflection;
- the solar angle;
- Direct and scattered passage;
- Emission coefficients.

The full name, unit, causation and value reference are located in `modelDescription.xml` and `docs/FMI_VARIABLES.md`.

---

## 16. Full flow of operation

### Step 1: Install dependencies

```bash
python3 -m pip install -r requirements.txt
```

### Step 2: Build FMU

```bash
./scripts/build_fmu.sh
```

### Step 3: Get the Forecast

```bash
python3 scripts/download_openmeteo.py \
  --region region/region_v1.geojson \
  --output climate_dataset/openmeteo_24h.csv \
  --hours 24
```

### Step 4: Build Network and Dataset

```bash
python3 python/run_fmu_dataset.py \
  --input climate_dataset/openmeteo_24h.csv \
  --resolution-m 1000 \
  --dem-dir /media/p1/DigitalTwin/TDDT_navigation/datasets/CRP_map/code/boulder_multilayer_map_builder_v20260814_1214/outputs/region_v1_map \
  --elevation-ground-level-levels 100,200,300,400,500,600,700,800,900,1000 \
  --output climate_dataset/micromet_grid_24h.csv \
  --grid-output climate_dataset/grid_cells.csv
```

### Step 5: Instant drone estimation

```bash
python3 python/estimate_climate.py \
  --input climate_dataset/openmeteo_24h.csv \
  --dem-dir /media/p1/DigitalTwin/TDDT_navigation/datasets/CRP_map/code/boulder_multilayer_map_builder_v20260814_1214/outputs/region_v1_map \
  --time "2026-08-24T17:00:00" \
  --latitude 40.025 \
  --longitude -105.295615 \
  --elevation-ground-level 100
{
  "fmu_outputs": {
    "Du_Dt": 0.01254945993470705,
    "Dv_Dt": 0.018809623510591202,
    "Dw_Dt": 0.000593674285391909,
    "actual_vapor_pressure": 913.3045621501811,
    "actual_vapor_pressure_local": 899.45548963232,
    "air_density": 0.9458905117242286,
    "aspect_deg": 252.9410858154297,
    "aspect_rad": 4.414654761048774,
    "atmospheric_emissivity": 0.7547046837880967,
    "barnes_distance_m": 961.5174927017155,
    "barnes_second_pass_applied": 1.0,
    "barnes_weight": 0.997691379251508,
    "cloud_fraction": 0.13364226176799157,
    "coefficient_Xs": 0.4435457101004464,
    "coefficient_Ys": 0.11753982064383371,
    "coefficient_Zs": 0.7361627627999442,
    "continuity_residual": -3.8674838620523356e-08,
    "curvature_raw": 0.036900981876598904,
    "curvature_scaled": -0.005776687653064782,
    "dewpoint_lapse_rate": 0.0055072563135641645,
    "dewpoint_local": 5.439378909557604,
    "dewpoint_reference": 15.556483717027152,
    "dewpoint_source": 5.65955517909003,
    "diagnostic_vertical_wind": -1.6794132647365188,
    "diffuse_transmissivity": 0.03590579212480245,
    "direct_transmissivity": 0.46553029622734143,
    "du_dt": 0.0017533303344072083,
    "du_dx": 1.0663205223333527e-05,
    "du_dy": -5.178766494240428e-06,
    "du_dz": -0.006435456441645648,
    "dv_dt": 0.0017749223055848922,
    "dv_dx": -2.7825408418018506e-05,
    "dv_dy": -1.1224584321274378e-05,
    "dv_dz": -0.010022162582996508,
    "dw_dt": 0.0005816343971595889,
    "dw_dx": 5.677199751263906e-07,
    "dw_dy": -2.212611443273005e-06,
    "dw_dz": 5.227042593203279e-07,
    "enabled_source_count": 5.0,
    "fmi_time_s": 3.0,
    "formula_error_code": 0.0,
    "formula_valid": 1.0,
    "longwave_radiation": 351.321031060335,
    "precipitation_local": 0.08494095717074827,
    "precipitation_reference": 0.08348557909078201,
    "raw_relative_humidity_local": 23.99382315695266,
    "raw_shortwave_radiation": 404.0379416358658,
    "raw_surface_pressure_pa": 82172.8092362522,
    "raw_temperature_local": 27.858556928177382,
    "raw_wind_direction_terrain_rad": 0.4395231588802269,
    "raw_wind_speed_terrain": 5.379487190777617,
    "relative_humidity_local": 23.874701470032708,
    "rh700_used": 23.927498595697,
    "saturation_vapor_pressure": 3814.7036655503343,
    "saturation_vapor_pressure_local": 3748.696002919759,
    "saturation_vapor_pressure_source": 3814.7036655503343,
    "shortwave_radiation": 184.72633213675184,
    "slope_deg": 20.172861099243164,
    "slope_in_wind_direction": -0.2094444572582856,
    "slope_in_wind_direction_raw": -0.2094444572582856,
    "slope_rad": 0.3520828457292758,
    "solar_azimuth": 1.5470825271445647,
    "solar_declination": 0.1852992191749256,
    "solar_hour_angle": 1.3089969389957474,
    "solar_incidence": 0.9155601775951919,
    "solar_zenith": 1.252140228734911,
    "source_elevation_barnes": 1802.4858227331029,
    "surface_pressure_forecast_pa": 82528.60598583291,
    "surface_pressure_pa": 82172.8092362522,
    "temperature_local": 28.219864275857432,
    "temperature_reference": 39.79938145210316,
    "temporal_interp_t0_s": 0.0,
    "temporal_interp_t1_s": 3600.0,
    "terrain_dzdx_used": 0.3518010586185044,
    "terrain_dzdy_used": 0.10806597877033612,
    "vertical_interp_lower_level": 10.0,
    "vertical_interp_upper_level": 10.0,
    "wind_3dw_profile_mode": 0.0,
    "wind_3dw_valid": 1.0,
    "wind_direction_background_deg": 19.444640319109926,
    "wind_direction_background_rad": 0.33937299543450905,
    "wind_direction_diversion": 0.10015016344571787,
    "wind_direction_terrain_deg": 32.70543426605294,
    "wind_direction_terrain_rad": 0.5708175112371989,
    "wind_speed_3d": 8.47489677130127,
    "wind_speed_background": 6.140294161922654,
    "wind_speed_terrain": 5.976341294594394,
    "wind_u": -2.0440788443077587,
    "wind_u_3dw": -4.488348187217834,
    "wind_u_terrain": -3.229137516218628,
    "wind_v": -5.790073753692165,
    "wind_v_3dw": -6.989862439328695,
    "wind_v_terrain": -5.0288493883614755,
    "wind_weight": 0.8760960059759071
  },
  "request": {
    "altitude_agl_m": 100.0,
    "altitude_msl_m": 1837.0499267578125,
    "aspect_deg": 252.9410858154297,
    "curvature_raw": -0.005776687653064782,
    "curvature_scaled": -0.005776687653064782,
    "ground_elevation_m": 1737.0499267578125,
    "latitude": 40.025,
    "longitude": -105.295615,
    "slope_deg": 20.172861099243164,
    "terrain_aspect_band": 3,
    "terrain_elevation_band": 1,
    "terrain_slope_band": 2,
    "terrain_source": "/media/p1/DigitalTwin/TDDT_navigation/datasets/CRP_map/code/boulder_multilayer_map_builder_v20260814_1214/outputs/region_v1_map/terrain_obstacles.tif",
    "time": "2026-08-24T17:00:00",
    "vertical_reference": "ground-level (AGL); ground=shared-DEM:/media/p1/DigitalTwin/TDDT_navigation/datasets/CRP_map/code/boulder_multilayer_map_builder_v20260814_1214/outputs/region_v1_map/terrain_obstacles.tif"
  },
  "source_count": 5
}

```

### Step 6: Build Report

#### The 2nd Report
```bash
python3 scripts/generate_plotly_2d_report.py \
  --input climate_dataset/micromet_grid_24h.csv \
  --dem-dir /media/p1/DigitalTwin/TDDT_navigation/datasets/CRP_map/code/boulder_multilayer_map_builder_v20260814_1214/outputs/region_v1_map \
  --output-dir reports/parameters_3d \
  --elevation-ground-level 100
```

#### The 3D Report

```bash
python3 scripts/generate_plotly_3d_report.py \
  --input climate_dataset/micromet_grid_24h.csv \
  --dem-dir /media/p1/DigitalTwin/TDDT_navigation/datasets/CRP_map/code/boulder_multilayer_map_builder_v20260814_1214/outputs/region_v1_map \
  --output-dir reports/parameters_3d \
  --elevation-ground-level 100
```
#### 3D Wind Report
```bash
python3 scripts/generate_plotly_3dw_report.py \
  --input climate_dataset/openmeteo_24h.csv \
  --region region/region_v1.geojson \
  --fmu fmu/MicroMetTwin.fmu \
  --time "2026-08-24T12:30:00" \
  --levels-agl 10,80,180 \
  --grid-n 5 \
  --dem-dir /media/p1/DigitalTwin/TDDT_navigation/datasets/CRP_map/code/boulder_multilayer_map_builder_v20260814_1214/outputs/region_v1_map \
  --output reports/parameters_3d/micromet_3dw_wind_report.html
```

## MicroMet Evaluation Against Online Reference

```bash
python3 scripts/evaluate_micromet.py \
  --input climate_dataset/openmeteo_24h.csv \
  --region region/region_v1.geojson \
  --dem-dir /media/p1/DigitalTwin/TDDT_navigation/datasets/CRP_map/code/boulder_multilayer_map_builder_v20260814_1214/outputs/region_v1_map \
  --fmu fmu/MicroMetTwin.fmu \
  --elevation-ground-level 10 \
  --points 9 \
  --time-step 1 \
  --output-dir ./reports/evaluation
```

---

## 17. Run the tests

Version test works are located in the `tests/` folder. Important items:

```text
tests/BUILD_TEST_REPORT_v1823.md
tests/fmi_exported_symbols_v1823.txt
tests/fmi_state_machine_output_v1823.txt
tests/estimate_fmi_standard_v1823.json
tests/grid_dataset_smoke_v1823.txt
```

ctypes interface test:

```bash
python3 tests/test_fmi_ctypes.py
```

FMI Mode Machine Exam:

```bash
python3 tests/test_fmi_state_machine_v1823.py
```

---

## 18. Current Limits

- Bundled binary is only made for Linux x86-64;
- twin is not a substitute for a full dynamic atmospheric model such as WRF or CFD;
- The vertical wind, turbulence, gust, separation of current and vortex behind the mountain are not directly resolved;
- Output quality is a function of the quality and density of input predictive data;
- In the accompanying sample, if the actual DEM is not supplied, the pitch height proxy and topographic parameters are simplified;
- Air density in the numbered relationships of the MicroMet document This package is not defined and is not the original official output;
- The spatial report uses IDW for representation; this representational interpolation is not the same as the physical calculation inside the FMU.

---

## 19. Recommendation for operational use with UAV

For precise use in navigation and flight simulation:

1. Read the ground elevation of each cell from the actual dem;
2. Calculate `terrain_dzdx` and `terrain_dzdy` from DEM;
3. Provide the necessary neighbors of the curvature relationship for each cell;
4. Equalize the sensor height and wind forecast height;
5. Use drone sensor data only for bias correction;
6. Check `formula_valid` status and error codes before consuming output;
7. Interpret MicroMet’s wind output as a modified topographical horizontal wind, not a full-flow three-dimensional solution.

---

## 20. Supplementary Documentation

- Formalism: `docs/micromet_formalism.md`
- Covering the ties: `docs/FORMULA_COVERAGE.md`
- FMI Compliance: `docs/FMI_CONFORMANCE.md`
- List of variables: `docs/FMI_VARIABLES.md`
- Test Report: `tests/BUILD_TEST_REPORT_v1823.md`

## Arbitrary Altitude Report with Direct FMU Assessment

The `scripts/generate_plotly_3d_report.py` script is no longer dependent on the presence of two vertical layers in the `micromet_grid_24h.csv` file for the requested height. The grid file provides only the horizontal coordinates of the cells and the ground height; then for each cell and at any time, the requested height value is converted to MSL and `MicroMetTwin.fmu` is invoked directly via FMI.

Therefore, the following request is valid even when the packet dataset has only `100 m AGL` layer:

```bash
python3 scripts/generate_plotly_3d_report.py \
  --input climate_dataset/micromet_grid_24h.csv \
  --fmu fmu/MicroMetTwin.fmu \
  --output-dir reports/parameters_3d \
  --elevation-ground-level 200
```

For each cell the following relationship applies:

```text
altitude_msl_m = ground_elevation_m + requested_agl_m
```

All climate parameters are then calculated at the same height and time by the FMU. The expression `vertical_sampling_mode=direct_fmu_evaluation` in the internal data of the report specifies this computational route. A cell is masked only when the requested MSL height is really lower than the ground height of the same cell; the absence of a vertical layer in the CSV is no longer interpreted as "underground".


### Automatic selection of report forecast file

When the `--forecast-input` option is not written, the report script finds the offline forcing file in the following order:

1. The provenance file next to the dataset named `micromet_grid_24h.csv.meta.json`;
2. `climate_dataset/openmeteo_24h.csv` file that is made by the Help Download command;
3. Sample file `climate_dataset/example_offline_input_spatial.csv` for packet instance execution only.

The `run_fmu_dataset.py` script will auto-generate the provenance file from this version onwards. So the prediction file used for building the grid and report remains the same. The following explicit option remains valid for selecting the other file:

```bash
--forecast-input climate_dataset/openmeteo_24h.csv
```

This modification prevents unwanted dependency of the report on the sample file, and the sequence of the original README commands will be executed without adding an additional option.

## 3D Climate Report on DEM

The `scripts/generate_plotly_3d_report.py` script displays the actual surface of the DEM as the 3D substrate and places the 2D climatic field at the selected height on it. For the height of AGL, the geometric height of each point of the climatic plane is:

```text
climate_altitude_msl = terrain_elevation_msl + requested_altitude_agl
```

The `terrain_obstacles.tif` file in the multilayer map package keeps the ground height in the prime band. The default DEM path is `outputs/region_v1_map` and can be changed with `--dem` or `--dem-dir`.

```bash
python3 scripts/generate_plotly_3d_report.py \
  --input climate_dataset/micromet_grid_24h.csv \
  --dem-dir ../boulder_multilayer_map_builder_v20260814_0850/outputs/region_v1_map \
  --output-dir reports/parameters_3d \
  --elevation-ground-level 100
```

Output includes DEM level, semi-transparent climate screen, parameter selection and 24 clock slider. In case of prediction file and FMU, parameters are calculated directly at the height requested by FMI.

### Toggle the DEM terrain layer

The 3D report now includes a **Show DEM terrain** checkbox in the control panel. Clear the checkbox to hide the terrain/background surface while retaining the climate sheet and evaluation-cell markers. Re-enable it to restore the DEM surface. The setting is preserved while changing the selected climate parameter or forecast time.


## GeoJSON Standard Range and WGS 84

From this version, the reference file and the only geographical area of the package is:

```text
region/region_v1.geojson
```

The old `config/region.json` file is no longer used by the original workflow. GeoJSON coordinates are interpreted according to RFC 7946 with the `[longitude, latitude]` order and based on WGS 84. Scripts accept `FeatureCollection`, `Feature`, `Polygon` and `MultiPolygon`, and in `FeatureCollection` select a complication with `id=region-boundary` or `feature_role=region_boundary` first.

Get 24 next hour forecast data for the same range:

```bash
python3 scripts/download_openmeteo.py \
  --region region/region_v1.geojson \
  --output climate_dataset/openmeteo_24h.csv \
  --hours 24
```

Validate range and view requests without downloading:

```bash
python3 scripts/download_openmeteo.py \
  --region region/region_v1.geojson \
  --output climate_dataset/openmeteo_24h.csv \
  --hours 24 \
  --dry-run
```

Building a climate network exactly inside the GeoJSON polygon:

```bash
python3 python/run_fmu_dataset.py \
  --input climate_dataset/openmeteo_24h.csv \
  --region region/region_v1.geojson \
  --resolution-m 1000 \
  --elevation-ground-level-levels 100,200,300 \
  --output climate_dataset/micromet_grid_24h.csv \
  --grid-output climate_dataset/grid_cells.csv
```

The 2D report also uses the same GeoJSON boundary by default to cut the climatic field.

## Structured error for a request time outside the forecast range

`python/estimate_climate.py` does not emit a Python traceback when `--time` is outside the time interval stored in the offline forecast CSV. It prints a machine-readable JSON dictionary and exits with status code `2`.

Example error code:

```text
CLIMATE_TIME_OUTSIDE_FORECAST_RANGE
```

The error details include the requested time, forecast start and end times, input file, execution context, and affected forecast source points.

## MicroMet Evaluation Against Online Reference

The `scripts/evaluate_micromet.py` script calculates the `estimate_climate.py` and FMU output at a few points inside the `region/region_v1.geojson` and compares with the Open-Meteo online spot prediction at the same coordinates and time.

```bash
python3 scripts/evaluate_micromet.py \
  --input climate_dataset/openmeteo_24h.csv \
  --region region/region_v1.geojson \
  --fmu fmu/MicroMetTwin.fmu \
  --elevation-ground-level 10 \
  --points 9 \
  --time-step 1 \
  --output-dir ./reports/evaluation
```

Outlets:

- `evaluation/micromet_evaluation_records.csv`: All point comparisons;
- `evaluation/micromet_evaluation_summary.json`: MAE, RMSE, Bias and Correlation Coefficient;
- `evaluation/micromet_evaluation_report.html`: Interactive report with MicroMet value chart against reference and line 1:1.

The parameters compared include temperature, relative humidity, wind speed and direction, surface pressure, precipitation and short-wave radiation. For wind direction, error is calculated as circular angle in the shortest difference interval.

> This evaluation is a "predict to forecast" comparison and is not an independent validation against station observation, as MicroMet input may also be supplied from Open-Meteo. For independent scientific validation, use station data, radiosonds or field sensors. Also, the Open-Meteo reference height for temperature and humidity is 2 meters and 10 meters for wind; `--elevation-ground-level 10` is therefore the same height for wind, but the temperature and humidity comparison in this case has a height difference of 8 meters.

## Accuracy calibration and raw outputs

In this release a transparent, deactivable calibration layer has been added after implementing the official MicroMet relationships. The formalism numbered relationships have been maintained, and raw outputs are also provided alongside the calibrated outputs via FMI. Details are in the `docs/ACCURACY_IMPROVEMENT.md` file.

To disable calibration and get a direct output of formalism, zero the following input:

```text
calibration_enabled = 0
```

## MicroMet-3DW extension

In this independent plugin version `MicroMet-3DW Extension` Without changing the main relationships MicroMet It is added. Script `python/estimate_climate.py` Now the three-dimensional wind vector, Speed gradient, Time derivative, Returns the material derivative and continuity compatibility indicators. Script `scripts/generate_plotly_3dw_report.py` For a certain time, the wind vector field over the entire sampled network of the region GeoJSON/DEM the Alignment AGL asked to produce.

The forecast in the current package is up to 2026-08-07T11:00:00; later times are not intentionally extrapolated without a new forecast file.

### Note keeping version v20260807_1052
The `generate_plotly_3dw_report.py` script now constructs the horizontal reporting grid from the requested Region secure intersection and the actual DEM raster coverage. As a result, the larger Region than the DEM or the presence of NoData margins does not stop the entire 3DW report. In this modification, the MicroMet formalism, MicroMet-3DW formalism and the FMU binary file have not been changed.

## Common Ground TDDT — Version 20260807_1150

In this version MicroMet uses the same `terrain_obstacles.tif` used in the MESA-NAV and WingMPET data path as ground truth. The FMU itself remains a native/FMI component independent of the file path; the `python/terrain_truth.py` module samples the GeoTIFF file windowwise with CRS control, and gives the ground values scalar to MicroMet via FMI.

Map of the Earth:

- Band 1: Ground height MSL;
- Band 2: Tilt;
- Band 3: Tilt direction;
- 1 band: basis for calculating DEM gradient and curve.

The original TDDT CLIs are now `require-dem` by default. So the absence of DEM no longer leads to Barnes proxy and zero slope/direction/decline. The old fallback can only be used explicitly with `--terrain-policy prefer-dem`.

### Grid and Terrain cover rule in version v20260807_1154

The `python/run_fmu_dataset.py` script now constructs the horizontal amplitude of the computation from the intersection of the GeoJSON region of the RFC 7946 and the valid raster coverage of the common ground. Candidate points outside of `terrain_obstacles.tif` or located on NoData cells are removed prior to each FMU call. The number of these points is recorded in provenance with the fields `horizontal_candidate_cells`, `horizontal_valid_terrain_cells`, `skipped_outside_terrain` and `skipped_terrain_nodata`. If the valid intersection is empty, the dataset generation is stopped by the explicit extent/CRS error and does not fallback to the estimated climatic terrain.


## FMI semantic units and schema

All `Real` variables in `modelDescription.xml` now have explicit FMI units; dimensionless quantities are specified with `unit="1"`. The `docs/fmi_semantic_schema.json` file defines the `value/unit/frame/timestamp/source/quality/uncertainty/validity` mapping. The old numeric output is unchanged and semantic records are added with the `--with-metadata` option in `estimate_climate.py`. The `uncertainty=null` value means uncertainty is not yet quantified, not zero.

---

## Update Dynamic N-Twin Layer 2 — 2026-08-12

To coordinate with `TDDT_Dynamic_NTwin_Layer2_details_FA_v2.md`, the climate twin is assigned as an independent domain Twin with scientific convention, epistemic metadata, validity envelope, reliability profile, and TEP. The output of Layer 2 includes `state/U/Q/V/R/context/timestamp/provenance` and can be downloaded with the `--tddt-layer2` option in `estimate_climate.py`.

This package intentionally does not include any Layer 3 logic including `STD(t)`, topology, coupling, network weights or `Center of Consistency` inside MicroMet. The initial TEP is `TEP_sim` and is not field validation. The posterior update can only be done in slow, versioned, and field-backed paths.

Documentation: `docs/TDDT_DYNAMIC_NTWIN_LAYER2_ALIGNMENT.md` and `docs/TDDT_LAYER2_V2_COMPLETENESS_AUDIT.md`.

## TEP v2 update of Dynamic N-Twin network

The `test-senarios/micromet_all_formulas_scenario.py` script provides an independent dictionary-based interface for setting and running all the twin-implemented path. The TEP constructor now runs perturbation ensemble directly on the FMU, generating full covariance, bounds/centroid cells, regularized reliability, held-out validation, provenance, and VERSION. This TEP is still `simulation prior` and does not mean field validation or operational reliability.

## Completing Dynamic N-Twin Layer 2/TEP compliance — 2026-08-12
The Climate Twin science convention, the accompanying state metadata in the packet, the actual TEP tests and the field evidence-controlled posterior path were completed in accordance with the Layer 2 and TEP v2 documents. MicroMet/3DW numerical behavior has not changed. Details are in `docs/TDDT_LAYER2_V2_COMPLETENESS_AUDIT.md` and `docs/TDDT_TEP_V2_CONFORMANCE_AUDIT.md`.


### Air density output / Air density output

`MicroMetTwin.fmu` exports `air_density` (`kg/m3`, VR=246), derived from the final operational pressure, temperature and relative humidity. It is an operational thermodynamic extension and does not alter the original MicroMet equations (1-33).


## TDDT uncertainty extension 2026-08-21
The Layer-2 TEP now quantifies `wind_u_3dw`, `wind_v_3dw`, `diagnostic_vertical_wind`, `wind_speed_3d`, and `air_density` with per-cell std/variance/full covariance; runtime gates preserve conservative behavior when 3DW is invalid.

### TEP manufacturer safety (v20260824_0944)

The historical name `python/build_tddt_layer2_tep_v2.py` has been retained only as the deprecated compatibility input. This file no longer has the old six-output builder in it and redirects to `build_tddt_layer2_tep_v3.py`; `python/build_tddt_layer2_tep.py` also runs v3 directly. So no remaining entry point can downgrade `resources/tddt_layer2/tep` to the old six-output schema.
