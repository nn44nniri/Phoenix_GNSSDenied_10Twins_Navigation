# Step 3 — Layer-3 Modification: Contract authority, timing, and snapshot

**Closed:** `03_layer3_v20260911_1131_repaired.tar.gz`  
** Base source:** `TDDT_integrated_fix_v5.tar.gz`, internal root of `TDDT_integrated_fix_v4/layer3_v20260911_1131/`.
**Domain:** Layer-3 only. The output of this step is not flight authorization, native controller certificate or GNSS-denied validation.

## Real reform

1. **L3-01 source authority:** The `src/layer3/state_authority.py` file adds an opt-in convention called `TDDT-L3-StateAuthority-v1`. The `navigation` fields of `MESA_NAV`, `execution` of `JSBSIM_PLANT` and `controller` are accepted only from `ARDUPILOT_FCU`. The producer/role/source_sha256/epoch_id/snapshot_id/time/semantic/frame/unit/certainty are mandatory. The controller state slot is reported with `UNOBSERVED`, not with dummy numbers. `controller_prediction_eligible=false` and `flight_authorized=false` remain; the source hash at this stage is **producer's claim and is not authenticated independently**.
2. **L3-02 boundary integration:** The above contract is provided only `context['layer3_state_authority_v1']` By producer Valid at the `STDAlignment.build_std` Validation and in `std.control_status.state_authority` Placement; Pathway Legacy No contract as well *Expressively* `NOT_PROVIDED` And it lacks a controller certificate. Still no producer the Native Auto Layer-3/TDOC It has not been created. To connect native It really has to be at the stage integration The same provenance the bond.
3. **L3-03 GPS authority isolation:** `canonical_state`/`shared_state` cannot overwrite `position_ned_m`, `ground_velocity_ned_m_s` and `heading_rad` derived from MESA or inject GPS/ground-truth into the MESA authority. GPS data contained in log/validation does not mean navigation without GNSS.
4. **L3-04 timestamp fail closed:** Invalid or deleted timestamp causes `gate=0` and `freshness=0`; future skew also rejects gate as before. With no metadata, we do not convert real time to reference time.
5. **L3-05 rollback/hold:** In `HOLD_LAST_SAFE` the source time of the old snapshot is not overwritten; `held_at_reference_time_s` separates register, `execution_eligible=false` and executable candidates are blanked. Past valid history is not converted to new time decision.
6. **L3-06 snapshot persistence:** `SnapshotStore.write` closes the full contents of the snapshot with SHA256 on the conventional payload in provenance and stores atomic with temporary-file+`fsync`+`os.replace`. The previous file is retained if serialization fails.** Hash is merely placed in the saved file**; `NetworkSnapshot` does not necessarily have the same field. Changing the JSON convention of previous consumers is just an additional field in provenance.

**Not changed:** FMUs, ArduPilot flight, `TDOC` adapters, SARG/CRP datasets, climate forcing, executive policy, `FINAL` and Online license. The controller model and spool in Layer-4/TDOC still require native evidence.

## Install on user Debian 13 system — no handling of existing runtime

The archive has only one `layer3_v20260911_1131/` folder. Existing files `runtime/ss_kstore.jsonl`, `runtime/setd_kstore.jsonl`, `runtime/provenance.jsonl`, `runtime/versions/` and `runtime/snapshots/` are intentionally not *inside the archive*.

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
ARCHIVE="/path/to/03_layer3_v20260911_1131_repaired.tar.gz"
# Before the extraction, All the execution Layer3/TDOC that uses this folder to stop.
tar -tzf "$ARCHIVE" | head -20
# It is better than before overlay, of the entire folder with the preservation runtime The backup is provided.
tar -czf "$HOME/layer3_before_stage3_$(date -u +%Y%m%dT%H%M%SZ).tar.gz" -C "$ROOT" layer3_v20260911_1131
# Overlay Source and Tests; from --delete Do not use.
tar -xzf "$ARCHIVE" -C "$ROOT"
cd "$ROOT/layer3_v20260911_1131"
```

**Shouldn't** replace this data with a sample or fixture due to lack of CRP/SARG. In the main system, use the actual dataset and packages you have already installed to test the dependency.

## Test A — independent, repeatable and no FlightStack

```bash
cd "$ROOT/layer3_v20260911_1131"
python3 -m pytest -q \
 tests/test_stage3_authority_and_atomicity.py \
 tests/test_future_timestamp_fail_closed.py \
 tests/test_tdoc_isolated_fmi_time_alignment.py \
 tests/test_packaging_contract.py
```

**Acceptable output:** `41 passed` and zero exit code. If `tdoc_unit_converter` was not importable:

```bash
export PYTHONPATH="$PWD/src:$ROOT/TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0914/src:${PYTHONPATH:-}"
python3 -m pytest -q tests/test_stage3_authority_and_atomicity.py tests/test_future_timestamp_fail_closed.py tests/test_tdoc_isolated_fmi_time_alignment.py tests/test_packaging_contract.py
```

Negative tests with `pytest.raises` reject stale, future, mixed epoch, wrong producer, GPS truth, missing frame/unit, false RPM and invalid time, not the whole pytest ending with unsuccessful exit.

## Test B — CLI contract state, without sending command

The `examples/stage3_state_authority_EXAMPLE_NOT_SITE_EVIDENCE.json` training file displays only the contract structure and **evidence is not the actual site**.

```bash
python3 scripts/validate_stage3_state_authority.py \
 --input examples/stage3_state_authority_EXAMPLE_NOT_SITE_EVIDENCE.json \
 --reference-time-s 10 --max-age-s 1
