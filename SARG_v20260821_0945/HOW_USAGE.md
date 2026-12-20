# HOW_USAGE.md — SARG Dataset Builder v2.1.0

This document is the complete call-and-use guide for the implementation contained in `SARG_v20260821_0944`; it describes the interfaces that the package actually exposes and does not invent unsupported switches or data fields.

## 1. Package purpose and canonical contracts

- SARG builds an offline safe/reference dataset by orchestrating `WingMPET.fmu` and `MESA_NAV.fmu` through the independent `twins_fmi` Layer-2 library.
- The canonical record key is `(regime_id, phase_id, crp_id)` and the exact runtime selector is `Select_SARG(r_m, s_m, k_m*)`, where `s_m ≡ p_m` is the current mission phase/stage.
- If the current regime is unknown, SARG returns all valid Regime candidates for the requested Phase×CRP context and never selects a regime implicitly.
- Dataset cardinality is `N_SARG = 10 × 6 × N_CRP,in-region`, while policy/report cardinality is `10 × N_CRP,in-region`.
- The authoritative geodetic CRS is WGS 84 / `EPSG:4326`, projected map coordinates use the raster CRS such as `EPSG:32613`, the declared local frame is `ENU`, and vertical route coordinates use `MSL`.
- Missing summary values for non-triggered or invalid phases use the numeric sentinel `-9999.0`.
- Flight, navigation, safety, energy, and trajectory model calculations are delegated to FMU operations; Python performs I/O, adaptation, phase scheduling, retry/rejection, aggregation, and serialization.

## 2. Requirements and installation

### 2.1 Runtime requirements

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| Python | >=3.10 | version | Python interpreter required by `pyproject.toml`; the bundled examples call `python3.13`. |
| numpy | >=1.24 | package | Numerical array dependency used by report generation and terrain processing. |
| pandas | >=2.0 | package | Tabular dependency used to read, aggregate, index, and serialize SARG/CRP data. |
| PyYAML | >=6.0 | package | YAML dependency used by helper I/O and the external twin configuration stack. |
| rasterio | >=1.3 | package | GeoTIFF and CRS dependency used for terrain sampling, masking, and WGS84↔map transformations. |
| plotly | >=5.20 | package | Interactive 3D report dependency used by `sarg-report`. |
| pyarrow | >=14.0 | optional package | Optional Parquet backend; install it only if `sarg_patterns.parquet` is required. |

### 2.2 Installation commands

```bash
python3 -m venv env
source env/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
```

Install optional Parquet support with:

```bash
python -m pip install -e ".[parquet]"
```

The installed console entry points are `sarg-build` and `sarg-report`; the equivalent module calls are `python -m sarg_builder.cli` and `python -m sarg_builder.report_cli`.

## 3. Required external Layer-2 twins library

`--twins-library` must point to a directory with this minimum layout:

```text
<twins-library>/
├── python/twins_fmi/__init__.py
├── python/twins_fmi/library.py
├── python/twins_fmi/formula_fmi.py
├── python/twins_fmi/native_fmu.py
├── python/twins_fmi/drone_config.py
├── fmus/WingMPET.fmu
├── fmus/MESA_NAV.fmu
└── config/phoenix_drone_v3.yaml
```

The public external package must export `TwinsLayer2`, `FormulaFMU`, and `DroneConfig`; SARG does not duplicate the external FMU loader or FMU lifecycle manager.

## 4. Environment variables used by the bundled shell examples

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| TWINS_LIBRARY | filesystem path | Directory | Root of the independent Layer-2 twin package; `run_build.sh` passes it to `--twins-library`. |
| MAPS | filesystem path | Directory or GeoTIFF | Map-root path; the build script also uses `$MAPS/CRP` as the CRP source. |
| REGION_FILE | filesystem path | GeoJSON | Authoritative WGS84 mission-region file passed to both build and report commands. |
| SARG_OUTPUT | filesystem path | Directory | Destination directory for the generated SARG dataset and reports. |

Note: `TWINS_LIBRARY` is declared in the bundled `run_reports.sh` but the report CLI itself does not consume that variable.

## 5. Command-line interface: build the SARG dataset

### 5.1 Canonical call

```bash
sarg-build \
  --twins-library /absolute/path/to/twins_layer2_vYYYYMMDD_HHMM \
  --maps /absolute/path/to/region_v1_map \
  --crp /absolute/path/to/region_v1_map/CRP \
  --region-file ./region/region_v1.geojson \
  --output ./generated/SARG
```

Equivalent module call:

```bash
python -m sarg_builder.cli --twins-library ... --maps ... --crp ... --region-file ... --output ...
```

### 5.2 All `sarg-build` switches

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| `--twins-library` | path | required | Root directory containing `python/twins_fmi`, `fmus`, and `config`; use an absolute or shell-expanded path. |
| `--wingmpet-fmu` | path | optional | Overrides `<twins-library>/fmus/WingMPET.fmu`; use only when the FMU lives outside the standard twins layout. |
| `--mesa-nav-fmu` | path | optional | Overrides `<twins-library>/fmus/MESA_NAV.fmu`; use only when the FMU lives outside the standard twins layout. |
| `--drone-config` | path | optional | Overrides `<twins-library>/config/phoenix_drone_v3.yaml`; the current default file name is `phoenix_drone_v3.yaml`. |
| `--maps` | path | required | Map directory or GeoTIFF source containing terrain data that fully covers the GeoJSON region. |
| `--crp` | path | required | CRP directory or direct CSV catalog path from which regional climate clusters are loaded. |
| `--region-file` | path | optional | WGS84 GeoJSON mission region; the default is the package file `region/region_v1.geojson`. |
| `--output` | path | required | Output directory into which canonical SARG files and `routes/` are written. |
| `--samples-per-pattern` | integer | default 48 | Accepted compatibility option stored in `BuildOptions`, but the current builder does not use it to control generation. |
| `--seed` | integer | default 42 | Accepted compatibility option stored in `BuildOptions`, but the current deterministic builder does not consume it. |
| `--allow-mock-fmu` | flag | deprecated/rejected | This flag is intentionally rejected because the current builder enforces strict FMI-only generation. |


### 5.3 Bundled build script

Run the package example with:

```bash
./examples/run_build.sh
```

The bundled script first builds SARG and then invokes the report generator against the same output directory.

## 6. Command-line interface: generate reports

### 6.1 Canonical call

```bash
sarg-report \
  --sarg ./generated/SARG \
  --maps /absolute/path/to/region_v1_map \
  --region-file ./region/region_v1.geojson \
  --reports ./generated/SARG/reports
```

### 6.2 All `sarg-report` switches

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| `--sarg` | path | required | Generated SARG directory containing `sarg_records.csv`, `routes/`, and related metadata. |
| `--maps` | path | required | Map directory or terrain GeoTIFF used to sample and render the terrain surface. |
| `--reports` | path | optional | Report output directory; the default is `<SARG>/reports`. |
| `--region-file` | path | optional | Authoritative WGS84 GeoJSON region; the default is the package `region/region_v1.geojson`. |
| `--origin-x` | float | map CRS unit | Optional projected origin x/easting override; all four endpoint override switches must be supplied together to activate override mode. |
| `--origin-y` | float | map CRS unit | Optional projected origin y/northing override; the point must still lie inside the GeoJSON polygon. |
| `--destination-x` | float | map CRS unit | Optional projected destination x/easting override; the point must still lie inside the GeoJSON polygon. |
| `--destination-y` | float | map CRS unit | Optional projected destination y/northing override; the point must still lie inside the GeoJSON polygon. |
| `--terrain-max-size` | integer | default 180 | Maximum terrain grid dimension used for downsampled Plotly surface rendering. |
| `--route-points` | integer | default 180 | Report option retained in the interface; the current report implementation does not resample routes from this value. |
| `--vertical-exaggeration` | float | default 1.0 | Multiplier applied to terrain and flight z-values only for visualization. |


## 7. Canonical input formats

### 7.1 Region GeoJSON

- File type: GeoJSON `FeatureCollection`.
- Geodetic CRS: WGS 84 / `EPSG:4326`.
- Coordinate order: `[longitude, latitude]`.
- Region geometry: at least one `Polygon` or `MultiPolygon`.
- Origin/Destination: `Point` features recognized by role-like text, or the first and last coordinates of a route `LineString/MultiLineString` as a fallback.
- Recognized region role words: `region`, `boundary`, `area`, or `mission`.
- Recognized origin role words: `origin`, `start`, `source`, or `departure`.
- Recognized destination role words: `destination`, `goal`, `target`, `end`, or `arrival`.
- Role text is searched in feature properties `role`, `type`, `kind`, `name`, `label`, `id`, and the feature `id`.
- Both Origin and Destination must lie inside the selected polygon geometry.

Minimal usable example:

```json
{
  "type": "FeatureCollection",
  "features": [
    {"type":"Feature","properties":{"feature_role":"region_boundary","name":"Region"},"geometry":{"type":"Polygon","coordinates":[[[-105.31,40.00],[-105.27,40.00],[-105.27,40.03],[-105.31,40.03],[-105.31,40.00]]]}},
    {"type":"Feature","properties":{"feature_role":"start","name":"Start"},"geometry":{"type":"Point","coordinates":[-105.30,40.01]}},
    {"type":"Feature","properties":{"feature_role":"destination","name":"Destination"},"geometry":{"type":"Point","coordinates":[-105.28,40.025]}}
  ]
}
```

### 7.2 Map/terrain input

- `--maps` may be a single GeoTIFF or a directory containing `.tif/.tiff` files.
- The builder prefers `terrain_obstacles.tif`; otherwise it uses the first discovered GeoTIFF for terrain sampling.
- The report generator independently scores raster names and prefers names containing `dem`, `elev`, `terrain`, `dtm`, or `height` while penalizing `slope`, `aspect`, `cluster`, `mask`, `landcover`, and `obstacle`.
- The selected terrain raster must have a valid CRS and must fully cover the projected bounds of the authoritative GeoJSON region.
- Terrain elevations are interpreted as metres MSL by the current SARG contract.

### 7.3 CRP input

The CRP source may be a direct CSV file or a directory containing `crp_cluster_catalog.csv`; the loader also searches `<path>/CRP/crp_cluster_catalog.csv` and recursively below the supplied path.

