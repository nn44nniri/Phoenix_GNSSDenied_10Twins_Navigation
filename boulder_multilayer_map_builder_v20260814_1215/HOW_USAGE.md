# HOW_USAGE.md

## Complete Usage Guide for `boulder_multilayer_map_builder_v20260814_1214`

This document describes how to call and use every user-facing script and reusable module in the package, including every command-line switch, accepted input format, units, defaults, generated outputs, raster band schema, CRP runtime statistics, GeoJSON conventions, offline-source controls, and practical Python usage.

---

## 1. Package purpose

The package builds a georeferenced multilayer regional dataset from a WGS 84 GeoJSON region, queries or reuses terrain/OSM/climate/magnetic sources, creates aligned GeoTIFF and vector products, generates 2.5D/3D Plotly reports, and derives a canonical CRP dataset whose runtime cluster representation is `C_k=(mu_k,Sigma_k,n_k,q_k)`.

The principal executable scripts are:

- `build_regional_map.py` — builds the regional terrain, obstacle, climate, magnetic, vector, cache, and metadata products.
- `map_mosaic_query.py` — inspects rasters, samples points, mosaics rasters, extracts tiles, and produces regional or route-based 3D reports.
- `build_crp_dataset.py` — builds the classified CRP dataset and canonical runtime statistics from the aligned regional rasters.
- `region_geojson.py` — shared Python module that validates and exposes the authoritative WGS 84 region, boundary, origin, and destination.

The default authoritative region file is:

```text
region/region_v1.geojson
```

The default output directory derived from that file is:

```text
outputs/region_v1_map/
```

---

## 2. Installation

Recommended Python version:

```text
Python 3.11 or 3.12
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
pip install -r requirements.txt
```

The package declares these Python dependencies:

| Package | Purpose |
|---|---|
| `numpy>=1.26` | Numerical arrays, gradients, vector calculations, and covariance operations. |
| `pandas>=2.2` | Tabular climate and CRP processing plus CSV input/output. |
| `requests>=2.31` | HTTP downloads for public remote datasets. |
| `rasterio>=1.3.10` | GeoTIFF I/O, mosaics, reprojection, masking, tiling, and raster sampling. |
| `geopandas>=0.14` | OpenStreetMap vector handling and GeoPackage output. |
| `shapely>=2.0` | Geometry operations and spatial clipping. |
| `pyproj>=3.6` | CRS transformations and WGS 84 geodesic calculations. |
| `scipy>=1.12` | Scientific numerical support used by the processing stack. |
| `scikit-learn>=1.4` | Standardization, one-hot encoding, and MiniBatchKMeans clustering. |
| `rich>=13.7` | Terminal tables, progress indicators, and formatted diagnostics. |
| `osmnx>=2.0` | OpenStreetMap/Overpass feature acquisition. |
| `pystac-client>=0.8` | STAC search for Copernicus DEM source tiles. |
| `planetary-computer>=1.0` | Microsoft Planetary Computer access/signing for DEM assets. |
| `plotly>=5.24` | Interactive HTML 3D terrain, climate, magnetic, route, and CRP reports. |

Optional Debian/Ubuntu system packages when binary wheels are unavailable:

```bash
sudo apt-get install -y gdal-bin libgdal-dev libgeos-dev proj-bin
```

---

# Part I — Authoritative region input

## 3. `region/region_v1.geojson`

### 3.1 Required format

The region file must be an RFC 7946-style GeoJSON `FeatureCollection` interpreted as WGS 84 longitude/latitude (`OGC:CRS84`, equivalent coordinate values to EPSG:4326 with longitude first).

Accepted boundary geometry types are:

```text
Polygon
MultiPolygon
```

Point coordinates must be supplied in this order:

```text
[longitude, latitude]
```

Longitude unit is decimal degrees in the range `[-180, 180]`, and latitude unit is decimal degrees in the range `[-90, 90]`.

### 3.2 Minimal usable example

```json
{
  "type": "FeatureCollection",
  "name": "Example region",
  "features": [
    {
      "type": "Feature",
      "properties": {"name": "Region boundary"},
      "geometry": {
        "type": "Polygon",
        "coordinates": [[
          [-105.31, 40.00],
          [-105.27, 40.00],
          [-105.27, 40.03],
          [-105.31, 40.03],
          [-105.31, 40.00]
        ]]
      }
    },
    {
      "type": "Feature",
      "properties": {"name": "Start"},
      "geometry": {"type": "Point", "coordinates": [-105.30, 40.01]}
    },
    {
      "type": "Feature",
      "properties": {"name": "Destination"},
      "geometry": {"type": "Point", "coordinates": [-105.28, 40.025]}
    }
  ]
}
```

### 3.3 Region-file variables

| Variable | Format / unit | Definition and use |
|---|---|---|
| `type` | string | The root value must be `FeatureCollection` so the shared region loader accepts the file. |
| `name` | string | Human-readable region name used as provenance metadata when present. |
| `features` | array | Contains the boundary and optional point features used by all spatial workflows. |
| `geometry.type` | string | Defines each geometry as `Polygon`, `MultiPolygon`, or `Point`. |
| `geometry.coordinates` | GeoJSON coordinate arrays | Stores WGS 84 longitude/latitude coordinates with longitude first. |
| `properties.name` | string | Can identify a point as Start/Origin or Destination/Goal and can label the boundary. |
| `properties.role` | string | Optional role field recognized for `origin`, `destination`, or `boundary` semantics. |
| `properties.type` | string | Optional alternate role-bearing field inspected by the loader. |
| `properties.point_role` | string | Optional point-role field inspected when identifying origin and destination. |
| `properties.marker_role` | string | Optional marker-role field inspected when identifying origin and destination. |
| `properties.id` | string | Optional property-level identifier that may participate in role detection. |
| `bbox` | `[west,south,east,north]` | Optional descriptive bounding box; processing bounds are recalculated from the boundary geometry. |

Recognized origin-like labels include `origin`, `start`, `source`, and `departure`; recognized destination-like labels include `destination`, `goal`, `target`, `finish`, and `end`.

If explicit roles are absent, the loader conservatively treats the first unlabeled point as the origin and the second unlabeled point as the destination.

### 3.4 Spatial authority rule

When `--region-file` is supplied or its default is used, the exact GeoJSON Polygon/MultiPolygon is the spatial authority for downloaded coverage, raster masking, report boundaries, route endpoints, and CRP cell inclusion.

---

# Part II — Building the complete regional dataset

## 4. `build_regional_map.py`

### 4.1 Standard invocation using the GeoJSON region

```bash
python3 build_regional_map.py \
  --region-file region/region_v1.geojson \
  --start-date 2010-05-20 \
  --end-date 2025-05-20
```

With the default region file and no explicit output path, products are written under:

```text
outputs/region_v1_map/
```

### 4.2 Legacy square-region invocation

```bash
python3 build_regional_map.py \
  --output outputs/boulder_9km2 \
  --center-lat 40.015 \
  --center-lon -105.292 \
  --size-m 3000 \
  --resolution-m 10 \
  --start-date 2010-05-20 \
  --end-date 2025-05-20
```

The legacy `--center-lat`, `--center-lon`, and `--size-m` values must be supplied together when overriding the GeoJSON geometry with an explicit square.

## 5. Complete `build_regional_map.py` switch reference

