# Stage 8 — Climate Twin: forcing identity, time/plant alignment, wind semantics, native evidence boundary

## Result and scope of correction

The `08_climate_twin_v20260911_0922_repaired_v1_forcing_binding.tar.gz` package is a limited and consistent **overlay** on the `climate_twin_v20260911_0922`. According to 6 `problem_v1.md` section, **Deterministic failure of MicroMet FMU** and the current Native Controller prevention in Layer-4/5 have not been attributed to Climate. The goal of the stage is to close *Climate Evidence* gaps, not tampering with the FMU structure or generating new forcing.

Changes:
- `python/climate_binding.py`: fail-closed validation for actual hash forcing and FMU, common time coverage **all points**, `mission_epoch_utc + plant_elapsed_s` mapping and explicit UTC convention; control wind-*from* meteorological direction and speed conversion to NED.
- `scripts/validate_stage8_binding.py`: Read-only test, CLI with new/unoverwrite output, model/adapter winds control and, if native CSV property, value-time comparison test; **No command type MAVLink/JSBSim**.
- `tests/test_stage8_climate_binding.py`: 13 independent positive and negative testing for timestamp, model/adapter mismatch, file change without new hash, standalone CSV without definitive identity, lack of native permission and safety.
- `tests/test_fmi_ctypes.py`: Corrected the historical test that consumed empty GUID and old VR offsets; now it checks the `fmu/MicroMetTwin.fmu` itself on the site and valid variables. **No code changed in FMU.**
- `scripts/test_stage8_local.sh`: Run tests with the correct PYTHONPATH, without the need for CMake or rebuild.

Data and artifacts are intentionally **not located in TAR**: `climate_dataset/`, central pressing file `internet_datasets/`, `fmu/MicroMetTwin.fmu`, `resources/tddt_layer2/tep/`, `runtime/`, DEM files, report and build output. These files are retained on site. Overlay extraction only adds/edits the above files and documentation.

## Physical Tips and Limitations

For wind speed \(V\) with meteorological bearing **wind direction** (degree, round clock from north), wind motion vector in NED framework:

```
wind_north_m_s = -V * cos(deg_to_rad(from_deg))
wind_east_m_s  = -V * sin(deg_to_rad(from_deg))
wind_down_m_s  = 0  # the Surface Two Component Contract; Claim vertical wind is not
```

This convention follows the existing implementation of the `src/micromet.cpp`. Do not confuse it with pilot heading, wind destination or ENU axes. The tool only shows the model vector and the adapter's reported command are semantically comparable. **The `SIM_WIND_SPD/DIR applied` report is merely the readback of the MAVLink parameter, not the standalone readback of the JSBSim property.**

Even if the CSV has `simulation/sim-time-sec`, `atmosphere/wind-north-fps`, `atmosphere/wind-east-fps`, `atmosphere/wind-down-fps`, and its hash matches, the origin of the CSV cannot be verified from the file itself. In this case `native_property_readback_comparable=true` is a *diagnostic comparison with the claimed provenance*, but `native_environment_confirmed=false` and `flight_authorized=false` remain. Independent proof of the origin of JSBSim, transaction matching, and behavior of other quantities in integration is related to TDOC/FlightStack. Temperature and humidity are not injected into the plant like the wind in the current SIM_JSBSim path and should not be reported as applied.

## Install with state and hash.

**Note:** This TAR is not a replacement for the Climate base. The existing version of Stage-8 must be already installed on the site. Stop consumer services and back up editable files, then:

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
cd "$ROOT"
sha256sum -c 08_climate_twin_v20260911_0922_repaired_v1_forcing_binding.tar.gz.sha256
tar -tzf 08_climate_twin_v20260911_0922_repaired_v1_forcing_binding.tar.gz | head -30
tar -xzf 08_climate_twin_v20260911_0922_repaired_v1_forcing_binding.tar.gz -C "$ROOT"
L8="$ROOT/climate_twin_v20260911_0922"
cd "$L8"
export PYTHONPATH="$L8/python:${PYTHONPATH:-}"
```

**Avoid extracting an old bundle on this step, `--delete`, refresh forcing, TEP reconstruction, or replacing FMU.** If the site's FMU is different from the reference file, the current hash and the source of the version should be specified; this tool does not match the site's hash without permission with another hash.

## Test A — Independent set and true binary FMI

```bash
cd "$L8"
./scripts/test_stage8_local.sh
echo "STAGE8_LOCAL_EXIT_CODE=$?"
```

Expectation: `14 passed`, `STAGE8_LOCAL_CLIMATE_BOUNDARY_PASS` and `STAGE8_LOCAL_EXIT_CODE=0`. Binary FMI testing uses `fmu/MicroMetTwin.fmu` itself; neither dummy data nor rebuild.

## Test B — hash/epoch bundle with actual site forcing (diagnostic)

```bash
FORCING="$ROOT/internet_datasets/climate_twin/openmeteo_24h.csv"
FMU="$L8/fmu/MicroMetTwin.fmu"
mkdir -p "$ROOT/reports/stage8"
RUN=$(mktemp -d "$ROOT/reports/stage8/binding_XXXXXX") || exit 1

