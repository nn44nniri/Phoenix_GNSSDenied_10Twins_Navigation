# SARG Dataset Architecture — 2 Version

> **Amendment of version 2:** All components of version 1 have been preserved. Only the cardinality convention and CRP coverage for region-based runtime is explicit: in all runtime formulas and algorithms, `N_CRP` means `N_CRP,in-region`, i.e., the number of clusters with valid spatial evidence within the `region_v1.geojson` reference range. The total number of catalog clusters with `N_CRP,total` maintained and clusters lacking regional presence are catalog-only audited.

Based on the twin `MESA_NAV_Multi-field_Excited_Self_Anchoring_Navigation_v3.md` navigation estimators and `WingMPET_Unified_fixed_wing_mechanical_path_time_energy_formalism_FA_revised_v2.md` flight simulator and `CRP` data set detailed in the `classification_crp_v1.md` file attached, specify the following:
1- Define the `SARG` dataset.
2 - Explain the exact structure of the `SARG` dataset in detail. This dataset must be a very simple structure and free of complexity to be easy to read for an edge device.
3: Identify the role of each twin in supplying `SARG` data.
4- Specify the status tag of each `SARG` record and its states in the proposed file structure.

Note 1: The `SARG` dataset, must contain all regimes and all phases, meaning that this dataset must contain the 10 reference scenario. In the 1 scenario, from origin to destination by selecting the R1 regime, using the capacity of all phases in this scenario participate in the state of **All climate clusters with valid spatial evidence within the operating range (`CRP_in-region`)**. This trend continues until the end of the 10 scenario. Clusters that exist only in the CRP catalog but do not have location evidence within the operating range are audited in metadata but do not have fictitious records and spatial paths for runtime.

Note 2: To build the context-aware `SARG` dataset, the flight simulator and navigation estimator are executed as `stand-alone` only relative to the origin/destination (by reading the multi-layer map whose layer details are in the `CRP_and_map_layers_complete_user_guide_FA_v1.md` attached file, except for the climate layer). This means that there are no slow loops, mesos and sharpness in these runs.
The main condition is that records have status, confidence, WingMPET reference output and navigation indicators MESA-NAV. SARG is used as reference and prior, not definitive truth for all unknown circumstances.




## The main summation

In this design, the `SARG` dataset is a simple, offline reference library of mission–flight–energy–navigation behavior of the UAV, built for a given origin and destination, running two twins independently:

\[
\boxed{
CRP + Map + Origin + Destination
\rightarrow
WingMPET
\rightarrow
MESA\text{-}NAV
\rightarrow
SARG
}
\]

In the production of SARG:

* There are no spicy, meso or slow loops;
* `WingMPET` and `MESA-NAV` run as `stand-alone`;
* 10 independent reference execution is performed for `R1` to `R10` regimes;
* In each reference run, all phases `P1` to `PX` and **all clusters with a valid spatial presence within the operating range** are checked;
* Catalog-only clusters are not deleted and remain auditable in metadata;
* The final output is stored in the form of several small, simple, readable CSV files sequentially on the edge device.

---

# 1. Definition of SARG Data Set

Suggested name:

\[
\boxed{
\text{SARG}
===========

\text{Stage–Aware Reference Guidance}
}
\]

The proposed formal definition:

> Data set `SARG` An Offline Library, stage aware and context aware that for any operating regime, Each mission phase and each peripheral cluster `CRP` **Possess valid location evidence within the operating area**, Emulator Reference Answer `WingMPET` and the ability to execute navigation of that response by `MESA-NAV` Saves it in the form of a compressed record.

Each record responds:

1. Which reference scenario are we in?
2. What is the chosen regime?
3. What is the mission phase?
4. Environmental conditions belong to which CRP cluster?
5. What route, time, energy and safety margins has WingMPET predicted?
6. How does MESA-NAV evaluate its implementation in terms of drift, uncertainty and observability?
7. Is this combination usable, conditional, invalid or inflightable?

---

# 2. Base unit of a SARG record