| Switch | Value format | Unit | Default | Definition and use |
|---|---|---:|---|---|
| `--region-file` | file path | — | `region/region_v1.geojson` | Selects the WGS 84 GeoJSON FeatureCollection containing the authoritative boundary and route endpoints. |
| `--output` | directory path | — | `outputs/<region_stem>_map` | Selects the destination directory for generated regional products and persistent source caches. |
| `--center-lat` | floating-point number | degrees | unset | Legacy latitude of the square-region center used only with `--center-lon` and `--size-m`. |
| `--center-lon` | floating-point number | degrees | unset | Legacy longitude of the square-region center used only with `--center-lat` and `--size-m`. |
| `--size-m` | positive floating-point number | m | unset | Legacy square edge length that overrides the GeoJSON boundary when the complete legacy center triplet is supplied. |
| `--epsg` | integer EPSG code | — | `32613` | Defines the projected processing CRS used for the output grid and distance-based operations. |
| `--resolution-m` | positive floating-point number | m/pixel | `10.0` | Defines nominal output raster cell spacing without increasing the native information content of coarser sources. |
| `--start-date` | `YYYY-MM-DD` | UTC date | `2020-05-20` | Defines the inclusive beginning of the historical climate interval. |
| `--end-date` | `YYYY-MM-DD` | UTC date | `2020-05-20` | Defines the inclusive end of the historical climate interval. |
| `--climate-grid` | positive integer | samples/axis | `3` | Defines the regular latitude/longitude sampling grid dimension used to query historical climate context across the region. |
| `--clusters` | positive integer | clusters | `12` | Defines the number of climate-context clusters stored in `climate_contexts.tif` and the climate centroid table. |
| `--offline` | flag | — | false | Forbids network access for OSM, DEM, climate, and magnetic sources and requires compatible persisted source data. |
| `--source-dir` | directory path | — | `<output>/offline_sources` | Selects the root directory for persistent OSM, DEM, and climate source data. |
| `--osm-offline` | flag | — | false | Forces OSM acquisition to use only persisted OSM source layers. |
| `--overpass-config` | JSON file path | — | `config/overpass_endpoints.json` | Selects the ordered Overpass API failover pool configuration. |
| `--overpass-endpoints` | comma-separated URLs | — | unset | Overrides the JSON endpoint pool with an explicit ordered list of Overpass base or interpreter URLs. |
| `--osm-retries-per-endpoint` | integer `>=1` | attempts | `2` | Defines how many round-robin attempts are allowed per configured Overpass endpoint. |
| `--osm-timeout` | integer `>=1` | s | `180` | Defines the request timeout passed to the OSM/Overpass acquisition layer. |
| `--osm-endpoint-cooldown` | float `>=0` | s | `1.0` | Defines the wait after an endpoint failure before failover continues. |
| `--dem-offline` | flag | — | false | Forces DEM processing to use only persisted complete Copernicus source tiles. |
| `--climate-offline` | flag | — | false | Forces climate processing to use only persisted validated historical chunks. |
| `--refresh-osm` | flag | — | false | Redownloads and replaces persistent OSM layer sources for the requested region. |
| `--refresh-dem` | flag | — | false | Redownloads complete Copernicus DEM tiles intersecting the requested region. |
| `--refresh-climate` | flag | — | false | Redownloads all climate chunks instead of reusing compatible cached chunks. |
| `--climate-retries` | positive integer | attempts | `5` | Defines retry count for each annual Open-Meteo climate chunk. |
| `--climate-timeout` | positive integer | s | `180` | Defines the HTTP timeout for each historical climate request. |
| `--climate-model` | Open-Meteo model string | — | `era5` | Selects the requested historical reanalysis model used for climate variables. |
| `--climate-fallback-model` | Open-Meteo model string | — | `era5` | Selects the fallback model tried when required fields from the requested model contain null values. |
| `--skip-magnetic` | flag | — | false | Disables all EMAG2 magnetic acquisition and omits `magnetic_anomaly.tif`. |
| `--magnetic-anomaly-url` | URL or local TIFF path | — | EMAG2 v3 UpCont URL | Selects the complete magnetic anomaly source grid. |
| `--magnetic-error-url` | URL or local TIFF path | — | EMAG2 v3 Error URL | Selects the optional EMAG2 estimated-error grid. |
| `--magnetic-code-url` | URL or local TIFF path | — | EMAG2 v3 Code URL | Selects the optional EMAG2 source-code grid. |
| `--magnetic-dir` | directory path | — | `<output>/magnetic` | Selects where complete persistent EMAG2 source files and their manifest are stored. |
| `--magnetic-cache-dir` | directory path | — | unset | Deprecated compatibility alias for `--magnetic-dir`. |
| `--magnetic-offline` | flag | — | false | Forbids magnetic network access and requires complete local EMAG2 source files. |
| `--refresh-magnetic` | flag | — | false | Redownloads or recopies complete EMAG2 source files before regional processing. |
| `--magnetic-source-crs` | CRS string | — | `EPSG:4326` | Supplies a fallback source CRS when an EMAG2 TIFF does not embed CRS metadata. |

### 5.1 Invalid switch combinations

`--offline` must not be combined with any `--refresh-*` switch.

`--osm-offline` must not be combined with `--refresh-osm`.

`--dem-offline` must not be combined with `--refresh-dem`.

`--climate-offline` must not be combined with `--refresh-climate`.

`--magnetic-offline` must not be combined with `--refresh-magnetic`.

## 6. Overpass failover configuration

The default endpoint configuration is read from:

```text
config/overpass_endpoints.json
```

Accepted conceptual structure:

```json
{
  "description": "Ordered Overpass API failover pool",
  "endpoints": [
    {"name": "Server A", "url": "https://example.org/api", "enabled": true},
    {"name": "Server B", "url": "https://example.net/api", "enabled": true}
  ]
}
```

| Variable | Format | Definition and use |
|---|---|---|
| `description` | string | Human-readable description of the endpoint pool. |
| `endpoints` | array | Ordered list of Overpass endpoints considered by failover logic. |
| `name` | string | Human-readable endpoint name used for configuration clarity. |
| `url` | HTTP/HTTPS URL | Overpass base API URL or full interpreter URL normalized by the script before use. |
| `enabled` | boolean | Enables or suppresses a configured endpoint without deleting it. |

Explicit command-line override example:

```bash
python3 build_regional_map.py \
  --region-file region/region_v1.geojson \
  --overpass-endpoints "https://server-a.example/api,https://server-b.example/api" \
  --osm-retries-per-endpoint 2 \
  --osm-timeout 180 \
  --osm-endpoint-cooldown 1
```

## 7. Complete online then offline workflow

First build with network access:

```bash
python3 build_regional_map.py \
  --region-file region/region_v1.geojson \
  --start-date 2010-05-20 \
  --end-date 2025-05-20
```

Rebuild from the same persisted sources without network access:

```bash
python3 build_regional_map.py \
  --region-file region/region_v1.geojson \
  --start-date 2010-05-20 \
  --end-date 2025-05-20 \
  --offline
```

Refresh only climate data:

```bash
python3 build_regional_map.py \
  --region-file region/region_v1.geojson \
  --start-date 2010-05-20 \
  --end-date 2025-05-20 \
  --refresh-climate
```

---

# Part III — Regional build output formats

## 8. Main generated files

The normal regional build can create:

```text
outputs/<region_stem>_map/
├── terrain_obstacles.tif
├── climate_contexts.tif
├── magnetic_anomaly.tif
├── vectors.gpkg
├── climate_samples.csv.gz
├── climate_assignments.csv
├── climate_centroids.csv
├── metadata.json
├── README.md
├── offline_sources/
│   ├── osm/
│   ├── dem/
│   └── climate/
└── magnetic/
```

## 9. `terrain_obstacles.tif`

The terrain GeoTIFF is a `float32`, DEFLATE-compressed, tiled raster in the selected projected CRS with `-9999.0` nodata and tile block dimensions constrained to multiples of 16.

| Band | Semantic name | Unit / encoding | Definition and use |
|---:|---|---|---|
| 1 | `terrain_elevation_m` | m | Terrain elevation sampled from Copernicus DEM and aligned to the regional grid. |
| 2 | `terrain_slope_deg` | degrees | Local terrain slope derived from the elevation raster. |
| 3 | `terrain_aspect_deg` | degrees clockwise from north | Downslope terrain orientation derived from elevation. |
| 4 | `road_class` | categorical numeric code | Rasterized OpenStreetMap road class used by map reports and CRP classification. |
| 5 | `building_mask` | `0/1` | Indicates whether the cell intersects a mapped building. |
| 6 | `building_height_m` | m | Stores mapped, inferred, or default building height for building cells. |
| 7 | `natural_obstacle_class` | categorical numeric code | Encodes water and natural terrain/vegetation obstacle classes. |
| 8 | `artificial_obstacle_class` | categorical numeric code | Encodes towers, masts, chimneys, tanks, and power infrastructure. |

### 9.1 Road raw codes

| Code | CRP interpretation | Definition and use |
|---:|---|---|
| `0` | `ROAD0_NONE` | No rasterized road feature occupies the cell. |
| `1` | `ROAD1_LIGHT_PATH` | Light path-type road feature used as the lowest nonzero road category. |
| `2` | `ROAD2_SERVICE` | Service-road category. |
| `3` | `ROAD3_LOCAL` | Local-road category. |
| `4` | `ROAD4_COLLECTOR` | Collector-road category. |
| `5,6` | `ROAD5_MAIN` | Main-road grouped category. |
| `7,8` | `ROAD6_HIGHWAY` | Highway grouped category. |

### 9.2 Natural obstacle raw codes

| Code | Meaning | Definition and use |
|---:|---|---|
| `0` | none | No natural obstacle class is present. |
| `1` | water | Water feature used by CRP as `O1_WATER_WETLAND`. |
| `2` | wetland | Wetland feature used by CRP as `O1_WATER_WETLAND`. |
| `3` | woodland | Woodland/forest feature used by CRP as `O2_WOOD_FOREST`. |
| `4` | scrub | Scrub feature used by CRP as `O3_SCRUB`. |
| `5` | cliff | Cliff feature used by CRP as `O5_CLIFF`. |
| `6` | scree | Scree feature grouped into `O4_ROCK_SCREE`. |
| `7` | bare rock | Bare-rock feature grouped into `O4_ROCK_SCREE`. |

### 9.3 Artificial obstacle raw codes