#### 7.3.1 CRP catalog and assignment aliases

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| cluster_id | integer | — | Canonical cluster identifier; if absent, the loader inserts sequential IDs starting at 0. |
| cluster_code / crp_code / context_code / climate_code | string | — | Accepted aliases for the human-readable CRP code; absent values fall back to `CRP-C###`. |
| state_signature / context_signature / signature | string | — | Legacy combined state signature split positionally into temperature, humidity, and wind only when explicit state columns are absent. |
| temperature_state / temperature_class / thermal_state / temp_state / temp_class | string | — | Accepted aliases for categorical CRP temperature state. |
| humidity_state / humidity_class / moisture_state / rh_state / rh_class | string | — | Accepted aliases for categorical CRP humidity state. |
| wind_state / wind_class / airflow_state / wind_regime | string | — | Accepted aliases for categorical CRP wind state. |
| time_state / time_window / utc_window / time_bin / hour_bin | string | — | Accepted aliases for the required temporal CRP context; missing time context causes the build to fail. |
| temperature*mean or temperature* | float | °C | Token-matched temperature value used as CRP mean air temperature. |
| humidity*mean or humidity* | float | % | Token-matched humidity value used as CRP mean relative humidity. |
| wind*speed*mean / wind*mean / wind* | float | m/s | Token-matched wind speed used as the CRP mean speed. |
| wind*direction*mean / wind*direction | float | deg | Token-matched wind direction used as the CRP mean direction. |
| pressure_mean_pa / pressure_pa_mean / surface_pressure_mean_pa / surface_pressure_pa / air_pressure_mean_pa / pressure_pa / pressure | float | Pa | Accepted pressure aliases; assignment-table variants are also recognized. |
| air_density_mean_kg_m3 / density_mean_kg_m3 / air_density_kg_m3 / density_kg_m3 / air_density / rho | float | kg/m³ | Accepted air-density aliases; assignment-table variants are also recognized. |
| elevation_mean_m / terrain_elevation_mean_m / terrain_elevation_m / elevation_m / terrain_height_m | float | m | Accepted representative elevation aliases used only when pressure must be derived. |
| position*sigma | float | m | Optional token-matched position sigma used in safety inflation; the default is 2.0 m and the minimum accepted value is 0.1 m. |
| wind*sigma | float | m/s | Optional token-matched wind sigma used in safety and residual variance; the default is 1.0 m/s and the minimum accepted value is 0.1 m/s. |
| confidence / cluster_confidence / crp_confidence / quality_confidence / quality_score | float | 0..1 or 0..100 | Optional CRP quality confidence; values in 1..100 are divided by 100 and absence defaults to 1.0. |


#### 7.3.2 CRP cell assignments

If `crp_cell_assignments.csv.gz` exists, the loader can aggregate `time_state`, pressure, density, and elevation back to the cluster catalog when those cluster-level fields are absent.

Spatial membership inside the GeoJSON region is proven by the union of all temporal bands in cluster rasters, cell-assignment coordinates, and catalog representative coordinates; only clusters with actual in-region spatial evidence are used.

#### 7.3.3 CRP fallback rules

- Missing pressure is derived from CRP elevation with the ISA tropospheric relation; if elevation is also missing, the derivation uses 0 m.
- Missing density is derived from pressure, temperature, and humidity; if density is missing and temperature/humidity are unavailable, the build fails.
- After climate-context construction, non-finite route temperature falls back to 15 °C, humidity to 50 %, wind speed to 3 m/s, and wind direction to 0° before FMI calls.
- CRP wind is environmental/map context and is never synthesized as a physical `ULTRASONIC_WIND` observation in the Phoenix-FA MESA contract.

### 7.4 Phoenix YAML keys directly read by SARG orchestration

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| battery.usable_energy_Wh | float | Wh | Usable battery energy used to calculate `energy_remaining_wh`; it falls back to `battery.nominal_energy_Wh`. |
| battery.nominal_energy_Wh | float | Wh | Nominal battery energy used as the mission energy normalization reference; an additional fallback is `derived.nominal_energy_Wh` then 24 Wh. |
| derived.nominal_energy_Wh | float | Wh | Fallback nominal battery energy used only when the primary battery key is absent. |
| mass.empty_or_flight_mass_kg | float | kg | Primary vehicle mass used by WingMPET aerodynamic/envelope calls; it falls back to `derived.mission_mass_kg` then 0.65 kg. |
| derived.mission_mass_kg | float | kg | Fallback mission mass used when the primary mass key is absent. |
| model.gravity_m_s2 | float | m/s² | Gravitational acceleration used to form the lift command; the fallback is 9.80665 m/s². |
| geometry.wing_area_m2 | float | m² | Wing reference area passed to WingMPET aerodynamic operation 9; the fallback is 0.12 m². |
| aerodynamics.cd0 | float | — | Zero-lift drag coefficient passed to WingMPET operation 9; the fallback is 0.045. |
| derived.induced_drag_factor | float | — | Induced-drag factor passed to WingMPET operation 9; the fallback is 0.13. |
| aerodynamics.cl_max | float | — | Maximum lift coefficient passed to WingMPET aerodynamic/envelope calls; the fallback is 1.05. |
| speed.stall_speed_m_s | float | m/s | Configured stall speed passed to the Phoenix MESA mechanical-constraint operation; it falls back to the WingMPET-computed stall speed. |
| speed.minimum_command_speed_m_s | float | m/s | Minimum commanded speed used by flight-envelope/mechanical checks; Phoenix fallback is 12 m/s. |
| speed.maximum_speed_m_s | float | m/s | Maximum speed used by envelope/mechanical checks; Phoenix fallback is 18 m/s. |
| control_limits.max_bank_angle_deg | float | deg | Legacy flight-envelope maximum bank angle; the fallback is 45°. |
| control_limits.max_flightpath_angle_deg | float | deg | Legacy minimum/maximum flight-path magnitude; the fallback is 20°. |
| control_limits.max_load_factor | float | g-ratio | Maximum allowed load factor passed to WingMPET/MESA checks; the fallback is 2.5. |
| control_limits.max_sideslip_deg | float | deg | Maximum sideslip magnitude used by MESA mechanical constraints; the Phoenix fallback is 12°. |
| navigation.default_sensor_variance | float | measurement² | Default pitot/pressure variance passed to MESA operations; the fallback is 1.0. |
| navigation.nis_gate | float | — | NIS gate used by MESA wind, pressure, and robust operations; the fallback is 6.0. |
| navigation.pressure_scale_height_m | float | m | Pressure scale height used by MESA pressure anchoring; the fallback is 8400 m. |
| navigation.pressure_time_scale_s | float | s | Pressure temporal scale used by MESA pressure anchoring; the fallback is 30 s. |
| navigation.student_t_nu | float | — | Student-t degrees of freedom used by MESA robust weighting; the fallback is 4.0. |
| navigation.wind_filter_tau_s | float | s | Legacy MESA wind filter time constant used only with old fixed-wing operation 8; the fallback is 10 s. |


## 8. Regimes and phases

### 8.1 Regimes

| Code / ID | Name | Kind | Definition and use |
| --- | --- | --- | --- |
| R1 / 1 | economic_range | policy | Economic-range reference policy. |
| R2 / 2 | endurance | policy | Endurance-oriented reference policy. |
| R3 / 3 | balanced | policy | Balanced length/time/energy/safety reference policy. |
| R4 / 4 | fast_flight | policy | Fast-flight reference policy. |
| R5 / 5 | wind_robust | policy | Wind-robust reference policy. |
| R6 / 6 | terrain_obstacle_safety | policy | Terrain/obstacle-safety-heavy reference policy. |
| R7 / 7 | return_to_origin | policy | Return-to-origin reference policy. |
| R8 / 8 | emergency_landing | policy | Emergency-landing reference policy. |
| R9 / 9 | fault_tolerant | policy | Fault-tolerant reference policy. |
| R10 / 10 | hazard_escape | policy | Hazard-escape reference policy. |


### 8.2 Policy command variables

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| speed | float | m/s | Per-regime airspeed command used to drive the WingMPET reference route. |
| clearance | float | m | Per-regime minimum clearance command used by safety operations. |
| climb | float | m/s | Per-regime climb/descent-rate limit applied to the WingMPET goal-elevation command. |
| bank | float | rad | Per-regime bank-angle command passed to aerodynamic/envelope operations; all current policies set 0.0. |
| inflation | float | — | Safety inflation factor passed to WingMPET obstacle/terrain safety calculations. |
| condition | float | 0..1 | Minimum condition/information score used by MESA observability and candidate-excitation construction. |
| wl | float | — | Objective weight for path length. |
| wt | float | — | Objective weight for mission time. |
| we | float | — | Objective weight for energy. |
| ws | float | — | Objective weight for safety penalty. |


### 8.3 Mission phases

| ID / code | Stage | Unit | Definition and use |
| --- | --- | --- | --- |
| 1 / P1 | takeoff_transition | — | Initial takeoff/transition stage scheduled for mission progress below 0.08. |
| 2 / P2 | climb | — | Climb stage scheduled for mission progress from 0.08 to below 0.22. |
| 3 / P3 | cruise | — | Cruise stage scheduled for mission progress from 0.22 to below 0.72. |
| 4 / P4 | turn | — | Turn/replan stage scheduled for mission progress from 0.72 to below 0.84. |
| 5 / P5 | approach | — | Approach stage scheduled after 0.84 when the emergency/return gate is not active. |
| 6 / PX | emergency_return | — | Emergency/return stage scheduled for regimes 7..10 when mission progress reaches at least 0.90. |


## 9. Python API

### 9.1 Top-level imports

```python
from sarg_builder import PRIMARY_KEY, SARGSelector, SARGSelectionError, SARGIndexError
```

`PRIMARY_KEY` is the tuple `("regime_id", "phase_id", "crp_id")`; use it as the semantic primary key for canonical records and indexes.

### 9.2 Build API: `sarg_builder.builder`

```python
from sarg_builder.builder import BuildOptions, build_sarg

options = BuildOptions(
    twins_library="/path/to/twins_layer2_v20260820_1232",
    region_file="./region/region_v1.geojson",
    max_route_steps=600,
    communication_dt_s=1.0,
)

output = build_sarg(
    "/path/to/WingMPET.fmu",
    "/path/to/MESA_NAV.fmu",
    "/path/to/phoenix_drone_v3.yaml",
    "/path/to/region_v1_map",
    "/path/to/region_v1_map/CRP",
    "./generated/SARG",
    options,
)
```