The base unit is defined as follows:

\[
\boxed{
\text{A record}
===============

\text{A scenario}
\times
\text{A phase}
\times
\text{A cluster CRP Inside the Zone}
}
\]

The three cardinalities of the CRP are separated:

* `N_CRP,total`: the total number of unique clusters of the source catalog;
* `N_CRP,in-region`: the number of clusters that have valid spatial evidence in `region_v1.geojson`;
* `N_CRP,catalog-only = N_CRP,total - N_CRP,in-region`: Catalog clusters lacking location presence in the operating area.

Canonical runtime convention version 2:

\[
\boxed{N_{CRP}=N_{CRP,in-region}}
\]

So:

\[
N_{\mathrm{records}}
====================

10
\times
N_{\mathrm{phases}}
\times
N_{\mathrm{CRP,in-region}}.
\]

With the phases:

\[
\mathcal P=
\{P1,P2,P3,P4,P5,PX\}
\]

We have:

\[
N_{\mathrm{records}}
====================

60N_{\mathrm{CRP,in-region}}.
\]

For example, if the CRP catalog has 32 clusters, but 30 clusters have valid spatial evidence within the region:

\[
N_{\mathrm{records}}
====================

10\times6\times30
=1800.
\]

In this example:

```text
N_CRP,total = 32
N_CRP,in-region = 30
N_CRP,catalog-only = 2
```

Catalog-only clusters are not deleted; their identifiers, such as `28` and `29` in the current instance, are recorded in metadata and `region_context.json`, but they are not created for artificial spatial paths.

This number corresponds to the SARG Summary Table. path files may have multiple waypoints for each record.

---

# 3. Definition of 10 reference scenario

Each scenario is devoted to exactly one regime:

| Scenario | Diet regime  | Nature of reference            |
| -----: | ----- | --------------------- |
|  `S01` | `R1`  | Economic win           |
|  `S02` | `R2`  | Endurance or Endurance |
|  `S03` | `R3`  | Balanced compromise         |
|  `S04` | `R4`  | Flying fast            |
|  `S05` | `R5`  | Wind resistant    |
|  `S06` | `R6`  | Ground Safety and Barrier     |
|  `S07` | `R7`  | Return to origin        |
|  `S08` | `R8`  | Emergency landing          |
|  `S09` | `R9`  | Tolerance of downtime            |
|  `S10` | `R10` | Out of danger           |

In each scenario, the main regime does not change:

\[
S_i\leftrightarrow R_i.
\]

But the phases and peripheral clusters change within the same scenario.

For example:

\[
S01=
\left\{
R1,
P1\ldots PX,
C_1\ldots C_{N_{CRP,in-region}}
\right\}.
\]

As such:

\[
S10=
\left\{
R10,
P1\ldots PX,
C_1\ldots C_{N_{CRP,in-region}}
\right\}.
\]

---

# 4. Meaning of "Partnership of All Phases"

In each scenario there should be records for all phases:

| Phase code | Title                   |
| ------ | ----------------------- |
| `P1`   | He got up                  |
| `P2`   | Climbing                    |
| `P3`   | Cruise                    |
| `P4`   | Maneuvering or reprogramming |
| `P5`   | Near or Landing            |
| `PX`   | Emergency or Return       |

But the existence of the record does not mean that the phase must have been executed in the normal direction.

For example, in a slow run, `PX` may not occur. In this case, the record will still exist, but the situation will be:

```text
phase_used = 0
record_status = NOT_TRIGGERED
```

This method has two advantages:

* The structure of all scenarios remains the same;
* The edge device does not require complex search or missing record management to find the phase.

---

# 5. Meaning of "Partnership of all CRP clusters"

The CRP collection is made up of combining climatic variables, land, infrastructure, time, and in a more complete version of the magnetic field. The main files include cluster catalog, cell assignment, and cluster ID raster map.

In version 2, "all CRP clusters" for runtime means **all clusters with valid spatial presence within the operating range**, not all global catalog rows.