| Code | Meaning | Definition and use |
|---:|---|---|
| `0` | none | No artificial obstacle is present. |
| `1` | tower | Tower-class obstacle used in the artificial obstacle layer. |
| `2` | mast | Mast-class obstacle used in the artificial obstacle layer. |
| `3` | chimney | Chimney-class obstacle used in the artificial obstacle layer. |
| `4` | water tower | Water-tower obstacle used in the artificial obstacle layer. |
| `5` | tank | Tank obstacle used in the artificial obstacle layer. |
| `6` | power tower | Power-tower obstacle grouped as power infrastructure by CRP. |
| `7` | power pole | Power-pole obstacle grouped as power infrastructure by CRP. |
| `8` | power line | Buffered power-line obstacle grouped as power infrastructure by CRP. |

## 10. `climate_contexts.tif`

The climate GeoTIFF contains eight bands for each of four UTC time bins, for a total of 32 bands.

Time bins are:

```text
00_06
06_12
12_18
18_24
```

For each time bin `<TB>`, the bands are:

| Semantic name | Unit / encoding | Definition and use |
|---|---|---|
| `temperature_c_<TB>` | °C | Mean historical air temperature context interpolated across the regional grid. |
| `relative_humidity_percent_<TB>` | % | Mean historical relative humidity context on a `0–100` percentage scale. |
| `wind_u_east_ms_<TB>` | m/s | East-positive horizontal wind component derived from meteorological wind direction and speed. |
| `wind_v_north_ms_<TB>` | m/s | North-positive horizontal wind component derived from meteorological wind direction and speed. |
| `wind_vector_speed_ms_<TB>` | m/s | Horizontal wind-vector magnitude computed as `sqrt(u^2+v^2)`. |
| `wind_direction_from_deg_<TB>` | degrees | Meteorological direction FROM which the wind arrives, wrapped to `[0,360)`. |
| `climate_cluster_id_<TB>` | 0-based integer stored as float32 | ID of the nearest climate-context cluster for that grid cell and UTC bin. |
| `cluster_confidence_<TB>` | dimensionless | Exponential distance-derived confidence associated with the climate cluster assignment. |

The UTC-hour selector used by query/report tools maps hours to bins as follows:

```text
00–05 -> 00_06
06–11 -> 06_12
12–17 -> 12_18
18–23 -> 18_24
```

## 11. Historical climate source variables

The required Open-Meteo historical variables are:

| Variable | Unit | Definition and use |
|---|---|---|
| `temperature_2m` | °C | Two-metre air temperature used to create the temperature context. |
| `relative_humidity_2m` | % | Two-metre relative humidity used to create the humidity context. |
| `wind_speed_10m` | m/s after package processing | Ten-metre wind speed used with direction to derive horizontal wind components. |
| `wind_direction_10m` | degrees FROM | Ten-metre meteorological wind direction used to derive east/north wind components. |

Historical requests are split into calendar-year chunks, validated for every expected UTC hour and required variable, and cached as compressed CSV files.

## 12. `magnetic_anomaly.tif`

The magnetic GeoTIFF is aligned to the regional raster grid and is derived from NOAA/NCEI EMAG2 v3 source grids.

| Band | Semantic name | Unit / encoding | Definition and use |
|---:|---|---|---|
| 1 | `magnetic_anomaly_nt` | nT | EMAG2 magnetic anomaly resampled to the regional grid. |
| 2 | `magnetic_anomaly_error_nt` | nT | EMAG2 estimated anomaly error where the optional source is available. |
| 3 | `magnetic_source_code` | source code | EMAG2 source-category code resampled with nearest-neighbour semantics. |
| 4 | `magnetic_anomaly_gradient_nt_per_m` | nT/m | Horizontal magnitude of the anomaly gradient computed on the projected regional grid. |

The configured anomaly source is the EMAG2 v3 upward-continued grid referenced at 4 km above the WGS 84 ellipsoid, so it is a coarse regional magnetic prior rather than a local low-altitude magnetometer survey.

## 13. `vectors.gpkg`

`vectors.gpkg` is an OGC GeoPackage containing non-empty vector layers acquired from OpenStreetMap.

Expected logical layers are:

```text
roads
buildings
water
natural
artificial
```

Each layer retains geometry plus safe scalar/string attributes from the corresponding OpenStreetMap feature records.

## 14. Climate tabular outputs

### `climate_samples.csv.gz`

This compressed CSV stores validated raw/processed historical samples for all requested climate sample points and timestamps.

### `climate_assignments.csv`

This CSV stores aggregated climate sample records plus spatial coordinates and their climate cluster assignment/confidence.

### `climate_centroids.csv`

Expected columns are:

| Variable | Unit | Definition and use |
|---|---|---|
| `cluster_id` | 0-based integer | Identifies the climate cluster. |
| `temperature_c` | °C | Cluster centroid temperature. |
| `relative_humidity_percent` | % | Cluster centroid relative humidity. |
| `wind_u_east_ms` | m/s | Cluster centroid eastward wind component. |
| `wind_v_north_ms` | m/s | Cluster centroid northward wind component. |
| `wind_vector_speed_ms` | m/s | Derived cluster centroid wind speed. |
| `wind_direction_from_deg` | degrees | Derived meteorological FROM direction of the centroid wind vector. |

## 15. `metadata.json`

| Variable | Format / unit | Definition and use |
|---|---|---|
| `title` | string | Human-readable dataset title. |
| `center_wgs84` | `[lon,lat]` degrees | Stores the WGS 84 center of the processed region. |
| `bounds_wgs84` | `[west,south,east,north]` degrees | Stores the WGS 84 envelope of the processed region. |
| `bounds_projected` | `[minx,miny,maxx,maxy]` projected units | Stores the region envelope in the selected projected CRS. |
| `crs` | CRS string | Identifies the projected CRS of generated raster products. |
| `size_m` | m | Reports nominal region size used by the builder. |
| `area_km2` | km² | Reports nominal projected region area. |
| `resolution_m` | m/pixel | Reports requested output-grid spacing. |
| `width` | pixels | Reports raster column count. |
| `height` | pixels | Reports raster row count. |
| `historical_period_utc` | `[start,end]` dates | Records the requested historical climate interval. |
| `sources` | JSON object | Identifies the public source families used for OSM, DEM, climate, and magnetic data. |
| `terrain_bands` | string array | Records the terrain GeoTIFF semantic band order. |
| `climate_bands` | string array | Records the climate GeoTIFF semantic band order. |
| `magnetic_bands` | string array | Records the magnetic GeoTIFF semantic band order. |
| `magnetic_offline_sources` | JSON object | Records persistent magnetic source paths and manifest information. |
| `osm_offline_sources` | JSON object | Records OSM source-cache and Overpass acquisition provenance. |
| `dem_offline_sources` | JSON object | Records complete Copernicus DEM source-tile provenance. |
| `climate_offline_sources` | JSON object | Records validated historical climate cache provenance. |
| `offline_source_root` | path string | Identifies the persistent OSM/DEM/climate source root. |
| `limitations` | string array | Records known source-resolution and operational-use limitations. |

## 16. Persistent source layout

```text
<output>/offline_sources/
├── osm/
│   ├── roads.gpkg
│   ├── buildings.gpkg
│   ├── water.gpkg
│   ├── natural.gpkg
│   ├── artificial.gpkg
│   └── osm_sources_manifest.json
├── dem/
│   ├── <complete_Copernicus_tile>.tif
│   └── dem_sources_manifest.json
└── climate/
    ├── point_..._<date-range>_<model>.csv.gz
    └── climate_sources_manifest.json

<output>/magnetic/
├── <complete_EMAG2_source_files>
└── magnetic_sources_manifest.json
```

---

# Part IV — Raster inspection, point query, mosaic, tile, and 3D reports

## 17. `map_mosaic_query.py` command overview

Syntax:

```bash
python3 map_mosaic_query.py <command> [options]
```

Supported commands:

```text
info
point
mosaic3d
route3d
mosaic
tile
```

---

## 18. `info` command

### Invocation

```bash
python3 map_mosaic_query.py info \
  --input outputs/region_v1_map/terrain_obstacles.tif \
          outputs/region_v1_map/climate_contexts.tif
```

### Switches

| Switch | Value format | Definition and use |
|---|---|---|
| `--input` | one or more file paths or glob patterns | Required raster list inspected for CRS, bounds, dimensions, resolution, and band metadata. |

---

## 19. `point` command

### Default GeoJSON-based invocation

```bash
python3 map_mosaic_query.py point \
  --region-file region/region_v1.geojson \
  --hour 14
```

When `--lon` and `--lat` are omitted, the center of the GeoJSON boundary envelope is sampled.

### Explicit point invocation

```bash
python3 map_mosaic_query.py point \
  --terrain outputs/region_v1_map/terrain_obstacles.tif \
  --climate outputs/region_v1_map/climate_contexts.tif \
  --magnetic outputs/region_v1_map/magnetic_anomaly.tif \
  --centroids outputs/region_v1_map/climate_centroids.csv \
  --lon -105.292 \
  --lat 40.015 \
  --hour 14 \
  --plot3d
```

