# HOW_USAGE.md

## MicroMetTwin climate package — complete raw usage reference

**Package inspected:** `climate_twin_v20260824_0945`  
**Scope:** current Python CLIs, importable Python APIs, native C++/FMI build interface, datasets, reports, TDDT Layer-2/TEP resources, schemas, FMI variables, input/output formats, and copy-ready commands.  
**Important:** this document describes the files and behavior actually present in the inspected package; it does not assume files that are not packaged.

---

## 1. Package layout

```text
climate_twin_v20260821_1031/
├── fmu/MicroMetTwin.fmu
├── modelDescription.xml
├── python/
│   ├── estimate_climate.py
│   ├── run_fmu_dataset.py
│   ├── climate_io.py
│   ├── fmu_client.py
│   ├── terrain_truth.py
│   ├── region_geojson.py
│   ├── fmi_semantics.py
│   ├── fmi_variables.py
│   ├── climate_errors.py
│   ├── tddt_layer2.py
│   ├── build_tddt_layer2_tep.py
│   ├── build_tddt_layer2_tep_v2.py
│   └── build_tddt_layer2_tep_v3.py
├── scripts/
│   ├── build_fmu.sh
│   ├── download_openmeteo.py
│   ├── evaluate_micromet.py
│   ├── generate_plotly_2d_report.py
│   ├── generate_plotly_3d_report.py
│   └── generate_plotly_3dw_report.py
├── test-senarios/micromet_all_formulas_scenario.py
├── climate_dataset/
├── region/
├── resources/tddt_layer2/
├── reports/parameters_3d/
├── docs/
├── include/
├── src/
├── CMakeLists.txt
└── requirements.txt
```

## 2. Runtime and build prerequisites

Python runtime requirements from `requirements.txt`:

```text
pandas>=2.0
plotly>=5.18
numpy>=1.24
rasterio>=1.3
```

Recommended environment setup:

```bash
python3 -m venv env
source env/bin/activate
python3 -m pip install -r requirements.txt
```

Building the native FMU additionally requires CMake >= 3.16, a C++17 compiler, and `zip`.

```bash
bash scripts/build_fmu.sh
```

The build script recreates `build/cmake`, builds `MicroMet.so`, stages the FMI resources, and writes `fmu/MicroMetTwin.fmu`.

---

## 3. Primary workflows

### 3.1 Download a 24-hour forcing bundle

```bash
python3 scripts/download_openmeteo.py \
  --region region/region_v1.geojson \
  --output climate_dataset/openmeteo_24h.csv \
  --start "2026-08-21T10:00:00-04:00" \
  --hours 24 \
  --timezone auto \
  --max-source-points 5
```

### 3.2 Generate the full space × time × altitude FMU dataset

```bash
python3 python/run_fmu_dataset.py \
  --fmu fmu/MicroMetTwin.fmu \
  --input climate_dataset/openmeteo_24h.csv \
  --region region/region_v1.geojson \
  --resolution-m 1000 \
  --elevation-ground-level-levels 100,200,300,400,500,600,700,800,900,1000 \
  --dem-dir /path/to/region_v1_map \
  --output climate_dataset/micromet_grid_24h.csv \
  --grid-output climate_dataset/grid_cells.csv
```

### 3.3 Estimate one position/time

```bash
python3 python/estimate_climate.py \
  --fmu fmu/MicroMetTwin.fmu \
  --input climate_dataset/openmeteo_24h.csv \
  --time "2026-08-21T17:00:00" \
  --latitude 40.01749878 \
  --longitude -105.28999781 \
  --elevation-ground-level 100 \
  --dem-dir /path/to/region_v1_map \
  --with-metadata \
  --tddt-layer2
```

### 3.4 Generate 2D, 3D and 3DW reports

```bash
python3 scripts/generate_plotly_2d_report.py \
  --input climate_dataset/micromet_grid_24h.csv \
  --forecast-input climate_dataset/openmeteo_24h.csv \
  --fmu fmu/MicroMetTwin.fmu \
  --dem-dir /path/to/region_v1_map \
  --elevation-ground-level 100 \
  --output-dir reports/parameters_3d

python3 scripts/generate_plotly_3d_report.py \
  --input climate_dataset/micromet_grid_24h.csv \
  --forecast-input climate_dataset/openmeteo_24h.csv \
  --fmu fmu/MicroMetTwin.fmu \
  --dem-dir /path/to/region_v1_map \
  --elevation-ground-level 100 \
  --output-dir reports/parameters_3d

python3 scripts/generate_plotly_3dw_report.py \
  --input climate_dataset/openmeteo_24h.csv \
  --region region/region_v1.geojson \
  --fmu fmu/MicroMetTwin.fmu \
  --time "2026-08-21T12:30:00" \
  --levels-agl 10,80,180 \
  --grid-n 5 \
  --dem-dir /path/to/region_v1_map \
  --output reports/parameters_3d/micromet_3dw_wind_report.html
```

### 3.5 Evaluate forecast consistency

```bash
python3 scripts/evaluate_micromet.py \
  --input climate_dataset/openmeteo_24h.csv \
  --region region/region_v1.geojson \
  --fmu fmu/MicroMetTwin.fmu \
  --elevation-ground-level 10 \
  --points 9 \
  --time-step 1 \
  --dem-dir /path/to/region_v1_map \
  --reference-mode auto \
  --output-dir reports/evaluation
```

### 3.6 Run the all-formulas dictionary scenario

```bash
python3 test-senarios/micromet_all_formulas_scenario.py > test-senario.json
```

The scenario exposes `run_twin(config: dict) -> dict` for programmatic use and prints the same dictionary as JSON when executed as a script.

---

## 4. CLI reference

### `python/estimate_climate.py`

| Switch | Input format | Default | Required | Definition / use |
|---|---|---|---|---|
| `--fmu` | path | fmu/MicroMetTwin.fmu | no | Path to the FMI 2.0 Co-Simulation FMU. |
| `--input` | path | climate_dataset/example_offline_input_spatial.csv | no | Offline forcing CSV; the packaged 1031 archive does not contain the default example path, so pass `climate_dataset/openmeteo_24h.csv` explicitly. |
| `--time` | YYYY-MM-DDTHH:MM:SS | — | yes | Requested local forecast time inside the CSV range; Python ISO-8601 forms accepted by `datetime.fromisoformat` also work. |
| `--latitude` | float degrees | — | yes | Target WGS 84 latitude. |
| `--longitude` | float degrees | — | yes | Target WGS 84 longitude. |
| `--elevation-sea-level` | float m | — | one of required pair | Absolute MSL altitude; mutually exclusive with `--elevation-ground-level`. |
| `--elevation-ground-level` | float m | — | one of required pair | AGL altitude above local terrain; mutually exclusive with `--elevation-sea-level`. |
| `--dem` | path | — | no | Explicit shared terrain GeoTIFF, normally `terrain_obstacles.tif`. |
| `--dem-dir` | directory | — | no | Directory containing shared `terrain_obstacles.tif`. |
| `--terrain-policy` | prefer-dem\|require-dem | require-dem | no | `require-dem` enforces common TDDT terrain truth; `prefer-dem` permits legacy fallback. |
| `--curvature-radius-m` | float m | 1000.0 | no | Radius used to derive MicroMet curvature from the shared DEM. |
| `--ground-elevation-m` | float m MSL | — | no | Legacy explicit ground override used only when no shared DEM resolves. |
| `--slope-deg` | float deg | 0.0 | no | Legacy terrain slope fallback when no DEM is used. |
| `--aspect-deg` | float deg | 0.0 | no | Legacy terrain aspect fallback when no DEM is used. |
| `--curvature` | float | 0.0 | no | Legacy scaled-curvature fallback when no DEM is used. |
| `--barnes-filter-km` | float km | 20.0 | no | Barnes objective-analysis filter scale. |
| `--wind-3dw-dx-m` | float m | 100.0 | no | 3DW finite-difference spacing along x/east. |
| `--wind-3dw-dy-m` | float m | 100.0 | no | 3DW finite-difference spacing along y/north. |
| `--wind-3dw-dz-m` | float m | 10.0 | no | 3DW finite-difference vertical spacing. |
| `--wind-profile-power` | float | 0.143 | no | Fallback 10 m wind-profile exponent when sparse vertical levels are absent. |
| `--with-metadata` | flag | false | no | Adds semantic records with value/unit/frame/timestamp/source/quality/uncertainty/validity. |
| `--tddt-layer2` | flag | false | no | Adds the Layer-2 state/U/Q/V/R/context/timestamp/provenance packet. |
| `--context-id` | string | UNSPECIFIED | no | Context or future CRP routing identifier carried through Layer 2 without Layer-3 lookup. |
| `--stage-id` | string | UNSPECIFIED | no | Stage identifier carried through Layer 2 without SARG decision logic. |
| `--operation-code` | string | climate_estimate | no | Caller-defined operation identifier included in Layer-2 context. |
| `--evidence-log` | path | — | no | Optional append-only JSONL path receiving generated Layer-2 packets for later review. |
| `--compact` | flag | false | no | Prints compact JSON instead of indented JSON. |

**Output:** JSON dictionary on stdout with `request`, `source_count`, and `fmu_outputs`; optional `fmu_outputs_semantic` and `tddt_layer2_packet` are added by switches.

**Exit behavior:** successful execution exits 0; machine-readable request/terrain/time errors print JSON and exit 2.

### `python/run_fmu_dataset.py`

| Switch | Input format | Default | Required | Definition / use |
|---|---|---|---|---|
| `--fmu` | path | fmu/MicroMetTwin.fmu | no | FMU used for all grid/time/altitude evaluations. |
| `--input` | path | climate_dataset/example_offline_input_spatial.csv | no | Offline forcing CSV; pass `climate_dataset/openmeteo_24h.csv` explicitly in the packaged 1031 archive. |
| `--region` | path | region/region_v1.geojson | no | RFC 7946 WGS 84 polygon defining the candidate spatial domain. |
| `--output` | path | climate_dataset/micromet_grid_24h.csv | no | Main generated MicroMet grid/time dataset CSV. |
| `--grid-output` | path | climate_dataset/grid_cells.csv | no | Generated grid-cell/terrain/vertical-coordinate CSV. |
| `--resolution-m` | float m | 5000.0 | no | Nominal horizontal grid spacing used to create candidate cells. |
| `--elevation-sea-level-levels` | comma-separated floats m | — | one of required pair | Absolute MSL levels such as `300,500,800`; mutually exclusive with AGL levels. |
| `--elevation-ground-level-levels` | comma-separated floats m | 100,500,1000 if neither option is supplied | one of required pair | AGL levels such as `100,200,300`; mutually exclusive with MSL levels. |
| `--dem` | path | — | no | Explicit shared `terrain_obstacles.tif`. |
| `--dem-dir` | directory | — | no | Directory containing shared `terrain_obstacles.tif`. |
| `--terrain-policy` | prefer-dem\|require-dem | require-dem | no | Controls whether missing DEM is fatal or permits legacy terrain fallback. |
| `--curvature-radius-m` | float m | 1000.0 | no | DEM curvature sampling radius. |
| `--slope-deg` | float deg | 0.0 | no | Legacy slope fallback used only without DEM. |
| `--aspect-deg` | float deg | 0.0 | no | Legacy aspect fallback used only without DEM. |
| `--curvature` | float | 0.0 | no | Legacy scaled-curvature fallback used only without DEM. |
| `--barnes-filter-km` | float km | 20.0 | no | Barnes objective-analysis filter scale. |

**Output files:** main dataset CSV, grid-cell CSV, `<output>.meta.json` provenance sidecar, plus a JSON summary on stdout.

### `scripts/download_openmeteo.py`

| Switch | Input format | Default | Required | Definition / use |
|---|---|---|---|---|
| `--region` | path | region/region_v1.geojson | no | RFC 7946 WGS 84 region used to choose center/boundary source points. |
| `--output` | path | climate_dataset/openmeteo_24h.csv | no | Destination forcing CSV. |
| `--start` | ISO-8601 local datetime | current local hour rounded down | no | First requested forecast hour; timezone offsets are accepted. |
| `--hours` | integer >=1 | 24 | no | Number of consecutive forecast hours. |
| `--timezone` | Open-Meteo timezone string | auto | no | Timezone sent to Open-Meteo. |
| `--max-source-points` | integer | 5 | no | Maximum source points sampled from the region, normally center plus boundary points. |
| `--dry-run` | flag | false | no | Validates region and prints request URLs without downloading rows. |

**Output files:** forcing CSV and `<output>.meta.json`; `--dry-run` writes only metadata and prints the request URLs.

### `scripts/evaluate_micromet.py`

| Switch | Input format | Default | Required | Definition / use |
|---|---|---|---|---|
| `--input` | path | climate_dataset/openmeteo_24h.csv | no | Forcing CSV and offline fallback reference source. |
| `--region` | path | region/region_v1.geojson | no | Region from which evaluation target points are sampled. |
| `--fmu` | path | fmu/MicroMetTwin.fmu | no | FMU being evaluated. |
| `--elevation-ground-level` | float m AGL | 10.0 | no | AGL evaluation height passed to MicroMet. |
| `--points` | integer | 5 | no | Maximum number of sampled target points. |
| `--time-step` | integer | 3 | no | Stride through unique forecast timestamps, where 1 evaluates every time. |
| `--output-dir` | directory | evaluation | no | Directory receiving records CSV, summary JSON, and HTML report. |
| `--timeout` | float seconds | 5 | no | HTTP timeout per online reference request. |
| `--reference-cache` | path to JSON | — | no | Optional prebuilt reference cache keyed by sampled point index. |
| `--reference-mode` | auto\|online\|input | auto | no | `auto` tries online then switches to input fallback, `online` requires API, and `input` is fully offline. |
| `--dem` | path | — | no | Explicit common terrain raster. |
| `--dem-dir` | directory | — | no | Directory containing common terrain raster. |
| `--terrain-policy` | prefer-dem\|require-dem | require-dem | no | Terrain-truth enforcement policy. |
| `--curvature-radius-m` | float m | 1000.0 | no | Curvature radius forwarded to terrain sampling. |

**Output files:** `micromet_evaluation_records.csv`, `micromet_evaluation_summary.json`, and `micromet_evaluation_report.html`.

**Interpretation:** this is forecast-to-forecast consistency evaluation unless the supplied cache/reference is independently observational.

### `scripts/generate_plotly_2d_report.py`

| Switch | Input format | Default | Required | Definition / use |
|---|---|---|---|---|
| `--input` | path | climate_dataset/micromet_grid_24h.csv | no | Grid dataset supplying horizontal locations and terrain metadata. |
| `--forecast-input` | path | — | no | Offline forcing CSV; if omitted it resolves from dataset sidecar, `openmeteo_24h.csv`, then legacy example. |
| `--fmu` | path | fmu/MicroMetTwin.fmu | no | FMU evaluated directly at the requested report altitude. |
| `--barnes-filter-km` | float km | 20.0 | no | Barnes filter used during direct FMU report evaluation. |
| `--dem` | path | — | no | Explicit shared terrain raster. |
| `--dem-dir` | directory | — | no | Directory containing shared terrain raster. |
| `--terrain-policy` | prefer-dem\|require-dem | require-dem | no | Terrain-truth enforcement policy. |
| `--output-dir` | directory | reports/parameters_3d | no | Directory receiving the HTML report and `manifest_2d.json`. |
| `--elevation-sea-level` | elevation string: 100, 100m, 0.1km | — | one of required pair | Absolute MSL report altitude; mutually exclusive with AGL. |
| `--elevation-ground-level` | elevation string: 100, 100m, 0.1km | — | one of required pair | AGL report altitude; mutually exclusive with MSL. |
| `--parameters` | all or comma-separated names | all | no | FMU/dataset parameters available in the interactive selector. |
| `--region` | path | region/region_v1.geojson | no | Region polygon used for clipping and boundary display. |
| `--raster-size` | integer >=20 | 90 | no | IDW raster samples along each map axis. |
| `--idw-power` | float >0 | 2.0 | no | Inverse-distance-weighting exponent. |

**Output files:** one interactive HTML report plus `manifest_2d.json` in the output directory.

### `scripts/generate_plotly_3d_report.py`