#### `BuildOptions` variables

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| samples_per_pattern | int | default 48 | Compatibility field accepted by the CLI but not consumed by the current generation algorithm. |
| seed | int | default 42 | Compatibility field accepted by the CLI but not consumed by the current deterministic generation algorithm. |
| confidence_floor | float | default 0.50 | Stored option that is currently not referenced by the builder status/confidence path. |
| allow_mock_fmu | bool | default False | Must remain False because `build_sarg` rejects mock-FMU generation. |
| twins_library | str or None | required in practice | Root path used by `discover_assets`; `build_sarg` raises if it is missing. |
| max_route_steps | int | default 600 | Maximum number of accepted/retried FMI route iterations before route generation fails. |
| communication_dt_s | float | s; default 1.0 | Initial FMI communication-step duration; it is halved adaptively when an FMU candidate leaves the GeoJSON region. |
| region_file | str or None | path | Authoritative WGS84 mission region consumed by the builder. |


#### `build_sarg(...)` arguments

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| wingmpet_fmu | str \| Path | FMU file | Path to WingMPET FMU; normally resolved through the twins library. |
| mesa_nav_fmu | str \| Path | FMU file | Path to MESA-NAV FMU; normally resolved through the twins library. |
| drone_config | str \| Path | YAML file | Path to Phoenix configuration consumed by `twins_fmi.DroneConfig`. |
| map_path | str \| Path | map source | Map directory or GeoTIFF used for terrain sampling and region projection checks. |
| crp_path | str \| Path | CRP source | CRP catalog/directory from which climate contexts and regional membership are loaded. |
| output_dir | str \| Path | directory | Directory where the full generated SARG dataset is serialized. |
| options | BuildOptions \| None | object | Optional build controls; omitted values use `BuildOptions()` defaults. |


Return value: `Path` to the generated SARG output directory.

### 9.3 Runtime lookup API: `sarg_builder.selector`

Exact selection:

```python
from sarg_builder import SARGSelector
selector = SARGSelector("./generated/SARG")
record = selector.select(regime_id=3, phase_id=2, crp_id=7)
```

Unknown-regime candidate selection:

```python
candidates = selector.select(regime_id=None, phase_id=2, crp_id=7)
# equivalent:
candidates = selector.select_candidates(phase_id=2, crp_id=7)
```

Restricted candidate set:

```python
candidates = selector.select_candidates(phase_id=2, crp_id=7, regime_ids=[1, 3, 5])
```

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| dataset_dir | str \| Path | directory | Directory containing both `sarg_records.csv` and `sarg_lookup_index.csv`. |
| regime_id | int \| None | 1..10 | Exact regime key; use None only when the caller intentionally wants all regime candidates. |
| phase_id | int | 1..6 | Current mission phase/stage key. |
| crp_id | int | catalog ID | Current in-region CRP identifier. |
| regime_ids | Iterable[int] \| None | candidate IDs | Optional whitelist applied by `select_candidates` before returning candidate records. |


`select(...)` returns one record as a Python `dict` for an exact key and returns `list[dict]` when `regime_id=None`; a missing exact key raises `KeyError`.

`SARGIndexError` is raised when records or lookup-index rows are missing required key columns, contain duplicate canonical keys, have invalid row offsets, or have inconsistent cardinality.

### 9.4 Index builder API

```python
from sarg_builder.selector import build_lookup_index
index_df = build_lookup_index(records_df, crp_ids)
```

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| records | pandas.DataFrame | table | Canonical record table that must contain `regime_id`, `phase_id`, `crp_id`, and `record_id`. |
| crp_ids | Iterable[int] | ordered IDs | Ordered in-region CRP ID list used to assign zero-based `crp_local_index` offsets. |


The returned DataFrame is sorted in `regime_id, crp_local_index, phase_id` order and contains one row per canonical record.

### 9.5 Report API: `sarg_builder.report`

```python
from sarg_builder.report import ReportOptions, build_reports
opts = ReportOptions(region_file="./region/region_v1.geojson", terrain_max_size=180)
report_dir = build_reports("./generated/SARG", "/path/to/maps", "./generated/SARG/reports", opts)
```

#### `ReportOptions` variables

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| terrain_max_size | int | default 180 | Maximum rendered terrain grid dimension after downsampling. |
| route_points | int | default 180 | Compatibility report option that is currently not used to resample route files. |
| vertical_exaggeration | float | default 1.0 | Visual-only multiplier for report z coordinates. |
| origin_x | float \| None | map CRS unit | Optional projected origin override used only when all four endpoint fields are supplied. |
| origin_y | float \| None | map CRS unit | Optional projected origin override used only when all four endpoint fields are supplied. |
| destination_x | float \| None | map CRS unit | Optional projected destination override used only when all four endpoint fields are supplied. |
| destination_y | float \| None | map CRS unit | Optional projected destination override used only when all four endpoint fields are supplied. |
| include_plotlyjs | str \| bool | default "directory" | Plotly HTML embedding mode forwarded to `plotly.io.write_html`; `directory` allows a shared local Plotly JavaScript file. |
| region_file | str \| None | path | Authoritative WGS84 GeoJSON used to mask terrain and validate endpoints/routes. |


### 9.6 Twins integration API: `sarg_builder.twins_library`

```python
from sarg_builder.twins_library import discover_assets, TwinsLibrary
assets = discover_assets("/path/to/twins_layer2_v20260820_1232")
twins = TwinsLibrary(assets)
print(twins.provenance())
with twins.open_manager() as manager:
    wing = manager.wingmpet
    mesa = manager.mesa
```

#### `TwinsAssets` variables

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| root | Path | directory | Resolved root of the independent twins library. |
| wingmpet_fmu | Path | FMU file | Resolved WingMPET FMU path. |
| mesa_nav_fmu | Path | FMU file | Resolved MESA-NAV FMU path. |
| drone_config | Path | YAML file | Resolved Phoenix YAML configuration path. |
| python_dir | Path | directory | Resolved `<root>/python` directory added to `sys.path` for importing `twins_fmi`. |
| package_dir | Path | directory | Resolved `<root>/python/twins_fmi` public package directory. |


`probe_all(allow_mock=False)` opens both twins and returns identity/catalog/provenance information; mock probing exists only as a diagnostic method and is not permitted by canonical SARG generation.

### 9.7 Region/CRS API: `sarg_builder.region`

```python
from sarg_builder.region import load_region, transform_point_between, validate_crs_roundtrip
region_def = load_region("./region/region_v1.geojson")
region = region_def.in_map_crs("EPSG:32613")
inside = region.contains_map(474500.0, 4429000.0)
check = validate_crs_roundtrip((-105.30, 40.01), region.origin_map, "EPSG:32613")
```

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| WGS84 | constant | EPSG:4326 | Canonical geodetic CRS constant used by the region module. |
| point_in_geometry(x,y,geometry) | function | geometry CRS | Tests whether a 2D point lies inside a Polygon/MultiPolygon while respecting holes and boundary tolerance. |
| geometry_bounds(geometry) | function | geometry CRS | Returns `(min_x, min_y, max_x, max_y)` for a polygon geometry. |
| transform_geometry(geometry,dst_crs) | function | CRS transform | Transforms canonical WGS84 region geometry to the requested map CRS. |
| transform_point_between(point,src_crs,dst_crs) | function | CRS transform | Transforms one 2D point between explicit CRS definitions. |
| transform_point(point,dst_crs) | function | CRS transform | Transforms one WGS84 `(lon,lat)` point to the requested destination CRS. |
| validate_crs_roundtrip(...) | function | 0.05 m / 1e-8 deg defaults | Checks forward WGS84→map and reverse map→WGS84 errors against explicit tolerances. |
| load_region(path) | function | GeoJSON | Loads and validates the authoritative mission region and returns `RegionDefinition`. |


#### `RegionDefinition` variables

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| path | Path | file | Resolved source GeoJSON path. |
| region_id | str | — | Region identifier derived from region properties, feature ID, or file stem. |
| geometry_wgs84 | dict | EPSG:4326 | Selected authoritative Polygon/MultiPolygon geometry. |
| origin_wgs84 | tuple[float,float] | lon,lat deg | Validated WGS84 Origin coordinate. |
| destination_wgs84 | tuple[float,float] | lon,lat deg | Validated WGS84 Destination coordinate. |
| raw | dict | — | Complete decoded GeoJSON document retained for provenance. |
| bounds_wgs84 | property | deg | Returns WGS84 region bounds. |


#### `ResolvedRegion` variables

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| source | RegionDefinition | — | Original canonical WGS84 region definition. |
| geometry_map | dict | map CRS | Region polygon transformed to the map CRS. |
| origin_map | tuple[float,float] | map CRS unit | Origin transformed to projected map coordinates. |
| destination_map | tuple[float,float] | map CRS unit | Destination transformed to projected map coordinates. |
| map_crs | str | CRS | String representation of the active map CRS. |
| bounds_map | property | map CRS unit | Returns transformed region bounds. |


### 9.8 I/O API: `sarg_builder.io`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| load_yaml(path) | function | YAML | Loads a YAML mapping and raises if the file does not contain a mapping. |
| flatten(d,prefix="") | function | dict | Flattens nested dictionaries to dotted keys for configuration lookup and provenance. |
| find_crp_catalog(crp_path) | function | path | Finds `crp_cluster_catalog.csv` from a direct file, CRP directory, or recursive search. |
| load_crp(path) | function | DataFrame | Loads the CRP catalog, normalizes cluster IDs, and enriches missing context from cell assignments. |
| map_inventory(map_path) | function | list[dict] | Returns path/size and readable raster metadata for every discovered GeoTIFF. |
| sha256(path) | function | hex string | Computes a SHA-256 digest for provenance of a file. |
| write_json(path,obj) | function | JSON file | Writes UTF-8 indented JSON with non-ASCII characters preserved. |
| filter_crp_to_region(df,crp_path,resolved_region) | function | DataFrame + provenance | Selects the union of all CRP clusters with real spatial evidence inside the mission region. |


### 9.9 Strict FMI engine: `sarg_builder.fmi_execution`

