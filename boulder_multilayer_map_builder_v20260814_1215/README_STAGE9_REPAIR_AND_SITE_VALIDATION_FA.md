# Stage-9 — Boulder Multilayer Map Builder (read-only spatial contracts)

**Deterministic range derived from `problem_v1.md`, Section 13:**DEM reliability, barriers, CRP, CRS, AGL/MSL separation, origin/destination and clarity. The baseline document does not prove direct failure of the map model in the takeoff incident, as the takeoff command was not issued at all. This Overlay corrects only the specific drawback of border sampling and the lack of a strict location data usage gate; no DEM/CRP/training data or GPS truth is generated, reconstructed or replaced.

## Change of source

- `map_mosaic_query.py`: `sample_file` function now rejects invalid lon/lat, raster lacking CRS, pixel off grid, and masked/nodata/nonfinite cell. In the past, `<=` on bounds may address pixel outside grid. At IEEE-754 boundaries, there may be a finite number difference resulting from CRS reversal, and only valid index definitive interval is accepted.
- `region_geojson.py`: Origin/destination points must be finite lon/lat and within the WGS84 range. GeoJSON's order is still `[longitude, latitude]`.
- `site_spatial_contract.py`: Read-only validation of terrain/climate/magnetic/CRP cluster map rasters with a metric CRS, grid transform, ground height valid for origin/destination, and CRP `C_k=(mu,Sigma,n,q)` convention.
- CRP metadata must have compatible `region_file_sha256`, `cluster_count` and `runtime_feature_order`. PSD symmetric covariance, regularized definite positive covariance, n positive and q limited to [0,1] controlled.
- `scripts/validate_stage9_site_map.py`: JSON report with separate status, SHA256 each file, projected East/North coordinates, DEM instance, CRP information, and acceptance restriction flags. Existing outputs are not overwritten.

The `terrain_elevation_m` raster height does not necessarily have a vertical datum equal to the height of the flight system. The difference of a declarative `vehicle_altitude_msl_m` to it only makes `origin_agl_unverified_m` diagnostic, even if the value is positive. Vertical datum, sensor authority, route clearance, and native/flight verification have not yet been performed. Site map cannot substitute GPS truth for navigation MESA.

## The package file

`09_boulder_multilayer_map_builder_v20260814_1215_repaired_v1_spatial_boundary.tar.gz`

This package is Overlay and **Only** has two correction sources, new module, new tools/tests, and documentation. It does not contain `outputs/`, `cache/`, actual `CRP/`, DEM, dataset, FMI, runtime or historical data. Do not delete existing folder when installed on the main bundle.

## Install by maintaining site data

Stop map/TDOC consumers and back up changing sources:

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
L9="$ROOT/boulder_multilayer_map_builder_v20260814_1215"
cd "$ROOT"
sha256sum -c 09_boulder_multilayer_map_builder_v20260814_1215_repaired_v1_spatial_boundary.tar.gz.sha256
mkdir -p "$HOME/stage9_source_backup"
cp -a "$L9/region_geojson.py" "$L9/map_mosaic_query.py" "$HOME/stage9_source_backup/"
tar -xzf 09_boulder_multilayer_map_builder_v20260814_1215_repaired_v1_spatial_boundary.tar.gz -C "$ROOT"
cd "$L9"
export PYTHONPATH="$L9:${PYTHONPATH:-}"
```

None of `outputs/region_v1_map`, `CRP`, `runtime`, `cache` are overwritten with this.

## Test A — Closed Tests No Real Dataset Requirement

```bash
./scripts/test_stage9_local.sh
printf 'STAGE9_LOCAL_EXIT_CODE=%s\n' "$?"
```

Acceptable output: `18 passed`, `STAGE9_LOCAL_SPATIAL_CONTRACT_PASS`, and `0` exit code. Tests in `tmp_path` generate synthetic raster/CRP **for single test** only and do not enter it into your runtime. Negative tests include inconsistent CRS, misaligned grid, nodata, invalid covariance, another region-owned CRP, incongruous hash, and overwrite reports.

## Test B — Real Boulder Dataset Read-Only Verification

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
L9="$ROOT/boulder_multilayer_map_builder_v20260814_1215"
cd "$L9"
mkdir -p "$ROOT/reports/stage9"
RUN=$(mktemp -d "$ROOT/reports/stage9/site_XXXXXX") || exit 1
python3 scripts/validate_stage9_site_map.py \
 --region region/region_v1.geojson \
 --dataset-dir outputs/region_v1_map \
 --output "$RUN/site_map_audit.json"
echo "STAGE9_MAP_EXIT_CODE=$?"
echo "REPORT=$RUN/site_map_audit.json"
```

**Acceptable output (condition to original data):** `status=MAP_CRP_SPATIAL_DIAGNOSTIC_PASS_UNCERTIFIED`, `0` exit code, `crs=EPSG:32613` (current Boulder area), `crp.cluster_count=32` (current data), both finite `points.origin/destination.terrain_elevation_m`, and in all reports `native_agl_verified=false`, `flight_authorized=false`. Read the actual elevation value from the current instance; do not assume a fixed number. If any path or provenance/CRP was corrupted, `BLOCKED_SPATIAL_CONTRACT`, `2` exit code is the correct result of **invalid data rejection**, not site-stage PASS.

**Independent Identity Check:** The SHA256 tool registers files. To match the freeze identity, provide the hash value **pre-accepted and independent** with the `--expected-region-sha256` and `--expected-terrain-sha256` switches.

## Test C — Not Granting Native AGL Approval

```bash
python3 scripts/validate_stage9_site_map.py \
 --region region/region_v1.geojson \
 --dataset-dir outputs/region_v1_map \
 --vehicle-altitude-msl-m 1802 \
 --require-native-agl \
 --output "$RUN/native_required.json"
echo "STAGE9_NATIVE_EXIT_CODE=$?"
```

**Expected output when dataset is valid:** `BLOCKED_NATIVE_AGL_CONFIRMATION_UNAVAILABLE`, `2` exit, `native_agl_verified=false`, `flight_authorized=false`. `1802` height is just a test value; not the actual FCU observation. If the dataset itself is not valid, `BLOCKED_SPATIAL_CONTRACT` and `2` code will appear instead.

## Test D — Intentional Hash Error Invalid

```bash
python3 scripts/validate_stage9_site_map.py \
 --region region/region_v1.geojson \
 --dataset-dir outputs/region_v1_map \
 --expected-region-sha256 "$(printf '0%.0s' {1..64})" \
 --output "$RUN/wrong_hash.json"
echo "STAGE9_NEGATIVE_EXIT_CODE=$?"
```

Acceptable output: `BLOCKED_SPATIAL_CONTRACT`, reason `region:sha256_mismatch`, code `2`.

## Build Limit and Acceptance Definition

In the reference TAR preparation environment, `outputs/region_v1_map/*` files did not exist; therefore, the actual site execution test of the rasters **was not executed here**. `build_regional_map.py --help` was not possible in the preparation environment due to `osmnx` not being installed; this failure is not the result of the Site test or a proven map source flaw. `map_mosaic_query.py --help` and `build_crp_dataset.py --help` were executable. This step does not require a rebuild to modify data consumption conventions.

Stage-9 independent acceptance requirement: All 18 successful local test + actual audit with zero code, source identity matching freeze independent, CRS/grid/CRP compliant; **no AGL/native claim and no flight permission**. True altitude/clearance, datum vertical, MESA and ArduPilot controller verification continues to be subject to TDOC/FlightStack integrated review.
