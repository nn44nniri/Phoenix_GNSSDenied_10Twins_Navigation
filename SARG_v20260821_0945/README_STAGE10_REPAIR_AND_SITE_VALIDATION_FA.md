# Stage-10 — Contract Modification of SARG v2, without restructuring accepted knowledge

**Closed version:** `10_SARG_v20260821_0945_repaired_v1_reference_integrity.tar.gz`  
**Target folder:** `SARG_v20260821_0945/` at root `TDDT_integrated_fix_v4`  
**Review source:** Section "12. SARG" of the `problem_v1.md` document and the SARG v2.1.0 source available in the `TDDT_integrated_fix_v5.tar.gz` bundle.

## 1. Issue status and true realm of correction

In `problem_v1.md`, a direct failure in SARG is *not verified* as the cause of flight failure. It demands schema/version/provenance validation, area and endpoint matching, mission phase coverage, and no reference injection to current state navigation. Never rebuild SARG-generated references to fix the controller gate.

In the existing source, two independent and repeatable errors were identified:

1. `SARGSelector._validate_loaded_contract()` only controlled the uniqueness of the key and offset. Displacement of two valid `row_offset` or difference of `record_id` could have resulted in the wrong reference retrieval; this is now fail-closed.
2. `schemas/sarg_pattern.schema.json` required `SAFE_REFERENCE` status, but `builder.py` actually writes `FMI_VALID` and `FMI_CONDITIONAL`. The schema was modified with source output, **not with dataset manipulation**.

In addition, a new API **optional and reference-only** `SARGSelector.select_reference(regime_id, phase_id, crp_id)` was added. Only `record_status` zero/one records (`VALID`/`VALID_LOW_CONF`) with Wing/MESA OK, `phase_used=1` and finite confidence can receive `reference_admissible=true`; this value is not **flight/FINAL/online permission**. `FLIGHT_ONLY`, `NAV_ONLY`, `NOT_TRIGGERED` and the rest remain only diagnostic. This method does not guess regime or do fallback between regulations. The previous `select()`/`select_candidates()` have been retained for older consumers, but their output is not executable admission.

The read-only independent point controls records, index, patterns, metadata, CRP catalog, `region_v1.geojson`, projection identity, and SARG-provenance. For this point, generated files are read from the **available path of the site**; the dummy data generated in the unit test is not transmitted to the site.

**Still Out-of-Domain:** Evaluation of the ArduPilot controller model, Native FF issuance, final selection of Layer-5, Climate environment authentication in JSBSim, retraining, sensor telemetry origin, and GNSS-denied functionality in flight. SARG-reference is neither measurement nor current state navigation.

## 2. Package Content

Only source/test/script/README/manifest files that have been changed; `generated/SARG`, `runtime`, `reports`, FMU, CRP, TEP, KStore **are not in the archive**. Extracting is an overlay. The original SARG `BUILD_FILES.sha256` remains a pre-modified historical index; for changed files use the new Stage-10 package manifest and checksum and do not generalize it to the SARG rebuild certificate.

## 3. Install on Debian 13 with retained generated SARG

Before installing, Python SARG users stop and back up the target source. In the example below, the variable `ARCHIVE` points to the actual location of the downloaded file:

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
SARG="$ROOT/SARG_v20260821_0945"
ARCHIVE="/path/to/10_SARG_v20260821_0945_repaired_v1_reference_integrity.tar.gz"
cd "$(dirname "$ARCHIVE")"
sha256sum -c "$(basename "$ARCHIVE").sha256"
# Existing source backup; the Data Center generated It is not changed
mkdir -p "$HOME/SARG_stage10_before"
cp -a "$SARG/sarg_builder/selector.py" "$SARG/schemas/sarg_pattern.schema.json" "$HOME/SARG_stage10_before/"
tar -tzf "$ARCHIVE" | head -30
tar -xzf "$ARCHIVE" -C "$ROOT"
cd "$SARG"
export PYTHONPATH="$SARG:${PYTHONPATH:-}"
```

## 4. Test A — local regression and negative

```bash
./scripts/test_stage10_local.sh
echo "STAGE10_LOCAL_EXIT_CODE=$?"
```

**Verified local expectation:** `46 passed`, `STAGE10_LOCAL_REFERENCE_CONTRACT_PASS`, and exit0. This test includes index displacement, change record_id, invalid phase/CRP, inconsistent source-hash, wrong region hash, unauthorized record_status, and fake trust injection. Data from this unit test are generated only in `tmp_path`.

## 5. Test B — Real audit 1920 record SARG and 32 CRP site

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
SARG="$ROOT/SARG_v20260821_0945"
DATA="$SARG/generated/SARG"
CRP="$ROOT/boulder_multilayer_map_builder_v20260814_1215/outputs/region_v1_map/CRP/crp_cluster_catalog.csv"
REGION="$SARG/region/region_v1.geojson"
mkdir -p "$ROOT/reports/stage10"
RUN=$(mktemp -d "$ROOT/reports/stage10/site_XXXXXX") || exit 1
cd "$SARG"
export PYTHONPATH="$SARG:${PYTHONPATH:-}"
python3 scripts/validate_stage10_site_sarg.py \
  --dataset-dir "$DATA" \
  --region "$REGION" \
  --crp-catalog "$CRP" \
  --expected-records 1920 \
  --expected-region-sha256 2a3c9342c84cf8d10ea58803714c4d4ca30cb5b1f76dc518aa9de0740592eec6 \
  --output "$RUN/sarg_audit.json"
echo "SARG_AUDIT_EXIT_CODE=$?"
```

