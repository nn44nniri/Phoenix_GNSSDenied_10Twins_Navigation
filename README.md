# Phoenix GNSS-Denied 10-Twin Navigation

A source-only TDDT research bundle for the Phoenix VTOL navigation architecture.
All ten twin source packages, TDOC, Layers 2–7, native FlightStack sources,
vehicle/model definitions, schemas and relative source links are included.

Clone the source repository with an account that has access:

```bash
git clone https://github.com/nn44nniri/Phoenix_GNSSDenied_10Twins_Navigation.git
cd Phoenix_GNSSDenied_10Twins_Navigation
```

Follow [SETUP.md](SETUP.md) for prerequisites, the complete execution order and
individual CLI commands. The current `run_all.sh` enables the preparation and execution sequence,
with initial reset disabled to preserve knowledge, followed by Offline training
and Online guidance. Final reset is disabled. Review the editable stage switches in SETUP.md, then use the
executable script in the bundle root:

```bash
./run_all.sh --dry-run
./run_all.sh
```

An enabled Offline/Online sequence retains its reports. For a verification run with
factory cleanup at the end, use `./run_all.sh --reset-after`. The script contains editable `RUN_*` switches and numbered `stage_*()` command
functions. Set `RUN_OFFLINE=0`, `RUN_ONLINE=0` or `RUN_RESET_AFTER=0` directly
in that file to disable those steps. Use `--dry-run` to inspect their commands
and `--help` for resume/skip options.

Set `OFFLINE_RUNS` and `ONLINE_RUNS` in the script to repeat complete invocations.
For three Online missions using existing accepted Offline knowledge, first set
`RUN_ONLINE=1` in the script (`--from` does not enable a disabled stage):

```bash
./run_all.sh --from online --online-runs 3 --no-reset-after
```

Each run has a full independent report/evidence directory and iteration log.
With default `SAVE_RUN_REPORTS=1`, completed runs are retained outside the reset
boundary. The printed `RUN_REPORTS.html` index links all attempts, including FAIL
results. Online failures do not prevent later attempts by default; any failed
attempt still makes the overall batch fail. See SETUP.md for storage, counters
and the `CONTINUE_ONLINE_FAILURE` switch.

The sequence is reset, environment setup, reference-model construction, canonical
and ten-twin compilation, FlightStack compilation, Python layer compilation,
source downloads and dataset generation, resource packaging/prototype preparation,
Offline training, and fresh Online guidance. Explicit compilation is closed before
dataset acquisition. Resource packaging uses the accepted compiled libraries.

`--reset-after` cleans in-bundle generated state at completion or failure;
externally saved run trees remain available. To retain results
for inspection, use `./run_all.sh`. Initial reset is disabled by default to preserve knowledge;
set `RUN_RESET=1` only for a fresh start. Stage logs and `RESULT.json` are stored outside the bundle under
`../_validation/Phoenix_GNSSDenied_10Twins_Navigation/`. Actual validation outcomes
are recorded in [WORKFLOW_VALIDATION.md](WORKFLOW_VALIDATION.md).

Each accepted ten-twin build publishes a current FMU in each owner's `fmu/`
directory, in addition to its immutable versioned artifact. The exact ten paths
are listed in SETUP.md. Full reset removes these generated FMUs; stage 4 recreates
them. `MISSION_ROUTE_3D.html` includes full top and both side projections, isolated
takeoff/landing panels, and phase/DEM visibility controls.

## Full reset

```bash
./tddt reset --dry-run
./tddt reset
```

Reset requires only system Python 3 and removes downloaded/generated datasets,
TEP, learned knowledge, all profiles' Offline/Online artifacts, compiled code,
FMUs, virtual environments and reproducible nested FlightStack Git metadata.
It preserves source edits, delivered configuration, source links and the bundle
root's Git repository. Use version control to roll back source changes. Stop
training/simulator processes before standalone reset; workflow cleanup uses the
existing ownership-checked Native shutdown first.

The existing TDOC launcher also supports:

```bash
./TDOC_v20260911_2052/scripts/tddt-tdoc reset --factory
```

The original hand-defined qLPV is supplied as source constants and generated with
`./tddt prepare-reference-model`; no trained model NPZ is delivered. Source/model
readiness and a completed guidance mission have separate recorded outcomes.

## GitHub transfer

After final cleanup:

```bash
git init
python3 -B tools/stage_sources.py
git status --short
```

The staging helper uses `BUNDLE_SOURCE_INVENTORY.json` so upstream ignore rules
do not omit delivered source or licenses. Existing upstream licenses are retained.
The workflow does not commit or publish a repository.

All delivered Markdown content is English. Legacy `_FA` filenames remain stable
for compatibility with existing links and configuration references. See
[DOCUMENTATION_TRANSLATION.md](DOCUMENTATION_TRANSLATION.md) for translation scope.

Online runs retain qualified consumed electrical and sensor-only disturbance
adaptations in versioned profile knowledge. Use `--from online` for subsequent
batches; SETUP.md explains the one-time Offline revalidation required after a
control-source update, generation comparison and immutable Offline preservation.

Open `TDOC_v20260911_2052/reports/online/INDEX.html` or its `offline/` equivalent
for numbered full reports (`1/`, `2/`, ...), qualification results and learning
generations. Each run contains `KNOWLEDGE.json`. Latest-run shortcuts remain
available; SETUP.md explains numbering across batches and Online-only reuse.

`ONLINE_RETRIES=2` permits bounded additional attempts for transient incomplete
SITL missions with successful cleanup. Numbered reports identify full flights,
partial flights and startup diagnostics. Explicit Offline retraining versions
its one-episode KStore, preserving the previous knowledge and restoring it if
the new training fails.