`StrictFMIEngine` is an advanced integration API used internally by `build_sarg`; direct callers must already have an open `twins_fmi.TwinsLayer2` manager and configuration object.

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| manager | TwinsLayer2 manager | — | Open manager exposing `manager.wingmpet` and `manager.mesa` FormulaFMU objects. |
| config | DroneConfig | — | Phoenix configuration object supplying model and navigation parameters. |
| contract_profile | str | — | Detected semantic operation profile, currently `PHOENIX_FA_20260820` or `LEGACY_FIXED_WING`. |
| trace.wing_calls | int | calls | Cumulative number of WingMPET operation calls through the engine. |
| trace.mesa_calls | int | calls | Cumulative number of MESA-NAV operation calls through the engine. |
| trace.total | int | calls | Sum of WingMPET and MESA-NAV calls. |


Current Phoenix-FA mandatory operation sets are Wing common `{1,2,5,6,7,9,13,14,15,16}`, MESA common `{1,7,10,14,15,19,21}`, Wing Phoenix `{30,34}`, and MESA Phoenix `{11,24,27}`; physical ultrasonic operation 23 is optional and is never fed from CRP wind.

#### `StrictFMIEngine.step(...)` input variables

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| dt | float | s | Communication step duration used for the current propagation. |
| state.x | float | m | Current projected map x/easting position. |
| state.y | float | m | Current projected map y/northing position. |
| state.h | float | m MSL | Current flight altitude above mean sea level. |
| target.x | float | m | Destination projected x/easting coordinate. |
| target.y | float | m | Destination projected y/northing coordinate. |
| target.h | float | m MSL | Destination target altitude. |
| target.initial_distance | float | m | Initial origin-to-destination distance used to normalize mission progress. |
| target.tolerance | float | m | Goal-reached tolerance used by WingMPET operation 15. |
| target.time_reference | float | s | Mission-time normalization reference used in the WingMPET objective. |
| target.energy_reference | float | J | Mission-energy normalization reference used in the WingMPET objective. |
| airspeed_command | float | m/s | Policy airspeed command used to construct the wind-triangle air-velocity input. |
| climb_rate_command | float | m/s | Policy-limited vertical air-velocity command. |
| wind.x | float | m/s | Environmental/map wind x component supplied to WingMPET. |
| wind.y | float | m/s | Environmental/map wind y component supplied to WingMPET. |
| wind.h | float | m/s | Environmental vertical wind component; the current builder supplies 0.0. |
| wind.variance | float | (m/s)² | Wind residual/measurement variance used by MESA wind-context processing. |
| wind.sigma | float | m/s | Wind standard deviation used by WingMPET safety inflation. |
| wind.terrain_flow_residual_ms | float | m/s | Optional Phoenix terrain-flow consistency residual; absence defaults to 0.0. |
| wind.terrain_flow_jacobian_n | float | context-specific | Optional north Jacobian for the Phoenix terrain-flow anchor; absence defaults to 0.0. |
| wind.terrain_flow_jacobian_e | float | context-specific | Optional east Jacobian for the Phoenix terrain-flow anchor; absence defaults to 0.0. |
| atmosphere.temperature | float | K | Absolute external air temperature passed to WingMPET atmosphere operation 5. |
| atmosphere.pressure | float | Pa | External air pressure passed to WingMPET atmosphere operation 5. |
| atmosphere.density | float | kg/m³ | External air density passed to WingMPET atmosphere operation 5. |
| atmosphere.humidity | float | 0..1 | Relative-humidity fraction passed to WingMPET atmosphere operation 5. |
| terrain_height | float | m MSL | Terrain elevation at the current/next route point used by WingMPET safety. |
| obstacle_distance | float | m | Obstacle-distance input used by WingMPET safety; the current builder supplies a large sentinel distance of 1e6 m. |
| clearance_required | float | m | Policy minimum terrain/obstacle clearance. |
| position_sigma | float | m | Position uncertainty used by WingMPET safety inflation. |
| elapsed_path | float | m | Previous cumulative path length supplied to WingMPET accumulation operation 14. |
| elapsed_time | float | s | Previous cumulative mission time supplied to WingMPET accumulation operation 14. |
| elapsed_energy_j | float | J | Previous cumulative energy supplied to WingMPET accumulation operation 14. |
| policy_weights.bank_angle | float | rad | Bank-angle command/reference used by aerodynamic and envelope calculations. |
| policy_weights.inflation_factor | float | — | Safety-radius uncertainty inflation factor. |
| policy_weights.condition_score | float | 0..1 | Reference information/condition score used by MESA observability/excitation logic. |
| policy_weights.length | float | — | WingMPET objective weight for path length. |
| policy_weights.time | float | — | WingMPET objective weight for mission time. |
| policy_weights.energy | float | — | WingMPET objective weight for energy. |
| policy_weights.safety | float | — | WingMPET objective weight for safety penalty. |


#### `StrictFMIEngine.step(...)` output blocks

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| goal | dict | WingMPET op15 | Goal geometry, mission progress, distance, bearing/elevation, and goal-reached outputs. |
| motion | dict | WingMPET op7 | Propagated next state, groundspeed, and ground-track/flight-path outputs. |
| air | dict | WingMPET op5 | Atmosphere and dynamic-pressure outputs at the propagated altitude. |
| aero | dict | WingMPET op9 | Aerodynamic lift/drag/stall/load/power outputs. |
| envelope | dict | WingMPET op30 or legacy op10 | Mode-aware VTOL or legacy flight-envelope validity outputs. |
| safety | dict | WingMPET op13 | Terrain and obstacle safety margins plus safety-valid flag. |
| accumulation | dict | WingMPET op14 | Cumulative path length, time, and energy. |
| pitot | dict | MESA op7 | Pitot residual and NIS-related outputs. |
| wind | dict | MESA op11 Phoenix or legacy op8 | Terrain-flow/map wind context residual and validity outputs. |
| pressure | dict | MESA op10 | Pressure-anchor residual/validity outputs. |
| robust | dict | MESA op14 | Robust statistical weight outputs. |
| observability | dict | MESA op15 | Conditional observability outputs. |
| excitation | dict | MESA op19 | Candidate excitation/information outputs. |
| mechanical | dict | MESA op24 Phoenix or legacy op20 | Mode-aware or legacy mechanical-constraint outputs. |
| covariance | dict | MESA op21 | MESA covariance diagonal outputs used for uncertainty summaries. |
| objective | dict | WingMPET op16 | Weighted mission objective outputs. |
| accepted | bool | — | True only when envelope, safety, and mechanical constraints are all valid. |
| contract_profile | str | — | Semantic twin-operation profile detected by the engine. |


### 9.10 Legacy compatibility module: `sarg_builder.fmu`

`sarg_builder.fmu.FormulaFMU` is retained only to avoid breaking third-party imports from older releases; the canonical SARG build path does not import it and delegates all active FMU access to the external `twins_fmi` package.

The legacy wrapper supports `operation_signature(op)`, `evaluate(op, values, step_size=0.001)`, and `find_operation(required_outputs)` for compatibility/probing, but it must not be used as a substitute computation path for canonical SARG generation.

### 9.11 Legacy endpoint helper: `sarg_builder.endpoints`

`endpoints.py` can resolve old Boulder summary endpoints or explicit projected overrides, but the canonical current builder/report path uses `region_v1.geojson` through `sarg_builder.region` and does not depend on this helper.

```python
from sarg_builder.endpoints import find_reference_summary, resolve_reference_endpoints

summary = find_reference_summary("/path/to/maps")
(endpoints, provenance) = resolve_reference_endpoints(
    "/path/to/maps",
    "EPSG:32613",
    (473000.0, 4428000.0, 477000.0, 4432000.0),
)
```

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| `REFERENCE_SUMMARY` | string | file name | Legacy Boulder route-summary file name `boulder_route_overall_plotly_3d_summary.json`. |
| `REFERENCE_RELATIVE` | Path | relative path | Preferred relative location of the legacy Boulder route summary below the map root. |
| `REFERENCE_LONLAT` | tuple[4] | lon/lat deg | Documented fallback Boulder Origin/Destination pair used only by the legacy endpoint helper. |
| `find_reference_summary(map_root)` | function | path | Finds the preferred or recursively discovered legacy Boulder route-summary JSON. |
| `resolve_reference_endpoints(map_root,raster_crs,bounds,explicit)` | function | coordinates + provenance | Resolves explicit, summary-derived, or documented fallback endpoints and transforms geographic values when required by the raster CRS. |


## 10. Output directory layout

A successful canonical build can create:

```text
<output>/
├── README.md
├── metadata.json
├── schema.json
├── region_v1.geojson
├── region_context.json
├── scenarios.csv
├── scenario_climate_contexts.csv
├── sarg_records.csv
├── sarg_patterns.csv
├── sarg_patterns.parquet          # optional, only when a Parquet backend is installed
├── sarg_lookup_index.csv
├── fmi_execution_trace.csv
├── sarg_samples.csv.gz
├── sarg_stage_summary.csv
├── status_codes.csv
├── crs_rejections.csv
└── routes/
    └── Sxx_Cxxx.csv
```

Report generation additionally creates:

```text
<reports>/
├── index.html
├── report_metadata.json
├── policy_report_summary.csv
├── route_points_all_policies.csv.gz
├── plotly.min.js                  # normally created when include_plotlyjs="directory"
└── policies/
    └── Sxx_Rx_Cxxx.html
```

## 11. Output file schemas

### 11.1 `scenarios.csv`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| scenario_id | integer | — | Scenario/policy numeric identifier in the range 1..10; use it for provenance and route-file naming. |
| regime_id | integer | — | Canonical regime identifier in the range 1..10; use it as the first component of the SARG lookup key. |
| regime_code | string | — | Short regime code R1..R10; use it for compact human-readable policy labels. |
| regime_name | string | — | Descriptive regime name; use it to interpret the intent of the policy. |
| active | integer | 0/1 | Policy activation flag; the current builder writes 1 for every built regime. |
| region_id | string | — | Mission-region identifier read from the authoritative GeoJSON; use it to bind the row to one region. |
| origin_lon_deg | float | deg | Origin longitude in WGS 84/EPSG:4326; use it for geodetic interoperability. |
| origin_lat_deg | float | deg | Origin latitude in WGS 84/EPSG:4326; use it for geodetic interoperability. |
| destination_lon_deg | float | deg | Destination longitude in WGS 84/EPSG:4326; use it for geodetic interoperability. |
| destination_lat_deg | float | deg | Destination latitude in WGS 84/EPSG:4326; use it for geodetic interoperability. |
| origin_x_m | float | m | Origin projected easting in the map CRS; use it for metric map and FMU calculations. |
| origin_y_m | float | m | Origin projected northing in the map CRS; use it for metric map and FMU calculations. |
| destination_x_m | float | m | Destination projected easting in the map CRS; use it for metric map and FMU calculations. |
| destination_y_m | float | m | Destination projected northing in the map CRS; use it for metric map and FMU calculations. |
| airspeed_command_m_s | float | m/s | Regime airspeed command sent through the SARG/FMI orchestration; use it as the policy reference speed. |
| clearance_command_m | float | m | Regime required terrain/obstacle clearance; use it as the policy safety command. |