**Acceptable output subject to site accuracy:** `SARG_REFERENCE_CONTRACT_DIAGNOSTIC_PASS_UNCERTIFIED`, `record_count=1920`, `pattern_count=1920`, `crp_count=32`, `regime_count=10`, `phase_count=6`, `index_validated=true`, `flight_authorized=false`, exit0. The SHA value of the region comes from the accepted Stage-9 test; do not replace it with another hash unless an independent freeze version allows this.

In this test, the `source_fmu_hash_binding_checked=false` should remain; matching the current generation FMU with the FMUs used at SARG construction time has not yet been tested.

## 6. Test C — Matching current FMU source to SARG registered origin

```bash
python3 scripts/validate_stage10_site_sarg.py \
  --dataset-dir "$DATA" --region "$REGION" --crp-catalog "$CRP" \
  --twins-root "$ROOT/layer2_common" \
  --expected-records 1920 \
  --output "$RUN/sarg_source_hashes.json"
echo "SARG_SOURCE_EXIT_CODE=$?"
```

**Two possible valid results:**

- If the binaries are really identical to the origin of the SARG generation: `SARG_REFERENCE_CONTRACT_DIAGNOSTIC_PASS_UNCERTIFIED`, `source_fmu_hash_binding_checked=true`, exit0.
- If Stage-2 FMU has been modified after SARG production: `BLOCKED_SARG_REFERENCE_CONTRACT`, reason for `native_source_hash_mismatch:wingmpet_fmu` or `mesa_nav_fmu`, exit2. **This failure is a sign of genuine interoperability; it does not allow automatic reconstruction, metadata forgery, copy the old FMU, or delete the gate.**Resolving dependency requires an independent freeze/cross-version proof decision.

This comparison matches the previous SARG evidence with the current model; even exit0 does not mean native controller readiness.

## 7. Test D — Intentional negative output without changing any data

```bash
python3 scripts/validate_stage10_site_sarg.py \
  --dataset-dir "$DATA" --region "$REGION" --crp-catalog "$CRP" \
  --expected-region-sha256 "$(printf '0%.0s' {1..64})" \
  --output "$RUN/wrong_hash.json"
echo "NEGATIVE_EXIT_CODE=$?"
```

**Expected Output:** `BLOCKED_SARG_REFERENCE_CONTRACT`, reason `region:independent_sha256_mismatch`, exit2. This rejection is the result of **correct** negative test.

## 8. Stage acceptance criterion 10

| Exam | The result of acceptance |
|---|---|
| Implementation of the SARG unit | `46 passed`, exit0 |
| Actual record audit/index/phase/CRP/region | 1920 record, 32 cluster, pass or **REPORT REAL blocker** |
| Version and FMU identity | Real match or fail-closed with explicit blocker; never fake metadata |
| The Negative Hash Test | `BLOCKED_SARG_REFERENCE_CONTRACT`, exit2 |
| auto-fallback between regimes | Banned |
| conversion SARG reference→MESA current state | Banned |
| native_controller_certified / flight_authorized | `false` |

In the preparation environment, the unified archive of reference **does not carry the `generated/SARG/` folder**; therefore, the actual site test has not been executed and the existence/match hash of the current model is not claimed. The new point uses actual site data and does not change them.

**Delivery Status:** `STAGE10_SOURCE_LOCAL_PASS / STAGE10_SITE_AUDIT_PENDING / FLIGHT_AUTHORIZED=false`. After viewing A/B/C/D outputs, SARG limit acceptance and transition to the next step are determined.