| Switch | Input format | Default | Required | Definition / use |
|---|---|---|---|---|
| `--input` | path | climate_dataset/micromet_grid_24h.csv | no | Grid dataset supplying horizontal support and terrain metadata. |
| `--dem` | path or directory | — | no | Explicit DEM file or directory containing `terrain_obstacles.tif`. |
| `--dem-dir` | directory | outputs/region_v1_map | no | Default DEM directory when `--dem` is absent. |
| `--output-dir` | directory | reports/parameters_3d | no | Directory receiving HTML, data JS, Plotly JS, and manifest. |
| `--forecast-input` | path | — | no | Offline forcing CSV used for direct FMU evaluation; automatic provenance/fallback resolution is supported. |
| `--fmu` | path | fmu/MicroMetTwin.fmu | no | FMU evaluated at the requested climate-sheet altitude. |
| `--elevation-ground-level` | elevation string: 100, 100m, 0.1km | — | one of required pair | AGL sheet altitude; mutually exclusive with MSL. |
| `--elevation-sea-level` | elevation string: 100, 100m, 0.1km | — | one of required pair | Absolute MSL sheet altitude; mutually exclusive with AGL. |
| `--parameters` | all or comma-separated names | all | no | Parameters exposed in the 3D report selector. |
| `--default-parameter` | string | temperature_local | no | Parameter selected when the report opens. |
| `--dem-max-size` | integer | 120 | no | Maximum DEM samples along either dimension after downsampling. |
| `--idw-power` | float | 2.0 | no | IDW interpolation exponent for climate surfaces. |
| `--barnes-filter-km` | float km | 20.0 | no | Barnes filter used during direct FMU evaluation. |
| `--terrain-opacity` | float | 1.0 | no | Plotly opacity of the DEM terrain surface. |
| `--climate-opacity` | float | 0.62 | no | Plotly opacity of the climate sheet. |
| `--vertical-exaggeration` | float | 2.0 | no | Display-only exaggeration of local terrain relief; it does not alter MSL values. |
| `--z-padding-m` | float m | 20.0 | no | Vertical display padding around local altitude range. |

**Output files:** HTML report, `*_data.js`, Plotly JS asset, and `*_manifest.json`.

### `scripts/generate_plotly_3dw_report.py`

| Switch | Input format | Default | Required | Definition / use |
|---|---|---|---|---|
| `--input` | path | — | yes | Offline forecast forcing CSV. |
| `--region` | path | — | yes | RFC 7946 region polygon. |
| `--fmu` | path | — | yes | MicroMetTwin FMU. |
| `--time` | YYYY-MM-DDTHH:MM:SS | — | yes | Single forecast time for the wind-vector field. |
| `--levels-agl` | comma-separated floats m | 10,80,180 | no | Requested AGL wind-vector levels. |
| `--grid-n` | integer | 5 | no | Candidate longitude/latitude samples per axis before polygon/DEM filtering. |
| `--dem-dir` | directory | — | yes | Directory containing `terrain_obstacles.tif`. |
| `--output` | path .html | — | yes | HTML output path; matching `.csv` and `.manifest.json` are also written. |
| `--barnes-filter-km` | float km | 20.0 | no | Barnes filter used in FMU evaluations. |
| `--fd-xy-m` | float m | 100.0 | no | Common x/y finite-difference spacing for 3DW derivatives. |
| `--fd-z-m` | float m | 10.0 | no | Vertical finite-difference spacing for 3DW derivatives. |
| `--wind-profile-power` | float | 0.143 | no | Fallback 10 m wind-profile exponent. |

**Output files:** the requested HTML plus same-basename `.csv` and `.manifest.json`.

---

## 5. Programmatic Python API

When importing package modules from the repository root, add `python/` to `PYTHONPATH` or `sys.path`.

```bash
export PYTHONPATH="$PWD/python:$PYTHONPATH"
```

### `python/climate_io.py`

Offline forecast parsing, temporal interpolation, sparse wind-level discovery, and conversion of source records into FMI input dictionaries.

| API | Definition / use |
|---|---|
| `read_forecast(path: str \| Path) -> List[dict]` | Loads the offline forcing CSV, parses timestamps, validates required columns, and returns row dictionaries. |
| `group_by_time(rows: Sequence[dict]) -> Dict[datetime, List[dict]]` | Groups forcing rows by parsed timestamp for dataset generation. |
| `sources_at_time(rows: Sequence[dict], requested: datetime) -> List[dict]` | Returns per-point forcing values at the requested time with linear interpolation between bracketing snapshots. |
| `detect_sparse_wind_levels(rows: Sequence[Mapping[str, object]]) -> List[float]` | Finds optional paired `wind_speed_<H>m_ms` and `wind_direction_<H>m_deg` columns and returns available AGL levels. |
| `build_fmi_inputs(sources, *, latitude, longitude, elevation_m, requested_time, slope_deg=0.0, aspect_deg=0.0, curvature=0.0, barnes_filter_km=20.0, lapse_rate_c_per_m=0.0065, vapor_coefficient_per_m=0.0004, gamma_s=0.58, gamma_c=0.42, precipitation_chi_km=0.25) -> Dict[str,float]` | Converts source forcing and local context into the core FMI Real input dictionary. |
| `estimate_ground_elevation_m(sources, *, latitude, longitude, barnes_filter_km=20.0) -> float` | Returns a Barnes-weighted source-elevation proxy only for legacy no-DEM fallback. |

### `python/fmu_client.py`

Low-level ctypes FMI 2.0 client used to instantiate MicroMetTwin.fmu, set Real inputs, advance one step, and read all outputs.

| API | Definition / use |
|---|---|
| `MicroMetFMU(fmu_path)` | Opens the FMU ZIP, loads the Linux x86_64 shared library, instantiates FMI 2.0 Co-Simulation, and initializes it. |
| `set_real_dict(values: Mapping[str,float]) -> None` | Sets known FMI Real inputs by name and rejects unknown input names. |
| `step(values: Mapping[str,float], step_seconds: float=1.0) -> Dict[str,float]` | Sets inputs, performs one FMI step, reads all registered outputs, and adds degree wind-direction convenience outputs. |
| `close() -> None` | Terminates/frees the FMI component and deletes the temporary extraction directory. |

Example:

```python
from pathlib import Path
from fmu_client import MicroMetFMU

inputs = {"latitude": 40.0175, "longitude": -105.29, "elevation": 1768.0}
with MicroMetFMU(Path("fmu/MicroMetTwin.fmu")) as fmu:
    outputs = fmu.step(inputs)
print(outputs["temperature_local"], outputs["air_density"])
```

### `python/terrain_truth.py`

Windowed shared-terrain GeoTIFF adapter that samples ground elevation, slope, aspect, gradients, curvature, and neighbouring elevations.

| API | Definition / use |
|---|---|
| `find_terrain_tif(path=None, *, dem_dir=None) -> Optional[Path]` | Resolves an explicit TIFF or searches a directory for `terrain_obstacles.tif`. |
| `TerrainTruth(path, curvature_radius_m=1000.0)` | Opens the shared terrain raster and discovers elevation/slope/aspect bands without loading the whole raster. |
| `TerrainTruth.contains(lon, lat) -> bool` | Checks whether a WGS 84 point lies inside raster coverage. |
| `TerrainTruth.bounds_wgs84() -> (west,south,east,north)` | Returns raster bounds transformed to EPSG:4326. |
| `TerrainTruth.nearest_covered_lonlat(lon, lat) -> (lon,lat)` | Returns a diagnostic nearest inside coordinate without sampling/clamping the request. |
| `TerrainTruth.sample(lon, lat) -> TerrainSample` | Samples ground elevation, slope, aspect, gradients, curvature, neighbours, and provenance at one WGS 84 point. |
| `TerrainSample.fmi_overrides() -> dict[str,float]` | Converts a terrain sample into the precise FMI terrain inputs including gradients and DEM-neighbour elevations. |

### `python/region_geojson.py`

RFC 7946 region loader/validator plus source-point and vertex extraction helpers.

| API | Definition / use |
|---|---|
| `load_region_geojson(path) -> dict` | Loads and validates an RFC 7946 WGS 84 FeatureCollection/Polygon and returns normalized region metadata. |
| `sampling_points(region, max_points=5) -> list[dict]` | Returns center plus boundary source locations used for forecast downloading. |
| `geojson_vertices(region) -> list[dict]` | Returns polygon boundary vertices as longitude/latitude dictionaries. |

### `python/fmi_semantics.py`

Semantic metadata loader and annotator that converts numeric FMU outputs into value/unit/frame/timestamp/source/quality/uncertainty/validity records.

| API | Definition / use |
|---|---|
| `load_schema(path=None)` | Loads `docs/fmi_semantic_schema.json` unless an alternate schema path is supplied. |
| `annotate_values(values, timestamp, *, formula_valid=None, wind_3dw_valid=None, schema=None)` | Wraps numeric values in semantic records with unit, frame, source, quality, uncertainty, and evaluated validity. |

### `python/climate_errors.py`

Stable machine-readable error dictionary helpers for altitude and forecast-time failures.

| API | Definition / use |
|---|---|
| `error_dict(code, message, **details) -> dict` | Builds a stable `{ok:false,error,message,...}` error dictionary. |
| `below_ground_error(...) -> dict` | Builds the standardized ALTITUDE_BELOW_GROUND error with requested/ground altitude details. |
| `time_outside_forecast_error(...) -> dict` | Builds the standardized FORECAST_TIME_OUT_OF_RANGE error with forecast limits and affected points. |

### `python/estimate_climate.py`

Single-point/high-level Climate Twin API and CLI that combines forecast, terrain, FMU, semantic metadata, and optional TDDT Layer-2 packaging.

| API | Definition / use |
|---|---|
| `resolve_altitude(args, sources, terrain=None) -> (msl, agl, ground, reference)` | Resolves AGL/MSL using shared DEM first, then explicit legacy ground, then Barnes elevation proxy. |
| `estimate(args: argparse.Namespace) -> dict` | Runs the complete single-point estimate and returns a Python dictionary instead of printing it. |

Programmatic single-point call:

```python
from types import SimpleNamespace
from estimate_climate import estimate

args = SimpleNamespace(
    fmu="fmu/MicroMetTwin.fmu", input="climate_dataset/openmeteo_24h.csv",
    time="2026-08-21T17:00:00", latitude=40.0175, longitude=-105.29,
    elevation_sea_level=None, elevation_ground_level=100.0,
    dem=None, dem_dir="/path/to/region_v1_map", terrain_policy="require-dem",
    curvature_radius_m=1000.0, ground_elevation_m=None,
    slope_deg=0.0, aspect_deg=0.0, curvature=0.0, barnes_filter_km=20.0,
    wind_3dw_dx_m=100.0, wind_3dw_dy_m=100.0, wind_3dw_dz_m=10.0,
    wind_profile_power=0.143, with_metadata=True, tddt_layer2=True,
    context_id="demo", stage_id="cruise", operation_code="estimate", evidence_log=None
)
result = estimate(args)
```

### `python/run_fmu_dataset.py`

Spatial/temporal dataset generator over the intersection of a GeoJSON region and valid shared terrain.

| API | Definition / use |
|---|---|
| `xy_from_latlon(lat, lon, lat0, lon0) -> (x,y)` | Converts small-region WGS 84 offsets to local metres for grid construction. |
| `latlon_from_xy(x, y, lat0, lon0) -> (lat,lon)` | Converts local-metre offsets back to WGS 84 coordinates. |
| `point_in_polygon(x, y, poly) -> bool` | Tests a local x/y point against the region polygon. |
| `parse_elevations(text) -> list[float]` | Parses comma-separated elevation levels into floats. |
| `build_grid(region_path, resolution_m, elevations) -> list[dict]` | Creates candidate grid cells inside the GeoJSON polygon before terrain-validity filtering. |

### `python/tddt_layer2.py`

Dynamic N-Twin Layer-2 adapter for TEP matching, state/U/Q/V/R packets, evidence logging, and slow field-backed posterior TEP updates.

| API | Definition / use |
|---|---|
| `ClimateDomainTwin(resources=resources/tddt_layer2)` | Loads Twin contract, TEP manifest/cells, and semantic schema for runtime Layer-2 packaging. |
| `ClimateDomainTwin.match_tep(result) -> TEPMatch` | Matches an estimate to the nearest epistemic operating cell and marks novelty beyond the configured radius. |
| `ClimateDomainTwin.packet_from_estimate(result, *, context_id="UNSPECIFIED", stage_id="UNSPECIFIED", operation_code="climate_estimate", evidence_log=None, data_age_s=0.0) -> dict` | Builds the Layer-2 state/U/Q/V/R/context/timestamp/provenance packet and optionally appends it to JSONL evidence. |
| `TEPVersionManager(resources=resources/tddt_layer2)` | Initializes the slow Layer-7/field-evidence posterior-update manager. |
| `TEPVersionManager.create_field_posterior(evidence_jsonl, output_dir, *, version, min_evidence=2)` | Validates field evidence, updates reliability and full covariance posterior by cell, and writes a versioned rollback-capable TEP directory. |

Field-posterior update example:

```python
from tddt_layer2 import TEPVersionManager
manager = TEPVersionManager()
manifest = manager.create_field_posterior(
    "field_evidence.jsonl", "resources/tddt_layer2/tep_posterior",
    version="2026-08-23-field-v1", min_evidence=2
)
```

### `python/fmi_variables.py`

Static FMI variable-reference maps used by the Python client; it contains input/output names and valueReferences but no callable API.

### `python/build_tddt_layer2_tep_v3.py`

Current TEP v4 builder with 11-output uncertainty, perturbation ensembles, covariance, quality tests, air-density Jacobian check, and held-out validation.

| API | Definition / use |
|---|---|
| `main()` | Rebuilds the current 11-output TEP under `resources/tddt_layer2/tep/` using packaged datasets, perturbation ensembles, quality tests, covariance, and held-out validation. |
| `rho_jacobian(temperature_c, relative_humidity_pct, pressure_pa)` | Returns the analytical Jacobian dρ/d[T,RH,p] used to cross-check air-density uncertainty. |
| `rho_delta_variance(profile)` | Computes Jacobian-propagated air-density variance from the TEP covariance of temperature, RH, and pressure. |

### `python/build_tddt_layer2_tep_v2.py`

Deprecated compatibility entry point retained so historical commands do not break; it contains no six-output builder and forwards to the current v3 11-output production builder.

| API | Definition / use |
|---|---|
| `main()` | Emits a deprecation warning and invokes `build_tddt_layer2_tep_v3.main()`; accidental execution cannot downgrade the production TEP. |

### `python/build_tddt_layer2_tep.py`

Stable compatibility entry point that delegates directly to the current v3 production builder.

| API | Definition / use |
|---|---|
| `main() via imported v3 builder` | Rebuilds the same current 11-output production TEP as `build_tddt_layer2_tep_v3.py`. |

---

## 6. Native C++ API and FMI build interface

`include/micromet.hpp` exposes the native C++17 MicroMet calculation API; `src/fmi2_wrapper.cpp` maps that implementation to FMI 2.0 Co-Simulation Real variables.

| Native symbol | Definition / use |
|---|---|
| `micromet::Source` | One meteorological forcing source with lat/lon/elevation/temperature/RH/wind/precipitation/pressure plus an enabled flag. |
| `micromet::In` | Complete native MicroMet input/configuration structure including target, terrain, Barnes, calibration, and up to five source points. |
| `micromet::Out` | Native output structure for MicroMet core/operational quantities including air density; 3DW FMI outputs are handled in the wrapper extension. |
| `haversine_m(lat1,lon1,lat2,lon2)` | Computes great-circle distance between two WGS 84 coordinates in metres. |
| `barnes_weight(r,filter_m2)` | Computes the Gaussian Barnes distance weight. |
| `saturation_vapor_pressure(T,ice=false)` | Computes saturation vapour pressure for liquid water or ice. |
| `dewpoint(e,ice=false)` | Computes dew-point temperature from vapour pressure. |
| `dewpoint_lapse(vapor_coeff,ice=false)` | Computes dew-point lapse rate from the vapour coefficient. |
| `surface_pressure(z)` | Computes fallback altitude-dependent pressure. |
| `moist_air_density(pressure_pa,temperature_c,relative_humidity_pct)` | Computes operational moist-air density from pressure, temperature, and RH. |
| `terrain_slope(dzdx,dzdy)` | Computes terrain slope angle from horizontal elevation gradients. |
| `terrain_aspect(dzdx,dzdy)` | Computes terrain aspect from horizontal elevation gradients. |
| `terrain_curvature(...)` | Computes raw terrain curvature from center and eight neighbour elevations. |
| `compute(const In& in) -> Out` | Evaluates the native MicroMet core plus operational extension for one input state. |