### 11.2 `scenario_climate_contexts.csv`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| scenario_context_id | string | — | Unique human-readable scenario×CRP context identifier. |
| scenario_id | integer | — | Scenario/policy identifier. |
| regime_id | integer | — | Regime identifier corresponding to the scenario. |
| regime_code | string | — | Short R1..R10 regime code. |
| regime_name | string | — | Descriptive regime name. |
| region_id | string | — | Mission-region identifier. |
| crp_id | integer | — | Raw CRP cluster identifier from the CRP catalog; use it as the third component of the canonical SARG lookup key. |
| crp_code | string | — | Human-readable CRP code; use it for reports and traceability. |
| crp_temperature_state | string | — | Categorical temperature state of the CRP; use it to interpret the thermal regime. |
| crp_humidity_state | string | — | Categorical humidity state of the CRP; use it to interpret the moisture regime. |
| crp_wind_state | string | — | Categorical wind state of the CRP; use it to interpret the airflow regime. |
| crp_time_window | string | — | CRP time-state/time-window label such as UTC_12_18; use it to retain temporal climate context. |
| crp_temperature_mean_c | float | °C | Mean CRP air temperature; the builder converts it to kelvin before FMI atmosphere calls. |
| crp_humidity_mean_pct | float | % | Mean CRP relative humidity; the builder converts values above 1 to a 0..1 fraction for FMI calls. |
| crp_wind_speed_mean_ms | float | m/s | Mean CRP wind speed; use it to construct horizontal wind components for the offline route. |
| crp_wind_direction_mean_deg | float | deg | Mean CRP wind direction used by the current builder trigonometric component conversion. |
| crp_pressure_mean_pa | float | Pa | Mean CRP pressure; use it as the atmospheric pressure input to WingMPET. |
| crp_air_density_mean_kg_m3 | float | kg/m³ | Mean CRP air density; use it as the atmospheric density input to WingMPET. |
| crp_pressure_source | string | — | Provenance label for pressure, either CRP-derived or derived from CRP elevation with ISA. |
| crp_air_density_source | string | — | Provenance label for density, either CRP-derived or derived from CRP pressure/temperature/humidity. |

### 11.3 `sarg_records.csv` — canonical summary

Primary key: `regime_id + phase_id + crp_id`.

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| record_id | integer | — | Stable sequential record identifier produced from regime, local CRP offset, and phase; use it for row provenance but not as the canonical semantic key. |
| scenario_id | integer | — | Scenario identifier retained for provenance; the current implementation maps scenario_id one-to-one to regime_id. |
| regime_id | integer | — | Canonical regime key 1..10. |
| phase_id | integer | — | Mission phase identifier 1..6; use it as the second component of the canonical SARG lookup key. |
| crp_id | integer | — | Raw CRP cluster identifier from the CRP catalog; use it as the third component of the canonical SARG lookup key. |
| region_id | string | — | Mission-region identifier read from GeoJSON. |
| origin_lon_deg | float | deg | Origin longitude in WGS 84/EPSG:4326; use it for geodetic interoperability. |
| origin_lat_deg | float | deg | Origin latitude in WGS 84/EPSG:4326; use it for geodetic interoperability. |
| destination_lon_deg | float | deg | Destination longitude in WGS 84/EPSG:4326; use it for geodetic interoperability. |
| destination_lat_deg | float | deg | Destination latitude in WGS 84/EPSG:4326; use it for geodetic interoperability. |
| origin_x_m | float | m | Origin projected easting in the map CRS; use it for metric map and FMU calculations. |
| origin_y_m | float | m | Origin projected northing in the map CRS; use it for metric map and FMU calculations. |
| destination_x_m | float | m | Destination projected easting in the map CRS; use it for metric map and FMU calculations. |
| destination_y_m | float | m | Destination projected northing in the map CRS; use it for metric map and FMU calculations. |
| origin_x | float | m | Deprecated alias of origin_x_m in the projected map CRS; keep only for backward compatibility. |
| origin_y | float | m | Deprecated alias of origin_y_m in the projected map CRS; keep only for backward compatibility. |
| destination_x | float | m | Deprecated alias of destination_x_m in the projected map CRS; keep only for backward compatibility. |
| destination_y | float | m | Deprecated alias of destination_y_m in the projected map CRS; keep only for backward compatibility. |
| record_status | integer | code | Canonical record status code; interpret it through status_codes.csv. |
| phase_used | integer | 0/1 | Indicates whether the phase occurred on the generated route; 0 marks a NOT_TRIGGERED summary row. |
| wing_status | integer | code | WingMPET status code; interpret it through status_codes.csv. |
| mesa_status | integer | code | MESA-NAV status code; interpret it through status_codes.csv. |
| wind_u_mean_ms | float | m/s | Horizontal CRP wind x/easting component used by SARG orchestration. |
| wind_v_mean_ms | float | m/s | Horizontal CRP wind y/northing component used by SARG orchestration. |
| crp_code | string | — | Human-readable CRP code; use it for reports and traceability. |
| crp_temperature_state | string | — | Categorical temperature state of the CRP; use it to interpret the thermal regime. |
| crp_humidity_state | string | — | Categorical humidity state of the CRP; use it to interpret the moisture regime. |
| crp_wind_state | string | — | Categorical wind state of the CRP; use it to interpret the airflow regime. |
| crp_time_window | string | — | CRP time-state/time-window label such as UTC_12_18; use it to retain temporal climate context. |
| crp_temperature_mean_c | float | °C | Mean CRP air temperature; the builder converts it to kelvin before FMI atmosphere calls. |
| crp_humidity_mean_pct | float | % | Mean CRP relative humidity; the builder converts values above 1 to a 0..1 fraction for FMI calls. |
| crp_wind_speed_mean_ms | float | m/s | Mean CRP wind speed; use it to construct horizontal wind components for the offline route. |
| crp_wind_direction_mean_deg | float | deg | Mean CRP wind direction used by the current builder trigonometric component conversion. |
| crp_pressure_mean_pa | float | Pa | Mean CRP pressure; use it as the atmospheric pressure input to WingMPET. |
| crp_air_density_mean_kg_m3 | float | kg/m³ | Mean CRP air density; use it as the atmospheric density input to WingMPET. |
| crp_pressure_source | string | — | Provenance label for pressure, either CRP-derived or derived from CRP elevation with ISA. |
| crp_air_density_source | string | — | Provenance label for density, either CRP-derived or derived from CRP pressure/temperature/humidity. |
| fmi_execution_mode | string | — | Execution-mode marker; the canonical current value is strict_native_operations. |
| route_file_id | integer | — | Internal route-group identifier for one Regime×CRP route; use it to associate six phase summaries with one route. |
| path_length_m | float | m | Path length accumulated within the phase from route groundspeed and adaptive step duration. |
| flight_time_s | float | s | Total communication-step duration accumulated within the phase. |
| energy_used_wh | float | Wh | WingMPET accumulated energy used during the phase converted from joules to watt-hours. |
| airspeed_mean_ms | float | m/s | Mean phase airspeed reference/route value. |
| groundspeed_mean_ms | float | m/s | Mean phase ground speed returned by WingMPET. |
| min_ground_clearance_m | float | m | Minimum phase altitude clearance above sampled terrain. |
| observability_score | float | 0..1 | Legacy/diagnostic observability confidence derived from MESA excitation information. |
| energy_remaining_wh | float | Wh | Remaining usable battery energy at the end of the phase based on WingMPET energy accumulation and configured usable energy. |
| min_obstacle_clearance_m | float | m | Minimum WingMPET obstacle safety margin for the phase. |
| position_error_m | float | m | One-sigma 3D position reference-error magnitude derived from MESA covariance diagonal elements 1..3. |
| velocity_error_ms | float | m/s | One-sigma 3D velocity reference-error magnitude derived from MESA covariance diagonal elements 4..6. |
| heading_error_deg | float | deg | One-sigma heading/yaw reference error derived from MESA covariance diagonal element 9. |
| position_sigma_m | float | m | Published one-sigma 3D position uncertainty derived from the MESA covariance. |
| wind_error_ms | float | m/s | MESA terrain-flow/map consistency residual for Phoenix-FA or the legacy operation-8 wind residual for old twins. |
| wing_confidence | float | 0..1 | Wing reference confidence based on valid flight envelope, safety, and mechanical constraints. |
| mesa_confidence | float | 0..1 | MESA reference confidence built from observability/excitation, robust weight, and anchor validity. |
| record_confidence | float | 0..1 | Canonical combined confidence equal to wing_confidence × mesa_confidence × crp_confidence. |
| objective | float | normalized | WingMPET weighted objective value for length, time, energy, and safety. |
| phase_start_x | float | m | Projected map x/easting coordinate of the first route point in the phase. |
| phase_start_y | float | m | Projected map y/northing coordinate of the first route point in the phase. |
| phase_end_x | float | m | Projected map x/easting coordinate of the last route point in the phase. |
| phase_end_y | float | m | Projected map y/northing coordinate of the last route point in the phase. |
| flight_ok | integer | 0/1 | Indicates whether every route point in the phase passed the WingMPET flight-valid test. |
| nav_ok | integer | 0/1 | Indicates whether every route point in the phase passed the SARG/MESA navigation-valid test. |


For `record_status=4` (`NOT_TRIGGERED`) the unavailable reference fields use `-9999.0`; the row remains present so the six-phase cardinality is preserved.

