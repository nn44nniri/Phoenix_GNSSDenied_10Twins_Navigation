#!/usr/bin/env bash
# Editable Phoenix ten-twin pipeline. Change switches or commands in THIS file.
set -Eeuo pipefail

# ===== EDIT HERE: 1 = run, 0 = skip =====
RUN_RESET=0                  # Preserve learned state. Set 1 only for a fresh start.
RUN_BOOTSTRAP=1              # Create environment and install Python requirements.
RUN_REFERENCE=1              # Source-defined Layer4 reference model.
RUN_TWINS=1                  # Canonical FMUs and all ten profile FMUs.
RUN_FLIGHTSTACK=1            # ArduPlane/JSBSim source builds and Native dependencies.
RUN_LAYERS=1                 # First-party Python compilation/import checks.
RUN_DATASETS=1               # Internet sources and dataset construction.
RUN_PROTOTYPE=1              # Resource packaging; no new compilation.
RUN_OFFLINE=1                # Independent Offline training AND its reports.
RUN_ONLINE=1                 # Full Native Online guidance AND its reports.
RUN_RESET_AFTER=0            # Final cleanup; externally saved reports survive.

# ===== EDIT HERE: stage parameters =====
PROFILE=dec_tddt_10twin
BUILD_JOBS=4
CLIMATE_HOURS=24
HISTORICAL_START=2024-05-20
HISTORICAL_END=2025-05-20
TERRAIN_GRID_N=6

# Complete sequential invocations; no rebuild/download/reset BETWEEN repeats.
OFFLINE_RUNS=1
ONLINE_RUNS=3
ONLINE_RETRIES=2             # Extra attempts for transient incomplete SITL missions.
CONTINUE_ONLINE_FAILURE=1    # Try remaining Online runs; batch still returns FAIL.
SAVE_RUN_REPORTS=1           # Keep full run trees outside the reset boundary.

# ===== EDIT HERE: the actual commands for each numbered stage =====
# 1. Full reset: stop only the recorded Native session owned by this bundle.
# This function is also used by the optional final reset.
stage_reset() {
    local layer6="$bundle_dir/layer6_v20261007_1032"
    if [[ -f "$layer6/runtime/flightstack_state.json" ]]; then
        [[ -x "$bundle_dir/.venv/bin/python" ]] || {
            printf 'Stop the recorded Native session before reset: bundle Python is missing.\n' >&2
            return 2
        }
        PYTHONPATH="$layer6/src" "$bundle_dir/.venv/bin/python" -B "$layer6/src/run_flightstack.py" stop
    fi
    "$bootstrap_python" -B "$bundle_dir/tools/reset_bundle.py"
}

# 2. Python requirements. System prerequisites are listed in SETUP.md.
stage_bootstrap() {
    "$PYTHON" -m pip install --upgrade pip setuptools wheel
    if [[ -f "$bundle_dir/requirements-tested.txt" ]]; then
        "$PYTHON" -m pip install -r "$bundle_dir/requirements-tested.txt"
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
}

# 3. Materialize the original source-defined qLPV; no learned model is restored.
stage_reference() {
    "$PYTHON" -B "$bundle_dir/layer4_v20260907_0608/scripts/build_reference_qlpv.py"
}

# 4. Compile the baseline inputs and all DT1-DT10 profile FMUs.
stage_twins() {
    bash "$TDDT_TWINS_ROOT/scripts/build_all.sh"
    bash "$TDDT_CLIMATE_ROOT/scripts/build_fmu.sh"
    "$PYTHON" -B -m tddt_tdoc.cli --config "$TDDT_ORCHESTRATOR_ROOT/configs/tdoc.yaml" \
        --profile "$PROFILE" dec-build
}

# 5. Compile ArduPlane and JSBSim; install Native adapter/controller dependencies.
stage_flightstack() {
    bash "$bundle_dir/tools/build_flightstack_from_source.sh"
}

# 6. Compile/check the first-party Python layers before downloading data.
stage_layers() {
    "$PYTHON" -B "$bundle_dir/tools/compile_layers.py"
}