```

**Acceptable output:** `STATE_BINDING_DIAGNOSTIC_PASS_UNCERTIFIED`, `flight_authorized=false` and `native_controller_certified=false`. With the lack of controller and execution in the example, it should be `domains.controller.status=UNOBSERVED` and `domains.execution.status=UNOBSERVED`; do not consider either `measured` or `certified`.

Independent Negative Test:

```bash
TMP=$(mktemp)
python3 - "$TMP" <<'PYTEST'
import json,sys
p='examples/stage3_state_authority_EXAMPLE_NOT_SITE_EVIDENCE.json'
d=json.load(open(p));d['states']['navigation']['source_time_s']=0
json.dump(d,open(sys.argv[1],'w'))
PYTEST
python3 scripts/validate_stage3_state_authority.py \
 --input "$TMP" --reference-time-s 10 --max-age-s 1
RC=$?
rm -f "$TMP"
echo "NEGATIVE_EXIT_CODE=$RC"
```

**Acceptable Output:** `BLOCKED_INVALID_STATE_AUTHORITY` with `reason` containing `stale_timestamp` and `NEGATIVE_EXIT_CODE=2`. Positive output for such input is failure of safety test.

## Test C — preflight Real dependencies and all tests

Adjust the values of these variables to fit your main TDDT folders (defaults are present for root):

```bash
export TDDT_TWINS_ROOT="$ROOT/layer2_common"
export TDDT_CLIMATE_ROOT="$ROOT/climate_twin_v20260911_0922"
export TDDT_TDOC_ROOT="$ROOT/TDOC_ISO_Universal_Unit_Conversion_Standard20260824_0914"
export TDDT_SARG_PACKAGE_ROOT="$ROOT/SARG_v20260821_0945"
export TDDT_SARG_ROOT="$TDDT_SARG_PACKAGE_ROOT/generated/SARG"
export TDDT_BOULDER_ROOT="$ROOT/boulder_multilayer_map_builder_v20260814_1215"
export TDDT_MAP_ROOT="$TDDT_BOULDER_ROOT/outputs/region_v1_map"
export TDDT_CRP_ROOT="$TDDT_MAP_ROOT/CRP"
export L3_TEST_DEPS_ROOT="$ROOT"
export PYTHONPATH="$PWD/src:$TDDT_TDOC_ROOT/src:${PYTHONPATH:-}"
python3 -m layer3.cli preflight --config configs/configuration_boulder.yaml
printf 'PREFLIGHT_EXIT_CODE=%s\n' "$?"
python3 -m pytest -q tests
printf 'FULL_PYTEST_EXIT_CODE=%s\n' "$?"
```

**Acceptable output conditioned on the full installation of datasets:** `preflight` has `ok:true` and exit0; then all tests PASS and exit0. If `SARG/generated/SARG`, `Boulder/outputs/region_v1_map`, `internet_datasets/climate_twin/openmeteo_24h.csv` are not available, the `ok:false` or pytest failure is correctly considered **`BLOCKED_EXTERNAL`**; do not report it as PASS. In the compilation environment of this package, 51 tests from 87 successful test and 36 other tests failed due to the absence of the same external data.

**Note:** Even if all tests are PASS, native control verification and FINAL issuance remain the responsibility of Stage-4/TDOC.

## Test D — Real snapshot check after allowable Runtime run

For snapshot generated by the actual execution of Layer-3 (not historical snapshot), check the `provenance.snapshot_payload_sha256` field:

```bash
python3 - /path/to/runtime/snapshots/snapshot_XXXXXXXX.json <<'PYVERIFY'
import hashlib,json,sys
p=sys.argv[1]; d=json.load(open(p,encoding='utf-8'))
actual=d['provenance'].pop('snapshot_payload_sha256')
canonical=json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
assert actual==hashlib.sha256(canonical.encode('utf-8')).hexdigest()
print('SNAPSHOT_HASH_PASS')
PYVERIFY
```

**Acceptable output:** `SNAPSHOT_HASH_PASS`. Hashes for snapshots made before modification do not exist and should not be re-hashed or overwritten to pretend to be the result of this version. The simulation/UTC/transaction identity still requires registration from the producer.

## Stage Acceptance Matrix 3

| Testing | Local result | The real site/main data |
|---|---|---|
| Source/Role protection and separation of three domains | PASS | Run A/B |
| stale/future/mixed epoch/unit/frame/uncertainty/semantic rejection | PASS | Run A/B |
| Prevent shadowing navigation MESA with GPS truth | PASS | Run A |
| HOLD_LAST_SAFE without renewing timestamp or action | PASS | Run A |
| Atomic storage of snapshot and SHA | PASS | Run A/D |
| SARG/CRP/climate forwarding data | BLOCKED_EXTERNAL | Must be run C |
| True TDOC/Layer4 snapshot matching | NOT CERTIFIED | Stage-4 integration |
| native actuator/controller prediction | NOT CERTIFIED | Stage-4/TDOC |
| Online and GNSS-denied guidance | NOT AUTHORIZED | Final stages |

**Official result:** `STAGE3_SOURCE_CONTRACT_LOCAL_PASS / STAGE3_SITE_INTEGRATION_PENDING / FLIGHT_AUTHORIZED=false`.


## Modify site fixture v2

This package includes site-specific modification with explanation in `docs/STAGE3_SITE_DIAGNOSIS_REPAIR_V2_FA.md`.
Local v2 test in an independent mining environment: **45 passed**; Full site acceptance requires full pytest with simultaneous forecast.