Direct CMake build:

```bash
cmake -S . -B build/cmake -DCMAKE_BUILD_TYPE=Release
cmake --build build/cmake --config Release -j
```

Preferred FMU packaging build:

```bash
bash scripts/build_fmu.sh
```

---

## 7. Current TEP builders

### Recommended current builder

```bash
python3 python/build_tddt_layer2_tep_v3.py
```

This builder has no CLI switches; it reads the package constants `climate_dataset/micromet_grid_24h.csv`, `climate_dataset/openmeteo_24h.csv`, and `fmu/MicroMetTwin.fmu`, then rewrites `resources/tddt_layer2/tep/`.

Current quantified covariance order:

```text
temperature_local, relative_humidity_local, wind_speed_terrain, wind_direction_terrain_deg, surface_pressure_pa, shortwave_radiation, wind_u_3dw, wind_v_3dw, diagnostic_vertical_wind, wind_speed_3d, air_density
```

### Compatibility entry points

```bash
python3 python/build_tddt_layer2_tep_v2.py
python3 python/build_tddt_layer2_tep.py
```

Both commands are now production-safe: the historical v2 filename is a deprecated shim and the generic wrapper delegates directly to v3; neither contains the old six-output builder or can overwrite the production TEP with the reduced covariance schema.

---

## 8. Dataset and persistent file schemas

### 8.1 `climate_dataset/openmeteo_24h.csv`

Current packaged shape: **120 rows × 12 columns**.

| Column | Type | Unit / format | Definition / use |
|---|---|---|---|
| `point` | string | string | Source-point identifier such as center or boundary_N; it groups forcing records by meteorological source location. |
| `latitude` | float | deg | WGS 84 latitude in decimal degrees; it locates a target or source point north/south. |
| `longitude` | float | deg | WGS 84 longitude in decimal degrees; it locates a target or source point east/west. |
| `elevation_m` | float | m MSL | Absolute elevation in metres MSL; in grid files it is a compatibility alias of altitude_msl_m. |
| `time` | string | ISO-8601 local datetime | ISO-8601 local forecast timestamp; it selects or indexes the meteorological forcing time. |
| `temperature_2m_C` | float | degC | Open-Meteo air temperature at 2 m in degrees Celsius; it is a primary MicroMet forcing variable. |
| `relative_humidity_2m_pct` | integer | % | Open-Meteo relative humidity at 2 m in percent; it is a primary moisture forcing variable. |
| `precipitation_mm` | float | mm | Open-Meteo hourly precipitation amount in millimetres; it supplies the precipitation background field. |
| `surface_pressure_hPa` | float | hPa | Open-Meteo surface pressure in hectopascals; it supplies forecast pressure before local elevation adjustment. |
| `wind_speed_10m_ms` | float | m/s | Open-Meteo 10 m wind speed in metres per second; it supplies the horizontal wind background. |
| `wind_direction_10m_deg` | integer | deg meteorological-from | Open-Meteo meteorological wind-from direction in degrees clockwise from north; it supplies wind direction forcing. |
| `shortwave_radiation_Wm2` | float | W/m² | Open-Meteo shortwave radiation in watts per square metre; it can anchor the operational shortwave output. |

Optional sparse 3DW profile columns are recognized when they appear as paired names:

```text
wind_speed_<H>m_ms
wind_direction_<H>m_deg
```

where `<H>` is an AGL height such as `80` or `180`; at least two levels are required to activate sparse-level vertical interpolation.

### 8.2 `climate_dataset/openmeteo_24h.csv.meta.json`

| Key | Type | Definition / use |
|---|---|---|
| `schema` | string | Schema identifier for the downloaded regional forcing bundle. |
| `requested_start` | ISO-8601 string | First requested forecast timestamp including local offset. |
| `requested_end` | ISO-8601 string | Last requested forecast timestamp including local offset. |
| `hours` | integer | Requested number of forecast hours. |
| `source` | string | External forcing provider label. |
| `region_file` | path string | GeoJSON region used to select source points. |
| `region_name` | string | Human-readable region name. |
| `region_bbox_wgs84` | array[4] float | Region bounding box `[west,south,east,north]` in WGS 84. |
| `region_geometry_type` | string | GeoJSON geometry type used as the region boundary. |
| `region_crs` | string | Coordinate-reference statement for the region. |
| `region_sha256` | hex string | SHA-256 hash of the region file for provenance. |
| `region_feature_properties` | object | Properties copied from the region-boundary feature. |
| `points` | array<object> | Source-point metadata including name, coordinates, URL, and downloaded source elevation. |

### 8.3 `climate_dataset/grid_cells.csv`

Current packaged shape: **140 rows × 16 columns**.

| Column | Type | Unit / format | Definition / use |
|---|---|---|---|
| `grid_cell_id` | integer | integer | Contiguous integer identifier of a valid horizontal grid cell; it joins the same horizontal location across times and vertical levels. |
| `grid_ix` | integer | integer | Zero-based grid index along the local east-west axis; it preserves the original horizontal grid topology. |
| `grid_iy` | integer | integer | Zero-based grid index along the local north-south axis; it preserves the original horizontal grid topology. |
| `grid_iz` | integer | integer | Zero-based index of the requested vertical level; it distinguishes multiple AGL or MSL layers at one horizontal cell. |
| `latitude` | float | deg | WGS 84 latitude in decimal degrees; it locates a target or source point north/south. |
| `longitude` | float | deg | WGS 84 longitude in decimal degrees; it locates a target or source point east/west. |
| `ground_elevation_m` | float | m MSL | Local shared-terrain ground elevation in metres MSL; it converts between AGL and MSL altitude. |
| `slope_deg` | float | deg | Local terrain slope angle in degrees; it drives MicroMet topographic wind adjustment. |
| `aspect_deg` | float | deg | Local terrain aspect azimuth in degrees; it specifies downslope orientation for terrain-aware wind correction. |
| `curvature_scaled` | float | 1 | Dimensionless terrain curvature after scaling/clipping; it contributes to the MicroMet terrain wind weight. |
| `curvature_raw` | float | terrain-curvature raw unit | Unscaled terrain-curvature value before normalization; it diagnoses the terrain-curvature calculation. |
| `terrain_source` | string | path/string | Path or source label for the terrain truth used at this record; it provides provenance for shared-terrain alignment. |
| `altitude_msl_m` | float | m MSL | Absolute requested air-point altitude in metres above mean sea level; it is the physical vertical coordinate sent to the FMU. |
| `altitude_agl_m` | float | m AGL | Requested altitude in metres above local ground; it is the terrain-relative vertical coordinate used by 3DW and reports. |
| `vertical_reference` | string | AGL|MSL | String value AGL or MSL describing how the requested level was specified; it prevents ambiguous altitude interpretation. |
| `elevation_m` | float | m MSL | Absolute elevation in metres MSL; in grid files it is a compatibility alias of altitude_msl_m. |

### 8.4 `climate_dataset/micromet_grid_24h.csv`

Current packaged shape: **3360 rows × 109 columns**.

The first 19 columns are grid/time metadata and the remaining columns are FMU outputs or Python convenience outputs.

| Column | Type | Unit / format | Definition / use |
|---|---|---|---|
| `grid_cell_id` | integer | integer | Contiguous integer identifier of a valid horizontal grid cell; it joins the same horizontal location across times and vertical levels. |
| `grid_ix` | integer | integer | Zero-based grid index along the local east-west axis; it preserves the original horizontal grid topology. |
| `grid_iy` | integer | integer | Zero-based grid index along the local north-south axis; it preserves the original horizontal grid topology. |
| `grid_iz` | integer | integer | Zero-based index of the requested vertical level; it distinguishes multiple AGL or MSL layers at one horizontal cell. |
| `latitude` | float | deg | WGS 84 latitude in decimal degrees; it locates a target or source point north/south. |
| `longitude` | float | deg | WGS 84 longitude in decimal degrees; it locates a target or source point east/west. |
| `ground_elevation_m` | float | m MSL | Local shared-terrain ground elevation in metres MSL; it converts between AGL and MSL altitude. |
| `slope_deg` | float | deg | Local terrain slope angle in degrees; it drives MicroMet topographic wind adjustment. |
| `aspect_deg` | float | deg | Local terrain aspect azimuth in degrees; it specifies downslope orientation for terrain-aware wind correction. |
| `curvature_scaled` | float | 1 | Dimensionless terrain curvature after scaling/clipping; it contributes to the MicroMet terrain wind weight. |
| `curvature_raw` | float | raw curvature | Unscaled terrain-curvature value before normalization; it diagnoses the terrain-curvature calculation. |
| `terrain_source` | string | path/string | Path or source label for the terrain truth used at this record; it provides provenance for shared-terrain alignment. |
| `altitude_msl_m` | float | m MSL | Absolute requested air-point altitude in metres above mean sea level; it is the physical vertical coordinate sent to the FMU. |
| `altitude_agl_m` | float | m AGL | Requested altitude in metres above local ground; it is the terrain-relative vertical coordinate used by 3DW and reports. |
| `vertical_reference` | string | AGL\|MSL | String value AGL or MSL describing how the requested level was specified; it prevents ambiguous altitude interpretation. |
| `elevation_m` | float | m MSL | Absolute elevation in metres MSL; in grid files it is a compatibility alias of altitude_msl_m. |
| `time` | string | ISO-8601 datetime | ISO-8601 local forecast timestamp; it selects or indexes the meteorological forcing time. |
| `time_index` | integer | integer | Zero-based index of the forecast time in the generated dataset; it supports ordered time-series processing. |
| `resolution_m` | float | m | Requested horizontal grid spacing in metres; it documents the nominal spatial sampling resolution. |
| `barnes_weight` | float | 1 | Effective Barnes spatial weight associated with the nearest/contributing analysis support; it diagnoses spatial interpolation strength. |
| `temperature_reference` | float | degC | Temperature transferred to the common reference elevation before local target correction; it is an intermediate temperature field. |
| `temperature_local` | float | degC | Operational local air temperature at the target elevation in °C; it is a primary Climate Twin state. |
| `saturation_vapor_pressure` | float | Pa | Saturation vapour pressure used by the humidity/dew-point chain in pascals; it supports moisture-state conversion. |
| `actual_vapor_pressure` | float | Pa | Actual vapour pressure used by the humidity/dew-point chain in pascals; it supports dew-point and RH calculations. |
| `dewpoint_local` | float | degC | Local dew-point temperature at the target elevation in °C; it characterizes atmospheric moisture. |
| `dewpoint_lapse_rate` | float | degC/m | Dew-point lapse rate in °C/m; it transfers dew point between vertical levels. |
| `relative_humidity_local` | float | % | Operational local relative humidity in percent; it is a primary Climate Twin moisture state. |
| `wind_u` | float | m/s | Background horizontal u/east-axis wind component before terrain correction in m/s; it represents the Barnes-analyzed wind field. |
| `wind_v` | float | m/s | Background horizontal v/north-axis wind component before terrain correction in m/s; it represents the Barnes-analyzed wind field. |
| `wind_speed_background` | float | m/s | Magnitude of the background horizontal wind before terrain correction in m/s; it is the base wind speed for topographic adjustment. |
| `wind_direction_background_rad` | float | rad | Background meteorological wind direction in radians; it is the base direction for terrain diversion. |
| `slope_rad` | float | rad | Terrain slope angle actually used by the model in radians; it is a terrain diagnostic and wind-correction input state. |
| `aspect_rad` | float | rad | Terrain aspect angle actually used by the model in radians; it is a terrain diagnostic and wind-correction input state. |
| `slope_in_wind_direction` | float | rad | Scaled slope component aligned with the background wind; it measures windward/leeward terrain exposure. |
| `wind_weight` | float | 1 | Dimensionless multiplicative topographic wind-speed factor; it modifies background wind magnitude. |
| `wind_speed_terrain` | float | m/s | Operational terrain-adjusted wind speed in m/s; it is a primary Climate Twin wind state. |
| `wind_direction_diversion` | float | rad | Terrain-induced wind-direction deflection in radians; it rotates the background wind direction. |
| `wind_direction_terrain_rad` | float | rad | Operational terrain-adjusted wind direction in radians; it is the angular counterpart of wind_speed_terrain. |
| `wind_u_terrain` | float | m/s | Terrain-adjusted horizontal u/east-axis wind component in m/s; it supplies downstream horizontal wind coupling. |
| `wind_v_terrain` | float | m/s | Terrain-adjusted horizontal v/north-axis wind component in m/s; it supplies downstream horizontal wind coupling. |
| `cloud_fraction` | float | 1 | Estimated cloud-cover fraction from 0 to 1; it controls direct/diffuse radiation partitioning. |
| `solar_zenith` | float | rad | Solar zenith angle in radians; it is used in shortwave-radiation geometry. |
| `solar_hour_angle` | float | rad | Solar hour angle in radians; it locates the sun relative to local solar noon. |
| `solar_declination` | float | rad | Solar declination angle in radians; it captures seasonal solar geometry. |
| `solar_incidence` | float | rad | Solar incidence angle on the terrain surface in radians; it adjusts direct radiation for slope/aspect. |
| `solar_azimuth` | float | rad | Solar azimuth angle in radians; it determines sun direction relative to terrain aspect. |
| `direct_transmissivity` | float | 1 | Dimensionless effective atmospheric transmissivity for direct shortwave radiation; it scales the direct solar term. |
| `diffuse_transmissivity` | float | 1 | Dimensionless effective atmospheric transmissivity for diffuse shortwave radiation; it scales the diffuse solar term. |
| `shortwave_radiation` | float | W/m2 | Operational incoming shortwave radiation at the target in W/m²; it is a primary radiative Climate Twin state. |
| `atmospheric_emissivity` | float | 1 | Dimensionless effective atmospheric emissivity; it drives incoming longwave-radiation calculation. |
| `longwave_radiation` | float | W/m2 | Incoming atmospheric longwave radiation in W/m²; it is a primary Climate Twin radiative state. |
| `surface_pressure_pa` | float | Pa | Operational local surface/air pressure at the target altitude in pascals; it is a primary thermodynamic state. |
| `precipitation_local` | float | mm/h | Locally altitude-corrected precipitation rate/amount in mm/h for the dataset convention; it is the Climate Twin precipitation state. |
| `barnes_distance_m` | float | m | Distance diagnostic in metres used by Barnes weighting; it indicates source support distance. |
| `saturation_vapor_pressure_source` | float | Pa | Saturation vapour pressure at the source/background stage in pascals; it diagnoses moisture conversion before local adjustment. |
| `dewpoint_source` | float | degC | Dew-point temperature at the source/background stage in °C; it diagnoses the initial moisture state. |
| `dewpoint_reference` | float | degC | Dew-point temperature transferred to the common reference elevation in °C; it is an intermediate vertical-normalization value. |
| `saturation_vapor_pressure_local` | float | Pa | Saturation vapour pressure at the local target temperature in pascals; it supports final relative-humidity calculation. |
| `actual_vapor_pressure_local` | float | Pa | Actual local vapour pressure in pascals; it supports final relative-humidity calculation. |
| `slope_in_wind_direction_raw` | float | rad | Unscaled/raw slope component in the wind direction; it diagnoses the terrain directional-slope term before scaling. |
| `rh700_used` | float | % | Relative humidity at 700 hPa used by the cloud model in percent; it records supplied or internally derived RH700. |
| `coefficient_Xs` | float | 1 | Altitude-dependent dimensionless longwave coefficient Xs; it is used in atmospheric-emissivity calculation. |
| `coefficient_Ys` | float | 1 | Altitude-dependent longwave coefficient Ys; it is used in atmospheric-emissivity calculation. |
| `coefficient_Zs` | float | 1 | Altitude-dependent dimensionless longwave coefficient Zs; it is used in cloud/emissivity adjustment. |
| `surface_pressure_forecast_pa` | float | Pa | Barnes-interpolated forecast pressure reference in pascals before target-elevation adjustment; it anchors operational pressure. |
| `source_elevation_barnes` | float | m | Barnes-weighted source elevation in metres MSL; it supplies the reference elevation for forecast-pressure transfer. |
| `precipitation_reference` | float | mm/h | Barnes/interpolated precipitation before local elevation correction; it is the background precipitation field. |
| `enabled_source_count` | float | 1 | Number of meteorological source points enabled in the current FMU call; it diagnoses forcing support. |
| `formula_valid` | float | 1 | Validity flag equal to 1 when the principal MicroMet evaluation is finite/valid; it gates downstream use of outputs. |
| `formula_error_code` | float | 1 | Numeric formula status code where 0 is OK, 1 means no enabled source, and 2 means a non-finite result; it supports machine-readable error handling. |
| `fmi_time_s` | float | s | Current FMI communication time in seconds; it records the simulation communication clock. |
| `terrain_dzdx_used` | float | 1 | Terrain dz/dx gradient actually used by the model; it records shared-terrain geometry consumed by the formalism. |
| `terrain_dzdy_used` | float | 1 | Terrain dz/dy gradient actually used by the model; it records shared-terrain geometry consumed by the formalism. |
| `barnes_second_pass_applied` | float | 1 | Flag equal to 1 when the Barnes residual-correction pass was applied; it reports which interpolation branch executed. |
| `raw_temperature_local` | float | degC | Uncalibrated local MicroMet temperature after the physical equations; it preserves the raw model result before operational bias. |
| `raw_relative_humidity_local` | float | % | Uncalibrated local relative humidity after the physical equations; it preserves the raw model result before operational bias. |
| `raw_wind_speed_terrain` | float | m/s | Uncalibrated terrain-adjusted wind speed after the physical equations; it preserves the raw wind result before scaling. |
| `raw_wind_direction_terrain_rad` | float | rad | Uncalibrated terrain-adjusted wind direction in radians; it preserves the raw wind direction before circular bias. |
| `raw_shortwave_radiation` | float | W/m2 | Uncalibrated shortwave radiation from the MicroMet equations; it preserves the physical result before scaling/blending. |
| `raw_surface_pressure_pa` | float | Pa | Uncalibrated local pressure in pascals; it preserves the pressure result before optional additive bias. |
| `wind_u_3dw` | float | m/s | MicroMet-3DW u/east horizontal wind component in m/s; it is an uncertainty-aware 3DW Climate state when wind_3dw_valid is true. |
| `wind_v_3dw` | float | m/s | MicroMet-3DW v/north horizontal wind component in m/s; it is an uncertainty-aware 3DW Climate state when wind_3dw_valid is true. |
| `diagnostic_vertical_wind` | float | m/s | Continuity/DEM-derived vertical wind component in m/s; it is diagnostic and not a CFD/convection/turbulence solution. |
| `wind_speed_3d` | float | m/s | Magnitude of the 3D wind vector in m/s; it summarizes u, v, and diagnostic vertical wind. |
| `du_dx` | float | 1/s | Spatial derivative ∂u/∂x in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `du_dy` | float | 1/s | Spatial derivative ∂u/∂y in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `du_dz` | float | 1/s | Spatial derivative ∂u/∂z in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dv_dx` | float | 1/s | Spatial derivative ∂v/∂x in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dv_dy` | float | 1/s | Spatial derivative ∂v/∂y in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dv_dz` | float | 1/s | Spatial derivative ∂v/∂z in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dw_dx` | float | 1/s | Spatial derivative ∂w/∂x in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dw_dy` | float | 1/s | Spatial derivative ∂w/∂y in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dw_dz` | float | 1/s | Spatial derivative ∂w/∂z in 1/s; it closes the velocity-gradient tensor and continuity residual. |
| `du_dt` | float | m/s2 | Local temporal derivative ∂u/∂t in m/s²; it measures fixed-point change of the u wind component. |
| `dv_dt` | float | m/s2 | Local temporal derivative ∂v/∂t in m/s²; it measures fixed-point change of the v wind component. |
| `dw_dt` | float | m/s2 | Local temporal derivative ∂w/∂t in m/s²; it measures fixed-point change of the diagnostic vertical wind. |
| `Du_Dt` | float | m/s2 | Material derivative Du/Dt in m/s²; it gives the kinematic parcel acceleration associated with u. |
| `Dv_Dt` | float | m/s2 | Material derivative Dv/Dt in m/s²; it gives the kinematic parcel acceleration associated with v. |
| `Dw_Dt` | float | m/s2 | Material derivative Dw/Dt in m/s²; it gives the kinematic parcel acceleration associated with w. |
| `continuity_residual` | float | 1/s | Divergence residual ∂u/∂x+∂v/∂y+∂w/∂z in 1/s; it diagnoses mass-consistency of the 3DW field. |
| `vertical_interp_lower_level` | float | m | Lower AGL wind-profile level used for interpolation in metres; it records 3DW vertical interpolation provenance. |
| `vertical_interp_upper_level` | float | m | Upper AGL wind-profile level used for interpolation in metres; it records 3DW vertical interpolation provenance. |
| `temporal_interp_t0_s` | float | s | Relative lower forecast snapshot time in seconds; it records the 3DW temporal interpolation bracket. |
| `temporal_interp_t1_s` | float | s | Relative upper forecast snapshot time in seconds; it records the 3DW temporal interpolation bracket. |
| `wind_3dw_valid` | float | 1 | Flag equal to 1 when principal 3DW outputs are finite/usable; it gates 3DW uncertainty and coupling. |
| `wind_3dw_profile_mode` | float | 1 | Profile-mode flag where 1 means sparse-level interpolation and 0 means the documented 10 m fallback power law; it reports 3DW vertical methodology. |
| `air_density` | float | kg/m3 | Moist-air density in kg/m³ derived from operational pressure, temperature, and relative humidity; it supplies aerodynamic density to coupled twins. |
| `wind_direction_background_deg` | float | deg | Background wind direction converted from radians to degrees; it is a convenience output derived in the Python client/dataset layer. |
| `wind_direction_terrain_deg` | float | deg | Terrain-adjusted wind direction converted from radians to degrees; it is a primary degree-based state for TDDT exchange. |