### Complete `point` switches

| Switch | Value format | Unit | Default | Definition and use |
|---|---|---:|---|---|
| `--terrain` | GeoTIFF path | — | region-derived | Selects the terrain/obstacle raster to sample. |
| `--climate` | GeoTIFF path | — | region-derived | Selects the climate-context raster to sample. |
| `--magnetic` | GeoTIFF path | — | auto if present | Selects the optional magnetic anomaly raster to sample and plot. |
| `--centroids` | CSV path | — | region-derived | Selects the climate centroid table used to describe the sampled climate cluster. |
| `--region-file` | GeoJSON path | — | `region/region_v1.geojson` | Supplies default data paths, region provenance, and default sample center. |
| `--lon` | float | degrees | GeoJSON center longitude | Defines WGS 84 longitude of the sampled point. |
| `--lat` | float | degrees | GeoJSON center latitude | Defines WGS 84 latitude of the sampled point. |
| `--hour` | integer `0..23` | UTC hour | unset | Selects the climate time bin used for the point result and climate report. |
| `--plot3d` | flag | — | false | Generates interactive terrain/climate/magnetic Plotly outputs plus saved JSON. |
| `--plot-output-dir` | directory path | — | automatically selected | Selects the directory for point-query Plotly and JSON artifacts. |
| `--plot-prefix` | safe file prefix | — | automatically selected | Defines the generated report filename prefix. |
| `--max-grid` | positive integer | cells | `140` | Limits Plotly surface resolution through downsampling without modifying source rasters. |

### Point result semantics

Only one raster pixel is sampled from each selected raster, while `--plot3d` can additionally read downsampled regional surfaces for visualization.

Typical saved files with `--plot3d` include:

```text
<prefix>_point_query.json
<prefix>_terrain_obstacles_3d.html
<prefix>_climate_dashboard_3d_<time-bin>.html
<prefix>_magnetic_anomaly_3d.html          # when magnetic input exists
<prefix>_plotly_3d_summary.json
```

---

## 20. `mosaic3d` command

### Default complete-region invocation

```bash
python3 map_mosaic_query.py mosaic3d \
  --region-file region/region_v1.geojson \
  --hour 14
```

### Explicit bounded invocation

```bash
python3 map_mosaic_query.py mosaic3d \
  --terrain-input outputs/region_v1_map/terrain_obstacles.tif \
  --climate-input outputs/region_v1_map/climate_contexts.tif \
  --magnetic-input outputs/region_v1_map/magnetic_anomaly.tif \
  --bounds -105.300 40.010 -105.280 40.025 \
  --bounds-crs EPSG:4326 \
  --hour 14 \
  --output-dir outputs/region_v1_map/mosaic3d \
  --prefix example \
  --max-grid 180
```

### Complete `mosaic3d` switches

| Switch | Value format | Unit | Default | Definition and use |
|---|---|---:|---|---|
| `--region-file` | GeoJSON path | — | `region/region_v1.geojson` | Supplies authoritative regional bounds, provenance, and default raster paths. |
| `--terrain-input` | one or more paths/globs | — | region-derived | Selects terrain GeoTIFF tiles whose shared schema is mosaicked. |
| `--climate-input` | one or more paths/globs | — | region-derived | Selects climate GeoTIFF tiles whose shared schema is mosaicked. |
| `--magnetic-input` | one or more paths/globs | — | region-derived if present | Selects optional magnetic GeoTIFF tiles for aligned extraction and reporting. |
| `--bounds` | `WEST SOUTH EAST NORTH` | units of `--bounds-crs` | GeoJSON bounds | Defines the requested extraction rectangle. |
| `--bounds-crs` | CRS string | — | `EPSG:4326` | Defines the coordinate system of `--bounds`. |
| `--hour` | integer `0..23` | UTC hour | `12` | Selects the climate time bin shown in the 3D climate report. |
| `--output-dir` | directory path | — | `outputs/<region>_map/mosaic3d` | Selects the folder for extracted rasters, HTML reports, JSON summaries, and index. |
| `--prefix` | filename-safe string | — | `mosaic` | Defines the prefix of generated mosaic files. |
| `--max-grid` | positive integer | cells | `180` | Limits Plotly grid dimensions by visualization-only downsampling. |

### `mosaic3d` outputs

```text
<prefix>_terrain_mosaic.tif
<prefix>_climate_mosaic.tif
<prefix>_magnetic_mosaic.tif              # when magnetic input exists
<prefix>_terrain_obstacles_3d.html
<prefix>_climate_dashboard_3d_<time-bin>.html
<prefix>_magnetic_anomaly_3d.html          # when magnetic input exists
<prefix>_mosaic_3d_manifest.json
<prefix>_plotly_3d_summary.json
mosaic_3d_index.html
```

The extracted GeoTIFFs retain source band descriptions and use DEFLATE-compressed tile blocks whose block dimensions are multiples of 16.

### `mosaic3d` manifest variables

| Variable | Format / unit | Definition and use |
|---|---|---|
| `command` | string | Records `mosaic3d` as the producing workflow. |
| `region_geojson` | JSON object | Stores exact GeoJSON provenance when a region file is active. |
| `region_coverage_validation` | JSON object | Records whether source datasets cover the complete requested region. |
| `requested_bounds` | four-number array | Stores the user/request-derived extraction rectangle. |
| `requested_bounds_crs` | CRS string | Identifies the coordinate system of `requested_bounds`. |
| `hour_utc` | integer | Stores the requested UTC hour. |
| `time_bin_utc` | string | Stores the selected climate time bin. |
| `terrain_inputs` | path array | Records terrain source rasters used to build the mosaic. |
| `climate_inputs` | path array | Records climate source rasters used to build the mosaic. |
| `magnetic_inputs` | path array | Records magnetic source rasters used when present. |
| `terrain_mosaic` | JSON object | Stores output path, dimensions, CRS, bounds, resolution, and bands of the terrain mosaic. |
| `climate_mosaic` | JSON object | Stores output path, dimensions, CRS, bounds, resolution, and bands of the climate mosaic. |
| `magnetic_mosaic` | JSON object or null | Stores output metadata for the optional magnetic mosaic. |
| `plot_outputs` | JSON object | Stores generated Plotly report paths and plot summary information. |
| `max_plot_grid` | integer | Records the maximum Plotly grid dimension. |
| `index_html` | path string | Points to the generated HTML index. |

---

## 21. `route3d` command

### Recommended GeoJSON invocation

```bash
python3 map_mosaic_query.py route3d \
  --region-file region/region_v1.geojson \
  --mosaic-count 3 \
  --hour 14
```

With a region file, origin and destination default to the GeoJSON point features and numbered mosaics are pixel-aligned partitions of the complete regional raster.

### Explicit route invocation

```bash
python3 map_mosaic_query.py route3d \
  --terrain-input outputs/region_v1_map/terrain_obstacles.tif \
  --climate-input outputs/region_v1_map/climate_contexts.tif \
  --magnetic-input outputs/region_v1_map/magnetic_anomaly.tif \
  --origin -105.300 40.010 \
  --destination -105.280 40.025 \
  --mosaic-count 3 \
  --corridor-width-m 300 \
  --hour 14 \
  --output-dir outputs/region_v1_map/route3d \
  --prefix route \
  --max-grid 180
```

### Complete `route3d` switches

| Switch | Value format | Unit | Default | Definition and use |
|---|---|---:|---|---|
| `--region-file` | GeoJSON path | — | `region/region_v1.geojson` | Supplies authoritative boundary, origin, destination, provenance, and default raster paths. |
| `--terrain-input` | one or more paths/globs | — | region-derived | Selects terrain source rasters used for overall and per-mosaic extraction. |
| `--climate-input` | one or more paths/globs | — | region-derived | Selects climate source rasters used for overall and per-mosaic extraction. |
| `--magnetic-input` | one or more paths/globs | — | region-derived if present | Selects optional magnetic source rasters used for overall and per-mosaic extraction. |
| `--origin` | `LON LAT` | decimal degrees WGS 84 | GeoJSON origin | Overrides the GeoJSON origin point. |
| `--destination` | `LON LAT` | decimal degrees WGS 84 | GeoJSON destination | Overrides the GeoJSON destination point. |
| `--mosaic-count` | positive integer | mosaics | mutually exclusive | Defines the exact number of sequential raster partitions. |
| `--mosaic-area-km2` | positive float | km² | mutually exclusive | Defines the maximum nominal area target used to derive the number of partitions. |
| `--corridor-width-m` | positive float | m | `500.0` | Defines the route-corridor width for route geometry and non-GeoJSON legacy partitioning. |
| `--hour` | integer `0..23` | UTC hour | `12` | Selects the climate time bin used in route reports. |
| `--output-dir` | directory path | — | `outputs/<region>_map/route3d` | Selects the route report root directory. |
| `--prefix` | filename-safe string | — | `route` | Defines the prefix used for route products. |
| `--max-grid` | positive integer | cells | `180` | Limits Plotly surface dimensions during visualization-only downsampling. |