Membership is designated a place of the community of credible evidence:

\[
CRP_{in-region}=CRP_{raster}\cup CRP_{assignments}\cup CRP_{representatives}.
\]

Sources of credible evidence include:

1. `crp_cluster_map.tif` by checking all time bands;
2. `crp_cell_assignments.csv.gz` or equivalent if you have coordinates;
3. centroid or representative point cluster.

The mere existence of `cluster_id` in `crp_cluster_catalog.csv` alone is not location evidence.

For each scenario and each phase all `CRP_in-region` clusters should be evaluated:

\[
\forall S_i,\forall P_j,\forall C_k\in CRP_{in-region}:
\quad
X_{i,j,k}\in SARG.
\]

A cluster that exists only in the catalog but does not appear in any timeband, cell allocation, or representative point inside Polygon is catalog-only. Such a cluster must be recorded in the metadata, but creating centroid or dummy path to force it into the region is not allowed.

If the cluster map has multiple time bands, the regional membership of the community of all bands is valid. For example:

```text
00–06
06–12
12–18
18–24
```

A cluster that occurs only in one of these windows within the region is a valid `CRP_in-region` member.

CRP stores the climate for the time windows, along with temperature, humidity, wind components, wind speed and direction, pressure, air density, cluster ID and confidence, or provides the necessary context for their extraction.

---

# 6. Shared inputs of SARG build

## 6.1. Mission Input

```text
origin_lon
origin_lat
origin_alt_m
destination_lon
destination_lat
destination_alt_m
```

## 6.2. Map Layers

Layer `terrain_obstacles.tif` includes height, slope, slope direction, road, building, building height and natural and artificial barriers.

Layers used:

```text
terrain_obstacles.tif
climate_contexts.tif
magnetic_anomaly.tif
vectors.gpkg
CRP/crp_cluster_catalog.csv
CRP/crp_cluster_map.tif
```

For a low memory device, the map should be read window-based or block-based, not full loading in RAM. The map guide also recommends reading small raster windows.

## 6.3. Parameter of UAV

```text
mass
wing_area
drag_parameters
lift_limits
stall_speed
maximum_speed
bank_limits
climb_limits
propulsion_parameters
battery_or_fuel_parameters
```

## 6.4. Parameters of MESA-NAV

```text
sensor_noise_profile
sensor_bias_profile
initial_position
initial_velocity
initial_heading
initial_covariance
map_uncertainty
wind_model_uncertainty
magnetic_map_uncertainty
```

---

# 7. method of running stand-alone

## 7.1. Run WingMPET

For each combination:

\[
(S_i,R_i,C_k),\qquad C_k\in CRP_{in-region}
\]

WingMPET runs from origin to destination:

\[
Y^W_{i,k}
=========

WingMPET
\left(
O,D,R_i,C_k,\mathcal M
\right).
\]

WingMPET produces the following:

* the reference path;
* the waypoints;
* mechanical state;
* the time;
* energy or fuel;
* air and ground speed;
* effect of wind;
* the land and the obstacles;
* the possibility of reaching;
* Phases passed.

WingMPET is designed for track, time, energy, flight limits, terrain, obstacles and wind.

## 7.2. Sensor data build

From the truth generated by WingMPET, artificial sensor data is created:

```text
IMU
pitot
3D airflow
magnetometer
barometer
actuator telemetry
clock
```

They will be added to:

```text
noise
bias
scale error
delay
dropout
temperature drift
model mismatch
```

## 7.3. Run MESA-NAV

MESA-NAV is implemented without receiving straight truth:

\[
Y^M_{i,k}
=========

MESA
\left(
Z_{i,k},
O,
DEM,
W_{map},
B_{map},
P_{prior}
\right).
\]

Its output includes:

* Estimated state of affairs;
* covariance;
* Estimated wind;
* the bias;
* horizontal information;
* The viewability index;
* The flag is the validity of the anchors.

MESA-NAV expressly provides that the horizontal position is deemed valid only after the observability test; in the event of a lack of horizontal information rating, only relative diffusion and honest uncertainty growth are permitted.