### 11.4 `sarg_patterns.csv`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| sarg_id | string | — | Human-readable SARG pattern identifier encoding scenario, regime, CRP, and phase. |
| scenario_id | integer | — | Scenario/policy identifier retained for provenance. |
| regime_id | integer | — | Regime identifier for the pattern. |
| region_id | string | — | Mission-region identifier associated with the pattern. |
| regime_code | string | — | Short regime code R1..R10. |
| crp_cluster_id | integer | — | CRP cluster identifier retained under the legacy pattern-field name. |
| phase_id | integer | — | Mission phase identifier 1..6. |
| phase_code | string | — | Compact phase code P1, P2, P3, P4, P5, or PX. |
| mission_stage | string | — | Human-readable mission stage name associated with phase_id. |
| status_label | string | — | Pattern label emitted as FMI_VALID or FMI_CONDITIONAL by the current builder. |
| airspeed_ref_m_s | float | m/s | Phase mean airspeed copied as the compact pattern speed reference. |
| min_clearance_m | float | m | Phase minimum ground clearance copied as the compact pattern safety reference. |
| pattern_confidence | float | 0..1 or -9999 | Compact pattern confidence copied from record_confidence. |
| objective | float | normalized | Compact pattern objective copied from the canonical record. |
| crp_id | integer | — | Raw CRP cluster identifier from the CRP catalog; use it as the third component of the canonical SARG lookup key. |
| crp_code | string | — | Human-readable CRP code; use it for reports and traceability. |
| crp_temperature_state | string | — | Categorical temperature state of the CRP; use it to interpret the thermal regime. |
| crp_humidity_state | string | — | Categorical humidity state of the CRP; use it to interpret the moisture regime. |
| crp_wind_state | string | — | Categorical wind state of the CRP; use it to interpret the airflow regime. |
| crp_time_window | string | — | CRP time-state/time-window label such as UTC_12_18; use it to retain temporal climate context. |
| crp_temperature_mean_c | float | °C | Mean CRP air temperature; the builder converts it to kelvin before FMI atmosphere calls. |
| crp_humidity_mean_pct | float | % | Mean CRP relative humidity; the builder converts values above 1 to a 0..1 fraction for FMI calls. |
| crp_wind_speed_mean_ms | float | m/s | Mean CRP wind speed; use it to construct horizontal wind components for the offline route. |
| crp_wind_direction_mean_deg | float | deg | Mean CRP wind direction used by the current builder trigonometric component conversion. |
| crp_pressure_mean_pa | float | Pa | Mean CRP pressure; use it as the atmospheric pressure input to WingMPET. |
| crp_air_density_mean_kg_m3 | float | kg/m³ | Mean CRP air density; use it as the atmospheric density input to WingMPET. |
| crp_pressure_source | string | — | Provenance label for pressure, either CRP-derived or derived from CRP elevation with ISA. |
| crp_air_density_source | string | — | Provenance label for density, either CRP-derived or derived from CRP pressure/temperature/humidity. |
| source | string | — | Provenance string identifying WingMPET.fmu+MESA_NAV.fmu/FMI as the model source. |


### 11.5 `sarg_lookup_index.csv`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| regime_id | integer | — | Regime component of the canonical record key. |
| crp_local_index | integer | 0-based | Compact zero-based CRP offset derived from the ordered in-region CRP list; use it for edge lookup layout only. |
| phase_id | integer | 1..6 | Phase component of the canonical record key. |
| crp_id | integer | — | Raw CRP ID retained to prevent local-index ambiguity. |
| record_id | integer | — | Canonical record identifier referenced by the index row. |
| row_offset | integer | 0-based | Zero-based row offset into the loaded `sarg_records.csv` DataFrame. |


Index ordering is `regime_id, crp_local_index, phase_id`; index cardinality must equal `sarg_records.csv` cardinality.

### 11.6 `routes/Sxx_Cxxx.csv`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| point_id | integer | — | Zero-based route point index within one Regime×CRP route. |
| phase_id | integer | — | Mission phase assigned to the point from WingMPET mission progress and SARG phase scheduling. |
| step_dt_s | float | s | Actual adaptive FMI communication step used to produce this accepted route point. |
| x_m | float | m | Projected map easting of the route point in metadata.coordinate_reference.map_crs. |
| y_m | float | m | Projected map northing of the route point in metadata.coordinate_reference.map_crs. |
| z_msl_m | float | m MSL | Route altitude above mean sea level returned by the propagation state. |
| lon_deg | float | deg | WGS 84 longitude transformed from the accepted projected route point. |
| lat_deg | float | deg | WGS 84 latitude transformed from the accepted projected route point. |
| h_m | float | m MSL | Deprecated compatibility alias of z_msl_m. |
| terrain_m | float | m MSL | Terrain elevation sampled from the selected GeoTIFF at the route point. |
| clearance_m | float | m | Vertical clearance above terrain for the accepted point. |
| time_s | float | s | Cumulative WingMPET mission time at the point. |
| airspeed_ms | float | m/s | Airspeed value written for the point; the first point uses WingMPET stall_speed and later points use the policy command. |
| groundspeed_ms | float | m/s | Ground speed returned by WingMPET motion propagation. |
| energy_used_j | float | J | Cumulative WingMPET energy consumption at the point. |
| mission_progress | float | 0..1 | WingMPET normalized progress toward the destination. |
| goal_distance_m | float | m | WingMPET remaining 3D/goal distance used by the goal-geometry operation. |
| objective | float | normalized | WingMPET cumulative weighted objective at the point. |
| flight_valid | integer | 0/1 | Indicates whether WingMPET envelope, safety, and mechanical conditions accepted the point. |
| navigation_valid | integer | 0/1 | Indicates whether SARG considered MESA information positive and mechanical constraints valid at the point. |
| observability_score | float | 0..1 | Point observability score computed from MESA excitation information. |
| crp_id | integer | — | Raw CRP cluster identifier from the CRP catalog; use it as the third component of the canonical SARG lookup key. |
| crp_code | string | — | Human-readable CRP code; use it for reports and traceability. |
| crp_temperature_state | string | — | Categorical temperature state of the CRP; use it to interpret the thermal regime. |
| crp_humidity_state | string | — | Categorical humidity state of the CRP; use it to interpret the moisture regime. |
| crp_wind_state | string | — | Categorical wind state of the CRP; use it to interpret the airflow regime. |
| crp_time_window | string | — | CRP time-state/time-window label such as UTC_12_18; use it to retain temporal climate context. |
| crp_temperature_mean_c | float | °C | Mean CRP air temperature; the builder converts it to kelvin before FMI atmosphere calls. |
| crp_humidity_mean_pct | float | % | Mean CRP relative humidity; the builder converts values above 1 to a 0..1 fraction for FMI calls. |
| crp_wind_speed_mean_ms | float | m/s | Mean CRP wind speed; use it to construct horizontal wind components for the offline route. |
| crp_wind_direction_mean_deg | float | deg | Mean CRP wind direction used by the current builder trigonometric component conversion. |
| crp_pressure_mean_pa | float | Pa | Mean CRP pressure; use it as the atmospheric pressure input to WingMPET. |
| crp_air_density_mean_kg_m3 | float | kg/m³ | Mean CRP air density; use it as the atmospheric density input to WingMPET. |


The route file name is `S{scenario_id:02d}_C{crp_id:03d}.csv`; one file represents the complete route of one regime/scenario under one CRP and carries multiple phase IDs.

### 11.7 `fmi_execution_trace.csv`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| scenario_id | integer | — | Scenario/regime identifier at the end of one Regime×CRP route build. |
| crp_id | integer | — | CRP identifier for the completed route. |
| route_points | integer | points | Number of accepted route points written for the route. |
| wing_calls_cumulative | integer | calls | Cumulative WingMPET call count at this route boundary. |
| mesa_calls_cumulative | integer | calls | Cumulative MESA-NAV call count at this route boundary. |
| total_calls_cumulative | integer | calls | Cumulative total twin-operation calls at this route boundary. |


### 11.8 `sarg_samples.csv.gz`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| sample_id | string/integer | — | Reserved sample identifier for future sample-level rows; the current builder writes only the empty schema. |
| scenario_id | integer | — | Reserved scenario link for sample-level data. |
| crp_cluster_id | integer | — | Reserved CRP link for sample-level data. |
| phase_id | integer | — | Reserved phase link for sample-level data. |
| note | string | — | Reserved free-text sample note. |


### 11.9 `sarg_stage_summary.csv`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| scenario_id | integer | — | Scenario identifier aggregated by mission stage. |
| mission_stage | string | — | Mission stage name used as the grouping dimension. |
| pattern_count | integer | patterns | Number of compact SARG patterns in the scenario/stage group. |
| mean_confidence | float | 0..1 or -9999 affected | Arithmetic mean of `pattern_confidence` values in the group. |


### 11.10 `status_codes.csv`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| group | string | — | Status namespace: `record`, `wing`, or `mesa`. |
| code | integer | — | Numeric status code used by the corresponding output column. |
| name | string | — | Human-readable status name. |


Current status mapping: `record: 0 VALID, 1 VALID_LOW_CONF, 2 FLIGHT_ONLY, 3 NAV_ONLY, 4 NOT_TRIGGERED, 5 INFEASIBLE, 6 CRS_MISMATCH`; `wing: 0 OK, 5 FMU_REJECTED`; `mesa: 0 OK, 4 FMU_REJECTED`.

### 11.11 `crs_rejections.csv`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| scope | string | — | Location of the CRS failure such as origin, destination, or route_point. |
| scenario_id | integer | — | Scenario associated with the rejected point when applicable. |
| crp_id | integer | — | CRP associated with the rejected point when applicable. |
| phase_id | integer | — | Mission phase associated with the rejected point when applicable. |
| point_id | integer | — | Route point index associated with the CRS failure when applicable. |
| status | string | — | Rejection status, currently `CRS_MISMATCH`. |
| geodetic_crs | string | CRS | Geodetic CRS label, canonical value `EPSG:4326`. |
| map_crs | string | CRS | Projected map CRS label such as `EPSG:32613`. |
| lon_deg | float | deg | WGS84 longitude involved in the validation. |
| lat_deg | float | deg | WGS84 latitude involved in the validation. |
| x_m | float | m | Projected x/easting involved in the validation. |
| y_m | float | m | Projected y/northing involved in the validation. |
| forward_error_m | float | m | Forward WGS84→map coordinate mismatch. |
| reverse_error_deg | float | deg | Reverse map→WGS84 coordinate mismatch. |
| reason | string | — | Human-readable explanation of why the coordinate was rejected. |


Default validation tolerances are 0.05 m forward and 1e-8 degrees reverse.