### 8.5 `climate_dataset/micromet_grid_24h.csv.meta.json`

| Key | Type | Definition / use |
|---|---|---|
| `schema` | string | Dataset provenance schema identifier. |
| `dataset_file` | path string | Path of the generated MicroMet dataset. |
| `grid_file` | path string | Path of the generated grid-cell dataset. |
| `forecast_input` | path string | Offline forcing CSV used for generation. |
| `fmu` | path string | FMU used to calculate records. |
| `region` | path string | GeoJSON region used for candidate grid generation. |
| `region_format` | string | Declared region format and CRS convention. |
| `region_sha256` | hex string | SHA-256 hash of the region file. |
| `region_bbox_wgs84` | array[4] float | Region `[west,south,east,north]` bounds. |
| `resolution_m` | float | Nominal horizontal grid spacing. |
| `vertical_reference` | AGL|MSL string | Vertical reference selected for requested levels. |
| `requested_levels_m` | array<float> | Requested AGL or MSL levels in metres. |
| `time_steps` | integer | Number of unique forecast times processed. |
| `records` | integer | Total number of rows written to the main dataset. |
| `terrain_source` | path|string | Shared terrain raster or legacy fallback label. |
| `terrain_policy` | string | Terrain policy used during generation. |
| `horizontal_candidate_cells` | integer | Candidate polygon cells before terrain filtering. |
| `horizontal_valid_terrain_cells` | integer | Horizontal cells surviving terrain coverage/NoData filtering. |
| `skipped_outside_terrain` | integer | Candidate cells dropped because they are outside raster coverage. |
| `skipped_terrain_nodata` | integer | Candidate cells dropped because the terrain sample is NoData/non-finite. |
| `spatial_domain_rule` | string | Human-readable statement that the computational domain is region ∩ valid terrain raster. |

### 8.6 Region files

#### `region/region_v1.geojson`

RFC 7946 FeatureCollection in WGS 84 coordinate order `[longitude, latitude]` containing a polygon boundary plus center/start/destination point features.

| Field | Type | Definition / use |
|---|---|---|
| `type` | string | Top-level GeoJSON type, expected to be `FeatureCollection`. |
| `name` | string | Human-readable region name. |
| `bbox` | array[4] float | WGS 84 `[west,south,east,north]` bounds. |
| `features` | array<Feature> | Region boundary and optional point features. |
| `feature.id` | string | Stable feature identifier such as `region-boundary`, `center`, `start`, or `destination`. |
| `feature.properties.feature_role` | string | Semantic role used by the region adapter. |
| `feature.geometry.type` | Polygon|Point | GeoJSON geometry type. |
| `feature.geometry.coordinates` | nested arrays | RFC 7946 WGS 84 coordinates. |

#### `region/region_v1.json`

| Key | Type | Definition / use |
|---|---|---|
| `name` | string | Human-readable region name. |
| `center_wgs84` | array[2] float | Region center `[longitude,latitude]`. |
| `bounds_wgs84` | array[4] float | WGS 84 bounding box. |
| `bounds_utm` | array[4] float | Projected processing bounds. |
| `bounds_utm13n` | array[4] float | Legacy explicit UTM zone 13N bounds. |
| `crs` | string | Projected processing CRS, here EPSG:32613. |
| `utm_zone` | integer | UTM zone number. |
| `hemisphere` | string | UTM hemisphere. |
| `width_m` | float | Projected region width in metres. |
| `height_m` | float | Projected region height in metres. |
| `area_km2` | float | Approximate region area in square kilometres. |
| `start` | object | Start latitude/longitude object. |
| `destination` | object | Destination latitude/longitude object. |

### 8.7 TEP cell CSV: `resources/tddt_layer2/tep/tep.csv` and `MicroMet_tep.csv`

Current packaged shape: **18 cells × 31 columns**; the two CSV files contain the same TEP cell schema.

| Column | Semantic type | Definition / use |
|---|---|---|
| `twin_id` | string | Twin identifier owning the epistemic cell; it binds the record to MicroMetTwin. |
| `cell_id` | string | Cell identifier retained as a general TEP cell key; it is equivalent to tep_cell_id in this package. |
| `tep_cell_id` | string | Unique MicroMet epistemic operating-cell identifier; runtime lookup returns this ID. |
| `bounds_json` | JSON string | JSON object containing min/max descriptor bounds for the cell; it defines local operating support. |
| `centroid_json` | JSON string | JSON object containing descriptor/state centroid values; it is the point used by nearest-cell runtime matching. |
| `uncertainty_std_json` | JSON string | JSON object of per-variable simulation-prior standard deviations; it supplies diagonal uncertainty magnitudes. |
| `variance_json` | JSON string | JSON object of per-variable simulation-prior variances; it is the diagonal of the prior covariance. |
| `covariance_json` | JSON string | JSON object containing `variables` order and full prior covariance matrix; it enables uncertainty-aware coupling. |
| `rho_uncertainty_check_json` | JSON string | JSON analytical-versus-ensemble air-density uncertainty comparison; it validates the ρ uncertainty consistency check. |
| `quality_prior` | float [0,1] | Cell quality prior Q in [0,1]; it summarizes executed convergence/completeness/physical/numerical/metamorphic/repeatability/support/metadata tests. |
| `validity_prior` | float [0,1] | Cell validity prior V in [0,1]; it represents applicability and physical/numerical validity of the simulation evidence. |
| `reliability_prior` | float [0,1] | Beta-regularized simulation reliability prior R in [0,1]; it is not operational field reliability. |
| `reliability_posterior` | float|null | Nullable field-backed reliability posterior; it is populated only by accepted slow posterior updates. |
| `uncertainty_std_posterior_json` | JSON string|null | Nullable JSON object of field-backed posterior standard deviations; it is empty in pure simulation-prior TEP. |
| `variance_posterior_json` | JSON string|null | Nullable JSON object of field-backed posterior variances; it is empty in pure simulation-prior TEP. |
| `covariance_posterior_json` | JSON string|null | Nullable JSON object of field-backed full covariance; it is empty in pure simulation-prior TEP. |
| `success_count` | integer | Number of build trials passing TEP acceptance checks; it contributes to the reliability prior. |
| `failure_count` | integer | Number of build trials failing TEP acceptance checks; it contributes to the reliability prior. |
| `field_evidence_count` | integer | Number of accepted field-evidence records used in this cell; zero means no field posterior evidence. |
| `evidence_count` | integer | Number of simulation build trials supporting this cell; it indicates prior evidence volume. |
| `q_convergence` | float [0,1] | Measured convergence component of Q; it scores finite-difference step-halving consistency. |
| `q_finite` | float [0,1] | Finite/completeness component of Q; it verifies all quantified outputs are finite. |
| `q_physical` | float [0,1] | Physical-consistency component of Q; it checks RH, wind, pressure, density, and formula validity. |
| `q_numerical` | float [0,1] | Numerical-health component of Q; it checks formula_valid, wind_3dw_valid, and finite diagnostic outputs. |
| `q_metamorphic` | float [0,1] | Metamorphic-consistency component of Q; it checks wind-norm and continuity identities. |
| `q_support` | float [0,1] | Input/support component of Q; it checks forcing values lie in basic admissible support. |
| `q_repeatability` | float [0,1] | Deterministic-repeatability component of Q; it compares identical-input reruns. |
| `q_metadata` | float [0,1] | Metadata-integrity component of Q; it checks unit/frame/source coverage for quantified outputs. |
| `generation_method` | string | Human-readable description of DOE, perturbation, and executed verification methods; it documents how the cell was built. |
| `provenance_json` | JSON string | JSON object describing evidence type, sampling method, seed, FMU hash, and source dataset; it makes the prior reproducible. |
| `source` | string | Compact source/maturity label for the cell evidence; it distinguishes simulation-prior origin. |

### 8.8 TEP `manifest.json`

| Key | Type | Definition / use |
|---|---|---|
| `tep_name` | string | Human-readable TEP name. |
| `schema_version` | string | TEP manifest schema version. |
| `tep_version` | string | Version identifier carried into runtime provenance. |
| `created_at` | ISO-8601 string | UTC creation timestamp. |
| `twin_id` | string | Owning twin identifier. |
| `twin_model_version` | string | Twin/FMU model version label. |
| `formalism_version` | string | Formalism version used by the TEP. |
| `simulation_version` | string | Simulation implementation label. |
| `generation_method` | string | Full Contract→DOE→perturbation→tests→U/Q/V/R→cells→held-out pipeline description. |
| `sampling_method` | string | DOE/base-point sampling description. |
| `perturbation_model` | object | Input/terrain/parameter perturbation magnitudes used for simulation ensembles. |
| `parameter_ranges` | object | Source declaration for parameter operating ranges. |
| `coverage` | object | Coverage fraction, descriptor list, and validity ranges. |
| `validity_ranges` | object | Observed/support ranges for TEP descriptors and selected states. |
| `cell_count` | integer | Number of epistemic operating cells. |
| `min_evidence_per_cell` | integer | Smallest simulation evidence count among cells. |
| `resolution` | float | Mean normalized cell diameter used as TEP resolution metric. |
| `evidence_type` | string | Evidence maturity, currently simulation prior. |
| `field_evidence_present` | boolean | Whether field evidence is incorporated in this manifest. |
| `maturity` | string | TEP maturity such as `TEP_sim`. |
| `uncertainty_representation` | string | Description of std/variance/full-covariance representation. |
| `covariance_variable_order` | array<string> | Exact variable order used by every covariance matrix. |
| `quantified_state_outputs` | array<string> | State outputs with simulation-prior uncertainty evidence. |
| `rho_uncertainty_consistency` | object | Jacobian-versus-ensemble air-density uncertainty check summary. |
| `quality_definition` | string | Definition of Q construction. |
| `validity_definition` | string | Definition of V construction. |
| `reliability_definition` | string | Definition of simulation reliability prior R. |
| `held_out_validation` | object | Reference to held-out file and acceptance metrics. |
| `limitations` | array<string> | Explicit scientific limitations and unquantified domains. |
| `provenance` | object | Dataset/forecast/FMU hash/seed/source-document provenance. |
| `runtime_lookup` | object | Nearest-cell, novelty, and freshness runtime policy. |
| `posterior_policy` | object | Slow field-backed update policy, prior cap, rollback, and posterior uncertainty settings. |
| `test_framework` | object | Executed physical/numerical/metamorphic/repeatability/convergence checks and tolerances. |
| `scientific_claim` | string | Scope statement restricting TEP claims to the declared evidence maturity. |