## 7.4. Matching two outputs

\[
e_p=
\hat{\mathbf p}_{MESA}
----------------------

\mathbf p_{WingMPET}^{true},
\]

\[
e_v=
\hat{\mathbf v}_{MESA}
----------------------

\mathbf v_{WingMPET}^{true},
\]

\[
e_w=
\hat{\mathbf w}_{MESA}
----------------------

\mathbf w_{WingMPET}^{true}.
\]

The result of each phase and cluster is then converted into a simple SARG record.

---

# 8. Suggested file structure

The main structure:

```text
SARG/
├── metadata.json
├── scenarios.csv
├── sarg_records.csv
├── routes/
│   ├── S01_C001.csv
│   ├── S01_C002.csv
│   ├── ...
│   └── S10_Cnnn.csv
├── status_codes.csv
└── README.md
```

The structure was deliberately kept small.

There are only five types of files:

1. information of the entire collection;
2. List of 10 scenarios;
3. The main table of records;
4. the waypoints of the path;
5. Culture of status codes.

---

# 9. File `metadata.json`

This file is read only once.

```json
{
  "dataset": "SARG",
  "version": 2,
  "origin": [-105.300, 40.010, 1650.0],
  "destination": [-105.280, 40.025, 1660.0],
  "scenario_count": 10,
  "phase_count": 6,
  "crp_cluster_count_total": 32,
  "crp_cluster_count_in_region": 30,
  "crp_cluster_count_catalog_only": 2,
  "crp_cluster_count": 30,
  "crp_cardinality_contract": "N_CRP = N_CRP,in-region",
  "catalog_clusters_absent_from_region": [28, 29],
  "record_count": 1800,
  "expected_record_count_formula": "10 * 6 * N_CRP,in-region",
  "expected_policy_count_formula": "10 * N_CRP,in-region",
  "coordinate_frame": "ENU",
  "map_crs": "EPSG:32613",
  "distance_unit": "m",
  "speed_unit": "m/s",
  "time_unit": "s",
  "energy_unit": "Wh",
  "angle_unit": "deg",
  "missing_value": -9999
}
```

It is better for edge machine:

* The field names are fixed;
* The missing value is always `-9999`;
* No long text values are stored in the main table.

---

# 10. File `scenarios.csv`

This file only has 10 rows:

```csv
scenario_id,regime_id,regime_code,active
1,1,R1,1
2,2,R2,1
3,3,R3,1
4,4,R4,1
5,5,R5,1
6,6,R6,1
7,7,R7,1
8,8,R8,1
9,9,R9,1
10,10,R10,1
```

Regime descriptions are kept in `README.md`, not in any record.

---

# 11. Original `sarg_records.csv` file

## 11.1. Principle of design

This file should be:

* have a fixed header;
* Include only numbers and shortcodes;
* No internal array or JSON;
* be sorted by `scenario_id, crp_id, phase_id`;
* Be readable line by line.

## 11.2. Final Proposal Columns

```csv
record_id,
scenario_id,
regime_id,
phase_id,
crp_id,
record_status,
phase_used,
wing_status,
mesa_status,
flight_ok,
nav_ok,
origin_x,
origin_y,
destination_x,
destination_y,
phase_start_x,
phase_start_y,
phase_end_x,
phase_end_y,
path_length_m,
flight_time_s,
airspeed_mean_ms,
groundspeed_mean_ms,
wind_u_mean_ms,
wind_v_mean_ms,
energy_used_wh,
energy_remaining_wh,
min_ground_clearance_m,
min_obstacle_clearance_m,
position_error_m,
velocity_error_ms,
heading_error_deg,
position_sigma_m,
wind_error_ms,
observability_score,
wing_confidence,
mesa_confidence,
record_confidence,
route_file_id
```

This structure has about 38 columns and is still simple for the edge machine because all fields are scalar.

---

# 12. Definition of Columns

## 12.1. IDs