# 7. Download actual environmental sources and construct datasets.
stage_datasets() {
    "$PYTHON" -B "$bundle_dir/tools/download_magnetic_sources.py"
    cd "$TDDT_ORCHESTRATOR_ROOT"
    "$PYTHON" -B scripts/prepare_all.py --no-install --reuse-built-fmus \
        --climate-hours "$CLIMATE_HOURS" \
        --historical-start "$HISTORICAL_START" --historical-end "$HISTORICAL_END"
}

# 8. Package fresh resources into precompiled libraries; prepare prototype data.
stage_prototype() {
    "$PYTHON" -B "$bundle_dir/tools/package_profile_resources.py"
    "$PYTHON" -B -m tddt_tdoc.cli --config "$TDDT_ORCHESTRATOR_ROOT/configs/tdoc.yaml" \
        --profile "$PROFILE" dec-prepare-prototype
}

# 9. Independent Offline training; this command also produces Offline reports.
stage_offline_once() {
    "$TDDT_ORCHESTRATOR_ROOT/scripts/run_training_workflows.sh" \
        --profile "$PROFILE" --offline --offline-driver dec-model \
        --terrain-grid-n "$TERRAIN_GRID_N"
}

stage_offline() {
    repeat_stage offline "$OFFLINE_RUNS" stage_offline_once 0
}

# 10. Full Online guidance and Online reports. Edit this command here if needed.
stage_online_once() {
    export TDDT_PROFILE="$PROFILE"
    cd "$TDDT_ORCHESTRATOR_ROOT"
    "$PYTHON" -B scripts/run_online_with_reports.py --profile "$PROFILE"
}

stage_online() {
    repeat_stage online "$ONLINE_RUNS" stage_online_once "$CONTINUE_ONLINE_FAILURE"
}

# Complete report generation before the next attempt. Save full run trees,
# not only latest aliases. A failed archive stops the batch.
repeat_stage() {
    local stage="$1" count="$2" command="$3" continue_failures="$4"
    local iteration attempt token code failure=0 retries=0
    local base="$TDDT_ORCHESTRATOR_ROOT/reports/profiles/$PROFILE/$stage"
    local records="$bundle_dir/tools/pipeline_run_records.py"
    if [[ "$stage" == online ]]; then retries=$ONLINE_RETRIES; fi
    for (( iteration=1; iteration<=count; iteration++ )); do
        for (( attempt=1; attempt<=retries+1; attempt++ )); do
            printf -v token '%s_%03d' "$stage" "$iteration"
            if (( attempt>1 )); then printf -v token '%s_retry_%03d' "$token" "$((attempt-1))"; fi
            printf '[%s %s/%s, attempt %s] START\n' "$stage" "$iteration" "$count" "$attempt"
            "$bootstrap_python" -B "$records" begin --logs "$log_dir" --base "$base" \
                --stage "$stage" --iteration "$iteration" --total "$count" --attempt "$attempt"
            # Each invocation retains fail-fast inside the actual stage command.
            set +e
            ( set -Eeuo pipefail; "$command" ) 2>&1 | tee "$log_dir/$token.log"
            code=$?
            set -e
            "$bootstrap_python" -B "$records" end --logs "$log_dir" --base "$base" \
                --stage "$stage" --iteration "$iteration" --total "$count" --attempt "$attempt" \
                --code "$code" --archive "$SAVE_RUN_REPORTS"
            if (( code == 0 )); then break; fi
            if (( failure == 0 )); then failure=$code; fi
            if (( continue_failures == 0 )); then return "$code"; fi
            if (( attempt<=retries )) && [[ -f "$log_dir/$token.log.retryable" ]]; then
                printf '[%s %s/%s] Retrying incomplete mission after transient failure; previous report and knowledge saved.\n' "$stage" "$iteration" "$count"
            else
                printf '[%s %s/%s] Continuing after FAIL because CONTINUE_ONLINE_FAILURE=1; previous knowledge is retained.\n' "$stage" "$iteration" "$count"
                break
            fi
        done
    done
    return "$failure"
}

# 11. Optional final reset. Edit this body independently of the initial reset.
# The default reuses the same ownership-aware full-reset implementation above.
stage_final_reset() {
    stage_reset
}

