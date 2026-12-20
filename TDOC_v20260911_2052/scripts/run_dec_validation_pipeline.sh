#!/usr/bin/env bash
# Reproduce the existing full preparation/training/Native chain, preserving history.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
source configs/environment_fixed.sh
export PYTHONUNBUFFERED=1
RUN_ID="$(date +%Y%m%d_%H%M%S)_$$"
OUTPUT="$ROOT/reports/development/revalidation/$RUN_ID"
mkdir -p "$OUTPUT"
"$PYTHON" scripts/preserve_preparation_inputs.py "$OUTPUT/inputs_before"
# The central shared-input preparation is profile independent; profile runtime
# preparation and a new accepted prior are performed immediately afterwards.
unset TDDT_PROFILE
"$PYTHON" scripts/prepare_all.py --no-install --climate-hours 24 --report "$OUTPUT/PREPARATION_REPORT.json" 2>&1 | tee "$OUTPUT/preparation.log"
scripts/prepare_dec_prototype.sh --build --refresh-assets --new-prior 2>&1 | tee "$OUTPUT/offline.log"
"$PYTHON" scripts/run_online_with_reports.py --profile dec_tddt_10twin 2>&1 | tee "$OUTPUT/online.log"
for MODE in offline online; do
    MISSION="$ROOT/reports/profiles/dec_tddt_10twin/$MODE/mission"
    "$PYTHON" scripts/validate_energy_visual_artifacts.py "$MISSION" --output "$OUTPUT/${MODE}_SOURCE_AUDIT.json"
    "$PYTHON" scripts/validate_dec_report_browser.py "$MISSION" --output "$OUTPUT/browser_$MODE"
    "$PYTHON" scripts/validate_ffd_laboratory.py "$MISSION/assets/ffd_mission_laboratory.html" --body-cases "$MISSION/ffd_diagnostics" --output "$OUTPUT/ffd_browser_$MODE"
done
printf '%s\n' "Full chain completed. Evidence: $OUTPUT"