| Column            | Type of type      | Meaning              |
| --------------- | -------- | ----------------- |
| `record_id`     | `uint32` | Unique record identifier |
| `scenario_id`   | `uint8`  | 1 to 10           |
| `regime_id`     | `uint8`  | 1 to 10           |
| `phase_id`      | `uint8`  | 1 to 6            |
| `crp_id`        | `uint16` | Cluster ID        |
| `route_file_id` | `uint32` | The path file identifier   |

## 12.2. Statuses

| Column            | Type of type     |
| --------------- | ------- |
| `record_status` | `uint8` |
| `phase_used`    | `uint8` |
| `wing_status`   | `uint8` |
| `mesa_status`   | `uint8` |
| `flight_ok`     | `uint8` |
| `nav_ok`        | `uint8` |

## 12.3. Position

```text
origin_x
origin_y
destination_x
destination_y
phase_start_x
phase_start_y
phase_end_x
phase_end_y
```

All stored in local device in meters. Longitude/latitude is not necessary in each record.

## 12.4. WingMPET Output

```text
path_length_m
flight_time_s
airspeed_mean_ms
groundspeed_mean_ms
wind_u_mean_ms
wind_v_mean_ms
energy_used_wh
energy_remaining_wh
min_ground_clearance_m
min_obstacle_clearance_m
```

## 12.5. MESA-NAV output

```text
position_error_m
velocity_error_ms
heading_error_deg
position_sigma_m
wind_error_ms
observability_score
```

## 12.6. confidence

```text
wing_confidence
mesa_confidence
record_confidence
```

All in the form of:

\[
0\le q\le1.
\]

Final confidence:

\[
q_{\mathrm{record}}
===================

q_{\mathrm{Wing}}
q_{\mathrm{MESA}}
q_{\mathrm{CRP}}.
\]

If you wish to avoid too much drop:

\[
q_{\mathrm{record}}
===================

\left(
q_{\mathrm{Wing}}
q_{\mathrm{MESA}}
q_{\mathrm{CRP}}
\right)^{1/3}.
\]

---

# 13. file of paths

To prevent `sarg_records.csv` from being enlarged, waypoints should be stored in separate file:

```text
routes/S01_C001.csv
routes/S01_C002.csv
...
routes/S10_C012.csv
```

Structure of each file:

```csv
point_id,phase_id,x_m,y_m,h_m,time_s,airspeed_ms,energy_remaining_wh
0,1,0.0,0.0,1650.0,0.0,18.0,500.0
1,1,25.0,10.0,1653.0,1.5,18.5,499.7
2,2,52.0,21.0,1660.0,3.0,19.0,499.1
```

Each path file corresponds to:

\[
\text{A scenario}
+
\text{A cluster }CRP_{in-region}
\]

is and phase is detected from column `phase_id`.

This method is better than creating separate files for each phase because it reduces the number of files:

\[
N_{\mathrm{route-files}}
========================

10N_{\mathrm{CRP,in-region}},
\]

No:

\[
60N_{\mathrm{CRP,in-region}}.
\]

---

# 14. Original status label of each record

A single, definite field with the name:

```text
record_status
```

It is suggested.

## The original codes

|   Code code | Name              | Meaning                                               |
| ---: | ---------------- | -------------------------------------------------- |
|  `0` | `VALID`          | Flight and navigation are both valid.                       |
|  `1` | `VALID_LOW_CONF` | Authentic but low confidence.                     |
|  `2` | `FLIGHT_ONLY`    | WingMPET Valid, navigation MESA Invalid                |
|  `3` | `NAV_ONLY`       | MESA estimates stable, but WingMPET route unflyable |
|  `4` | `NOT_TRIGGERED`  | Phase is not activated in this run                      |
|  `5` | `INFEASIBLE`     | Path is not flyable for regime and cluster              |
|  `6` | `UNOBSERVABLE`   | Horizontal position of MESA is not observable                  |
|  `7` | `DIVERGED`       | The estimator has diverged                             |
|  `8` | `MAP_INVALID`    | Map or cluster data is invalid                      |
|  `9` | `SENSOR_INVALID` | Artificial or real sensor data is not enough.                |
| `10` | `OUT_OF_RANGE`   | The variable is outside the valid limits of the model                   |
| `11` | `FAILED`         | Scenario execution is not complete                         |