`--mosaic-count` and `--mosaic-area-km2` are mutually exclusive.

When neither partition switch is given, the route logic defaults to four mosaics.

### GeoJSON route behavior

With `--region-file`, `overall_route` covers the complete requested GeoJSON region and `mosaic_001`, `mosaic_002`, ... are exact pixel-aligned partitions of that same complete raster grid.

The union of all numbered mosaics is validated against the overall raster, with zero intentional overlap and zero intentional gap pixels.

### `route3d` output layout

```text
<output-dir>/
├── overall_route/
│   ├── <prefix>_overall_terrain.tif
│   ├── <prefix>_overall_climate.tif
│   ├── <prefix>_overall_magnetic.tif      # optional
│   ├── <prefix>_overall_terrain_obstacles_3d.html
│   ├── <prefix>_overall_climate_dashboard_3d_<time-bin>.html
│   └── <prefix>_overall_magnetic_anomaly_3d.html  # optional
├── mosaic_001/
│   ├── <prefix>_mosaic_001_terrain.tif
│   ├── <prefix>_mosaic_001_climate.tif
│   ├── <prefix>_mosaic_001_magnetic.tif   # optional
│   ├── ...Plotly HTML files...
│   └── <prefix>_mosaic_001_report.json
├── mosaic_002/
├── ...
├── <prefix>_route_3d_manifest.json
└── route_3d_index.html
```

### Important route manifest variables

| Variable | Format / unit | Definition and use |
|---|---|---|
| `origin_wgs84` | `[lon,lat]` degrees | Stores the origin used by the route. |
| `destination_wgs84` | `[lon,lat]` degrees | Stores the destination used by the route. |
| `geodesic_distance_m` | m | Stores WGS 84 ellipsoidal origin-to-destination distance. |
| `initial_azimuth_deg` | degrees | Stores the WGS 84 initial route azimuth wrapped to `[0,360)`. |
| `hour_utc` | integer | Stores selected UTC hour. |
| `time_bin_utc` | string | Stores selected climate time bin. |
| `corridor_width_m` | m | Records configured route corridor width. |
| `overall_scope` | string | Distinguishes complete-GeoJSON overall coverage from legacy route-corridor coverage. |
| `overall_bounds_projected_requested` | projected bounds | Stores requested overall projected bounds. |
| `source_coverage_projected` | JSON object | Records available terrain, climate, and magnetic source coverage. |
| `partition` | JSON object | Records split axis, partition mode, mosaic count, projected bounds, and aligned windows. |
| `mosaic_grid_validation` | JSON object | Verifies that GeoJSON-based tile union equals the complete overall raster grid. |
| `mosaics` | array | Stores one report object for each numbered mosaic. |
| `index_html` | path string | Points to the route HTML index. |

### Per-mosaic report variables

| Variable | Format / unit | Definition and use |
|---|---|---|
| `index` | integer | Identifies the numbered mosaic. |
| `partition_mode` | string | Records whether the tile is a complete-region raster-aligned partition or legacy corridor partition. |
| `grid_window` | raster window | Stores pixel-aligned row/column window when GeoJSON partitioning is active. |
| `bounds_projected_requested` | projected bounds | Stores requested projected tile envelope. |
| `bounds_wgs84_requested` | `[west,south,east,north]` degrees | Stores tile envelope transformed to WGS 84. |
| `nominal_area_km2` | km² | Stores projected rectangular tile area. |
| `contains_origin` | boolean | Indicates whether the tile contains the origin point. |
| `contains_destination` | boolean | Indicates whether the tile contains the destination point. |
| `terrain` | JSON object | Stores terrain tile GeoTIFF metadata. |
| `climate` | JSON object | Stores climate tile GeoTIFF metadata. |
| `magnetic` | JSON object or null | Stores magnetic tile GeoTIFF metadata when available. |
| `plots` | JSON object | Stores the tile Plotly output paths. |

---

## 22. `mosaic` command

### Invocation

```bash
python3 map_mosaic_query.py mosaic \
  --input "outputs/tiles/*/terrain_obstacles.tif" \
  --output terrain_mosaic.tif
```

### Switches

| Switch | Value format | Definition and use |
|---|---|---|
| `--input` | one or more raster paths/globs | Required list of compatible rasters merged into one output raster. |
| `--output` | GeoTIFF path | Required path for the resulting mosaic. |

Input rasters must be schema-compatible for a meaningful mosaic.

---

## 23. `tile` command

### Invocation

```bash
python3 map_mosaic_query.py tile \
  --input "outputs/tiles/*/terrain_obstacles.tif" \
  --bounds -105.300 40.010 -105.280 40.030 \
  --output terrain_subset.tif
```

### Switches

| Switch | Value format | Unit | Definition and use |
|---|---|---:|---|
| `--input` | one or more raster paths/globs | — | Required source rasters used to create the extracted tile. |
| `--bounds` | `WEST SOUTH EAST NORTH` | WGS 84 degrees | Required geographic extraction rectangle. |
| `--output` | GeoTIFF path | — | Required path for the extracted tile. |

---

# Part V — Building and using CRP

## 24. `build_crp_dataset.py`

### Recommended invocation

```bash
python3 build_crp_dataset.py \
  --region-file region/region_v1.geojson \
  --clusters 32 \
  --plot3d-clusters
```

The script automatically resolves default terrain, climate, and magnetic products from the region-derived output directory.

### Explicit invocation

```bash
python3 build_crp_dataset.py \
  --region-file region/region_v1.geojson \
  --terrain outputs/region_v1_map/terrain_obstacles.tif \
  --climate outputs/region_v1_map/climate_contexts.tif \
  --magnetic outputs/region_v1_map/magnetic_anomaly.tif \
  --output-root outputs/region_v1_map \
  --clusters 32 \
  --random-state 42 \
  --plot3d-clusters \
  --plot3d-dir outputs/region_v1_map/CRP/plotly_3d_clusters \
  --plot-max-grid 140 \
  --plot-max-points 6000
```

## 25. Complete `build_crp_dataset.py` switch reference

| Switch | Value format | Unit | Default | Definition and use |
|---|---|---:|---|---|
| `--region-file` | GeoJSON path | — | `region/region_v1.geojson` | Selects the authoritative WGS 84 region and resolves default source raster paths. |
| `--terrain` | GeoTIFF path | — | region-derived | Selects `terrain_obstacles.tif`; it must align exactly with the climate raster. |
| `--climate` | GeoTIFF path | — | region-derived | Selects `climate_contexts.tif`; it must share CRS, transform, width, and height with terrain. |
| `--magnetic` | GeoTIFF path | — | sibling `magnetic_anomaly.tif` | Selects the magnetic raster; if absent, neutral zero-anomaly placeholders are used for backward compatibility. |
| `--output-root` | directory path | — | terrain raster directory | Selects the parent directory under which the `CRP/` folder is created. |
| `--clusters` | integer `>=28` | clusters | `32` | Selects the requested number of non-duplicate trans-domain CRP clusters. |
| `--random-state` | integer | — | `42` | Controls deterministic MiniBatchKMeans initialization and reproducibility. |
| `--plot3d-clusters` | flag | — | false | Generates one interactive 3D Plotly HTML map per CRP cluster. |
| `--plot3d-dir` | directory path | — | `CRP/plotly_3d_clusters` | Selects the directory for per-cluster HTML reports and their index/manifest. |
| `--plot-max-grid` | positive integer | cells | `140` | Limits terrain surface dimensions in each CRP Plotly report. |
| `--plot-max-points` | positive integer | points | `6000` | Limits the number of cluster cells rendered as Plotly markers in each cluster report. |

## 26. CRP input alignment requirements

`terrain_obstacles.tif`, `climate_contexts.tif`, and the optional `magnetic_anomaly.tif` must use the same CRS, affine transform, raster width, and raster height.

CRP generation applies the exact WGS 84 Polygon/MultiPolygon from `region_v1.geojson` at pixel-center precision with `all_touched=false`, so cells outside the requested geometry are excluded even when the source raster has a rectangular envelope.

## 27. CRP output layout

```text
<output-root>/CRP/
├── crp_cluster_catalog.csv
├── crp_cluster_catalog.md
├── crp_runtime_statistics.json
├── crp_cell_assignments.csv.gz
├── crp_cluster_map.tif
├── metadata.json
├── README.md
└── plotly_3d_clusters/                # only with --plot3d-clusters
```

---

## 28. Canonical CRP definition

Each cluster is stored for runtime use as:

```text
C_k = (mu_k, Sigma_k, n_k, q_k)
```

