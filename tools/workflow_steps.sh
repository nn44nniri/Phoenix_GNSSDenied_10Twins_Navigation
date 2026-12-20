#!/usr/bin/env bash
# The commands documented in SETUP.md, with one process-local environment.
set -Eeuo pipefail
bundle="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
stage="${1:?workflow stage required}"
cd "$bundle"
unset PYTHON PYTHONPATH TDDT_PROFILE VIRTUAL_ENV
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export TDDT_BUILD_JOBS="${TDDT_BUILD_JOBS:-4}"
case "$stage" in
    datasets|prototype|offline|online) export TDDT_COMPILATION_ALLOWED=0 ;;
    *) export TDDT_COMPILATION_ALLOWED=1 ;;
esac
if [[ "$stage" == reset ]]; then
    layer6="$bundle/layer6_v20261007_1032"
    if [[ -f "$layer6/runtime/flightstack_state.json" ]]; then
        [[ -x "$bundle/.venv/bin/python" ]] || { printf 'Stop the existing Native session before resetting: bundle Python is missing.\n' >&2; exit 2; }
        PYTHONPATH="$layer6/src" "$bundle/.venv/bin/python" -B "$layer6/src/run_flightstack.py" stop
    fi
    exec "$bundle/tddt" reset
fi
source "$bundle/TDOC_v20260911_2052/configs/environment_fixed.sh"
case "$stage" in
    bootstrap)
        "$PYTHON" -m pip install --upgrade pip setuptools wheel
        if [[ -f "$bundle/requirements-tested.txt" ]]; then
            "$PYTHON" -m pip install -r "$bundle/requirements-tested.txt"
        else
          "$PYTHON" -m pip install \
          -r "$TDDT_ORCHESTRATOR_ROOT/requirements.txt" \
          -r "$TDDT_BOULDER_ROOT/requirements.txt" \
          -r "$TDDT_SARG_PACKAGE_ROOT/requirements.txt" \
          -r "$TDDT_CLIMATE_ROOT/requirements.txt" \
          -r "$TDDT_LAYER3_ROOT/requirements.txt" \
          -r "$TDDT_LAYER4_ROOT/requirements.txt" \
          -r "$TDDT_LAYER5_ROOT/requirements.txt" \
          -r "$TDDT_LAYER6_ROOT/requirements.txt" \
          -r "$TDDT_LAYER7_ROOT/requirements.txt"
        fi
        "$PYTHON" -m pip check
        ;;
    reference) "$bundle/tddt" prepare-reference-model ;;
    twins)
        # The shared dataset builders consume the canonical baseline FMUs.
        bash "$TDDT_TWINS_ROOT/scripts/build_all.sh"
        bash "$TDDT_CLIMATE_ROOT/scripts/build_fmu.sh"
        "$bundle/tddt" --profile dec_tddt_10twin dec-build
        ;;
    flightstack) bash "$bundle/tools/build_flightstack_from_source.sh" ;;
    layers) "$PYTHON" -B "$bundle/tools/compile_layers.py" ;;
    datasets)
        "$PYTHON" -B "$bundle/tools/download_magnetic_sources.py"
        cd "$TDDT_ORCHESTRATOR_ROOT"
        "$PYTHON" scripts/prepare_all.py --no-install --reuse-built-fmus --climate-hours 24 \
          --historical-start 2024-05-20 --historical-end 2025-05-20
        ;;
    prototype)
        # Bind the newly generated TEP/resources into the profile FMUs and
        # their source manifests before creating assets and Offline knowledge.
        "$PYTHON" -B "$bundle/tools/package_profile_resources.py"
        "$bundle/tddt" --profile dec_tddt_10twin dec-prepare-prototype
        ;;
    offline)
        "$TDDT_ORCHESTRATOR_ROOT/scripts/run_training_workflows.sh" \
          --profile dec_tddt_10twin --offline --offline-driver dec-model --terrain-grid-n 6
        ;;
    online)
        export TDDT_PROFILE=dec_tddt_10twin
        cd "$TDDT_ORCHESTRATOR_ROOT"
        "$PYTHON" scripts/run_online_with_reports.py --profile dec_tddt_10twin
        ;;
    *) printf 'Unknown workflow stage: %s\n' "$stage" >&2; exit 2 ;;
esac