---

# 15. Rule of production final status

## Status of `VALID`

\[
flight_ok=1,
\quad
nav_ok=1,
\quad
q_{\mathrm{record}}\ge q_{\min}.
\]

## Status of `VALID_LOW_CONF`

\[
flight_ok=1,
\quad
nav_ok=1,
\quad
0<q_{\mathrm{record}}<q_{\min}.
\]

## Status of `FLIGHT_ONLY`

\[
flight_ok=1,
\quad
nav_ok=0.
\]

Example: The path is energy and barrier valid, but MESA is not sufficiently observability.

## Status of `NAV_ONLY`

\[
flight_ok=0,
\quad
nav_ok=1.
\]

This mode is not usually used for operational reference data, but is useful for failure analysis.

## Status of `NOT_TRIGGERED`

\[
phase_used=0.
\]

For example, `PX` was not activated on a normal mission.

## Status of `INFEASIBLE`

One of the following conditions holds:

\[
V_a<V_{\mathrm{stall}},
\]

\[
h_{\mathrm{clr}}<h_{\mathrm{clr,min}},
\]

\[
d_{\mathrm{obs}}<r_{\mathrm{safe}},
\]

\[
E_{\mathrm{final}}<E_{\mathrm{reserve}}.
\]

## Status of `UNOBSERVABLE`

\[
\operatorname{rank}(\Lambda_p)<2
\]

Or:

\[
O_p<\tau_O.
\]

MESA-NAV for the same situation should increase covariance and refrain from declaring absolute position.

## Status of `DIVERGED`

For example:

\[
\operatorname{tr}(P_p)>P_{\max}
\]

Or the estimate error crosses the acceptable range.

---

# 16. Internal Status of WingMPET

Field:

```text
wing_status
```

|  Code code | Meaning                 |
| --: | -------------------- |
| `0` | Successful                 |
| `1` | Unreachable destination  |
| `2` | Land collision          |
| `3` | Barrier collision          |
| `4` | Staying still             |
| `5` | Inadequate energy         |
| `6` | Speed or Bank Unauthorised |
| `7` | Solver did not converge.      |
| `8` | Map or Invalid Wind  |

---

# 17. Internal Status of MESA-NAV

Field:

```text
mesa_status
```

|  Code code | Meaning                        |
| --: | --------------------------- |
| `0` | Authentic and Observable         |
| `1` | Valid but low confidence     |
| `2` | Only relative position.             |
| `3` | Visible Single Direction Horizontal    |
| `4` | Horizontally Observing          |
| `5` | Peripheral anchors have been ruled out    |
| `6` | Great covariance             |
| `7` | Divergent estimation                 |
| `8` | Insufficient sensor data            |
| `9` | Invalid wind map or magnetism |

---

# 18. File `status_codes.csv`

```csv
group,code,name
record,0,VALID
record,1,VALID_LOW_CONF
record,2,FLIGHT_ONLY
record,3,NAV_ONLY
record,4,NOT_TRIGGERED
record,5,INFEASIBLE
record,6,UNOBSERVABLE
record,7,DIVERGED
record,8,MAP_INVALID
record,9,SENSOR_INVALID
record,10,OUT_OF_RANGE
record,11,FAILED
wing,0,OK
wing,1,GOAL_UNREACHABLE
wing,2,TERRAIN_COLLISION
wing,3,OBSTACLE_COLLISION
wing,4,STALL
wing,5,ENERGY_INSUFFICIENT
mesa,0,OK
mesa,2,RELATIVE_ONLY
mesa,4,UNOBSERVABLE
mesa,7,DIVERGED
```

On the edge device, reading this file is optional; the main logic can work directly with numeric codes.