FORCING_SHA=$(sha256sum "$FORCING" | awk '{print $1}')
FMU_SHA=$(sha256sum "$FMU" | awk '{print $1}')

# This order is, Selects the first time of the current file merely as a trial time.
# It is with epoch Do not get the wrong operation. Historical files can be timezone They are not explicit.
TEST_EPOCH=$(python3 - "$FORCING" <<'PY_SITE'
import csv,sys
with open(sys.argv[1],newline='',encoding='utf-8') as f:
    row=next(csv.DictReader(f))
t=row['time']
print(t if t.endswith('Z') or '+' in t[10:] else t+'Z')
PY_SITE
)

python3 scripts/validate_stage8_binding.py \
  --forcing "$FORCING" --fmu "$FMU" \
  --forcing-sha256 "$FORCING_SHA" --fmu-sha256 "$FMU_SHA" \
  --mission-epoch "$TEST_EPOCH" --plant-time-s 0 \
  --forecast-naive-is-utc \
  --output "$RUN/forcing_binding.json"
echo "STAGE8_BINDING_EXIT_CODE=$?"
```

Acceptable output of diagnostic test: `FORCING_EPOCH_BOUND_DIAGNOSTIC_ONLY`, `point_count>=1`, `STAGE8_BINDING_EXIT_CODE=0`, `native_environment_confirmed=false`, `temperature_applied_in_jsbsim=false`, `humidity_applied_in_jsbsim=false` and `flight_authorized=false`.

**Restriction:** SHA calculated from the same file does not prove by itself that the file is the same forcing freezed in TDOC. Compare SHA separately with the hash registered in your accepted freeze/handoff. If they are not equal, consider it `BLOCKED_FORCING_IDENTITY_MISMATCH` and do not change the data.

## Test C — strict Native Confirmation (must be blocked)

```bash
python3 scripts/validate_stage8_binding.py \
  --forcing "$FORCING" --fmu "$FMU" \
  --forcing-sha256 "$FORCING_SHA" --fmu-sha256 "$FMU_SHA" \
  --mission-epoch "$TEST_EPOCH" --plant-time-s 0 \
  --forecast-naive-is-utc --require-native \
  --output "$RUN/native_required.json"
echo "NATIVE_REQUIRED_EXIT_CODE=$?"
```

**Correct Output:** `status=BLOCKED_NATIVE_CONFIRMATION_UNAVAILABLE`, exit code `2`, `native_environment_confirmed=false` and `flight_authorized=false`. No access path to ArduPilot is opened.

## Test D — Historical request outside of the forecast (must be blocked)

```bash
python3 scripts/validate_stage8_binding.py \
  --forcing "$FORCING" --fmu "$FMU" \
  --forcing-sha256 "$FORCING_SHA" --fmu-sha256 "$FMU_SHA" \
  --mission-epoch '2026-08-24T11:00:00Z' --plant-time-s 0 \
  --forecast-naive-is-utc \
  --output "$RUN/out_of_range.json"
echo "OLD_EPOCH_EXIT_CODE=$?"
```

On the forecast of the site with the interval of October 2026: `BLOCKED_INVALID_CLIMATE_BINDING`, `reason=mission_time_outside_shared_forecast_window`, exit `2` and no data changes. If the site's forecast is for August, this date is not intentionally out of the window; for a negative test, choose a date definitely outside of its coverage.

## E test — wind model analogy and adapter

If you have **two real data both identity and time**, add `--model-wind-speed-ms/--model-wind-from-deg` and `--adapter-wind-speed-ms/--adapter-wind-from-deg` with the actually observed values. For positive mode, `wind_model_adapter_comparable=true` but `native_environment_confirmed=false` is expected. Mismatch over `--wind-tolerance-ms` with exit `2` should be rejected.

If you have a true native JSBSim CSV property with the columns listed above, add `--native-csv FILE --native-csv-sha256 HASH --native-time-tolerance-s 0.05`. **This is just a comparison of declared properties and does not claim read authentication or full environment execution.** The runtime process of this step does not generate any new CSVs from JSBSim.

## Status of Tests and Admission Path

In the full basic Climate environment (without central site forcing): `14 passed`; extracted in minimal overlay that does not carry an additional old test: `13 passed`. Both runs are successful. The archive and SHA256 are confirmed. The site test (A/B/C/D) has not yet been executed. The `STAGE8_LOCAL_SOURCE_PASS` + `STAGE8_SITE_BINDING_DIAGNOSTIC_PASS` criterion after the site test can stabilize the packet within the scope of independent contracts. Even after this acceptance, Native Environment Confirmation and Controller Prediction should not be certified to provide both identity and timed execution of FF and JSBSim.