### 8.9 TEP `heldout_validation.json`

| Key | Type | Definition / use |
|---|---|---|
| `validation_type` | string | Describes held-out synthetic perturbation validation. |
| `heldout_samples` | integer | Number of disjoint held-out base-point profiles. |
| `coverage` | float | Coverage metric over the declared held-out support. |
| `resolution_mean_cell_diameter` | float | Mean cell diameter in normalized descriptor space. |
| `resolution_definition` | string | Definition of the resolution metric. |
| `min_evidence_per_cell` | integer | Minimum build evidence count among cells. |
| `E_TEP_mean_profile_distance` | float | Mean normalized held-out profile distance used as the primary lookup-error metric. |
| `E_TEP_max_profile_distance` | float | Worst held-out profile distance. |
| `out_of_tep_rate` | float | Fraction of held-out samples classified outside TEP support. |
| `distance_definition` | string | Definition of profile distance from uncertainty-norm and Q/V/R errors. |
| `acceptance_threshold` | float | Implementation acceptance threshold for mean profile distance. |
| `pass` | boolean | Whether held-out mean error is below the threshold. |
| `samples` | array<object> | Per-cell held-out lookup profile, synthetic profile, and profile distance. |

### 8.10 TEP `raw_trials.jsonl.gz`

Gzip-compressed JSON Lines; each line is one perturbed FMU trial from either build or held-out phase.

| Field | Type | Definition / use |
|---|---|---|
| `phase` | build|heldout string | Marks whether the trial supported cell construction or held-out validation. |
| `tep_cell_id` | string | Cell ID associated with the sampled operating point. |
| `base_id` | integer | Base operating-point index within that cell/phase. |
| `operating_point` | object | Original grid/time/terrain/altitude descriptors defining the base point. |
| `temperature_local` | float | Operational local air temperature at the target elevation in °C; it is a primary Climate Twin state. |
| `relative_humidity_local` | float | Operational local relative humidity in percent; it is a primary Climate Twin moisture state. |
| `wind_speed_terrain` | float | Operational terrain-adjusted wind speed in m/s; it is a primary Climate Twin wind state. |
| `wind_direction_terrain_deg` | float | Terrain-adjusted wind direction converted from radians to degrees; it is a primary degree-based state for TDDT exchange. |
| `surface_pressure_pa` | float | Operational local surface/air pressure at the target altitude in pascals; it is a primary thermodynamic state. |
| `shortwave_radiation` | float | Operational incoming shortwave radiation at the target in W/m²; it is a primary radiative Climate Twin state. |
| `wind_u_3dw` | float | MicroMet-3DW u/east horizontal wind component in m/s; it is an uncertainty-aware 3DW Climate state when wind_3dw_valid is true. |
| `wind_v_3dw` | float | MicroMet-3DW v/north horizontal wind component in m/s; it is an uncertainty-aware 3DW Climate state when wind_3dw_valid is true. |
| `diagnostic_vertical_wind` | float | Continuity/DEM-derived vertical wind component in m/s; it is diagnostic and not a CFD/convection/turbulence solution. |
| `wind_speed_3d` | float | Magnitude of the 3D wind vector in m/s; it summarizes u, v, and diagnostic vertical wind. |
| `air_density` | float | Moist-air density in kg/m³ derived from operational pressure, temperature, and relative humidity; it supplies aerodynamic density to coupled twins. |
| `quality` | float [0,1] | Composite Q score of this perturbed trial. |
| `validity` | float [0,1] | Trial applicability/physical/numerical validity. |
| `pass` | integer 0|1 | Whether the trial passed all configured TEP acceptance checks. |
| `physical_residual` | float 1/s | Absolute continuity residual used as a physical/numerical diagnostic. |
| `run_index` | integer | Perturbation-run index within the ensemble. |
| `q_convergence` | float [0,1] | Finite-difference convergence score. |
| `q_complete` | float [0,1] | Finite/completeness score. |
| `q_physical` | float [0,1] | Physical-consistency score. |
| `q_numerical` | float [0,1] | Numerical-health score. |
| `q_metamorphic` | float [0,1] | Metamorphic-identity score. |
| `q_repeatability` | float [0,1] | Deterministic-repeatability score. |
| `q_support` | float [0,1] | Input-support score. |
| `q_metadata` | float [0,1] | Semantic metadata completeness score. |
| `perturbation_snapshot` | object | Actual sampled input/terrain/parameter perturbations used for this trial. |

### 8.11 `resources/tddt_layer2/field_evidence_schema.json`

Required JSONL evidence record:

| Field | Type | Definition / use |
|---|---|---|
| `evidence_type` | literal string `field_validated` | Declares that the record passed external field-validation eligibility. |
| `tep_cell_id` | string | TEP cell whose posterior is updated. |
| `pass` | boolean | Pass/fail field evidence used in posterior reliability. |
| `timestamp` | ISO-8601 string | Observation/evidence time. |
| `source` | string | Field data/source identifier. |
| `validation_status` | literal string `accepted` | External validation state required before posterior update. |
| `validation_id` | string | Stable validation-process identifier stored in provenance. |
| `provenance` | non-empty object | Source/instrument/process lineage required for accepted evidence. |
| `residual` | object | Finite residuals for every variable in the exact covariance order; they update posterior covariance/std/variance. |

Residual keys, in required covariance order:

```text
temperature_local, relative_humidity_local, wind_speed_terrain, wind_direction_terrain_deg, surface_pressure_pa, shortwave_radiation, wind_u_3dw, wind_v_3dw, diagnostic_vertical_wind, wind_speed_3d, air_density
```

### 8.12 TDDT metadata resources

`resources/tddt_layer2/twin_contract.json` defines Twin identity, states, inputs, parameters, operating domain, constraints, context/feedback boundary, scientific variable metadata, and uncertainty availability.

`resources/tddt_layer2/twin_output_schema.json` defines required packet sections: `state`, `state_semantics`, `uncertainty`, `quality`, `validity`, `reliability`, `context`, `timestamp`, and `provenance`.

`metadata/uncertainty_model.json` declares std/variance/full covariance, quantified and unquantified outputs, runtime gates, novelty behavior, and posterior policy.

`metadata/quality_rules.json` defines the weighted Q components and quality flags.

`metadata/validity_envelope.json` defines hard validity rules and simulation-support ranges.

`metadata/reliability_profile.json` defines Beta-regularized simulation reliability and field-backed posterior policy.

`metadata/variables.json` mirrors the semantic variable inventory with unit/frame/causality/valueReference/source/validity metadata.

---

## 9. Generated evaluation/report file schemas

### 9.1 `micromet_evaluation_records.csv`

| Column | Type / unit | Definition / use |
|---|---|---|
| `point` | integer | Sampled target-point index; it joins all parameters/times for the same evaluation location. |
| `latitude` | float degrees | Target WGS 84 latitude; it identifies the evaluated point. |
| `longitude` | float degrees | Target WGS 84 longitude; it identifies the evaluated point. |
| `time` | ISO-8601 string | Forecast timestamp; it aligns MicroMet prediction and reference. |
| `parameter` | string | Evaluated output name; it selects the corresponding error metrics. |
| `unit` | string | Display unit associated with the evaluated parameter; it labels records and plots. |
| `prediction` | float | MicroMet FMU estimate; it is compared with the selected reference. |
| `reference` | float | Online/cache/input reference value in the same unit; it is the consistency target. |
| `error` | float | Signed error, or shortest signed circular difference for wind direction; it drives bias/RMSE calculations. |
| `absolute_error` | float >=0 | Absolute magnitude of the record error; it drives MAE. |

### 9.2 `micromet_evaluation_summary.json`

| Key | Type | Definition / use |
|---|---|---|
| `ok` | boolean | True when comparable records were produced and summarized. |
| `reference` | string | Human-readable reference mode actually used. |
| `reference_mode_requested` | string | CLI mode requested by the user. |
| `reference_mode_used` | string | Effective mode after cache or network fallback logic. |
| `network_fallback_reason` | string|null | Network error that triggered auto fallback, if any. |
| `notice` | string | Scientific interpretation warning for forecast-consistency evaluation. |
| `region` | path string | Region used for point sampling. |
| `points` | integer | Number of sampled target points. |
| `times` | integer | Number of sampled forecast times. |
| `elevation_agl_m` | float | AGL evaluation level. |
| `terrain_dem` | path|string|null | Terrain source argument. |
| `terrain_policy` | string | Terrain policy used. |
| `metrics` | object | Per-parameter count/MAE/RMSE/bias/Pearson-r/reference-mean/prediction-mean summaries. |
| `reference_urls` | array<string> | Online URLs, cache labels, or input-source labels used as references. |
| `offline_reference_source_points` | array|null | Nearest source coordinates used by offline input mode. |

### 9.3 3DW report CSV

| Column | Type | Unit / format | Definition / use |
|---|---|---|---|
| `longitude` | float | deg | WGS 84 longitude in decimal degrees; it locates a target or source point east/west. |
| `latitude` | float | deg | WGS 84 latitude in decimal degrees; it locates a target or source point north/south. |
| `ground_elevation_m` | float | m | Local shared-terrain ground elevation in metres MSL; it converts between AGL and MSL altitude. |
| `slope_deg` | float | deg | Local terrain slope angle in degrees; it drives MicroMet topographic wind adjustment. |
| `aspect_deg` | float | deg | Local terrain aspect azimuth in degrees; it specifies downslope orientation for terrain-aware wind correction. |
| `curvature_scaled` | float | 1 | Dimensionless terrain curvature after scaling/clipping; it contributes to the MicroMet terrain wind weight. |
| `curvature_raw` | float | 1 | Unscaled terrain-curvature value before normalization; it diagnoses the terrain-curvature calculation. |
| `terrain_source` | string | — | Path or source label for the terrain truth used at this record; it provides provenance for shared-terrain alignment. |
| `altitude_agl_m` | float | m | Requested altitude in metres above local ground; it is the terrain-relative vertical coordinate used by 3DW and reports. |
| `altitude_msl_m` | float | m | Absolute requested air-point altitude in metres above mean sea level; it is the physical vertical coordinate sent to the FMU. |
| `forecast_t0` | string | ISO-8601 | Lower bracketing forecast timestamp used by 3DW temporal interpolation; it documents interpolation provenance. |
| `forecast_t1` | string | ISO-8601 | Upper bracketing forecast timestamp used by 3DW temporal interpolation; it documents interpolation provenance. |
| `wind_u_3dw` | float | m/s | MicroMet-3DW u/east horizontal wind component in m/s; it is an uncertainty-aware 3DW Climate state when wind_3dw_valid is true. |
| `wind_v_3dw` | float | m/s | MicroMet-3DW v/north horizontal wind component in m/s; it is an uncertainty-aware 3DW Climate state when wind_3dw_valid is true. |
| `diagnostic_vertical_wind` | float | m/s | Continuity/DEM-derived vertical wind component in m/s; it is diagnostic and not a CFD/convection/turbulence solution. |
| `wind_speed_3d` | float | m/s | Magnitude of the 3D wind vector in m/s; it summarizes u, v, and diagnostic vertical wind. |
| `du_dx` | float | 1/s | Spatial derivative ∂u/∂x in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `du_dy` | float | 1/s | Spatial derivative ∂u/∂y in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `du_dz` | float | 1/s | Spatial derivative ∂u/∂z in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dv_dx` | float | 1/s | Spatial derivative ∂v/∂x in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dv_dy` | float | 1/s | Spatial derivative ∂v/∂y in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dv_dz` | float | 1/s | Spatial derivative ∂v/∂z in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dw_dx` | float | 1/s | Spatial derivative ∂w/∂x in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dw_dy` | float | 1/s | Spatial derivative ∂w/∂y in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dw_dz` | float | 1/s | Spatial derivative ∂w/∂z in 1/s; it closes the velocity-gradient tensor and continuity residual. |
| `du_dt` | float | m/s2 | Local temporal derivative ∂u/∂t in m/s²; it measures fixed-point change of the u wind component. |
| `dv_dt` | float | m/s2 | Local temporal derivative ∂v/∂t in m/s²; it measures fixed-point change of the v wind component. |
| `dw_dt` | float | m/s2 | Local temporal derivative ∂w/∂t in m/s²; it measures fixed-point change of the diagnostic vertical wind. |
| `Du_Dt` | float | m/s2 | Material derivative Du/Dt in m/s²; it gives the kinematic parcel acceleration associated with u. |
| `Dv_Dt` | float | m/s2 | Material derivative Dv/Dt in m/s²; it gives the kinematic parcel acceleration associated with v. |
| `Dw_Dt` | float | m/s2 | Material derivative Dw/Dt in m/s²; it gives the kinematic parcel acceleration associated with w. |
| `continuity_residual` | float | 1/s | Divergence residual ∂u/∂x+∂v/∂y+∂w/∂z in 1/s; it diagnoses mass-consistency of the 3DW field. |
| `wind_3dw_valid` | float | 1 | Flag equal to 1 when principal 3DW outputs are finite/usable; it gates 3DW uncertainty and coupling. |
| `wind_3dw_profile_mode` | float | 1 | Profile-mode flag where 1 means sparse-level interpolation and 0 means the documented 10 m fallback power law; it reports 3DW vertical methodology. |
| `east_m` | float | m | Local east displacement from the report-region center in metres; it is used only for 3D Plotly geometry. |
| `north_m` | float | m | Local north displacement from the report-region center in metres; it is used only for 3D Plotly geometry. |

---

## 10. All-formulas scenario dictionary format

`test-senarios/micromet_all_formulas_scenario.py` contains editable `TWIN_INPUT` and callable `run_twin(config)`.

Top-level input dictionary:

```text
files
  fmu
  forecast
request
  time
  latitude
  longitude
  altitude_agl_m
  ground_elevation_m
terrain
  slope_deg
  aspect_deg
  curvature_scaled
  dzdx
  dzdy
  curvature_radius_m
  curvature_min
  curvature_max
  use_dem_curvature
micromet_parameters
  barnes_filter_km
  barnes_second_pass_enabled
  barnes_second_pass_radius_factor
  lapse_rate
  vapor_coefficient
  gamma_s
  gamma_c
  precipitation_chi_km
  rh700
calibration
  enabled
  temperature_bias_c
  relative_humidity_bias_pct
  wind_speed_scale
  wind_direction_bias_deg
  shortwave_scale
  pressure_bias_pa
  shortwave_reference_blend
wind_3dw
  enabled
  fd_dx_m
  fd_dy_m
  fd_dz_m
  wind_profile_power
tddt_layer2
  context_id
  stage_id
  operation_code
```

Output dictionary:

```text
ok
configuration
effective_fmi_inputs
outputs
semantic_outputs
tddt_layer2_packet
formula_coverage
all_outputs_finite
```

Every key is plain Python/JSON-compatible data; no custom object is required to consume the scenario result.

---

## 11. FMI variable inventory

`modelDescription.xml` contains **219 Real variables**: **129 inputs** and **90 outputs**; every Real variable has an explicit FMI unit.

### 11.1 FMI inputs