---

# 19. Arrangement of records

Fixed order:

```text
scenario_id
  → crp_id (It was just CRP_in-region; Tidyed up)
    → phase_id
```

For example:

```text
S01,C000,P1
S01,C000,P2
...
S01,C027,PX
S01,C030,P1
S01,C031,PX
...
S10,C031,PX
```

If the raw CRP identifiers are not continuous, such as the absence of `28` and `29`, the cluster's sorted local index in `CRP_in-region` should be used to calculate the offset, and the raw `crp_id` itself should be stored in the record unchanged.

The record ID is defined with `c_local`:

\[
record_id
=========

\left[
(s-1)N_C N_P
+
(c_{local}-1)N_P
+
(p-1)
\right]+1,
\]

In which case:

\[
N_C=N_{CRP,in-region},\qquad N_P=6.
\]

So:

\[
record_id
=========

(s-1)(6N_C)
+
(c_{local}-1)6
+
p.
\]

This formula allows the edge device to calculate the offset record without complex table searches; the `crp_id → c_local` mapping must be read from the `selected_cluster_ids` index or the accompanying compressed index of the set.

---

# 20. Even simpler structure for very limited device

For very limited hardware, `sarg_records.csv` can be converted to fixed-length binary file:

```text
records.bin
```

The structure of each record, for example:

```c
typedef struct {
    uint32_t record_id;
    uint8_t scenario_id;
    uint8_t regime_id;
    uint8_t phase_id;
    uint16_t crp_id;
    uint8_t record_status;
    uint8_t phase_used;
    uint8_t wing_status;
    uint8_t mesa_status;
    uint8_t flight_ok;
    uint8_t nav_ok;

    float path_length_m;
    float flight_time_s;
    float energy_used_wh;
    float energy_remaining_wh;
    float min_ground_clearance_m;
    float min_obstacle_clearance_m;

    float position_error_m;
    float heading_error_deg;
    float position_sigma_m;
    float observability_score;

    float record_confidence;
    uint32_t route_file_id;
} SargRecord;
```

This version:

* No parser is complicated;
* Random access is direct;
* Each record has a fixed size;
* It is more suitable for C/C++ and embedded.

However CSV should be kept as canonical version and `records.bin` be deployment version.

---

# 21. Detailed Role of WingMPET

WingMPET is responsible for producing truth and mission reference:

| Data                   | The Role of WingMPET |
| ---------------------- | ------------ |
| Reference path              | Production        |
| waypoint               | Production        |
| Time                   | Production        |
| The length of the route.               | Production        |
| Energy or Fuel          | Production        |
| Wind applied          | Register          |
| Air and ground speed     | Production        |
| Earth Clearance         | Calculation of calculation       |
| Obstacle clearance         | Calculation of calculation       |
| Mission Phase            | Determination        |
| The possibility of reaching            | Determination        |
| The state of despair         | Determination        |
| State of Energy            | Determination        |
| Artificial sensor truth data | Base of production  |

---

# 22. The exact role of MESA-NAV

MESA-NAV is responsible for generating the applicable navigation reference:

| Data                      | Role of MESA-NAV  |
| ------------------------- | ------------- |
| Estimated position             | Production         |
| Estimated speed               | Production         |
| Estimated attitude           | Production         |
| Estimated wind                | Production         |
| Sensor bias                | Production         |
| covariance                | Production         |
| Position error relative to truth | Common calculation  |
| Speed error                 | Common calculation  |
| Heading Error              | Common calculation  |
| Horizontal visibility         | Assessment       |
| Reputation of anchors             | Assessment       |
| Confidence Navigation         | Production         |
| Ability to run without GNSS    | Determination         |
| The path or waypoint.          | It does not produce |
| Decision of the Regime                | It does not produce |

MESA-NAV is not a route planner or command selector; its output is status, covariance, environmental parameters and validity indicators.

---

# 23. Role of CRP

CRP in SARG has a context index role:

\[
CRP_ID
\rightarrow
\{
temperature,
humidity,
wind,
pressure,
air\ density,
terrain,
obstacles,
time,
magnetic\ context
\}.
\]

In version 2, only `CRP_ID` members of `CRP_in-region` are allowed for runtime retrieval. Catalog-only identifiers are kept solely for provenance.

To read on edge:

```text
Current context
      ↓
Find in-region CRP_ID
      ↓
Map CRP_ID to compact local index
      ↓
Compute record_id
      ↓
Read one SARG record
      ↓
Read route only if needed
```

The package guide also suggests the pattern of reading a pixel or small window, getting the cluster ID, and referring to the compressed catalog.

---

# 24. SARG Construction Algorithm

```text
The entrance:
    region_v1.geojson
    Origin
    Destination
    UAV configuration
    multilayer map
    CRP catalog, cluster map and assignments
    WingMPET
    MESA-NAV

First of all:
    1. Range WGS84 Read and Read CRS Turn the map.
    2. All Rester Time Bands CRP And check all the location evidence.
    3. CRP_in-region the Community of Authentic Evidence Polygon Build.
    4. CRPthe High catalog-only the Door metadata Do an audit; Don't make artificial paths for them.

for scenario_id from 1 to 10:

    regime_id = scenario_id

    For each crp_id in CRP_in-region:

        1. Representative and context The Real Cluster CRP Read it.

        2. WingMPET the Face stand-alone Run:
              origin → destination
              regime = regime_id
              climate/terrain context = crp_id

        3. truth Pathway, Time, Energy, clearance
           And save the phases.

        4. from truth Build artificial sensor data.

        5. MESA-NAV the Face stand-alone Run.

        6. Estimated estimate MESA the U S truth WingMPET Compare.

        7. for phase_id from P1 to PX:

              If the phase has been implemented:
                   values of the same interval aggregate Ken.
              If not:
                   phase_used = 0
                   status = NOT_TRIGGERED

              wing_status Designate it.
              mesa_status Designate it.
              record_status Designate it.
              confidence Calculate the final.

              A line in sarg_records.csv Write down.

        8. waypointthe entire path in the file route Save.

Control at the end:
    record_count == 10 × 6 × N_CRP,in-region
    route_count  == 10 × N_CRP,in-region
    report_count == 10 × N_CRP,in-region
```

---

# 25. Final definition of SARG

\[
\boxed{
SARG_{runtime}
====

\left\{
X_{s,c,p}
\;\middle|\;
s\in\{1,\ldots,10\},
c\in CRP_{in-region},
p\in\{P1,\ldots,PX\}
\right\}
}
\]

Which:

\[
X_{s,c,p}
=========

[
ID,
R_s,
P_p,
C_c,
Y^{Wing},
Y^{MESA},
Status,
Confidence
].
\]

And the final count contract of the 2 version:

\[
\boxed{N_{SARG}=60N_{CRP,in-region}}
\]

In this definition:

* `WingMPET` specifies **what flight is possible in terms of route, time, energy and mechanical safety**;
* `MESA-NAV` specifies **whether the same flight without GNSS is applicable in terms of estimation and observability**;
* `CRP` specifies **the record corresponds to which actual environmental context within the region**;
* `record_status` converts the end result of each combination into a simple numeric code;
* `N_CRP,total` is retained for catalog provenance, but `N_CRP,in-region` is canonical runtime cardinality.

Therefore, the proposed SARG version, despite covering 10 regime, 6 phase and all CRP clusters having regional presence, is not complicated for the edge device; the device has only one valid `CRP_ID` within the region, one `regime_id` and one `phase_id`, and reads exactly a fixed length record from it.

For the current example:

```text
N_CRP,total = 32
N_CRP,in-region = 30
catalog_clusters_absent_from_region = [28, 29]
N_SARG = 10 × 6 × 30 = 1800
N_route = N_report = 10 × 30 = 300
```

The convention maintains the principle of full scanario/phase/context coverage, without the absence of a location cluster being artificially imposed on the operating area.