# ===== Execution support: flags above control the fixed, dependency-aware order =====
# Keep every compilation stage BEFORE datasets. Disabled stages are not restored
# automatically: downstream stages must find valid products from earlier runs.
STAGES=(reset bootstrap reference twins flightstack layers datasets prototype offline online)
declare -A SWITCH=( [reset]=RUN_RESET [bootstrap]=RUN_BOOTSTRAP
    [reference]=RUN_REFERENCE [twins]=RUN_TWINS [flightstack]=RUN_FLIGHTSTACK
    [layers]=RUN_LAYERS [datasets]=RUN_DATASETS [prototype]=RUN_PROTOTYPE
    [offline]=RUN_OFFLINE [online]=RUN_ONLINE )

usage() {
    cat <<'HELP'
Usage: ./run_all.sh [options]
Edit RUN_* switches (1=run, 0=skip) and stage_* commands near the top of this file.
  --dry-run          Show enabled/skipped stages AND their command bodies; no changes
  --from STAGE       Disable stages before STAGE
  --through STAGE    Disable stages after STAGE
  --skip STAGE       Disable one stage; repeat as needed
  --offline-runs N   Complete Offline training/report invocations (OFFLINE_RUNS)
  --online-runs N    Complete Online guidance/report invocations (ONLINE_RUNS)
  --reset-after      Enable final factory cleanup, even after failure
  --no-reset-after   Disable final cleanup, overriding RUN_RESET_AFTER
  --logs-dir PATH    New external directory for logs AND preserved full reports
  --help             Show this help without installing dependencies
Stages: reset bootstrap reference twins flightstack layers datasets prototype offline online
Runs only stages enabled by RUN_* switches; --from/--through do not enable them.
Per-run reports are saved externally. Initial reset deletes old in-bundle products.
Set CONTINUE_ONLINE_FAILURE=0 to stop at the first Online failure; otherwise all
requested iterations run and any failure makes the overall batch FAIL.
ONLINE_RETRIES controls additional attempts after identified transient incomplete
SITL missions. Every retry retains a separate report and status.
To reuse an accepted Offline handoff for Online, use --from online and keep its
model, data, configuration and forcing unchanged. See SETUP.md for prerequisites.
HELP
}

stage_index() {
    local i
    for i in "${!STAGES[@]}"; do
        if [[ "${STAGES[$i]}" == "$1" ]]; then printf '%s\n' "$i"; return 0; fi
    done
    printf 'Unknown stage: %s\n' "$1" >&2
    return 2
}

# Each stage gets a fresh environment. Reset never creates a virtual environment.
prepare_environment() {
    local name
    for name in ${!TDDT_@}; do unset "$name"; done
    unset PYTHON PYTHONPATH VIRTUAL_ENV GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE
    export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
    export TDDT_BOOTSTRAP_PYTHON="$bootstrap_python" TDDT_BUILD_JOBS="$BUILD_JOBS"
    case "$1" in
        datasets|prototype|offline|online) export TDDT_COMPILATION_ALLOWED=0 ;;
        *) export TDDT_COMPILATION_ALLOWED=1 ;;
    esac
    case "$1" in
        reset|final_reset) ;;
        *) source "$bundle_dir/TDOC_v20260911_2052/configs/environment_fixed.sh" ;;
    esac
}

# Catch a renamed folder/manifest mismatch before reset, installation or downloads.
# This is the same identity requirement enforced by Offline/Online provenance.
validate_release_identity() {
    "$bootstrap_python" -B - "$bundle_dir" <<'PYIDENTITY'
import json,sys
from pathlib import Path
root=Path(sys.argv[1])
try:
    names={name:json.loads((root/name).read_text())['release']
           for name in ('MANIFEST.json','PROVENANCE_POLICY.json')}
except (OSError,ValueError,KeyError,TypeError) as error:
    raise SystemExit('Cannot read bundle release identity: '+str(error))
if any(value!=root.name for value in names.values()):
    raise SystemExit('Release identity mismatch before execution: folder='+root.name+
                     ', '+', '.join(f'{name}={value}' for name,value in names.items())+
                     '. Align the release fields with the bundle folder name.')
PYIDENTITY
}