### 11.12 `metadata.json`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| dataset | string | — | Dataset family name, canonical value `SARG`. |
| version | integer | — | Generated dataset contract version, currently 2. |
| architecture_version | string | — | Architecture document/version label, currently `SARG_Architecture_v2`. |
| created_utc | ISO-8601 string | UTC | UTC creation timestamp. |
| origin | array[3] | x m, y m, terrain m | Projected origin coordinate plus sampled origin terrain elevation. |
| destination | array[3] | x m, y m, terrain m | Projected destination coordinate plus sampled destination terrain elevation. |
| scenario_count | integer | — | Number of regimes/scenarios, currently 10. |
| phase_count | integer | — | Number of canonical mission phases, currently 6. |
| crp_cluster_count | integer | — | Backward-compatible alias for the in-region CRP count. |
| crp_cluster_count_total | integer | — | Total clusters in the loaded CRP catalog before regional filtering. |
| crp_cluster_count_in_region | integer | — | Number of CRP clusters with spatial evidence inside the authoritative region. |
| crp_cluster_count_catalog_only | integer | — | Catalog cluster count with no in-region spatial evidence. |
| crp_cardinality_contract | string | — | Formal cardinality statement `N_CRP = N_CRP,in-region`. |
| catalog_clusters_absent_from_region | array[int] | — | Catalog IDs audited as absent from the operational region. |
| record_count | integer | records | Actual canonical record count. |
| expected_record_count | integer | records | Expected `10 × 6 × N_CRP,in-region` record count. |
| expected_record_count_formula | string | — | Human-readable canonical cardinality formula. |
| primary_key | array[string] | — | Canonical key list `[regime_id, phase_id, crp_id]`. |
| lookup_contract | object | — | Runtime selector/index contract and phase/stage notation equivalence. |
| expected_policy_count_formula | string | — | Expected policy/report formula `10 × N_CRP,in-region`. |
| record_count_validated | bool | — | True when actual canonical cardinality matches the expected formula. |
| missing_value | float | — | Missing reference sentinel, canonical value -9999.0. |
| summary_reference_contract | object | — | Required Wing/MESA summary fields and confidence formula. |
| coordinate_reference | object | CRS contract | Explicit geodetic CRS, map CRS, local frame, vertical reference, coordinate order, and units. |
| region | object | — | Resolved region provenance and transformed bounds/endpoints. |
| region_geometry_enforced | bool | — | True when route and CRP spatial membership are enforced against the GeoJSON geometry. |
| crp_region_filter | object | — | Evidence and counts explaining how in-region CRPs were selected. |
| endpoint_source | object | — | Origin/Destination provenance, canonical type `geojson_wgs84`. |
| generation_mode | string | — | Generation mode, canonical value `FMI_ONLY_STRICT`. |
| calculation_boundary | object | — | Declares which operations are FMU calculations and which are Python orchestration only. |
| inputs | object | paths | Absolute input asset paths used for the build. |
| sha256 | object | hex digests | Hashes of both FMUs and the drone configuration. |
| fmu_execution | object | — | Twin identity, operation-call counts, detected contract profile, and contract details. |
| fmi_operation_trace | string | path | Path to `fmi_execution_trace.csv`. |
| crs_rejections | string | path | Path to `crs_rejections.csv`. |
| map_inventory | array[object] | — | Discovered GeoTIFF path/size/driver/dimensions/bands/CRS/bounds metadata. |
| parquet | object | — | Optional Parquet write status, path, and import error if the backend is unavailable. |
| architecture_completeness | object | — | Boolean feature checklist used to document implemented SARG contracts. |
| software | object | — | Runtime software provenance, currently the Python version. |


### 11.13 `region_context.json`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| region_id | string | — | Mission-region identifier. |
| source_file | string | path | Authoritative source GeoJSON path. |
| source_crs | string | CRS | Source region CRS, canonical value `EPSG:4326`. |
| map_crs | string | CRS | Projected map/raster CRS. |
| bounds_wgs84 | array[4] | deg | Region WGS84 bounds `[west,south,east,north]`. |
| bounds_map | array[4] | map unit | Region projected bounds `[left,bottom,right,top]`. |
| origin_wgs84 | array[2] | lon,lat deg | Authoritative WGS84 origin. |
| destination_wgs84 | array[2] | lon,lat deg | Authoritative WGS84 destination. |
| origin_map | array[2] | m for metric map | Projected origin. |
| destination_map | array[2] | m for metric map | Projected destination. |
| coordinate_reference | object | CRS contract | Explicit geodetic/map/local/vertical coordinate contract. |
| crs_validation | object | errors/tolerances | Origin/destination round-trip validation results plus tolerance settings. |
| crp_cluster_count_total | integer | — | Total catalog cluster count. |
| crp_cluster_count_in_region | integer | — | Selected operational cluster count. |
| crp_cluster_count_catalog_only | integer | — | Catalog-only cluster count. |
| crp_cardinality_contract | string | — | Formal in-region cardinality contract. |
| catalog_clusters_absent_from_region | array[int] | — | Audited catalog IDs not evidenced in the mission polygon. |
| crp_region_filter | object | — | Complete spatial-selection provenance. |


### 11.14 `schema.json`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| primary_key | array[string] | — | Canonical key `[regime_id, phase_id, crp_id]`. |
| lookup_index | object | — | Lookup-index file name, sort order, columns, and zero-based local CRP indexing. |
| selector | object | — | Canonical selector API/formula and unknown-regime behavior. |
| coordinate_reference | object | — | Explicit coordinate and unit contract. |
| columns | object | — | Runtime dtype and available semantic metadata for every `sarg_records.csv` column. |
| route_columns | object | — | CRS/unit semantics for canonical route coordinate columns and the deprecated height alias. |


### 11.15 `sarg_patterns.parquet`

This optional file contains the same logical columns as `sarg_patterns.csv`; it is written only when pandas can find a Parquet engine such as `pyarrow`.

## 12. Report output schemas

### 12.1 `policy_report_summary.csv`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| policy_id | string | — | Report policy identifier such as `S01_R1_C007`. |
| scenario_id | integer | — | Scenario identifier for the report. |
| regime_id | integer | — | Regime identifier for the report. |
| regime_code | string | — | Short regime code displayed in the report. |
| crp_id | integer | — | CRP identifier for the report. |
| crp_code | string | — | Human-readable CRP code. |
| crp_temperature_state | string | — | Categorical CRP temperature state. |
| crp_humidity_state | string | — | Categorical CRP humidity state. |
| crp_wind_state | string | — | Categorical CRP wind state. |
| crp_temperature_mean_c | float | °C | Mean CRP temperature shown in report metadata. |
| crp_humidity_mean_pct | float | % | Mean CRP relative humidity shown in report metadata. |
| crp_wind_speed_mean_ms | float | m/s | Mean CRP wind speed shown in report metadata. |
| crp_wind_direction_mean_deg | float | deg | Mean CRP wind direction shown in report metadata. |
| phase_record_count | integer | records | Number of phase summary records found for the policy; a complete policy has 6. |
| route_point_count | integer | points | Number of route points rendered for the policy. |
| minimum_terrain_clearance_m | float | m | Minimum terrain clearance sampled along the route. |
| origin_x_m | float | m | Projected report origin x/easting. |
| origin_y_m | float | m | Projected report origin y/northing. |
| destination_x_m | float | m | Projected report destination x/easting. |
| destination_y_m | float | m | Projected report destination y/northing. |
| origin_lon_deg | float | deg | WGS84 report origin longitude. |
| origin_lat_deg | float | deg | WGS84 report origin latitude. |
| destination_lon_deg | float | deg | WGS84 report destination longitude. |
| destination_lat_deg | float | deg | WGS84 report destination latitude. |
| validation_status | string | — | `PASS` when all six canonical phase IDs exist, otherwise `INCOMPLETE`. |
| report_file | string | relative path | Relative HTML path under the report directory. |


### 12.2 `route_points_all_policies.csv.gz`

This compressed table concatenates every normalized route and preserves the route fields while adding the following report fields:

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| policy_id | string | — | Policy/report identifier inserted at the first column. |
| map_x | float | map CRS unit | Normalized projected x coordinate selected from `x_m`, `map_x`, or `x`. |
| map_y | float | map CRS unit | Normalized projected y coordinate selected from `y_m`, `map_y`, or `y`. |
| terrain_elevation_m | float | m MSL | Terrain elevation sampled for the route point during report generation. |
| flight_altitude_m | float | m MSL | Flight altitude used by the report after legacy AGL/MSL compatibility detection. |
| terrain_clearance_m | float | m | Report-computed flight altitude minus terrain elevation. |


### 12.3 `report_metadata.json`

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| report_type | string | — | Report family description. |
| created_utc | ISO-8601 string | UTC | UTC report creation timestamp. |
| policy_report_count | integer | reports | Actual number of generated policy HTML files. |
| expected_policy_report_count_formula | string | — | Expected report cardinality formula. |
| expected_policy_report_count | integer | reports | Expected `10 × dynamic CRP cluster count` report count. |
| report_count_validated | bool | — | True when actual and expected report counts match. |
| record_source_file | string | file name | Record file used by the reporter, normally `sarg_records.csv`. |
| record_count | integer | records | Number of records loaded by the reporter. |
| record_formula | string | — | Reporter record-cardinality formula. |
| terrain_raster | string | path | Terrain GeoTIFF selected by the reporter. |
| terrain_crs | string | CRS | CRS of the selected terrain raster. |
| terrain_bounds | array[4] | map unit | Bounds of the selected terrain raster. |
| coordinate_reference | object | — | Geodetic/map/local/vertical coordinate contract used by the report. |
| origin | object | deg + map unit | WGS84 and projected origin coordinates used by the report. |
| destination | object | deg + map unit | WGS84 and projected destination coordinates used by the report. |
| endpoint_source | object | — | Indicates GeoJSON endpoints or explicit CLI overrides. |
| region | object | — | Resolved region metadata. |
| region_geometry_enforced | bool | — | True when route points and terrain rendering are constrained to the GeoJSON polygon. |
| confidence_column | string or null | — | Confidence field used in hover text, preferring `record_confidence` then `observability_score`. |
| confidence_semantics | string | — | Human-readable confidence interpretation embedded by the current report implementation. |
| options | object | — | Serialized `ReportOptions` used for the report run. |
| outputs | object | relative paths | Names of index, summary, route-point table, and policy directory outputs. |