| Symbol / field | Format | Definition and use |
|---|---|---|
| `mu_k` / `centroid` | numeric vector | Mean continuous runtime feature vector of records assigned to cluster `k`. |
| `Sigma_k` / `covariance` | square numeric matrix | Empirical sample covariance of the actual cluster records in `feature_order`. |
| `n_k` / `sample_count` | integer | Number of actual CRP assignment records belonging to cluster `k`. |
| `q_k` / `quality_score` | float `[0,1]` | Build-time quality measure combining categorical compactness, quantitative separation, and sample support. |

The covariance and quality values are computed when CRP is built and should normally be read directly by runtime matching code rather than recomputed online.

---

## 29. `crp_runtime_statistics.json`

### Top-level variables

| Variable | Format | Definition and use |
|---|---|---|
| `schema` | string | Identifies the runtime statistics schema as `CRP-runtime-statistics-v1`. |
| `canonical_cluster_definition` | string | Records the canonical `C_k=(mu_k,Sigma_k,n_k,q_k)` contract. |
| `feature_order` | string array | Defines the exact order shared by centroid and covariance dimensions. |
| `feature_notes` | JSON object | Documents circular wind encoding and exclusion of spatial coordinates. |
| `covariance_definition` | string | States that covariance is empirical sample covariance with `ddof=1`. |
| `regularized_covariance_definition` | string | Describes the optional `covariance + epsilon*I` matrix intended for stable inversion. |
| `quality_score_definition` | string | Defines quality as the bounded geometric mean of the three stored quality components. |
| `quality_components_definition` | JSON object | Documents the mathematical meaning of each quality component. |
| `median_cluster_sample_count` | float | Stores median cluster support used to normalize the sample-support quality component. |
| `global_feature_std` | numeric array | Stores global feature standard deviations used for standardized separation/radius calculations. |
| `clusters` | array of JSON objects | Stores canonical statistics for every `cluster_id`. |

### Per-cluster variables

| Variable | Format / unit | Definition and use |
|---|---|---|
| `cluster_id` | 0-based integer | Stable numeric cluster identifier. |
| `cluster_code` | string such as `CRP_00` | Human-readable cluster code derived from `cluster_id`. |
| `centroid` | numeric array | Stores `mu_k` in exactly the top-level `feature_order`. |
| `covariance` | numeric square matrix | Stores empirical `Sigma_k` for runtime Mahalanobis-like matching. |
| `covariance_regularized` | numeric square matrix | Stores an epsilon-regularized covariance copy for safer inversion. |
| `covariance_regularization_epsilon` | positive float | Stores the diagonal regularization magnitude added to `Sigma_k`. |
| `sample_count` | integer | Stores canonical `n_k`. |
| `quality_score` | float `[0,1]` | Stores canonical `q_k`. |
| `quality_components.categorical_compactness` | float `[0,1]` | Mean fraction of categorical state variables agreeing with the canonical medoid signature. |
| `quality_components.quantitative_separation` | float `[0,1]` | Measures nearest-centroid separation relative to within-cluster standardized radius. |
| `quality_components.sample_support` | float `[0,1]` | Measures support as `min(1,n_k/median_cluster_sample_count)`. |
| `quality_components.nearest_centroid_distance_standardized` | float | Stores nearest centroid distance in globally standardized runtime feature space. |
| `quality_components.within_cluster_rms_radius_standardized` | float | Stores RMS cluster radius in globally standardized runtime feature space. |

## 30. Runtime feature order and units

The exact canonical runtime feature vector is:

```text
temperature_c
relative_humidity_percent
wind_speed_ms
wind_direction_sin
wind_direction_cos
terrain_elevation_m
terrain_slope_deg
local_relief_m
building_height_m
magnetic_anomaly_nt
magnetic_gradient_nt_per_m
```

| Variable | Unit | Definition and use |
|---|---|---|
| `temperature_c` | °C | Continuous regional temperature context. |
| `relative_humidity_percent` | % | Continuous relative humidity context. |
| `wind_speed_ms` | m/s | Horizontal wind-vector magnitude. |
| `wind_direction_sin` | dimensionless | Sine of meteorological wind direction used to avoid a discontinuity at 0/360 degrees. |
| `wind_direction_cos` | dimensionless | Cosine of meteorological wind direction used with the sine component for circular encoding. |
| `terrain_elevation_m` | m | Terrain elevation at the CRP cell. |
| `terrain_slope_deg` | degrees | Terrain slope at the CRP cell. |
| `local_relief_m` | m | Cell elevation relative to the minimum elevation inside the requested ROI. |
| `building_height_m` | m | Mapped/inferred building height associated with the cell. |
| `magnetic_anomaly_nt` | nT | EMAG2 anomaly value aligned to the CRP cell. |
| `magnetic_gradient_nt_per_m` | nT/m | Horizontal magnetic-anomaly gradient magnitude at the CRP cell. |

Spatial variables `row`, `col`, `x`, and `y` are intentionally excluded from this Mahalanobis context vector because spatial membership is stored separately in assignments and the cluster raster.

---

## 31. Example runtime Mahalanobis-like CRP matching

```python
import json
import numpy as np

with open("outputs/region_v1_map/CRP/crp_runtime_statistics.json", "r", encoding="utf-8") as f:
    stats = json.load(f)

z = np.asarray([
    18.5,      # temperature_c
    42.0,      # relative_humidity_percent
    4.2,       # wind_speed_ms
    0.50,      # wind_direction_sin
    0.8660254, # wind_direction_cos
    1650.0,    # terrain_elevation_m
    8.0,       # terrain_slope_deg
    90.0,      # local_relief_m
    0.0,       # building_height_m
    120.0,     # magnetic_anomaly_nt
    0.004      # magnetic_gradient_nt_per_m
], dtype=float)

best = None
for c in stats["clusters"]:
    mu = np.asarray(c["centroid"], dtype=float)
    cov = np.asarray(c["covariance_regularized"], dtype=float)
    d = z - mu
    d2 = float(d @ np.linalg.solve(cov, d))
    score = d2 / max(float(c["quality_score"]), 1e-12)
    if best is None or score < best["score"]:
        best = {"cluster_id": c["cluster_id"], "score": score, "d2": d2}

print(best)
```

`z` is the runtime observation vector and must follow the stored `feature_order` exactly.

`d2` is the squared Mahalanobis-like distance computed with the prebuilt regularized covariance.

`score` is an example quality-weighted distance and is not hard-coded by the CRP builder as the only valid Layer-3 matching policy.

---

## 32. `crp_cell_assignments.csv.gz`

Each row represents one valid regional raster cell for one UTC time state.

### Continuous/spatial assignment variables

| Variable | Unit / format | Definition and use |
|---|---|---|
| `time_state` | string `UTC_<bin>` | Identifies the UTC time bin represented by the record. |
| `row` | integer | Raster row index locating the assignment in the source grid. |
| `col` | integer | Raster column index locating the assignment in the source grid. |
| `x` | projected coordinate | Projected x coordinate of the pixel center. |
| `y` | projected coordinate | Projected y coordinate of the pixel center. |
| `temperature_c` | °C | Continuous climate temperature at the record. |
| `relative_humidity_percent` | % | Continuous relative humidity at the record. |
| `wind_speed_ms` | m/s | Continuous horizontal wind speed at the record. |
| `wind_direction_from_deg` | degrees | Continuous meteorological wind direction FROM at the record. |
| `terrain_elevation_m` | m | Terrain elevation at the record. |
| `terrain_slope_deg` | degrees | Terrain slope at the record. |
| `local_relief_m` | m | Elevation above the ROI minimum. |
| `road_class_raw` | integer code | Raw road code from `terrain_obstacles.tif`. |
| `natural_obstacle_class_raw` | integer code | Raw natural obstacle code from `terrain_obstacles.tif`. |
| `artificial_obstacle_class_raw` | integer code | Raw artificial obstacle code from `terrain_obstacles.tif`. |
| `building_height_m` | m | Building height value at the record. |
| `magnetic_anomaly_nt` | nT | Magnetic anomaly value at the record. |
| `magnetic_anomaly_error_nt` | nT | EMAG2 estimated anomaly error at the record when available. |
| `magnetic_gradient_nt_per_m` | nT/m | Horizontal anomaly gradient magnitude at the record. |

### Classified assignment variables

| Variable | Encoding | Definition and use |
|---|---|---|
| `temperature_state` | categorical string | Temperature class assigned from fixed operational thresholds. |
| `humidity_state` | categorical string | Relative-humidity class assigned from fixed operational thresholds. |
| `wind_force_state` | categorical string | Compact Beaufort-like wind-force class. |
| `wind_direction_state` | categorical string | CALM or eight-sector compass direction based on meteorological FROM direction. |
| `slope_state` | categorical string | Terrain slope class. |
| `local_relief_state` | categorical string | Local relief class. |
| `road_state` | categorical string | Semantic road class derived from raw raster road code. |
| `obstacle_type_state` | categorical string | Combined natural/building/artificial obstacle class. |
| `artificial_height_state` | categorical string | Operational obstacle/building height class. |
| `magnetic_anomaly_state` | categorical string | Magnetic anomaly polarity/magnitude class. |
| `magnetic_gradient_state` | categorical string | Magnetic gradient class. |
| `critical_level` | categorical string | Project composite flag derived from major/minor condition counts. |
| `cluster_id` | 0-based integer | CRP cluster assignment for this cell/time record. |
| `cluster_code` | string | Human-readable code such as `CRP_00`. |