write_result() {
    "$bootstrap_python" -B - "$log_dir" "$bundle_dir" "$1" "$2" "${selected_stages[*]}" <<'PYRESULT'
import json,sys
from pathlib import Path
out,root,status,code,selected=sys.argv[1:]
p=Path(out);events=[]
for line in (p/'stages.tsv').read_text().splitlines():
    name,state,rc,elapsed=line.split('\t')
    events.append({'stage':name,'status':state,'returncode':int(rc),'elapsed_s':int(elapsed),'log':str(p/(name+'.log')) if state!='SKIPPED' else None})
requested=selected.split();seen={e['stage'] for e in events}
result={'schema':'phoenix-editable-shell-workflow-v1','bundle':root,'status':status,
        'returncode':int(code),'requested_stages':requested,
        'results':[e for e in events if e['stage']!='final_reset'],
        'blocked_stages':[s for s in requested if s not in seen] if status in ('FAIL','INTERRUPTED') else []}
cleanup=next((e for e in events if e['stage']=='final_reset'),None)
if cleanup:result['final_reset']=cleanup
repeated=p/'REPEATED_RUNS.json'
if repeated.exists():
    result['repeated_runs']=json.loads(repeated.read_text())['runs']
    result['report_index']=str(p/'RUN_REPORTS.html')
tmp=p/'RESULT.json.tmp';tmp.write_text(json.dumps(result,indent=2)+'\n');tmp.replace(p/'RESULT.json')
PYRESULT
}

run_stage() {
    local name="$1" function_name="$2" code
    current_stage="$name"; current_started=$SECONDS
    printf '[%s] START\n' "$name"
    (
        set -Eeuo pipefail
        cd -- "$bundle_dir"
        prepare_environment "$name"
        "$function_name"
    ) 2>&1 | tee "$log_dir/$name.log"
    code=$?
    if (( code != 0 )); then return "$code"; fi
    printf '%s\tPASS\t0\t%s\n' "$name" "$((SECONDS-current_started))" >> "$log_dir/stages.tsv"
    current_stage=''
    printf '[%s] PASS\n' "$name"
    write_result RUNNING 0
}

finish() {
    local code="$1" cleanup_code=0 state=PASS
    trap - EXIT INT TERM
    set +e
    if (( code != 0 )) && [[ -n "$current_stage" ]]; then
        printf '%s\tFAIL\t%s\t%s\n' "$current_stage" "$code" "$((SECONDS-current_started))" >> "$log_dir/stages.tsv"
        printf '[%s] FAIL exit=%s\n' "$current_stage" "$code" >&2
    fi
    if (( RUN_RESET_AFTER == 1 )); then
        run_stage final_reset stage_final_reset
        cleanup_code=$?
        if (( cleanup_code != 0 )); then
            printf 'final_reset\tFAIL\t%s\t%s\n' "$cleanup_code" "$((SECONDS-current_started))" >> "$log_dir/stages.tsv"
            if (( code == 0 )); then code=$cleanup_code; fi
        fi
    fi
    if (( code == 130 || code == 143 )); then state=INTERRUPTED
    elif (( code != 0 )); then state=FAIL; fi
    write_result "$state" "$code"
    cleanup_code=$?
    if (( code == 0 && cleanup_code != 0 )); then code=$cleanup_code; fi
    if [[ -f "$log_dir/RUN_REPORTS.html" ]]; then printf 'All run reports: %s/RUN_REPORTS.html\n' "$log_dir"; fi
    printf 'Workflow result: %s | %s/RESULT.json\n' "$state" "$log_dir"
    exit "$code"
}

