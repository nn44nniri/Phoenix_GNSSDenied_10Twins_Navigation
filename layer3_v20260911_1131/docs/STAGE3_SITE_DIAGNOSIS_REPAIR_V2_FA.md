# Stage-3 v2 — Modification of integrated test contract with real data

## The cause is identified.

On `stage3_site_diagnosis.json` site, Climate request time equals
`2026-08-24T11:00:00` and `openmeteo_24h.csv` coverage equal
It has been `2026-10-09T12:00:00` to `2026-10-10T11:00:00`.
Therefore, `CLIMATE_TIME_OUTSIDE_FORECAST_RANGE` error is correct and safe.
MicroMetTwin quality zero and K zero for related edges.
Opening gates or building air data is prohibited.

On the other hand, the actual SARG record is equal to the key `[3,1,4]`
`VALID/Wing OK/MESA OK` is and should not expect historical `NAV_ONLY` testing
True negative key `[1,6,0]` status
It has `NOT_TRIGGERED` and `FMU_REJECTED`.

## Changes to v2

- Single fixture of integration tests (`tests/conftest.py`) test time
  Takes from *shared range all points of the real forecast file*.
  YAML production with historical epoch does not intentionally change.
- Select file with the same priority as runtime variables is found and its SHA256
  Along with the test time, the common range and number of points are recorded in the report.
- Selective override `L3_TEST_CLIMATE_TIME_UTC` only if inside the shared interval
  Be accepted; out of bounds = BLOCKED, no artificial fallback.
- SARG tests without changing the repository, SARG data or admission policy
  Matched with `[3,1,4]` true positive record and `[1,6,0]` true negative.
- Four new tests to cover valid time, false time, blank file and not
  The time overlap was added.
- The behavior of `flight_authorized=false`/fail-closed/FMUs intact.

## Installing overload without removing runtime

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
# After the stop Layer3/TDOC And they took backup From the folder Layer3
sha256sum -c 03_layer3_v20260911_1131_repaired_v2_site_fixture.tar.gz.sha256
tar -xzf 03_layer3_v20260911_1131_repaired_v2_site_fixture.tar.gz -C "$ROOT"
```

## Run site test (same terminal with env enabled)

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
L3="$ROOT/layer3_v20260911_1131"
export L3_TEST_DEPS_ROOT="$ROOT"
export TDDT_UNIT_ADAPTER_ROOT="$ROOT/TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0914"
export PYTHONPATH="$L3/src:$TDDT_UNIT_ADAPTER_ROOT/src:${PYTHONPATH:-}"
mkdir -p "$ROOT/reports/stage3"
RUN=$(mktemp -d "$ROOT/reports/stage3/v2_XXXXXX") || exit 1
cd "$L3"
python3 scripts/check_stage3_site_forecast.py --deps-root "$ROOT" --output "$RUN/forecast_fixture.json"
./scripts/test_stage3_local.sh
python3 -m pytest -q tests | tee "$RUN/full_pytest.txt"
# pipefail For reliable record status:
# in bash Before the performance pytest Order of Order set -o pipefail Run.
```

**Verified local wait in preparation environment:** 45 passed.
**Expect site after complete fix:** All tests pass and exit code is zero.
The number of new tests is 92; the number may vary as other packages change.
If Climate is valid but out-of-support, the remaining failure should not be hidden.

## Intentional negative test (no site change)

```bash
L3_TEST_CLIMATE_TIME_UTC=2026-08-24T11:00:00+00:00 \
python3 scripts/check_stage3_site_forecast.py --deps-root "$ROOT" \
 --output "$RUN/negative_outside_forecast.json"
```

On site with October forecast, acceptable output `BLOCKED_EXTERNAL`
With exit code `2`. Never count its status as dynamic PASS.

## Scope of admission

This modification only targets site tests and SARG assumption. runtime code Layer3,
Layer2, FMUs, CLIMATE Cache, SARG, K, authority/gates, and TDOC packages have not been changed.
Passing tests, flight authorization, or verification of the ArduPilot/GNSS-denied predictor.
The package must be full-suite on the site data again; in case of failure, it will be bundled
Provide with `forecast_fixture.json` and `full_pytest.txt`.
