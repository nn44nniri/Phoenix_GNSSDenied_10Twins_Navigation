# Accurate TEP path correction in 4 Preflight

## Site Evidence

- Guard: `9 passed` / `GUARD_EXIT_CODE=0`.
- native negative: `BLOCKED_NATIVE_CONTROLLER`, exit `2` (expected).
- Full suite: `133 passed, 9 warnings`, exit `0`.
- Strict preflight: exit `2` purely due to `TDDT_TWINS_ROOT: resources/tddt_layer2/tep`.

In the main archive, the valid MESA_NAV and WingMPET TEPs are in the following separate paths:

```
resources/tddt_layer2/MESA_NAV/tep/tep.csv
resources/tddt_layer2/MESA_NAV/tep/manifest.json
resources/tddt_layer2/WingMPET/tep/tep.csv
resources/tddt_layer2/WingMPET/tep/manifest.json
```

Therefore, the shared root of `resources/tddt_layer2/tep` is not included in the Layer-2 package ** and the Layer-4 review must rely on these four actual files. This change does not mean that TEP or Dynamics content is authentic; it merely corrects the file existence convention.

## Installation of Overlay

Stop all active consumer processes Layer-4 and back up the modified files before installing. This archive contains only four main Layer-4 files (dependency.py, EXTERNAL_COMPATIBILITY.json, HOW_USAGE.md and testing) and this document; runtime, certificate bank and FMU are not included.

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
L4="$ROOT/layer4_v20260907_0608"
cd "$ROOT"
sha256sum -c 04_layer4_preflight_tep_paths_hotfix_v1.tar.gz.sha256
# Touchless Backup runtime
mkdir -p "$HOME/layer4_preflight_backup"
cp -a "$L4/src/layer4/dependency.py" "$L4/EXTERNAL_COMPATIBILITY.json" "$L4/HOW_USAGE.md" "$HOME/layer4_preflight_backup/"
# First make sure of the archive list
 tar -tzf 04_layer4_preflight_tep_paths_hotfix_v1.tar.gz
 tar -xzf 04_layer4_preflight_tep_paths_hotfix_v1.tar.gz -C "$ROOT"
```

## Check before and after correction.

```bash
ROOT="/media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/TDDT_integrated_fix_v4"
L4="$ROOT/layer4_v20260907_0608"
export TDDT_TWINS_ROOT="$ROOT/layer2_common"
export PYTHONPATH="$L4/src:${PYTHONPATH:-}"
cd "$L4"
# These four files should be from source The Original Existing; symlink Or don't make up fake data
for rel in   resources/tddt_layer2/MESA_NAV/tep/tep.csv   resources/tddt_layer2/MESA_NAV/tep/manifest.json   resources/tddt_layer2/WingMPET/tep/tep.csv   resources/tddt_layer2/WingMPET/tep/manifest.json
do test -f "$TDDT_TWINS_ROOT/$rel" || echo "MISSING: $rel"; done
python3 -m pytest -q tests/test_stage4_preflight_tep_layout.py
# Keep all other site variables as the last test.
python3 -m layer4.cli preflight --config configs/configuration_boulder.yaml --strict-external --output "$ROOT/reports/stage4/preflight_after_tep_hotfix.json"
echo "PREFLIGHT_EXIT_CODE=$?"
```

Expected output: `5 passed` and `ok=true` and `PREFLIGHT_EXIT_CODE=0` **if all four actual TEP files exist**. If one of the files is absent, Preflight should report fail-closed and `missing` report the exact file; do not generate placeholder file.

The previous set was `133 passed`. With the addition of these five tests, the site criterion is full-suite **138 passed**, subject to no change in the other tests. `PendingDeprecationWarning`'s nine-fold warnings about the rasterio matrix are independently non-blocking, but should not be confused with certificate issuance.

## Decision of status

Native guard and full source regression have been successful. Until the strict preview is passed, modified: `STAGE4_PRECHECK_LAYOUT_FIX_PENDING_SITE`. After that `STAGE4_SOURCE_AND_CONTRACTS_ACCEPTED`; still `NATIVE_CONTROLLER_CERTIFIED=false`, `FLIGHT_AUTHORIZED=false` and native pilot prediction have not been implemented.