main() {
    bundle_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
    local first=0 last=$((${#STAGES[@]}-1)) dry_run=0 supplied_logs='' arg i stage flag
    while (( $# )); do
        arg="$1"; shift
        case "$arg" in
            --help|-h) usage; return 0 ;;
            --dry-run) dry_run=1 ;;
            --reset-after) RUN_RESET_AFTER=1 ;;
            --no-reset-after) RUN_RESET_AFTER=0 ;;
            --from|--through|--skip|--logs-dir|--offline-runs|--online-runs)
                (( $# )) || { printf 'Missing value for %s\n' "$arg" >&2; return 2; }
                case "$arg" in
                    --from) first=$(stage_index "$1") ;;
                    --through) last=$(stage_index "$1") ;;
                    --skip) flag="${SWITCH[$1]:-}"; [[ -n "$flag" ]] || { printf 'Unknown stage: %s\n' "$1" >&2; return 2; }; printf -v "$flag" '%s' 0 ;;
                    --logs-dir) supplied_logs="$1" ;;
                    --offline-runs) OFFLINE_RUNS="$1" ;;
                    --online-runs) ONLINE_RUNS="$1" ;;
                esac
                shift ;;
            *) printf 'Unknown option: %s\n' "$arg" >&2; usage >&2; return 2 ;;
        esac
    done
    (( first <= last )) || { printf '%s\n' '--from must precede --through' >&2; return 2; }
    selected_stages=()
    for flag in "${SWITCH[@]}" RUN_RESET_AFTER CONTINUE_ONLINE_FAILURE SAVE_RUN_REPORTS; do
        [[ "${!flag}" == 0 || "${!flag}" == 1 ]] || { printf '%s must be 0 or 1\n' "$flag" >&2; return 2; }
    done
    [[ "$ONLINE_RETRIES" =~ ^[0-9]+$ ]] || { printf 'ONLINE_RETRIES must be a nonnegative integer\n' >&2; return 2; }
    for flag in OFFLINE_RUNS ONLINE_RUNS; do
        [[ "${!flag}" =~ ^[1-9][0-9]*$ ]] || { printf '%s must be a positive integer\n' "$flag" >&2; return 2; }
    done
    for i in "${!STAGES[@]}"; do
        stage="${STAGES[$i]}"; flag="${SWITCH[$stage]}"
        if (( i < first || i > last )); then printf -v "$flag" '%s' 0; fi
        if [[ "${!flag}" == 1 ]]; then selected_stages+=("$stage"); fi
    done
    if (( dry_run )); then
        printf '[COUNTS] offline=%s online=%s continue_online_failure=%s save_reports=%s online_retries=%s\n' \
            "$OFFLINE_RUNS" "$ONLINE_RUNS" "$CONTINUE_ONLINE_FAILURE" "$SAVE_RUN_REPORTS" "$ONLINE_RETRIES"
        for stage in "${STAGES[@]}"; do
            flag="${SWITCH[$stage]}"
            if [[ "${!flag}" == 1 ]]; then
                printf '\n[PLAN] %s\n' "$stage"
                declare -f "stage_$stage"
                case "$stage" in offline|online) declare -f "stage_${stage}_once" ;; esac
            else printf '[SKIP] %s\n' "$stage"; fi
        done
        printf '\n[FINAL_RESET] %s (1=enabled, 0=disabled)\n' "$RUN_RESET_AFTER"
        return 0
    fi
    bootstrap_python="$(python3 -B -c 'from pathlib import Path; import sys; print(Path(sys.executable).resolve())')"
    if (( RUN_OFFLINE == 1 || RUN_ONLINE == 1 )); then validate_release_identity; fi
    # Resolve logs before any reset. Logs must survive both initial/final cleanup.
    log_dir="$("$bootstrap_python" -B - "$bundle_dir" "$supplied_logs" <<'PYLOGS'
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import os,sys
root=Path(sys.argv[1]);arg=sys.argv[2]
p=Path(arg).resolve() if arg else root.parent/'_validation'/root.name/(datetime.now(ZoneInfo('America/Toronto')).strftime('%Y%m%d_%H%M%S')+'_'+str(os.getppid()))
if p==root or p.is_relative_to(root):raise SystemExit('Logs must remain outside the bundle')
if p.exists():raise SystemExit('Log directory must be new: '+str(p))
print(p)
PYLOGS
)"
    mkdir -p -- "$(dirname -- "$log_dir")"
    mkdir -- "$log_dir"
    : > "$log_dir/stages.tsv"
    current_stage=''; current_started=$SECONDS
    trap 'finish "$?"' EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM
    printf 'Workflow logs: %s\n' "$log_dir"
    write_result RUNNING 0
    for stage in "${STAGES[@]}"; do
        flag="${SWITCH[$stage]}"
        if [[ "${!flag}" == 1 ]]; then run_stage "$stage" "stage_$stage"
        else
            printf '[SKIP] %s\n' "$stage"
            printf '%s\tSKIPPED\t0\t0\n' "$stage" >> "$log_dir/stages.tsv"
        fi
    done
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then main "$@"; fi