---

## 33. CRP categorical thresholds

### Temperature

```text
x < 0            -> T0_FREEZING
0 <= x < 5       -> T1_VERY_COLD
5 <= x < 10      -> T2_COLD
10 <= x < 25     -> T3_MILD
25 <= x < 30     -> T4_WARM
30 <= x < 35     -> T5_VERY_WARM
x >= 35          -> T6_EXTREME_HEAT
```

Temperature `x` is in degrees Celsius.

### Relative humidity

```text
x < 30           -> RH0_VERY_LOW
30 <= x < 50     -> RH1_LOW
50 <= x < 70     -> RH2_MODERATE
70 <= x < 85     -> RH3_HIGH
x >= 85          -> RH4_NEAR_SATURATION
```

Relative humidity `x` is in percent.

### Wind force

```text
x < 0.5          -> W0_CALM
0.5 <= x < 3.4   -> W1_LIGHT
3.4 <= x < 8.0   -> W2_MODERATE
8.0 <= x < 13.9  -> W3_STRONG
13.9 <= x < 24.5 -> W4_VERY_STRONG
x >= 24.5        -> W5_STORM
```

Wind speed `x` is in metres per second.

### Wind direction

Speed below `0.5 m/s` is classified as `CALM`; otherwise direction is quantized into `N`, `NE`, `E`, `SE`, `S`, `SW`, `W`, or `NW` using 45-degree sectors centered on the compass directions.

### Terrain slope

```text
x < 7            -> S0_GENTLE
7 <= x < 15      -> S1_MODERATE
15 <= x < 20     -> S2_HIGH
20 <= x < 25     -> S3_STEEP
25 <= x < 30     -> S4_VERY_STEEP
30 <= x < 40     -> S5_SEVERE
x >= 40          -> S6_EXTREME
```

Slope `x` is in degrees.

### Local relief

```text
x < 100          -> R0_LOW
100 <= x < 300   -> R1_MODERATE
x >= 300         -> R2_HIGH
```

Local relief `x` is in metres above the ROI minimum.

### Artificial/building height

```text
no obstacle      -> H0_NONE
unknown present  -> H1_UNKNOWN_PRESENT
0 < h < 15       -> H2_SHORT
15 <= h < 30     -> H3_MEDIUM
30 <= h < 61     -> H4_TALL
61 <= h < 152    -> H5_AERONAUTICAL_SIGNIFICANT
h >= 152         -> H6_VERY_TALL
```

Height `h` is in metres.

### Magnetic anomaly

```text
x < -200         -> MAG0_STRONG_NEGATIVE
-200 <= x < -50  -> MAG1_NEGATIVE
-50 <= x <= 50   -> MAG2_NEUTRAL
50 < x <= 200    -> MAG3_POSITIVE
x > 200          -> MAG4_STRONG_POSITIVE
```

Magnetic anomaly `x` is in nanotesla.

### Magnetic gradient

```text
x < 0.002             -> MGRAD0_LOW
0.002 <= x < 0.01     -> MGRAD1_MODERATE
0.01 <= x < 0.05      -> MGRAD2_HIGH
x >= 0.05             -> MGRAD3_EXTREME
```

Magnetic gradient `x` is in nanotesla per metre.

### Critical level

```text
L0_NO_FLAG
L1_ATTENTION
L2_WARNING
L3_CRITICAL
```

`critical_level` is a project composite classification and is not a universal regulatory hazard standard.

---

## 34. `crp_cluster_catalog.csv`

The catalog retains the canonical categorical medoid/signature and quantitative summaries for every CRP cluster.

Important explicit columns include:

| Variable | Format | Definition and use |
|---|---|---|
| `cluster_id` | 0-based integer | Primary numeric CRP cluster identifier. |
| `cluster_code` | string | Human-readable CRP code. |
| each state column | categorical string | Stores the canonical observed medoid state for the cluster. |
| `state_signature` | string | Combined full categorical signature used to verify that canonical cluster signatures are unique. |
| `record_count` | integer | Legacy count retained for backward compatibility. |
| `sample_count` | integer | Canonical `n_k`, verified equal to `record_count`. |
| `quality_score` | float `[0,1]` | Canonical `q_k` copied from runtime statistics. |
| `<numeric>_mean` | numeric | Mean of a continuous variable over records assigned to the cluster. |
| `<numeric>_min` | numeric | Minimum of a continuous variable over records assigned to the cluster. |
| `<numeric>_max` | numeric | Maximum of a continuous variable over records assigned to the cluster. |

The catalog also contains per-time-bin record counts generated from a cross-tabulation of `time_state`.

---

## 35. `crp_cluster_map.tif`

The CRP cluster map is a `uint16`, DEFLATE-compressed tiled GeoTIFF using nodata value `65535` and block dimensions constrained to multiples of 16.

It contains one band per UTC time bin:

```text
crp_cluster_id_00_06
crp_cluster_id_06_12
crp_cluster_id_12_18
crp_cluster_id_18_24
```

Each valid pixel stores a 0-based `cluster_id`, and pixels outside the valid GeoJSON/terrain/climate domain store nodata `65535`.

---

## 36. CRP Plotly outputs

When `--plot3d-clusters` is enabled, one interactive HTML report per cluster is written to the selected Plotly directory together with an index and JSON summary/manifest.

`--plot-max-grid` controls only the terrain visualization sampling density and does not alter CRP source data.

`--plot-max-points` controls only the number of displayed cluster-cell markers and does not change cluster membership or statistics.

---

# Part VI — Python module usage

## 37. `region_geojson.py`

### Import

```python
from region_geojson import (
    load_region_geojson,
    default_output_dir,
    default_dataset_paths,
    geometry_rings,
)
```

### Load the default region

```python
region = load_region_geojson()
```

### Load an explicit region

```python
region = load_region_geojson("region/region_v1.geojson")
```

### Main returned `GeoJSONRegion` attributes

| Attribute | Format / unit | Definition and use |
|---|---|---|
| `path` | `Path` | Absolute path to the loaded GeoJSON source. |
| `geometry` | GeoJSON geometry dict | Exact authoritative Polygon/MultiPolygon geometry. |
| `west` | degrees | Western WGS 84 boundary longitude. |
| `south` | degrees | Southern WGS 84 boundary latitude. |
| `east` | degrees | Eastern WGS 84 boundary longitude. |
| `north` | degrees | Northern WGS 84 boundary latitude. |
| `center_lon` | degrees | Longitude of the boundary envelope center. |
| `center_lat` | degrees | Latitude of the boundary envelope center. |
| `origin` | `(lon,lat)` or `None` | Parsed WGS 84 origin point. |
| `destination` | `(lon,lat)` or `None` | Parsed WGS 84 destination point. |
| `name` | string | Region name derived from GeoJSON `name` or filename stem. |
| `origin_properties` | dict | Properties associated with the selected origin feature. |
| `destination_properties` | dict | Properties associated with the selected destination feature. |
| `boundary_properties` | dict | Properties associated with the selected boundary feature. |
| `sha256` | hexadecimal string | SHA-256 digest used for provenance consistency checks. |
| `source_object` | dict | Complete decoded GeoJSON object. |
| `bounds` | tuple | Convenience tuple `(west,south,east,north)`. |

### `geometry_rings(geometry)`

```python
rings = geometry_rings(region.geometry)
```

`geometry` is a GeoJSON Polygon/MultiPolygon dictionary and `rings` is a list of closed `(lon,lat)` coordinate sequences used for plotting exact boundaries.

### `default_output_dir(region)`

```python
base = default_output_dir(region)
```

`region` is a `GeoJSONRegion`, and the function returns `outputs/<region_file_stem>_map`.

### `default_dataset_paths(region)`

```python
paths = default_dataset_paths(region)
```

Returned keys are:

| Key | Definition and use |
|---|---|
| `base` | Base output directory derived from the region filename. |
| `terrain` | Default path to `terrain_obstacles.tif`. |
| `climate` | Default path to `climate_contexts.tif`. |
| `magnetic` | Default path to `magnetic_anomaly.tif`. |
| `centroids` | Default path to `climate_centroids.csv`. |

### `provenance()`

```python
provenance = region.provenance()
```

The returned object records source filename, SHA-256, region name, WGS 84/CRS84 identity, EPSG value, exact geometry, bounds, origin, and destination.

---

## 38. Calling `map_mosaic_query.py` functions from Python

The script is primarily a CLI tool, but its main workflow functions can also be imported.