| Name | VR | Unit | Frame | Start | Definition / use |
|---|---:|---|---|---|---|
| `latitude` | 0 | deg | WGS84_geographic | 47.525190299169076 | Target WGS 84 latitude in decimal degrees; it locates the MicroMet evaluation point. |
| `longitude` | 1 | deg | WGS84_geographic | 44.29738495970912 | Target WGS 84 longitude in decimal degrees; it locates the MicroMet evaluation point. |
| `elevation` | 2 | m | MSL_vertical | 100 | Target absolute altitude/elevation in metres MSL; it is the vertical coordinate used by the core MicroMet computation. |
| `slope_rad_input` | 3 | rad | shared_terrain_local_xy | 0 | Terrain slope angle in radians supplied to the FMU; it is used directly or superseded by gradient-derived slope. |
| `aspect_rad_input` | 4 | rad | shared_terrain_local_xy | 0 | Terrain aspect azimuth in radians supplied to the FMU; it is used directly or superseded by gradient-derived aspect. |
| `curvature_scaled_input` | 5 | 1 | shared_terrain_local_xy | 0 | Dimensionless scaled terrain curvature supplied to the FMU; it controls the curvature term in terrain wind adjustment. |
| `lapse_rate` | 6 | degC/m | scalar_local_atmosphere | 0.0067999999999999996 | Air-temperature lapse rate in degrees Celsius per metre; it transfers temperature between source/reference/target elevations. |
| `vapor_coefficient` | 7 | 1/m | scalar_local_atmosphere | 0.00040000000000000002 | Water-vapour vertical coefficient in inverse metres; it determines the dew-point lapse rate. |
| `gamma_s` | 8 | 1 | scalar_local_atmosphere | 0.57999999999999996 | Dimensionless weight of terrain slope in the wind-speed correction; it sets the slope contribution to the MicroMet wind weight. |
| `gamma_c` | 9 | 1 | scalar_local_atmosphere | 0.41999999999999998 | Dimensionless weight of terrain curvature in the wind-speed correction; it sets the curvature contribution to the MicroMet wind weight. |
| `hour_local` | 10 | h | forecast_local_time | 12 | Local solar/forecast hour in decimal hours; it is used by solar-geometry equations. |
| `day_of_year` | 11 | d | forecast_local_time | 180 | Day number within the year; it is used to compute solar declination. |
| `rh700` | 12 | % | scalar_local_atmosphere | -1 | Optional relative humidity at 700 hPa in percent, with negative values meaning derive internally; it controls cloud-fraction estimation. |
| `barnes_filter_m2` | 13 | m2 | scalar_local_atmosphere | 100000000 | Barnes objective-analysis filter scale in square metres; it sets spatial weighting of source observations/forecast points. |
| `curvature_radius_m` | 14 | m | scalar_local_atmosphere | 1000 | Terrain-curvature sampling radius in metres; it defines the neighbourhood used for curvature estimation. |
| `zW` | 15 | m | MSL_vertical | 100 | Terrain elevation sample at the W neighbour in metres; it is used with the center elevation to compute raw terrain curvature. |
| `zE` | 16 | m | MSL_vertical | 100 | Terrain elevation sample at the E neighbour in metres; it is used with the center elevation to compute raw terrain curvature. |
| `zS` | 17 | m | MSL_vertical | 100 | Terrain elevation sample at the S neighbour in metres; it is used with the center elevation to compute raw terrain curvature. |
| `zN` | 18 | m | MSL_vertical | 100 | Terrain elevation sample at the N neighbour in metres; it is used with the center elevation to compute raw terrain curvature. |
| `zSW` | 19 | m | MSL_vertical | 100 | Terrain elevation sample at the SW neighbour in metres; it is used with the center elevation to compute raw terrain curvature. |
| `zNE` | 20 | m | MSL_vertical | 100 | Terrain elevation sample at the NE neighbour in metres; it is used with the center elevation to compute raw terrain curvature. |
| `zNW` | 21 | m | MSL_vertical | 100 | Terrain elevation sample at the NW neighbour in metres; it is used with the center elevation to compute raw terrain curvature. |
| `zSE` | 22 | m | MSL_vertical | 100 | Terrain elevation sample at the SE neighbour in metres; it is used with the center elevation to compute raw terrain curvature. |
| `curvature_min` | 23 | 1 | scalar_local_atmosphere | -0.5 | Lower scaling bound for raw terrain curvature; it normalizes curvature to the MicroMet scaled range. |
| `curvature_max` | 24 | 1 | scalar_local_atmosphere | 0.5 | Upper scaling bound for raw terrain curvature; it normalizes curvature to the MicroMet scaled range. |
| `precipitation_chi_km` | 25 | 1/km | scalar_local_atmosphere | 0.25 | Precipitation elevation-correction coefficient per kilometre; it controls orographic precipitation adjustment. |
| `use_dem_curvature` | 26 | 1 | scalar_local_atmosphere | 1 | Binary-like flag selecting DEM-neighbour curvature instead of the direct scaled-curvature input; it chooses the curvature source. |
| `source0_enabled` | 27 | 1 | scalar_local_atmosphere | 1 | Binary-like flag enabling meteorological source point 0; it controls whether source 0 participates in Barnes analysis. |
| `source0_latitude` | 28 | deg | WGS84_geographic | 47.525190299169076 | WGS 84 latitude of source point 0 in degrees; it is used to compute source-to-target distance. |
| `source0_longitude` | 29 | deg | WGS84_geographic | 44.29738495970912 | WGS 84 longitude of source point 0 in degrees; it is used to compute source-to-target distance. |
| `source0_elevation` | 30 | m | MSL_vertical | 100 | MSL elevation of source point 0 in metres; it is used for altitude normalization and pressure/temperature adjustment. |
| `source0_temperature` | 31 | degC | scalar_local_atmosphere | 20 | Air temperature at source point 0 in degrees Celsius; it is a Barnes/interpolation forcing value. |
| `source0_relative_humidity` | 32 | % | scalar_local_atmosphere | 50 | Relative humidity at source point 0 in percent; it is a moisture forcing value. |
| `source0_wind_speed` | 33 | m/s | scalar_local_atmosphere | 4 | Wind speed at source point 0 in m/s; it is converted to horizontal components for Barnes analysis. |
| `source0_wind_direction` | 34 | deg | meteorological_from_north_clockwise | 260 | Meteorological wind-from direction at source point 0 in degrees; it sets source horizontal wind orientation. |
| `source0_precipitation` | 35 | mm/h | scalar_local_atmosphere | 0 | Precipitation forcing at source point 0; it supplies the background precipitation field before altitude correction. |
| `source0_surface_pressure_hpa` | 36 | hPa | scalar_local_atmosphere | 1001 | Surface pressure at source point 0 in hPa; it supplies the forecast pressure field. |
| `source1_enabled` | 37 | 1 | scalar_local_atmosphere | 0 | Binary-like flag enabling meteorological source point 1; it controls whether source 1 participates in Barnes analysis. |
| `source1_latitude` | 38 | deg | WGS84_geographic | 47.525190299169076 | WGS 84 latitude of source point 1 in degrees; it is used to compute source-to-target distance. |
| `source1_longitude` | 39 | deg | WGS84_geographic | 44.29738495970912 | WGS 84 longitude of source point 1 in degrees; it is used to compute source-to-target distance. |
| `source1_elevation` | 40 | m | MSL_vertical | 100 | MSL elevation of source point 1 in metres; it is used for altitude normalization and pressure/temperature adjustment. |
| `source1_temperature` | 41 | degC | scalar_local_atmosphere | 20 | Air temperature at source point 1 in degrees Celsius; it is a Barnes/interpolation forcing value. |
| `source1_relative_humidity` | 42 | % | scalar_local_atmosphere | 50 | Relative humidity at source point 1 in percent; it is a moisture forcing value. |
| `source1_wind_speed` | 43 | m/s | scalar_local_atmosphere | 4 | Wind speed at source point 1 in m/s; it is converted to horizontal components for Barnes analysis. |
| `source1_wind_direction` | 44 | deg | meteorological_from_north_clockwise | 260 | Meteorological wind-from direction at source point 1 in degrees; it sets source horizontal wind orientation. |
| `source1_precipitation` | 45 | mm/h | scalar_local_atmosphere | 0 | Precipitation forcing at source point 1; it supplies the background precipitation field before altitude correction. |
| `source1_surface_pressure_hpa` | 46 | hPa | scalar_local_atmosphere | 1001 | Surface pressure at source point 1 in hPa; it supplies the forecast pressure field. |
| `source2_enabled` | 47 | 1 | scalar_local_atmosphere | 0 | Binary-like flag enabling meteorological source point 2; it controls whether source 2 participates in Barnes analysis. |
| `source2_latitude` | 48 | deg | WGS84_geographic | 47.525190299169076 | WGS 84 latitude of source point 2 in degrees; it is used to compute source-to-target distance. |
| `source2_longitude` | 49 | deg | WGS84_geographic | 44.29738495970912 | WGS 84 longitude of source point 2 in degrees; it is used to compute source-to-target distance. |
| `source2_elevation` | 50 | m | MSL_vertical | 100 | MSL elevation of source point 2 in metres; it is used for altitude normalization and pressure/temperature adjustment. |
| `source2_temperature` | 51 | degC | scalar_local_atmosphere | 20 | Air temperature at source point 2 in degrees Celsius; it is a Barnes/interpolation forcing value. |
| `source2_relative_humidity` | 52 | % | scalar_local_atmosphere | 50 | Relative humidity at source point 2 in percent; it is a moisture forcing value. |
| `source2_wind_speed` | 53 | m/s | scalar_local_atmosphere | 4 | Wind speed at source point 2 in m/s; it is converted to horizontal components for Barnes analysis. |
| `source2_wind_direction` | 54 | deg | meteorological_from_north_clockwise | 260 | Meteorological wind-from direction at source point 2 in degrees; it sets source horizontal wind orientation. |
| `source2_precipitation` | 55 | mm/h | scalar_local_atmosphere | 0 | Precipitation forcing at source point 2; it supplies the background precipitation field before altitude correction. |
| `source2_surface_pressure_hpa` | 56 | hPa | scalar_local_atmosphere | 1001 | Surface pressure at source point 2 in hPa; it supplies the forecast pressure field. |
| `source3_enabled` | 57 | 1 | scalar_local_atmosphere | 0 | Binary-like flag enabling meteorological source point 3; it controls whether source 3 participates in Barnes analysis. |
| `source3_latitude` | 58 | deg | WGS84_geographic | 47.525190299169076 | WGS 84 latitude of source point 3 in degrees; it is used to compute source-to-target distance. |
| `source3_longitude` | 59 | deg | WGS84_geographic | 44.29738495970912 | WGS 84 longitude of source point 3 in degrees; it is used to compute source-to-target distance. |
| `source3_elevation` | 60 | m | MSL_vertical | 100 | MSL elevation of source point 3 in metres; it is used for altitude normalization and pressure/temperature adjustment. |
| `source3_temperature` | 61 | degC | scalar_local_atmosphere | 20 | Air temperature at source point 3 in degrees Celsius; it is a Barnes/interpolation forcing value. |
| `source3_relative_humidity` | 62 | % | scalar_local_atmosphere | 50 | Relative humidity at source point 3 in percent; it is a moisture forcing value. |
| `source3_wind_speed` | 63 | m/s | scalar_local_atmosphere | 4 | Wind speed at source point 3 in m/s; it is converted to horizontal components for Barnes analysis. |
| `source3_wind_direction` | 64 | deg | meteorological_from_north_clockwise | 260 | Meteorological wind-from direction at source point 3 in degrees; it sets source horizontal wind orientation. |
| `source3_precipitation` | 65 | mm/h | scalar_local_atmosphere | 0 | Precipitation forcing at source point 3; it supplies the background precipitation field before altitude correction. |
| `source3_surface_pressure_hpa` | 66 | hPa | scalar_local_atmosphere | 1001 | Surface pressure at source point 3 in hPa; it supplies the forecast pressure field. |
| `source4_enabled` | 67 | 1 | scalar_local_atmosphere | 0 | Binary-like flag enabling meteorological source point 4; it controls whether source 4 participates in Barnes analysis. |
| `source4_latitude` | 68 | deg | WGS84_geographic | 47.525190299169076 | WGS 84 latitude of source point 4 in degrees; it is used to compute source-to-target distance. |
| `source4_longitude` | 69 | deg | WGS84_geographic | 44.29738495970912 | WGS 84 longitude of source point 4 in degrees; it is used to compute source-to-target distance. |
| `source4_elevation` | 70 | m | MSL_vertical | 100 | MSL elevation of source point 4 in metres; it is used for altitude normalization and pressure/temperature adjustment. |
| `source4_temperature` | 71 | degC | scalar_local_atmosphere | 20 | Air temperature at source point 4 in degrees Celsius; it is a Barnes/interpolation forcing value. |
| `source4_relative_humidity` | 72 | % | scalar_local_atmosphere | 50 | Relative humidity at source point 4 in percent; it is a moisture forcing value. |
| `source4_wind_speed` | 73 | m/s | scalar_local_atmosphere | 4 | Wind speed at source point 4 in m/s; it is converted to horizontal components for Barnes analysis. |
| `source4_wind_direction` | 74 | deg | meteorological_from_north_clockwise | 260 | Meteorological wind-from direction at source point 4 in degrees; it sets source horizontal wind orientation. |
| `source4_precipitation` | 75 | mm/h | scalar_local_atmosphere | 0 | Precipitation forcing at source point 4; it supplies the background precipitation field before altitude correction. |
| `source4_surface_pressure_hpa` | 76 | hPa | scalar_local_atmosphere | 1001 | Surface pressure at source point 4 in hPa; it supplies the forecast pressure field. |
| `terrain_dzdx` | 77 | 1 | shared_terrain_local_xy | 0 | Terrain elevation gradient dz/dx in the local x/east direction; it supports slope/aspect derivation and 3DW terrain boundary conditions. |
| `terrain_dzdy` | 78 | 1 | shared_terrain_local_xy | 0 | Terrain elevation gradient dz/dy in the local y/north direction; it supports slope/aspect derivation and 3DW terrain boundary conditions. |
| `derive_slope_aspect_from_gradients` | 79 | 1 | scalar_local_atmosphere | 1 | Binary-like flag requesting slope/aspect derivation from terrain_dzdx and terrain_dzdy; it enforces common terrain geometry. |
| `barnes_second_pass_enabled` | 80 | 1 | scalar_local_atmosphere | 1 | Binary-like flag enabling the Barnes residual correction pass; it selects one-pass or two-pass spatial analysis. |
| `barnes_second_pass_radius_factor` | 81 | 1 | scalar_local_atmosphere | 0.5 | Dimensionless radius multiplier for the second Barnes pass; it controls the residual-correction spatial scale. |
| `calibration_enabled` | 82 | 1 | scalar_local_atmosphere | 1 | Binary-like flag enabling the operational calibration layer after raw MicroMet equations; it preserves access to raw and calibrated outputs. |
| `temperature_bias_c` | 83 | degC | scalar_local_atmosphere | 0.4091377409640393 | Additive temperature calibration bias in degrees Celsius; it adjusts temperature_local from raw_temperature_local. |
| `relative_humidity_bias_pct` | 84 | % | scalar_local_atmosphere | 0.0 | Additive relative-humidity calibration bias in percentage points; it adjusts the operational humidity output. |
| `wind_speed_scale` | 85 | 1 | scalar_local_atmosphere | 1.194 | Multiplicative wind-speed calibration factor; it scales the terrain-adjusted raw wind speed. |
| `wind_direction_bias_deg` | 86 | deg | meteorological_from_north_clockwise | 0.0 | Additive circular wind-direction calibration bias in degrees; it rotates the operational terrain wind direction. |
| `shortwave_scale` | 87 | 1 | scalar_local_atmosphere | 1.69731 | Multiplicative shortwave-radiation calibration factor; it scales the raw MicroMet shortwave result. |
| `pressure_bias_pa` | 88 | Pa | scalar_local_atmosphere | 0.0 | Additive surface-pressure calibration bias in pascals; it adjusts the operational pressure output. |
| `shortwave_reference_wm2` | 89 | W/m2 | scalar_local_atmosphere | -1 | Optional reference shortwave radiation in W/m², where a negative value disables anchoring; it provides forecast anchoring for shortwave. |
| `shortwave_reference_blend` | 90 | 1 | scalar_local_atmosphere | 0.75 | Blend factor from 0 to 1 between scaled MicroMet and reference shortwave; it controls shortwave anchoring strength. |
| `wind_3dw_enabled` | 170 | 1 | scalar_local_atmosphere | 0 | Binary-like flag enabling the MicroMet-3DW diagnostic extension; it switches 3D wind and derivative outputs on. |
| `altitude_agl_m` | 171 | m | AGL_local_terrain | 10 | Requested altitude above local terrain in metres; it sets the vertical position used by 3DW interpolation/profile logic. |
| `fd_dx_m` | 172 | m | scalar_local_atmosphere | 100 | Finite-difference spacing in metres along east-west x; it controls numerical spatial derivatives in 3DW. |
| `fd_dy_m` | 173 | m | scalar_local_atmosphere | 100 | Finite-difference spacing in metres along north-south y; it controls numerical spatial derivatives in 3DW. |
| `fd_dz_m` | 174 | m | scalar_local_atmosphere | 10 | Finite-difference spacing in metres vertically; it controls numerical vertical derivatives in 3DW. |
| `temporal_t0_u10` | 175 | m/s | scalar_local_atmosphere | NaN | Terrain-adjusted horizontal u component at the lower forecast snapshot; it anchors 3DW temporal interpolation. |
| `temporal_t0_v10` | 176 | m/s | scalar_local_atmosphere | NaN | Terrain-adjusted horizontal v component at the lower forecast snapshot; it anchors 3DW temporal interpolation. |
| `temporal_t1_u10` | 177 | m/s | scalar_local_atmosphere | NaN | Terrain-adjusted horizontal u component at the upper forecast snapshot; it anchors 3DW temporal interpolation. |
| `temporal_t1_v10` | 178 | m/s | scalar_local_atmosphere | NaN | Terrain-adjusted horizontal v component at the upper forecast snapshot; it anchors 3DW temporal interpolation. |
| `temporal_interval_s` | 179 | s | FMI_simulation_time | 0 | Time interval between the two 3DW forecast snapshots in seconds; it scales temporal derivatives. |
| `temporal_alpha` | 180 | 1 | FMI_simulation_time | 0 | Dimensionless interpolation fraction between t0 and t1; it selects the requested time within the forecast bracket. |
| `profile_level_count` | 181 | 1 | scalar_local_atmosphere | 0 | Number of sparse vertical wind levels supplied, from 0 through 5; it selects sparse-level interpolation or the 10 m fallback profile. |
| `profile0_agl_m` | 182 | m | AGL_local_terrain | 10 | AGL height in metres of sparse wind-profile level 0; it defines the vertical coordinate of profile level 0. |
| `profile0_u_t0` | 183 | m/s | scalar_local_atmosphere | NaN | Horizontal u wind component at sparse profile level 0 and lower time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile0_v_t0` | 184 | m/s | scalar_local_atmosphere | NaN | Horizontal v wind component at sparse profile level 0 and lower time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile0_u_t1` | 185 | m/s | scalar_local_atmosphere | NaN | Horizontal u wind component at sparse profile level 0 and upper time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile0_v_t1` | 186 | m/s | scalar_local_atmosphere | NaN | Horizontal v wind component at sparse profile level 0 and upper time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile1_agl_m` | 187 | m | AGL_local_terrain | 80 | AGL height in metres of sparse wind-profile level 1; it defines the vertical coordinate of profile level 1. |
| `profile1_u_t0` | 188 | m/s | scalar_local_atmosphere | NaN | Horizontal u wind component at sparse profile level 1 and lower time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile1_v_t0` | 189 | m/s | scalar_local_atmosphere | NaN | Horizontal v wind component at sparse profile level 1 and lower time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile1_u_t1` | 190 | m/s | scalar_local_atmosphere | NaN | Horizontal u wind component at sparse profile level 1 and upper time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile1_v_t1` | 191 | m/s | scalar_local_atmosphere | NaN | Horizontal v wind component at sparse profile level 1 and upper time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile2_agl_m` | 192 | m | AGL_local_terrain | 150 | AGL height in metres of sparse wind-profile level 2; it defines the vertical coordinate of profile level 2. |
| `profile2_u_t0` | 193 | m/s | scalar_local_atmosphere | NaN | Horizontal u wind component at sparse profile level 2 and lower time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile2_v_t0` | 194 | m/s | scalar_local_atmosphere | NaN | Horizontal v wind component at sparse profile level 2 and lower time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile2_u_t1` | 195 | m/s | scalar_local_atmosphere | NaN | Horizontal u wind component at sparse profile level 2 and upper time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile2_v_t1` | 196 | m/s | scalar_local_atmosphere | NaN | Horizontal v wind component at sparse profile level 2 and upper time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile3_agl_m` | 197 | m | AGL_local_terrain | 220 | AGL height in metres of sparse wind-profile level 3; it defines the vertical coordinate of profile level 3. |
| `profile3_u_t0` | 198 | m/s | scalar_local_atmosphere | NaN | Horizontal u wind component at sparse profile level 3 and lower time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile3_v_t0` | 199 | m/s | scalar_local_atmosphere | NaN | Horizontal v wind component at sparse profile level 3 and lower time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile3_u_t1` | 200 | m/s | scalar_local_atmosphere | NaN | Horizontal u wind component at sparse profile level 3 and upper time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile3_v_t1` | 201 | m/s | scalar_local_atmosphere | NaN | Horizontal v wind component at sparse profile level 3 and upper time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile4_agl_m` | 202 | m | AGL_local_terrain | 290 | AGL height in metres of sparse wind-profile level 4; it defines the vertical coordinate of profile level 4. |
| `profile4_u_t0` | 203 | m/s | scalar_local_atmosphere | NaN | Horizontal u wind component at sparse profile level 4 and lower time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile4_v_t0` | 204 | m/s | scalar_local_atmosphere | NaN | Horizontal v wind component at sparse profile level 4 and lower time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile4_u_t1` | 205 | m/s | scalar_local_atmosphere | NaN | Horizontal u wind component at sparse profile level 4 and upper time snapshot; it supports vertical and temporal 3DW interpolation. |
| `profile4_v_t1` | 206 | m/s | scalar_local_atmosphere | NaN | Horizontal v wind component at sparse profile level 4 and upper time snapshot; it supports vertical and temporal 3DW interpolation. |
| `wind_profile_power` | 207 | 1 | scalar_local_atmosphere | 0.143 | Power-law exponent used when sparse wind levels are unavailable; it extrapolates 10 m wind to requested AGL. |

