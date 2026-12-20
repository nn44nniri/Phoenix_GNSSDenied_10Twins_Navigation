#!/usr/bin/env bash
# Reuse the existing TDOC pipeline. No reset, network refresh or FlightStack build.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source "$ROOT/configs/environment_fixed.sh"
build=false
refresh_assets=false
new_prior=false
training_source=""
for option in "$@"; do
    case "$option" in
        --source=*) training_source="${option#--source=}" ;;
        --build) build=true ;;
        --refresh-assets) refresh_assets=true ;;
        --new-prior) new_prior=true ;;
        --help) printf '%s\n' 'Usage: prepare_dec_prototype.sh [--build] [--refresh-assets] [--new-prior] [--source=/absolute/path/to/native]' 'Default: reuse compatible artifacts/prior. --new-prior archives all current profile runtime/reports before a fresh full-mission independent ten-twin model-training run.'; exit 0 ;;
        *) printf 'Unknown option: %s\n' "$option" >&2; exit 2 ;;
    esac
done
export TDDT_PROFILE=dec_tddt_10twin
cd "$ROOT"
if "$build"; then
    "$PYTHON" -m tddt_tdoc.cli --config configs/tdoc.yaml --profile "$TDDT_PROFILE" dec-build
fi
if "$refresh_assets" || [[ ! -f runtime/profiles/$TDDT_PROFILE/prototype/assets_latest.json ]]; then
    "$PYTHON" -m tddt_tdoc.cli --config configs/tdoc.yaml --profile "$TDDT_PROFILE" dec-prepare-prototype
fi
if "$new_prior"; then
    "$PYTHON" - <<'PY'
from datetime import datetime, timezone
from pathlib import Path
import shutil, uuid
from tddt_tdoc.config import TDOCConfig
c=TDOCConfig.from_yaml('configs/tdoc.yaml',profile='dec_tddt_10twin')
archive=c.reports_root/'archives'/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid.uuid4().hex[:8])
archive.mkdir(parents=True,exist_ok=False)
# Archive small active metadata and store once. Immutable run directories stay
# at their original paths so report/dataset source manifests remain resolvable.
if c.runtime_root.exists():shutil.copytree(c.runtime_root,archive/'runtime_before',symlinks=True)
store=c.path_value('TDDT_LAYER5_KSTORE_ROOT')
if store.exists():store.rename(archive/'previous_active_kstore')
offline=c.reports_root/'offline'
if offline.exists():
    saved=archive/'previous_active_offline_reports';saved.mkdir()
    for item in offline.iterdir():
        if item.is_symlink() and item.exists():
            (saved/item.name).symlink_to(item.resolve(),target_is_directory=item.is_dir())
        elif item.is_file():shutil.copy2(item,saved/item.name)
    if (offline/'runs').exists():(saved/'runs').symlink_to((offline/'runs').resolve(),target_is_directory=True)
for mode in ('online',):
    for name in ('latest','mission','evidence'):
        target=c.reports_root/mode/name
        if target.exists():(archive/(mode+'_'+name)).symlink_to(target.resolve(),target_is_directory=True)
print('Preserved profile runtime/reports:',archive,flush=True)
PY
    training_args=(--profile "$TDDT_PROFILE" --offline --offline-driver dec-model --terrain-grid-n 6)
    if [[ -n "$training_source" ]]; then training_args+=(--offline-replay-source "$training_source"); fi
    "$ROOT/scripts/run_training_workflows.sh" "${training_args[@]}"
fi
"$PYTHON" - <<'PY'
import json
from tddt_tdoc.config import TDOCConfig
from tddt_tdoc.knowledge_handoff import OfflineKnowledgeHandoff
c=TDOCConfig.from_yaml('configs/tdoc.yaml',profile='dec_tddt_10twin')
gate=OfflineKnowledgeHandoff(c.runtime_root,config=c).validate_online_start()
print(json.dumps({k:gate.get(k) for k in ('ok','status','reason','manifest_path')},indent=2))
if not gate.get('ok'):raise SystemExit('Compatible prior required: rerun with --new-prior after inspecting the diagnostic above.')
PY