### Point query

```python
from map_mosaic_query import point

point(
    terrain="outputs/region_v1_map/terrain_obstacles.tif",
    climate="outputs/region_v1_map/climate_contexts.tif",
    lon=-105.292,
    lat=40.015,
    hour=14,
    centroids="outputs/region_v1_map/climate_centroids.csv",
    magnetic="outputs/region_v1_map/magnetic_anomaly.tif",
    plot3d=False,
)
```

`terrain` is the terrain GeoTIFF path used for one-pixel sampling.

`climate` is the climate GeoTIFF path used for one-pixel/time-bin sampling.

`lon` is WGS 84 longitude in decimal degrees.

`lat` is WGS 84 latitude in decimal degrees.

`hour` is UTC hour used to choose one climate time bin.

`centroids` is the climate-centroid CSV path.

`magnetic` is an optional magnetic GeoTIFF path.

`plot3d` enables or disables interactive report generation.

`plot_output_dir` is an optional output directory for point-query JSON and Plotly artifacts.

`plot_prefix` is an optional generated filename prefix for the point-report products.

`max_grid` is the maximum visualization grid dimension and defaults to `140`.

`region_spec` is an optional loaded `GeoJSONRegion` used for exact boundary/provenance overlays.

### `mosaic3d(...)`

```python
from map_mosaic_query import mosaic3d
```

`terrain_patterns` is a list of terrain paths/globs.

`climate_patterns` is a list of climate paths/globs.

`bounds` is `[west,south,east,north]` in the CRS specified by `bounds_crs` or `None` for full union.

`hour` is the UTC hour selecting the climate time bin.

`output_dir` is the destination report directory.

`magnetic_patterns` is an optional list of magnetic paths/globs.

`prefix` is the generated filename prefix.

`max_grid` limits Plotly grid size only.

`bounds_crs` identifies the coordinate system of `bounds`.

`region_spec` is an optional loaded `GeoJSONRegion` enabling exact region provenance and coverage checks.

### `route3d(...)`

```python
from map_mosaic_query import route3d
```

`terrain_patterns` is a list of terrain paths/globs.

`climate_patterns` is a list of climate paths/globs.

`origin` is `(longitude,latitude)` in WGS 84.

`destination` is `(longitude,latitude)` in WGS 84.

`hour` is UTC hour selecting the climate time bin.

`output_dir` is the destination route-report directory.

`prefix` is the output filename prefix.

`mosaic_count` is the exact requested partition count or `None`.

`mosaic_area_km2` is the requested maximum nominal partition area in km² or `None`.

`corridor_width_m` is route corridor width in metres.

`max_grid` limits Plotly rendering resolution only.

`magnetic_patterns` is an optional list of magnetic paths/globs.

`region_spec` is an optional `GeoJSONRegion` that activates complete-region aligned partitions.

---

# Part VII — End-to-end recommended workflow

## 39. Step 1: Prepare the WGS 84 region

Place the authoritative file at:

```text
region/region_v1.geojson
```

Ensure it contains one Polygon/MultiPolygon boundary plus identifiable origin and destination points.

## 40. Step 2: Build all regional layers

```bash
python3 build_regional_map.py \
  --region-file region/region_v1.geojson \
  --start-date 2010-05-20 \
  --end-date 2025-05-20
```

## 41. Step 3: Verify raster metadata

```bash
python3 map_mosaic_query.py info \
  --input outputs/region_v1_map/terrain_obstacles.tif \
          outputs/region_v1_map/climate_contexts.tif \
          outputs/region_v1_map/magnetic_anomaly.tif
```

## 42. Step 4: Query one point

```bash
python3 map_mosaic_query.py point \
  --region-file region/region_v1.geojson \
  --hour 14
```

## 43. Step 5: Generate the complete-region 3D mosaic report

```bash
python3 map_mosaic_query.py mosaic3d \
  --region-file region/region_v1.geojson \
  --hour 14
```

## 44. Step 6: Generate aligned route mosaics

```bash
python3 map_mosaic_query.py route3d \
  --region-file region/region_v1.geojson \
  --mosaic-count 3 \
  --hour 14
```

## 45. Step 7: Build canonical CRP

```bash
python3 build_crp_dataset.py \
  --region-file region/region_v1.geojson \
  --clusters 32 \
  --plot3d-clusters
```

## 46. Step 8: Use CRP at runtime

Read `CRP/crp_runtime_statistics.json` for `mu_k`, `Sigma_k`, `n_k`, `q_k`, and `feature_order`; use `crp_cell_assignments.csv.gz` or `crp_cluster_map.tif` when spatial cluster membership is required.

---

# Part VIII — Input validation and operational constraints

## 47. GeoJSON constraints

The root object must be a `FeatureCollection`.

The boundary must be `Polygon` or `MultiPolygon`.

Boundary rings must contain at least four coordinate positions and are closed automatically if required.

Coordinates must be valid WGS 84 longitude/latitude values.

A non-WGS84 declared CRS is rejected.

## 48. Raster constraints

Terrain and climate rasters used for CRP must share exactly the same CRS, affine transform, width, and height.

A magnetic raster used for CRP must also share the same CRS, affine transform, width, and height.

Mosaic source groups must use internally compatible CRS and band schemas.

GeoTIFF tile block dimensions generated by the package are constrained to valid multiples of 16, with a preferred size up to `256 x 256` pixels.

## 49. Climate constraints

Climate start/end values use `YYYY-MM-DD` dates and are interpreted in UTC.

Every annual cached climate chunk is validated for expected timestamps, duplicates, missing/extra hours, and null values in all required fields.

## 50. Magnetic constraints

The EMAG2 product is a coarse regional source with approximately 2-arc-minute native resolution and does not become a true 10 m magnetic survey when resampled onto a 10 m output grid.

The default upward-continued magnetic anomaly is referenced at 4 km above the WGS 84 ellipsoid and is not intended by this package as a certified operational navigation map.

## 51. DEM constraint

Copernicus GLO-30 is approximately 30 m native source resolution, so requesting `--resolution-m 10` creates a 10 m processing grid but does not create new 10 m terrain measurements.

## 52. OSM constraint

OpenStreetMap coverage is community-contributed and may vary by geographic area, while public Overpass endpoints may also be temporarily unavailable or rate-limited.

## 53. Safety/usage constraint

The generated map, obstacle, climate, magnetic, and CRP products are research data products and are not certified aviation or safety-critical navigation databases.

---

# Part IX — Quick command reference

## Build

```bash
python3 build_regional_map.py \
  --region-file region/region_v1.geojson \
  --start-date 2010-05-20 \
  --end-date 2025-05-20
```

## Fully offline rebuild

```bash
python3 build_regional_map.py \
  --region-file region/region_v1.geojson \
  --start-date 2010-05-20 \
  --end-date 2025-05-20 \
  --offline
```

## Point query

```bash
python3 map_mosaic_query.py point \
  --region-file region/region_v1.geojson \
  --hour 14
```

## Point query with 3D reports

```bash
python3 map_mosaic_query.py point \
  --region-file region/region_v1.geojson \
  --hour 14 \
  --plot3d
```

## Complete regional 3D mosaic

```bash
python3 map_mosaic_query.py mosaic3d \
  --region-file region/region_v1.geojson \
  --hour 14
```

## Three complete-region aligned route mosaics

```bash
python3 map_mosaic_query.py route3d \
  --region-file region/region_v1.geojson \
  --mosaic-count 3 \
  --hour 14
```

## Build CRP

```bash
python3 build_crp_dataset.py \
  --region-file region/region_v1.geojson \
  --clusters 32
```

## Build CRP plus one 3D report per cluster

```bash
python3 build_crp_dataset.py \
  --region-file region/region_v1.geojson \
  --clusters 32 \
  --plot3d-clusters
```

---

# Part X — Canonical file relationships

```text
region/region_v1.geojson
        |
        v
build_regional_map.py
        |
        +--> terrain_obstacles.tif
        +--> climate_contexts.tif
        +--> magnetic_anomaly.tif
        +--> vectors.gpkg
        +--> climate_samples.csv.gz
        +--> climate_assignments.csv
        +--> climate_centroids.csv
        +--> metadata.json
        |
        +--------------------+
        |                    |
        v                    v
map_mosaic_query.py      build_crp_dataset.py
        |                    |
        +--> point           +--> crp_cluster_catalog.csv
        +--> mosaic3d        +--> crp_cell_assignments.csv.gz
        +--> route3d         +--> crp_cluster_map.tif
        +--> mosaic          +--> crp_runtime_statistics.json
        +--> tile            +--> CRP metadata/Plotly reports
        +--> info
```

For Layer-3-style CRP matching, `crp_runtime_statistics.json` is the canonical ready-to-read source for `C_k=(mu_k,Sigma_k,n_k,q_k)`, while the CSV assignment table and cluster-map GeoTIFF provide the spatial/time mapping of those cluster identities.