### 12.4 HTML reports

- `index.html` links every generated policy report and shows Regime, CRP, phase-record count, and validation status.
- `policies/Sxx_Rx_Cxxx.html` renders one complete Regime×CRP route with phase-colored 3D traces over terrain masked to the authoritative GeoJSON region.
- A policy report is marked `PASS` only when exactly six phase records with IDs 1..6 exist in the corresponding SARG group.

## 13. Coordinate contract and validation

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| geodetic_crs | string | EPSG:4326 | CRS for all `*_lon_deg` and `*_lat_deg` fields. |
| map_crs | string | raster CRS | CRS for projected `*_x_m`, `*_y_m`, route `x_m/y_m`, and metric intersection calculations. |
| local_frame | string | ENU | Declared local-frame convention used by the SARG coordinate contract. |
| vertical_reference | string | MSL | Reference for `z_msl_m` and canonical route altitude. |
| coordinate_order_geodetic | string | longitude,latitude | Required order for GeoJSON and WGS84 coordinate pairs. |
| linear_unit | string | m | Canonical projected linear unit for the current metric map contract. |
| angular_unit | string | deg | Canonical geodetic angular unit. |


Validation equation contract: `Transform_4326_to_map(lon,lat) ≈ (x,y)` and `Transform_map_to_4326(x,y) ≈ (lon,lat)`; any route point exceeding the configured tolerances is rejected with `CRS_MISMATCH` and is not written as a canonical record.

## 14. FMI operation compatibility

### 14.1 Phoenix-FA profile

| Name | Type | Unit / range | Definition and use |
| --- | --- | --- | --- |
| WingMPET 30 | mode-aware VTOL envelope | — | Replaces retired fixed-wing envelope operation 10 for the Phoenix-FA profile. |
| WingMPET 34 | formalism completeness | — | Confirms the current WingMPET Phoenix-FA completeness and full-envelope flags. |
| MESA-NAV 11 | terrain-flow/map anchor | — | Processes environmental/map wind consistency without inventing a physical ultrasonic measurement. |
| MESA-NAV 24 | mode-aware mechanical constraints | — | Replaces retired fixed-wing mechanical operation 20. |
| MESA-NAV 27 | formalism completeness | — | Confirms current MESA Phoenix-FA completeness and mode-aware constraint flags. |
| MESA-NAV 23 | physical ultrasonic wind | optional | Reserved for a real or emulated-realistic `ULTRASONIC_WIND` sample and never driven from CRP wind. |


### 14.2 Legacy profile

Older compatible twins may use WingMPET operation 10 for the flight envelope and MESA-NAV operations 8 and 20 for wind anchoring and mechanical constraints; `StrictFMIEngine` selects a profile by advertised operation capability and formalism version.

## 15. Canonical selector usage in Layer 3

Exact known-regime selection:

```text
G_m^SARG = Select_SARG(r_m, s_m, k_m*)
```

Equivalent notation used elsewhere:

```text
G_m^SARG = Select_SARG(r_m, p_m, k_m),  with s_m ≡ p_m
```

Unknown-regime selection:

```text
G_candidates = { G_ref(r, s_m, k_m*) | r in R_candidate }
```

SARG must not reduce `(Phase, CRP)` to one arbitrary regime; final regime choice belongs to the downstream decision layer.

## 16. Status and missing-value handling

- `NOT_TRIGGERED` phases are still written so every Regime×CRP combination has six canonical phase records.
- Unavailable complete-reference fields for `NOT_TRIGGERED` rows are written as `-9999.0`, not NaN.
- A route that cannot remain inside the GeoJSON region after adaptive step reduction raises `FMIExecutionError` and stops the build.
- A non-finite FMU output raises `FMIExecutionError` immediately.
- A missing required twin operation or inconsistent Phoenix formalism/completeness flag raises `FMIExecutionError` during engine initialization.
- Missing CRP temporal context raises `ValueError`; missing density without enough temperature/humidity data to derive density also raises `ValueError`.

## 17. Expected cardinality checks

For `N = N_CRP,in-region`:

```text
canonical records = 10 * 6 * N
routes            = 10 * N
lookup rows        = 10 * 6 * N
policy reports     = 10 * N
```

Every `(regime_id, phase_id, crp_id)` key must occur exactly once in `sarg_records.csv`; `SARGSelector` and `build_lookup_index` reject duplicate keys.

## 18. Validation and tests

Run the package tests from the package root with:

```bash
python -m pytest -q
```

The test suite covers builder behavior, region/CRS handling, report generation, selector uniqueness/candidate behavior, twins-library integration, optional FMI-symbol compatibility, and the Phoenix-FA operation contract.

## 19. Important implementation notes

- `samples_per_pattern`, `seed`, and `confidence_floor` exist in `BuildOptions`, but the current implementation does not consume them in the generation path.
- `route_points` exists in `ReportOptions`, but the current report implementation does not use it to resample routes.
- The canonical report confidence source is `record_confidence`; `observability_score` is accepted only as a legacy fallback.
- `origin_x`, `origin_y`, `destination_x`, and `destination_y` in `sarg_records.csv` are deprecated projected-coordinate aliases; use the explicit `*_x_m/*_y_m` columns.
- `h_m` in route files is a deprecated alias of `z_msl_m`; use `z_msl_m` for new consumers.
- The bundled `schemas/sarg_pattern.schema.json` still declares `status_label` as the constant `SAFE_REFERENCE`, while the current builder emits `FMI_VALID` or `FMI_CONDITIONAL`; treat that standalone pattern schema as a legacy artifact until it is reconciled, and use generated `schema.json` plus the actual CSV headers as the authoritative current interface.
- `sarg_builder.fmu` and `sarg_builder.endpoints` are compatibility modules and are not part of the canonical current build path.

## 20. End-to-end example

```bash
cd SARG_v20260821_0944
python -m pip install -e .

TWINS_LIBRARY=/path/to/twins_layer2_v20260820_1232
MAPS=/path/to/region_v1_map
REGION_FILE=./region/region_v1.geojson
SARG_OUTPUT=./generated/SARG

sarg-build \
  --twins-library "$TWINS_LIBRARY" \
  --maps "$MAPS" \
  --crp "$MAPS/CRP" \
  --region-file "$REGION_FILE" \
  --output "$SARG_OUTPUT"

sarg-report \
  --sarg "$SARG_OUTPUT" \
  --maps "$MAPS" \
  --region-file "$REGION_FILE" \
  --reports "$SARG_OUTPUT/reports"
```

Runtime Layer-3 lookup example:

```python
from sarg_builder import SARGSelector

selector = SARGSelector("./generated/SARG")
reference = selector.select(regime_id=5, phase_id=3, crp_id=12)
candidates = selector.select(regime_id=None, phase_id=3, crp_id=12)
```

## 20.1 Module callable inventory

The following inventory lists every top-level class/function name present in the current `sarg_builder` implementation; names beginning with `_` are internal helpers and are not stable public API.

| Module | Callable / class | Intended use |
| --- | --- | --- |
| `cli` | `parser()`, `main(argv=None)` | Build-command parser and console entry point. |
| `report_cli` | `parser()`, `main()` | Report-command parser and console entry point. |
| `builder` | `BuildOptions`, `TerrainSampler`, `build_sarg(...)` | Canonical dataset construction API and terrain sampler. |
| `builder` | `_clamp01`, `_crp_confidence`, `_mesa_reference_metrics`, `_wing_reference_metrics`, `numeric`, `_first_value`, `_signature_components`, `_numeric_alias`, `_standard_pressure_pa`, `_moist_air_density`, `_climate_context`, `_phase_from_progress`, `_status` | Internal normalization, climate, summary, phase, and status helpers. |
| `selector` | `SARGSelector`, `build_lookup_index`, `SARGSelectionError`, `SARGIndexError` | Canonical runtime lookup and index validation API. |
| `report` | `ReportOptions`, `build_reports`, `find_terrain_raster` | Public report configuration/build and terrain discovery helpers. |
| `report` | `_terrain_score`, `_read_terrain`, `_sample`, `_safe`, `_route_file`, `_normalize_route`, `_write_index` | Internal report rendering helpers. |
| `twins_library` | `TwinsAssets`, `TwinsLibrary`, `TwinsLibraryError`, `discover_assets` | External `twins_fmi` discovery, management, probing, and provenance API. |
| `twins_library` | `_import_public_package` | Internal importer for the external public twins package. |
| `fmi_execution` | `StrictFMIEngine`, `FMITrace`, `FMIExecutionError` | Strict semantic FMI dispatch, trace counting, and error API. |
| `fmi_execution` | `_finite_dict` | Internal guard that converts FMU outputs to finite floats. |
| `region` | `RegionDefinition`, `ResolvedRegion`, `load_region`, `point_in_geometry`, `geometry_bounds`, `transform_geometry`, `transform_point_between`, `transform_point`, `validate_crs_roundtrip` | GeoJSON, geometry, region, and CRS APIs. |
| `region` | `_norm`, `_feature_role`, `_coords_point`, `_iter_polygon_rings`, `_point_in_ring` | Internal GeoJSON-role and point-in-polygon helpers. |
| `io` | `load_yaml`, `flatten`, `find_crp_catalog`, `load_crp`, `map_inventory`, `sha256`, `write_json`, `filter_crp_to_region` | YAML/CRP/map/provenance I/O APIs. |
| `io` | `_first_existing_column`, `_mode_nonempty`, `_enrich_catalog_from_assignments` | Internal schema-tolerant CRP enrichment helpers. |
| `endpoints` | `find_reference_summary`, `resolve_reference_endpoints` | Legacy Boulder endpoint discovery/resolution helpers. |
| `endpoints` | `_point`, `_find_named`, `_transform_if_needed` | Internal legacy endpoint parsing/transform helpers. |
| `fmu` | `FormulaFMU`, `sample_value` | Legacy FMI wrapper and compatibility sample-value helper; not used by canonical generation. |

## 21. File authority order

For runtime consumption, use this order of authority: `metadata.json` for dataset-wide contracts and provenance, `schema.json` for canonical record/coordinate semantics, `sarg_records.csv` for reference summaries, `sarg_lookup_index.csv` for edge lookup, `routes/*.csv` for pointwise trajectories, `region_v1.geojson` for the canonical WGS84 mission geometry, and report files only for visualization/validation.