### 11.2 FMI outputs

| Name | VR | Unit | Frame | Source | Definition / use |
|---|---:|---|---|---|---|
| `barnes_weight` | 100 | 1 | scalar_local_atmosphere | MicroMetTwin_FMU | Effective Barnes spatial weight associated with the nearest/contributing analysis support; it diagnoses spatial interpolation strength. |
| `temperature_reference` | 101 | degC | scalar_local_atmosphere | MicroMetTwin_FMU | Temperature transferred to the common reference elevation before local target correction; it is an intermediate temperature field. |
| `temperature_local` | 102 | degC | scalar_local_atmosphere | MicroMetTwin_FMU | Operational local air temperature at the target elevation in °C; it is a primary Climate Twin state. |
| `saturation_vapor_pressure` | 103 | Pa | scalar_local_atmosphere | MicroMetTwin_FMU | Saturation vapour pressure used by the humidity/dew-point chain in pascals; it supports moisture-state conversion. |
| `actual_vapor_pressure` | 104 | Pa | scalar_local_atmosphere | MicroMetTwin_FMU | Actual vapour pressure used by the humidity/dew-point chain in pascals; it supports dew-point and RH calculations. |
| `dewpoint_local` | 105 | degC | scalar_local_atmosphere | MicroMetTwin_FMU | Local dew-point temperature at the target elevation in °C; it characterizes atmospheric moisture. |
| `dewpoint_lapse_rate` | 106 | degC/m | scalar_local_atmosphere | MicroMetTwin_FMU | Dew-point lapse rate in °C/m; it transfers dew point between vertical levels. |
| `relative_humidity_local` | 107 | % | scalar_local_atmosphere | MicroMetTwin_FMU | Operational local relative humidity in percent; it is a primary Climate Twin moisture state. |
| `wind_u` | 108 | m/s | local_ENU_east_north_up | MicroMetTwin_FMU | Background horizontal u/east-axis wind component before terrain correction in m/s; it represents the Barnes-analyzed wind field. |
| `wind_v` | 109 | m/s | local_ENU_east_north_up | MicroMetTwin_FMU | Background horizontal v/north-axis wind component before terrain correction in m/s; it represents the Barnes-analyzed wind field. |
| `wind_speed_background` | 110 | m/s | scalar_local_atmosphere | MicroMetTwin_FMU | Magnitude of the background horizontal wind before terrain correction in m/s; it is the base wind speed for topographic adjustment. |
| `wind_direction_background_rad` | 111 | rad | meteorological_angle_rad | MicroMetTwin_FMU | Background meteorological wind direction in radians; it is the base direction for terrain diversion. |
| `slope_rad` | 112 | rad | shared_terrain_local_xy | MicroMetTwin_FMU | Terrain slope angle actually used by the model in radians; it is a terrain diagnostic and wind-correction input state. |
| `aspect_rad` | 113 | rad | shared_terrain_local_xy | MicroMetTwin_FMU | Terrain aspect angle actually used by the model in radians; it is a terrain diagnostic and wind-correction input state. |
| `curvature_scaled` | 114 | 1 | shared_terrain_local_xy | MicroMetTwin_FMU | Dimensionless terrain curvature after scaling/clipping; it contributes to the MicroMet terrain wind weight. |
| `slope_in_wind_direction` | 115 | rad | meteorological_angle_rad | MicroMetTwin_FMU | Scaled slope component aligned with the background wind; it measures windward/leeward terrain exposure. |
| `wind_weight` | 116 | 1 | scalar_local_atmosphere | MicroMetTwin_FMU | Dimensionless multiplicative topographic wind-speed factor; it modifies background wind magnitude. |
| `wind_speed_terrain` | 117 | m/s | scalar_local_atmosphere | MicroMetTwin_FMU | Operational terrain-adjusted wind speed in m/s; it is a primary Climate Twin wind state. |
| `wind_direction_diversion` | 118 | rad | meteorological_angle_rad | MicroMetTwin_FMU | Terrain-induced wind-direction deflection in radians; it rotates the background wind direction. |
| `wind_direction_terrain_rad` | 119 | rad | meteorological_angle_rad | MicroMetTwin_FMU | Operational terrain-adjusted wind direction in radians; it is the angular counterpart of wind_speed_terrain. |
| `wind_u_terrain` | 120 | m/s | local_ENU_east_north_up | MicroMetTwin_FMU | Terrain-adjusted horizontal u/east-axis wind component in m/s; it supplies downstream horizontal wind coupling. |
| `wind_v_terrain` | 121 | m/s | local_ENU_east_north_up | MicroMetTwin_FMU | Terrain-adjusted horizontal v/north-axis wind component in m/s; it supplies downstream horizontal wind coupling. |
| `cloud_fraction` | 122 | 1 | scalar_local_atmosphere | MicroMetTwin_FMU | Estimated cloud-cover fraction from 0 to 1; it controls direct/diffuse radiation partitioning. |
| `solar_zenith` | 123 | rad | scalar_local_atmosphere | MicroMetTwin_FMU | Solar zenith angle in radians; it is used in shortwave-radiation geometry. |
| `solar_hour_angle` | 124 | rad | scalar_local_atmosphere | MicroMetTwin_FMU | Solar hour angle in radians; it locates the sun relative to local solar noon. |
| `solar_declination` | 125 | rad | scalar_local_atmosphere | MicroMetTwin_FMU | Solar declination angle in radians; it captures seasonal solar geometry. |
| `solar_incidence` | 126 | rad | scalar_local_atmosphere | MicroMetTwin_FMU | Solar incidence angle on the terrain surface in radians; it adjusts direct radiation for slope/aspect. |
| `solar_azimuth` | 127 | rad | scalar_local_atmosphere | MicroMetTwin_FMU | Solar azimuth angle in radians; it determines sun direction relative to terrain aspect. |
| `direct_transmissivity` | 128 | 1 | scalar_local_atmosphere | MicroMetTwin_FMU | Dimensionless effective atmospheric transmissivity for direct shortwave radiation; it scales the direct solar term. |
| `diffuse_transmissivity` | 129 | 1 | scalar_local_atmosphere | MicroMetTwin_FMU | Dimensionless effective atmospheric transmissivity for diffuse shortwave radiation; it scales the diffuse solar term. |
| `shortwave_radiation` | 130 | W/m2 | scalar_local_atmosphere | MicroMetTwin_FMU | Operational incoming shortwave radiation at the target in W/m²; it is a primary radiative Climate Twin state. |
| `atmospheric_emissivity` | 131 | 1 | scalar_local_atmosphere | MicroMetTwin_FMU | Dimensionless effective atmospheric emissivity; it drives incoming longwave-radiation calculation. |
| `longwave_radiation` | 132 | W/m2 | scalar_local_atmosphere | MicroMetTwin_FMU | Incoming atmospheric longwave radiation in W/m²; it is a primary Climate Twin radiative state. |
| `surface_pressure_pa` | 133 | Pa | scalar_local_atmosphere | MicroMetTwin_FMU | Operational local surface/air pressure at the target altitude in pascals; it is a primary thermodynamic state. |
| `precipitation_local` | 134 | mm/h | scalar_local_atmosphere | MicroMetTwin_FMU | Locally altitude-corrected precipitation rate/amount in mm/h for the dataset convention; it is the Climate Twin precipitation state. |
| `barnes_distance_m` | 135 | m | scalar_local_atmosphere | MicroMetTwin_FMU | Distance diagnostic in metres used by Barnes weighting; it indicates source support distance. |
| `saturation_vapor_pressure_source` | 136 | Pa | scalar_local_atmosphere | MicroMetTwin_FMU | Saturation vapour pressure at the source/background stage in pascals; it diagnoses moisture conversion before local adjustment. |
| `dewpoint_source` | 137 | degC | scalar_local_atmosphere | MicroMetTwin_FMU | Dew-point temperature at the source/background stage in °C; it diagnoses the initial moisture state. |
| `dewpoint_reference` | 138 | degC | scalar_local_atmosphere | MicroMetTwin_FMU | Dew-point temperature transferred to the common reference elevation in °C; it is an intermediate vertical-normalization value. |
| `saturation_vapor_pressure_local` | 139 | Pa | scalar_local_atmosphere | MicroMetTwin_FMU | Saturation vapour pressure at the local target temperature in pascals; it supports final relative-humidity calculation. |
| `actual_vapor_pressure_local` | 140 | Pa | scalar_local_atmosphere | MicroMetTwin_FMU | Actual local vapour pressure in pascals; it supports final relative-humidity calculation. |
| `curvature_raw` | 141 | 1 | shared_terrain_local_xy | MicroMetTwin_FMU | Unscaled terrain-curvature value before normalization; it diagnoses the terrain-curvature calculation. |
| `slope_in_wind_direction_raw` | 142 | rad | meteorological_angle_rad | MicroMetTwin_FMU | Unscaled/raw slope component in the wind direction; it diagnoses the terrain directional-slope term before scaling. |
| `rh700_used` | 143 | % | scalar_local_atmosphere | MicroMetTwin_FMU | Relative humidity at 700 hPa used by the cloud model in percent; it records supplied or internally derived RH700. |
| `coefficient_Xs` | 144 | 1 | scalar_local_atmosphere | MicroMetTwin_FMU | Altitude-dependent dimensionless longwave coefficient Xs; it is used in atmospheric-emissivity calculation. |
| `coefficient_Ys` | 145 | 1 | scalar_local_atmosphere | MicroMetTwin_FMU | Altitude-dependent longwave coefficient Ys; it is used in atmospheric-emissivity calculation. |
| `coefficient_Zs` | 146 | 1 | scalar_local_atmosphere | MicroMetTwin_FMU | Altitude-dependent dimensionless longwave coefficient Zs; it is used in cloud/emissivity adjustment. |
| `surface_pressure_forecast_pa` | 147 | Pa | scalar_local_atmosphere | MicroMetTwin_FMU | Barnes-interpolated forecast pressure reference in pascals before target-elevation adjustment; it anchors operational pressure. |
| `source_elevation_barnes` | 148 | m | MSL_vertical | MicroMetTwin_FMU | Barnes-weighted source elevation in metres MSL; it supplies the reference elevation for forecast-pressure transfer. |
| `precipitation_reference` | 149 | mm/h | scalar_local_atmosphere | MicroMetTwin_FMU | Barnes/interpolated precipitation before local elevation correction; it is the background precipitation field. |
| `enabled_source_count` | 150 | 1 | scalar_local_atmosphere | MicroMetTwin_FMU | Number of meteorological source points enabled in the current FMU call; it diagnoses forcing support. |
| `formula_valid` | 151 | 1 | scalar_local_atmosphere | MicroMetTwin_FMU | Validity flag equal to 1 when the principal MicroMet evaluation is finite/valid; it gates downstream use of outputs. |
| `formula_error_code` | 152 | 1 | scalar_local_atmosphere | MicroMetTwin_FMU | Numeric formula status code where 0 is OK, 1 means no enabled source, and 2 means a non-finite result; it supports machine-readable error handling. |
| `fmi_time_s` | 153 | s | FMI_simulation_time | MicroMetTwin_FMU | Current FMI communication time in seconds; it records the simulation communication clock. |
| `terrain_dzdx_used` | 154 | 1 | shared_terrain_local_xy | MicroMetTwin_FMU | Terrain dz/dx gradient actually used by the model; it records shared-terrain geometry consumed by the formalism. |
| `terrain_dzdy_used` | 155 | 1 | shared_terrain_local_xy | MicroMetTwin_FMU | Terrain dz/dy gradient actually used by the model; it records shared-terrain geometry consumed by the formalism. |
| `barnes_second_pass_applied` | 156 | 1 | scalar_local_atmosphere | MicroMetTwin_FMU | Flag equal to 1 when the Barnes residual-correction pass was applied; it reports which interpolation branch executed. |
| `raw_temperature_local` | 157 | degC | scalar_local_atmosphere | MicroMet_raw_formalism | Uncalibrated local MicroMet temperature after the physical equations; it preserves the raw model result before operational bias. |
| `raw_relative_humidity_local` | 158 | % | scalar_local_atmosphere | MicroMet_raw_formalism | Uncalibrated local relative humidity after the physical equations; it preserves the raw model result before operational bias. |
| `raw_wind_speed_terrain` | 159 | m/s | scalar_local_atmosphere | MicroMet_raw_formalism | Uncalibrated terrain-adjusted wind speed after the physical equations; it preserves the raw wind result before scaling. |
| `raw_wind_direction_terrain_rad` | 160 | rad | meteorological_angle_rad | MicroMet_raw_formalism | Uncalibrated terrain-adjusted wind direction in radians; it preserves the raw wind direction before circular bias. |
| `raw_shortwave_radiation` | 161 | W/m2 | scalar_local_atmosphere | MicroMet_raw_formalism | Uncalibrated shortwave radiation from the MicroMet equations; it preserves the physical result before scaling/blending. |
| `raw_surface_pressure_pa` | 162 | Pa | scalar_local_atmosphere | MicroMet_raw_formalism | Uncalibrated local pressure in pascals; it preserves the pressure result before optional additive bias. |
| `wind_u_3dw` | 220 | m/s | local_ENU_east_north_up | MicroMet-3DW_Extension | MicroMet-3DW u/east horizontal wind component in m/s; it is an uncertainty-aware 3DW Climate state when wind_3dw_valid is true. |
| `wind_v_3dw` | 221 | m/s | local_ENU_east_north_up | MicroMet-3DW_Extension | MicroMet-3DW v/north horizontal wind component in m/s; it is an uncertainty-aware 3DW Climate state when wind_3dw_valid is true. |
| `diagnostic_vertical_wind` | 222 | m/s | local_ENU_east_north_up | MicroMet-3DW_Extension | Continuity/DEM-derived vertical wind component in m/s; it is diagnostic and not a CFD/convection/turbulence solution. |
| `wind_speed_3d` | 223 | m/s | local_ENU_east_north_up | MicroMet-3DW_Extension | Magnitude of the 3D wind vector in m/s; it summarizes u, v, and diagnostic vertical wind. |
| `du_dx` | 224 | 1/s | local_ENU_east_north_up | MicroMet-3DW_Extension | Spatial derivative ∂u/∂x in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `du_dy` | 225 | 1/s | local_ENU_east_north_up | MicroMet-3DW_Extension | Spatial derivative ∂u/∂y in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `du_dz` | 226 | 1/s | local_ENU_east_north_up | MicroMet-3DW_Extension | Spatial derivative ∂u/∂z in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dv_dx` | 227 | 1/s | local_ENU_east_north_up | MicroMet-3DW_Extension | Spatial derivative ∂v/∂x in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dv_dy` | 228 | 1/s | local_ENU_east_north_up | MicroMet-3DW_Extension | Spatial derivative ∂v/∂y in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dv_dz` | 229 | 1/s | local_ENU_east_north_up | MicroMet-3DW_Extension | Spatial derivative ∂v/∂z in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dw_dx` | 230 | 1/s | local_ENU_east_north_up | MicroMet-3DW_Extension | Spatial derivative ∂w/∂x in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dw_dy` | 231 | 1/s | local_ENU_east_north_up | MicroMet-3DW_Extension | Spatial derivative ∂w/∂y in 1/s; it is an element of the 3D velocity-gradient tensor. |
| `dw_dz` | 232 | 1/s | local_ENU_east_north_up | MicroMet-3DW_Extension | Spatial derivative ∂w/∂z in 1/s; it closes the velocity-gradient tensor and continuity residual. |
| `du_dt` | 233 | m/s2 | local_ENU_east_north_up | MicroMet-3DW_Extension | Local temporal derivative ∂u/∂t in m/s²; it measures fixed-point change of the u wind component. |
| `dv_dt` | 234 | m/s2 | local_ENU_east_north_up | MicroMet-3DW_Extension | Local temporal derivative ∂v/∂t in m/s²; it measures fixed-point change of the v wind component. |
| `dw_dt` | 235 | m/s2 | local_ENU_east_north_up | MicroMet-3DW_Extension | Local temporal derivative ∂w/∂t in m/s²; it measures fixed-point change of the diagnostic vertical wind. |
| `Du_Dt` | 236 | m/s2 | local_ENU_east_north_up | MicroMet-3DW_Extension | Material derivative Du/Dt in m/s²; it gives the kinematic parcel acceleration associated with u. |
| `Dv_Dt` | 237 | m/s2 | local_ENU_east_north_up | MicroMet-3DW_Extension | Material derivative Dv/Dt in m/s²; it gives the kinematic parcel acceleration associated with v. |
| `Dw_Dt` | 238 | m/s2 | local_ENU_east_north_up | MicroMet-3DW_Extension | Material derivative Dw/Dt in m/s²; it gives the kinematic parcel acceleration associated with w. |
| `continuity_residual` | 239 | 1/s | local_ENU_east_north_up | MicroMet-3DW_Extension | Divergence residual ∂u/∂x+∂v/∂y+∂w/∂z in 1/s; it diagnoses mass-consistency of the 3DW field. |
| `vertical_interp_lower_level` | 240 | m | AGL_local_terrain | MicroMet-3DW_Extension | Lower AGL wind-profile level used for interpolation in metres; it records 3DW vertical interpolation provenance. |
| `vertical_interp_upper_level` | 241 | m | AGL_local_terrain | MicroMet-3DW_Extension | Upper AGL wind-profile level used for interpolation in metres; it records 3DW vertical interpolation provenance. |
| `temporal_interp_t0_s` | 242 | s | FMI_simulation_time | MicroMet-3DW_Extension | Relative lower forecast snapshot time in seconds; it records the 3DW temporal interpolation bracket. |
| `temporal_interp_t1_s` | 243 | s | FMI_simulation_time | MicroMet-3DW_Extension | Relative upper forecast snapshot time in seconds; it records the 3DW temporal interpolation bracket. |
| `wind_3dw_valid` | 244 | 1 | scalar_local_atmosphere | MicroMet-3DW_Extension | Flag equal to 1 when principal 3DW outputs are finite/usable; it gates 3DW uncertainty and coupling. |
| `wind_3dw_profile_mode` | 245 | 1 | scalar_local_atmosphere | MicroMet-3DW_Extension | Profile-mode flag where 1 means sparse-level interpolation and 0 means the documented 10 m fallback power law; it reports 3DW vertical methodology. |
| `air_density` | 246 | kg/m3 | scalar_local_atmosphere | MicroMetTwin_operational_extension | Moist-air density in kg/m³ derived from operational pressure, temperature, and relative humidity; it supplies aerodynamic density to coupled twins. |

### 11.3 Python convenience wind-direction outputs

| Name | Type / unit | Definition / use |
|---|---|---|
| `wind_direction_background_deg` | float deg | Background wind direction converted from the FMU radian output; it simplifies CSV/JSON consumption. |
| `wind_direction_terrain_deg` | float deg | Terrain-adjusted wind direction converted from the FMU radian output; it is also part of the TDDT state/uncertainty order. |

---

## 12. Semantic output record

With `estimate_climate.py --with-metadata`, each FMU output is wrapped as:

```json
{
  "value": 0.969,
  "unit": "kg/m3",
  "frame": "scalar_local_atmosphere",
  "timestamp": "2026-08-21T17:00:00",
  "source": "MicroMetTwin_operational_extension",
  "quality": "derived_thermodynamic",
  "uncertainty": null,
  "validity": true
}
```

| Field | Type | Definition / use |
|---|---|---|
| `value` | number | Numeric output value. |
| `unit` | string | FMI/semantic physical unit. |
| `frame` | string | Reference frame or semantic coordinate convention. |
| `timestamp` | ISO-8601 string | Evaluation time associated with the value. |
| `source` | string | Model/formalism component that produced the value. |
| `quality` | string | Semantic quality class such as model_derived, diagnostic_model_derived, or derived_thermodynamic. |
| `uncertainty` | number/object/null | Per-value semantic uncertainty if explicitly quantified here; null means not supplied in this semantic wrapper, not zero. |
| `validity` | boolean | Evaluated semantic validity using formula/3DW-specific rules. |

---

## 13. TDDT Layer-2 packet

Enable with `--tddt-layer2` or call `ClimateDomainTwin.packet_from_estimate(...)`.

| Section | Type | Definition / use |
|---|---|---|
| `twin_id` | string | Identifies the packet as MicroMetTwin. |
| `layer` | integer | Declares Layer 2. |
| `state` | object | Current Climate state values including horizontal/3DW wind and air density. |
| `state_semantics` | object | Unit/frame/source/timestamp/quality/validity rule for each state. |
| `uncertainty` | object | TEP std/variance/full covariance, availability gates, novelty distance, and unquantified outputs. |
| `quality` | object | Q score, flag, prior, and reason. |
| `validity` | object | V score, prior, and reason. |
| `reliability` | object | Simulation prior, optional field posterior, and evidence counts. |
| `context` | object | context_id, stage_id, operation_code, tep_cell_id, novelty, data age, and freshness factor. |
| `timestamp` | ISO-8601 string | Packet evaluation time. |
| `provenance` | object | FMU/formalism/TEP/terrain/source lineage and Layer-2 architectural boundary. |

The current uncertainty covariance order is exactly:

```text
temperature_local, relative_humidity_local, wind_speed_terrain, wind_direction_terrain_deg, surface_pressure_pa, shortwave_radiation, wind_u_3dw, wind_v_3dw, diagnostic_vertical_wind, wind_speed_3d, air_density
```

3DW uncertainty is available for coupling only when `wind_3dw_valid==1`; air-density uncertainty is available only when `formula_valid==1 && air_density>0`; missing evidence remains unquantified rather than zero.

---

## 14. Error and validation conventions

`estimate_climate.py` returns machine-readable errors rather than raw tracebacks for expected request-domain failures.

| Error / condition | Meaning | Required action |
|---|---|---|
| `FORECAST_TIME_OUT_OF_RANGE` | Requested `--time` lies outside the offline forecast interval. | Choose a time inside the CSV range or download a new forecast. |
| `shared_terrain_not_found` | `require-dem` could not resolve `terrain_obstacles.tif`. | Supply `--dem` or `--dem-dir`. |
| `terrain_point_outside_coverage` | Requested coordinate is outside the common terrain raster. | Use a point inside the shared terrain extent; the software does not silently clamp coordinates. |
| `ALTITUDE_BELOW_GROUND` | Requested MSL altitude is below local terrain. | Use AGL or a higher MSL altitude. |
| `formula_valid==0` | Principal FMU evaluation failed finite/formalism validity. | Treat the state as invalid and inspect `formula_error_code`. |
| `wind_3dw_valid==0` | Principal 3DW diagnostic outputs are not valid. | Do not use 3DW uncertainty/coupling for that state. |

---

## 15. Scientific/architectural usage limits

- MicroMet core is a terrain-aware downscaler, not an independent full NWP forecast model.
- `diagnostic_vertical_wind` is continuity/terrain-derived and does not represent full convection, gusts, rotor/wake flow, turbulence, or CFD.
- TEP uncertainty/reliability in the packaged TEP is a simulation prior unless a validated field-backed posterior is explicitly created.
- Layer 2 does not compute STD, topology, coupling, network weights, Center of Consistency, or control decisions; those are downstream Layer-3 responsibilities.
- `uncertainty=null` or membership in `unquantified_outputs` means uncertainty is not yet quantified and must never be interpreted as zero.
- The shared terrain truth should be the same `terrain_obstacles.tif` used by all coupled TDDT twins.

---

## 16. Quick copy-ready command index

```bash
# Install
python3 -m pip install -r requirements.txt

# Rebuild FMU
bash scripts/build_fmu.sh

# Download forcing
python3 scripts/download_openmeteo.py --region region/region_v1.geojson --output climate_dataset/openmeteo_24h.csv --hours 24

# Single estimate
python3 python/estimate_climate.py --input climate_dataset/openmeteo_24h.csv --time "2026-08-21T17:00:00" --latitude 40.0175 --longitude -105.29 --elevation-ground-level 100 --dem-dir /path/to/region_v1_map

# Single estimate + semantic metadata + TDDT Layer 2
python3 python/estimate_climate.py --input climate_dataset/openmeteo_24h.csv --time "2026-08-21T17:00:00" --latitude 40.0175 --longitude -105.29 --elevation-ground-level 100 --dem-dir /path/to/region_v1_map --with-metadata --tddt-layer2

# Dataset
python3 python/run_fmu_dataset.py --input climate_dataset/openmeteo_24h.csv --resolution-m 1000 --elevation-ground-level-levels 100,200,300 --dem-dir /path/to/region_v1_map --output climate_dataset/micromet_grid_24h.csv --grid-output climate_dataset/grid_cells.csv

# Evaluation
python3 scripts/evaluate_micromet.py --input climate_dataset/openmeteo_24h.csv --region region/region_v1.geojson --fmu fmu/MicroMetTwin.fmu --elevation-ground-level 10 --points 9 --time-step 1 --dem-dir /path/to/region_v1_map --output-dir reports/evaluation

# 2D report
python3 scripts/generate_plotly_2d_report.py --input climate_dataset/micromet_grid_24h.csv --forecast-input climate_dataset/openmeteo_24h.csv --fmu fmu/MicroMetTwin.fmu --dem-dir /path/to/region_v1_map --elevation-ground-level 100

# 3D report
python3 scripts/generate_plotly_3d_report.py --input climate_dataset/micromet_grid_24h.csv --forecast-input climate_dataset/openmeteo_24h.csv --fmu fmu/MicroMetTwin.fmu --dem-dir /path/to/region_v1_map --elevation-ground-level 100

# 3DW report
python3 scripts/generate_plotly_3dw_report.py --input climate_dataset/openmeteo_24h.csv --region region/region_v1.geojson --fmu fmu/MicroMetTwin.fmu --time "2026-08-21T12:30:00" --levels-agl 10,80,180 --grid-n 5 --dem-dir /path/to/region_v1_map --output reports/parameters_3d/micromet_3dw_wind_report.html

# Current TEP rebuild
python3 python/build_tddt_layer2_tep_v3.py

# All-formulas scenario
python3 test-senarios/micromet_all_formulas_scenario.py > test-senario.json
```

---

## 17. Notes specific to the inspected 1031 package

1. The current packaged forecast is `climate_dataset/openmeteo_24h.csv`; both `estimate_climate.py` and `run_fmu_dataset.py` still declare a legacy default `climate_dataset/example_offline_input_spatial.csv`, which is **not present** in this archive, so pass `--input climate_dataset/openmeteo_24h.csv` explicitly.
2. The current TEP covariance contains 11 quantified outputs, including 3DW wind states and `air_density`; longwave radiation, precipitation, aggregate velocity-gradient uncertainty, and aggregate material-derivative uncertainty remain explicitly unquantified.
3. `build_tddt_layer2_tep.py` is a compatibility wrapper to v2; use `build_tddt_layer2_tep_v3.py` to preserve the current uncertainty model.
4. Report elevation options in the 2D/3D report scripts accept `100`, `100m`, `100 m`, or `0.1km`; the estimate/dataset CLIs expect numeric metre values without unit suffixes.

