# Phoenix GNSS-Denied 10-Twin Navigation: complete setup

This guide starts from the source-only `Phoenix_GNSSDenied_10Twins_Navigation`
bundle. Run commands from its root. The experiment profile is
`dec_tddt_10twin`; Online launches a fresh ArduPilot/JSBSim SITL mission.

## One command for the complete sequence

The currently committed script preserves existing products (`RUN_RESET=0`) and enables
all preparation/build/data stages, Offline training and Online guidance. Final
reset is disabled so working products remain available. Review these editable
switches before starting:

```bash
RUN_RESET=1
RUN_BOOTSTRAP=1
RUN_REFERENCE=1
RUN_TWINS=1
RUN_FLIGHTSTACK=1
RUN_LAYERS=1
RUN_DATASETS=1
RUN_PROTOTYPE=1
RUN_OFFLINE=1
RUN_ONLINE=1
RUN_RESET_AFTER=0
```

The block above opts into a fresh start. Leave `RUN_RESET=0` to preserve existing
state. With those stages enabled:

```bash
cd /media/p1/DigitalTwin/TDDT_navigation/TDOC/code/chatgpg/reference_v4/Phoenix_GNSSDenied_10Twins_Navigation

# Display the execution order without deleting, installing or downloading:
./run_all.sh --dry-run

# Start from a full reset; retain results for inspection:
./run_all.sh

# Verification run: perform the same sequence and reset again at the end:
./run_all.sh --reset-after
```

`run_all.sh` contains the actual numbered stage commands and its own Bash
execution loop. Edit the `RUN_*` switches near the top: `1` runs a stage and `0`
skips it. Edit the corresponding `stage_*()` function in the same file to change
its commands. `stage_final_reset()` can be edited independently of the initial
`stage_reset()`. Dates, build concurrency and training/report parameters are also
near the top. No other workflow driver restores a stage you disabled.

For example, after enabling the preparation/build stages above, to omit
training and Online guidance set these lines in the script:

```bash
RUN_OFFLINE=0
RUN_ONLINE=0
RUN_RESET_AFTER=0
```

To enable cleanup after the selected stages, set `RUN_RESET_AFTER=1`. Final reset
also runs after a failed stage and removes generated datasets, knowledge, builds,
environments and in-bundle report links. With `SAVE_RUN_REPORTS=1`, full saved
run trees remain outside the bundle. The default final-reset switch `0` retains
the working products too.
`RUN_RESET=0` disables the initial reset when reusing existing products.
Disabling a stage does not create its prerequisites: keep valid existing data,
FMUs or knowledge when later enabled stages require them. For Online-only reuse
of an accepted handoff, set `RUN_ONLINE=1`, use `--from online` and keep its exact model/data/forcing
unchanged. With no existing handoff, disabling Offline while keeping Online
cannot produce a complete guidance run.

```bash
./run_all.sh --help
./run_all.sh --dry-run                 # Enabled/skipped stages AND command bodies
./run_all.sh --skip offline --skip online
./run_all.sh --from offline --through offline
./run_all.sh --from online --no-reset-after
```

The script accepts `--offline-runs`, `--online-runs`, `--from`, `--through`,
repeated `--skip`, `--logs-dir`,
`--reset-after` and `--no-reset-after`. Command-line final-reset options override
the switch in the file. Disabled switches remain disabled within a selected
range. `--dry-run` creates no environment, logs or other products. The legacy
`./tddt workflow` interface remains available separately and does not read these
editable `RUN_*` switches. Run `./run_all.sh` to use your edited stages.

### Persistent Online learning and episode comparison

`RUN_RESET=0` preserves existing knowledge. Use `--from online` for subsequent
batches so preparation, dataset replacement and Offline retraining are skipped.
Explicit factory reset still removes all working knowledge; archived reports
remain outside the bundle. Initial calibration, plant position and command/session
identities are fresh for each flight; learned model parameters are separate.

Online episodes now persist two existing adaptations: per-phase electrical
hold-predictor bias and the bounded sensor-only disturbance model. Only qualified
Layer7 updates actually consumed by a later Layer2/model tick are saved. Pending
or rejected feedback is excluded. A failed mission with qualified consumed
feedback may publish that feedback while retaining FAIL mission status. A startup
failure with no consumed feedback preserves the last accepted learned state.

Versioned records are in `runtime/profiles/<profile>/knowledge/online/runs/`,
with an atomic `latest.json` pointer. Each record includes parent hash, generation,
source run and consumption receipts. Reuse requires the exact Offline knowledge,
model and forcing identity; mismatched records remain stored but are not applied.
Offline SETD and its handoff are never overwritten by Online learning. This does
not guarantee monotonically improving flight results or transfer navigation pose
or unqualified simulator-truth observations between flights.

This code update changes model identity. Existing Offline knowledge is retained,
but must be revalidated by one Offline training invocation before the new Online
code runs. With the Offline and Online switches enabled and existing builds/data:

```bash
./run_all.sh --from offline --offline-runs 1 --online-runs 3 --no-reset-after
```

After a compatible Offline handoff exists, subsequent batches use:

```bash
./run_all.sh --from online --online-runs 3 --no-reset-after
```

`RUN_REPORTS.html` compares individual mission status, actual goal error and
consumed/published Online generations. Every archived run also contains
`ONLINE_LEARNING.json` and its original Native evidence. Report generation now
finishes diagnostics even when failure occurs before the first completed cycle;
missing activity is explicitly unavailable. Lazy specialist initialization runs
DISARMED before ARM, and the 300 ms observation-age gate is unchanged.

### Numbered report and knowledge views

Every completed or failed launcher attempt is indexed independently:

```text
TDOC_v20260911_2052/reports/online/INDEX.html
TDOC_v20260911_2052/reports/online/1/mission/MISSION_MANAGEMENT_DASHBOARD.html
TDOC_v20260911_2052/reports/online/1/KNOWLEDGE.json
TDOC_v20260911_2052/reports/online/2/mission/MISSION_MANAGEMENT_DASHBOARD.html
TDOC_v20260911_2052/reports/online/3/mission/MISSION_MANAGEMENT_DASHBOARD.html
TDOC_v20260911_2052/reports/offline/1/mission/MISSION_MANAGEMENT_DASHBOARD.html
TDOC_v20260911_2052/reports/offline/1/KNOWLEDGE.json
```

The same numbered views are present under `reports/profiles/<profile>/online/`
and `offline/`, with a `RUNS_INDEX.json` inventory. These directory links expose
independent full archived run trees; they do not duplicate large evidence files.
Existing timestamped `runs/` directories and `mission`/`latest` shortcuts remain.
The shortcuts show only the latest run; numbered views retain every attempt.
Numbers continue across batches (1, 2, 3, then 4, 5, 6), while the index also
shows each batch's local iteration. Re-indexing a run does not assign a new number.

Online `KNOWLEDGE.json` contains the actual consumed/published learning record;
startup failures explicitly show that no new knowledge was published. Numbered
receipts are also available under
`runtime/profiles/<profile>/knowledge/online/attempts/<number>.json`. The original
immutable learned states and `latest.json` pointer remain unchanged. Offline
`KNOWLEDGE.json` preserves that invocation's workflow summary and finalization
metadata. Qualification status is shown independently of Native flight completion.

For subsequent Online-only batches without CLI switches, disable preparation and
Offline training in the script, retain `RUN_RESET=0`, `RUN_RESET_AFTER=0`,
`RUN_ONLINE=1` and `ONLINE_RUNS=3`, then execute `./run_all.sh`. Keep `RUN_OFFLINE=1`
once after a control-source update to establish a compatible Offline handoff;
then set it back to `0`. Rebuilding inputs or retraining Offline can create a new
knowledge identity, so skip those stages when comparing reuse of the same prior.
`CONTINUE_ONLINE_FAILURE=1` allows later runs after failure. `ONLINE_RETRIES=2`
allows two extra attempts for the same requested iteration when a transient
startup or observation deadline failure interrupts a SITL mission and owned
session cleanup succeeds. Each attempt gets its own numbered report, log and
knowledge receipt. A complete flight with a failed qualification is retained
without automatic repetition. Any failed attempt keeps the overall batch FAIL.
Set `CONTINUE_ONLINE_FAILURE=0` for immediate stop or `ONLINE_RETRIES=0` to
suppress additional attempts. A failed startup publishes no learned generation.

The report index distinguishes `FULL_MISSION`, `PARTIAL_MISSION` and
`STARTUP_DIAGNOSTICS` from the command and qualification results. A completed
report manifest confirms rendering, while complete mission scope requires
observed touchdown and DISARM. Startup diagnostics include all advertised
pages with unavailable sections explicitly identified. Actual partial flight
histories stop at the last recorded cycle.

Motion-model adaptation is seeded once at episode startup; qualified live model
feedback then owns that state across phase changes. Historical per-phase values
remain recorded. Electrical phase priors still initialize their individual phases.
Pending environment writes and missing GUI status responses during ground
calibration are reacquired within the existing commissioning deadline. The
control loop reserves computation time by waiting for a fresh IMU sample before
processing. The 300 ms command freshness limit and flight acceptance checks
remain in force. A pending qualified electrical correction takes priority over
a phase seed, which is deferred until a later tick can actually consume it.

### Repeated Offline and Online executions

Enable the stages you intend to run (`RUN_OFFLINE=1` and/or `RUN_ONLINE=1`),
then edit these parameters near the top of `run_all.sh`:

```bash
OFFLINE_RUNS=1
ONLINE_RUNS=3
ONLINE_RETRIES=2
CONTINUE_ONLINE_FAILURE=1
SAVE_RUN_REPORTS=1
RUN_RESET_AFTER=0
```

The preparation/build/data stages execute once. Then the script completes all
requested Offline invocations sequentially, followed by all Online invocations.
Each invocation finishes its full report generation before the next starts.
There is no factory reset or rebuild between repetitions. Each Offline episode
has its own report/evidence tree; the final accepted Offline handoff is used by
Online. Layer5 KStore admits one Offline episode per store. Before explicit
retraining, the launcher archives the earlier KStore and knowledge under
`reports/offline_NNN/previous_offline_version/` in the external invocation
folder. A fresh KStore records the new episode. Failed training restores the
previous store and knowledge, retaining the failed attempt separately. This
allows retraining after a control-source change without a factory reset and
preserves earlier learned versions. An Offline failure stops the sequence rather than starting guidance
with invalid knowledge.

With `RUN_ONLINE=1`, to run three new Online missions using the existing valid Offline products:

```bash
./run_all.sh --from online --online-runs 3 --no-reset-after
```

With all preparation/Offline/Online stage switches enabled as above, to run
two full Offline episodes and then three Online missions from reset:

```bash
./run_all.sh --offline-runs 2 --online-runs 3 --no-reset-after
```

Counters are positive integers. `RUN_OFFLINE=0` / `RUN_ONLINE=0` still skip their
entire stage. `CONTINUE_ONLINE_FAILURE=1` attempts the remaining Online missions
after an individual failure and keeps each result; the overall batch still
returns nonzero if any attempt failed. Set it to `0` to stop at the first Online
failure. This changes sequencing, not mission tolerances or acceptance checks.

`SAVE_RUN_REPORTS=1` preserves each newly created full run directory outside the
bundle under this invocation's external log directory. On the same filesystem
this is a move without duplicating the large run tree. Original report paths
are kept as compatibility links, so current `mission`/`latest` views and Offline
reference loading continue to work. Shared external report/evidence links are
materialized in the saved tree, and archived Offline artifacts remain covered
by preservation hashes. Earlier runs are never replaced by a later run.

```text
../_validation/Phoenix_GNSSDenied_10Twins_Navigation/<timestamp>_<PID>/
    RESULT.json                  # Overall status, including all repetition records
    REPEATED_RUNS.json            # Attempt status, mission status and full report path
    RUN_REPORTS.html              # Links to EVERY saved dashboard, not only latest
    offline_001.log
    online_001.log
    online_002.log
    online_003.log
    reports/
        offline_001/<unique-run-id>/mission/...
        offline_001/TRAINING_WORKFLOW_SUMMARY.json
        online_001/<unique-run-id>/mission/...
        online_002/<unique-run-id>/mission/...
        online_003/<unique-run-id>/mission/...
```

Each saved run also retains its full evidence tree and local report assets.
`latest`/`mission` aliases show the latest run only; use `RUN_REPORTS.html` to
compare all attempts. A failed/blocked attempt can have partial or absent
reports; its log and actual status are still recorded, never changed to PASS.

Initial reset runs only once before the sequence. Optional final reset runs
only once after it (also after failure). Externally saved runs survive both
final cleanup and subsequent fresh runs. With `SAVE_RUN_REPORTS=0`, reports
remain in the mutable bundle and factory reset will remove them.

Full reports can occupy several gigabytes per run. Use a NEW log directory on
a volume with sufficient free space to preserve the entire batch:

```bash
./run_all.sh --from online --online-runs 3 --no-reset-after \
  --logs-dir /path/on/a/larger/volume/new_phoenix_batch
```

Offline report generation is part of `offline`. Native guidance and Online
report generation are part of `online`, through `run_online_with_reports.py`.
After each successful reporting stage, the latest report entry points are:

```text
TDOC_v20260911_2052/reports/profiles/dec_tddt_10twin/offline/mission/MISSION_MANAGEMENT_DASHBOARD.html
TDOC_v20260911_2052/reports/profiles/dec_tddt_10twin/online/mission/MISSION_MANAGEMENT_DASHBOARD.html
```

`MISSION_ROUTE_3D.html` is in each corresponding `mission/` directory. A failed
stage returns a nonzero exit status and blocks subsequent stages. Python
requirements are installed in bundle-local environments; install the system
prerequisites below once before starting the complete run.

**With `RUN_RESET=1`, execution first deletes existing generated state. The current default is `0`.**
Enabled stages run in the following order:

| Order | Stage | Work performed |
|---|---|---|
| 1 | `reset` | Remove datasets, all profiles' training/execution state, binaries, FMUs and environments |
| 2 | `bootstrap` | Create the local Python environment, install requirements and run `pip check` |
| 3 | `reference` | Materialize the original source-defined Layer4 reference qLPV |
| 4 | `twins` | Compile canonical baseline FMUs and all DT1–DT10 profile FMUs; run available CTest, XSD and independent FMI load checks |
| 5 | `flightstack` | Compile ArduPlane SITL and JSBSim; install and check native controller, adapter and map dependencies |
| 6 | `layers` | Compile first-party Python components, scripts and tests to bytecode; verify bundle-local layer imports |
| 7 | `datasets` | Download official environmental sources and generate map/CRP/TEP/SARG/climate products using the precompiled FMUs |
| 8 | `prototype` | Package fresh resources into the existing compiled profile libraries and construct the prototype products |
| 9 | `offline` | Complete fresh, independent ten-twin model training, generate Offline reports and validate the knowledge handoff |
| 10 | `online` | Run one fresh Native guidance mission using that handoff, generate independent Online reports and publish their latest entry points |

**All explicit compilation finishes before stage 7.** The dataset stage uses
`--reuse-built-fmus`. The prototype stage only packages resources: it verifies
that each compiled library matches the accepted build and rejects source/config
changes other than generated TEP/validation resources and climate-forcing pointers. It does not invoke CMake,
Make or a C/C++ compiler. The profile build, Native build, Python compilation
and shared preparation entry points enforce the workflow's compilation gate.
The bootstrap obtains software dependencies before the environmental
and mission dataset acquisition boundary.

A failed stage stops dependent stages and produces a nonzero exit code. With
`--reset-after`, final cleanup also runs after failure. Before that cleanup, the
existing ownership-checked lifecycle closes any recorded Native session owned
by this bundle. Logs remain outside the source tree:

```text
../_validation/Phoenix_GNSSDenied_10Twins_Navigation/<Toronto-time>_<PID>/
    RESULT.json
    reset.log
    bootstrap.log
    reference.log
    twins.log
    flightstack.log
    layers.log
    datasets.log
    prototype.log
    offline.log
    online.log
    final_reset.log
```

Only executed stages have log files. A custom log directory must be a new path
outside the bundle:

```bash
./run_all.sh --reset-after --logs-dir /absolute/path/to/new-validation-directory
```

## Continue after a folder/release identity error

Offline/Online provenance requires the bundle directory name and the `release`
fields in root `MANIFEST.json` and `PROVENANCE_POLICY.json` to agree. The current
name is `Phoenix_GNSSDenied_10Twins_Navigation`. If renaming a future copy, update
both release fields consistently; do not disable the provenance check. The shell
pipeline checks this identity before reset/install/build/download when Offline
or Online is enabled.

The earlier folder rename retained the old release fields and could stop Offline
with `run_provenance_invalid` / `bundle_release_manifest_release_mismatch`. The
current source corrects those fields. If preparation has already completed and
your generated data/build products are retained, continue without resetting or
repeating downloads:

```bash
./run_all.sh --from offline --no-reset-after
```

This runs Offline and Online according to their existing `RUN_*` switches and
retains reports. The original failed execution remains recorded as a failed
attempt; the next execution produces fresh provenance and training knowledge.

## Machine prerequisites

The source-build workflow targets Linux; this bundle's Native setup is tested on
Debian 13 with Python 3.13. The machine needs Python with venv support, Git,
CMake, Make, a C/C++ compiler, pkg-config, zip/unzip, GDAL and Expat development
libraries, system wxPython, xterm and the X11 screenshot utilities. An administrator
can install the system prerequisites once:

```bash
sudo apt-get update
sudo apt-get install build-essential cmake make git pkg-config zip unzip \
  python3-dev python3-venv python3-wxgtk4.0 libexpat1-dev libgdal-dev \
  zlib1g-dev xterm ccache x11-utils imagemagick
```

The normal workflow installs Python packages into bundle-local environments. It
does not change the user's shell configuration or install operating-system
packages. `requirements-tested.txt` and `tools/requirements-native-tested.txt`
record the resolved Python package versions used during validation.

Internet access is required for Python packages and the environmental sources.
Online needs an accessible graphical session with `DISPLAY` or
`WAYLAND_DISPLAY`: the GUI, Native terminals and MAVProxy map/console are checked
at startup. ArduPilot, JSBSim, Phoenix model and Environment Adapter sources are
already included. The recommended build consumes those sources directly and
does not require the old external installation archives.

## Individual commands, in execution order

The following are the stage commands called by `tools/workflow_steps.sh`. Each
stage establishes its own process-local environment and uses this bundle's
source trees. Inherited package addresses or interpreters from the old bundle
are not used by the workflow runner.

### 1. Full reset

```bash
./tddt reset --dry-run
./tddt reset
```

This removes downloaded/generated datasets, TEP, learned models, KStore/SETD,
handoffs, Offline/Online reports and recordings, build products, compiled
libraries, FMUs, virtual environments and reproducible nested FlightStack Git
metadata. Source files, delivered configuration, relative source links and the
bundle root's Git repository are preserved. Reset does not roll back source
edits or restore deleted source files. Stop training/simulator processes before
calling the standalone reset directly.

The TDOC launcher provides the same full-reset operation without requiring
installed dependencies:

```bash
./TDOC_v20260911_2052/scripts/tddt-tdoc reset --factory
```

### 2. Bootstrap

```bash
bash tools/workflow_steps.sh bootstrap
```

This creates `.venv`, installs the pinned requirements when available and runs
`pip check`. For subsequent interactive commands, load the environment explicitly:

```bash
unset PYTHON PYTHONPATH TDDT_PROFILE
source TDOC_v20260911_2052/configs/environment_fixed.sh
```

### 3. Source-defined reference model

```bash
bash tools/workflow_steps.sh reference
# Equivalent: ./tddt prepare-reference-model
```

The original hand-defined qLPV constants are supplied as source code. This step
creates the NPZ and metadata required by Layer4 and refuses to overwrite an
existing model. It performs no training and restores no learned POD/Pareto products.

### 4. Compile all ten twins and the baseline builder inputs

```bash
bash tools/workflow_steps.sh twins
```

Internally this runs the canonical Layer2/Climate source build scripts, then:

```bash
./tddt --profile dec_tddt_10twin dec-build
```

The canonical FMUs are inputs to the shared TEP/data builders. Profile FMUs are
separate versioned products. CMake builds DT1–DT10; available package CTests,
FMI XML/XSD validation and independent FMPy instantiate/free checks are run.
Packages without CTest definitions report `NOT_RUN` for that check. Successful
FMU construction alone does not establish mission qualification.

After an accepted build, each twin also exposes an independent, current FMU copy
in its own `fmu/` directory. Versioned artifacts and hashes remain under
`fmus/profiles/dec_tddt_10twin/<build-id>/`; the canonical copy does not modify
those immutable receipts when a legacy build script writes its own output.

| Twin directory | Current FMU |
|---|---|
| `DT1_MESA_NAV` | `fmu/MESA_NAV.fmu` |
| `DT2_WingMPET` | `fmu/WingMPET.fmu` |
| `DT3_MicroMet` | `fmu/MicroMetTwin.fmu` |
| `DT4_FFD_EORT` | `fmu/FFD_EORT.fmu` |
| `DT5_EnergyTwin` | `fmu/EnergyTwin.fmu` |
| `DT6_PropulsionTwin` | `fmu/PropulsionTwin.fmu` |
| `DT7_TerrainTwin` | `fmu/TerrainTwin.fmu` |
| `DT8_AirDataTwin` | `fmu/AirDataTwin.fmu` |
| `DT9_SensorHealthTwin` | `fmu/SensorHealthTwin.fmu` |
| `DT10_LandingTwin` | `fmu/LandingTwin.fmu` |

The resource-packaging stage refreshes these copies from the accepted FMUs.
Full reset deliberately removes both current and versioned FMUs. Their absence
in the final source-only delivery is expected; stage 4 recreates all ten.

### 5. Compile FlightStack and prepare Native dependencies

```bash
bash tools/workflow_steps.sh flightstack
```

This builds the delivered ArduPlane SITL and JSBSim sources and creates the
Native Python and Environment Adapter environments. It checks map dependencies
and installs the Phoenix presentation assets. Only the required system wxPython
package is exposed to the otherwise local Native environment. The local source
snapshot used to provide ArduPilot's Git build identity records its upstream
revision in `SOURCE_EXPORTS.json`; full reset removes that nested build metadata.
The default build concurrency is four. After Waf succeeds, the build records a
resettable local executable receipt in ArduPilot's build directory. Sender-source
pins remain checked; the receipt binds the locally produced binary instead of
requiring the hash of an executable built on another machine. It grants no
remote attestation or flight qualification.

### 6. Compile Python layers and supporting components

```bash
bash tools/workflow_steps.sh layers
```

Python sources in TDOC, the layer packages, all ten twins, unit conversion, map
and SARG builders, tools, presentation helpers, and first-party Native adapter,
controller and model helpers are compiled into
`build/python_layers/`. Imports of TDOC, Layers 3–7, Layer2 and the unit adapter
must resolve inside this bundle. These are syntax/import checks; dataset-dependent
readiness is evaluated after preparation. All bytecode is removed by full reset.

### 7. Download sources and construct datasets

```bash
bash tools/workflow_steps.sh datasets
```

The stage first obtains complete official NOAA EMAG2 rasters using verified,
bounded HTTP byte ranges where supported. The canonical downloader remains the
fallback. The complete files, sizes and hashes are recorded; no replacement
measurements or synthetic environmental inputs are created.

It then invokes the existing shared preparation pipeline:

```bash
cd TDOC_v20260911_2052
"$PYTHON" scripts/prepare_all.py --no-install --reuse-built-fmus --climate-hours 24 \
  --historical-start 2024-05-20 --historical-end 2025-05-20
cd ..
```

This downloads or validates OSM, complete Copernicus DEM tiles, historical
climate and magnetic sources, then produces the map, CRP, TEP, SARG and a current
24-hour climate-forcing product. It then evaluates the precompiled MicroMet FMU
on the actual region/DEM/forecast with a 500 m horizontal grid and explicit
0/100/500/900 m AGL levels, including takeoff/landing support, to construct
its spatial grid and runs the
production Climate TEP builder and records its held-out metrics. These statistical
quality results are advisory for the prototype; failure to build or load the FMU
and unreadable required inputs remain execution errors. No research metric is
converted into a controller or flight certificate. The canonical FMUs must already exist; no FMU
compilation occurs here. Source/provider failures are reported without inventing
missing data. Overpass failover bounds the entire per-server attempt, including
OSMnx retry waits, before trying the next configured provider. The provider
pool is in `boulder_multilayer_map_builder_v20260814_1215/config/overpass_endpoints.json`,
using global-coverage endpoints from the [OpenStreetMap public instance list](https://wiki.openstreetmap.org/wiki/Overpass_API#Public_Overpass_API_instances). Full historical source acquisition can take substantial time.

This shared preparation command runs without `--profile`: the independent
profile's existing preparation mode only validates cached shared inputs. Starting
from an empty distribution does not use `--no-build` or
`--reuse-downloaded-datasets`. The one-command prototype uses one representative year of real historical
weather (2024-05-20 through 2025-05-20), covering all seasons. It does not require
the older fifteen-year archive to demonstrate the workflow. To obtain that full
archive, use the same preparation command with `--historical-start 2010-05-20`
and `--historical-end 2025-05-20` after compilation, before Offline training.

### 8. Finalize resources and prepare prototype products

```bash
bash tools/workflow_steps.sh prototype
```

`tools/package_profile_resources.py` binds the freshly generated TEP/resources
into the precompiled profile FMUs, validates XML/XSD, independently loads the
FMUs and updates the versioned artifact pointer. Previously executed compilation
and CTest evidence retains its original provenance. No compiler is called.

The stage then runs:

```bash
./tddt --profile dec_tddt_10twin dec-prepare-prototype
```

The precompiled terrain importer/field solver consume the real DEM and climate
forcing to construct the prototype's required products.

### 9. Independent Offline training

```bash
bash tools/workflow_steps.sh offline
```

The underlying command is:

```bash
TDOC_v20260911_2052/scripts/run_training_workflows.sh \
  --profile dec_tddt_10twin --offline --offline-driver dec-model --terrain-grid-n 6
```

This runs the complete model scenario and produces fresh SS/SETD and a validated
handoff. It does not train from a previous Native mission or recorded Online
sensor stream. `--terrain-grid-n 6` controls report sampling; it does not replace
mission completion or weaken an acceptance gate. This is model-based research
training, separate from sensor-estimator and flight-control validation. A complete
independent model episode may have no learned Native pilot-command policy. This
absence is recorded explicitly; it creates no command or control authority.
Startup still verifies the SETD/handoff identity, and Online retains its own
current-state, controller, prediction and execution gates.

### 10. Fresh Online guidance

```bash
bash tools/workflow_steps.sh online
```

The underlying reporting wrapper is:

```bash
export TDDT_PROFILE=dec_tddt_10twin
cd TDOC_v20260911_2052
"$PYTHON" scripts/run_online_with_reports.py --profile dec_tddt_10twin
```

It invokes the canonical `nav-online --reuse-existing-offline-knowledge
--online-episodes 1 --online-max-cycles-per-episode-auto` path and produces
independent Online reports. For this realtime prototype, the mission objectives
come from the current profile's freshly generated Offline model reference. They
are converted from local north/east/height into the surveyed mission frame;
known origin/DEM geometry initializes navigation. Model-only output is not treated
as recorded on-ground or flight-control evidence. No legacy unprofiled mission
report is required. GNSS remains disabled in the Native profile;
simulator truth is retained for independent evaluation and is not a MESA
navigation observation. The normal GUI/FCU freshness, prediction, safety,
execution and feedback gates remain active. Opening windows or reaching ARM
alone is not a completed guidance mission.

`MISSION_ROUTE_3D.html` includes the complete East/North, East/MSL and North/MSL
projections, plus separate takeoff and landing panels with every recorded sample.
The 3D view retains phase-boundary edges and raw MSL coordinates. Its controls
can hide the DEM, isolate each phase or switch between visible vertical extent
and physical aspect ratio. Missing phases are reported rather than fabricated.

**Do not reset, refresh forcing, modify source/configuration or rebuild anything
between accepted Offline training and Online.** The handoff is bound to the
exact model, artifacts, data and source identity.

To validate the generated route page in Firefox and export its full/isolated
orthographic panels as PNG and SVG, run this before cleanup (or against a
separately preserved report snapshot). Firefox must be available on `PATH`.

```bash
python3 -B TDOC_v20260911_2052/scripts/validate_dec_report_browser.py \
  /absolute/path/to/the/generated/mission \
  --route-only --output /absolute/path/to/new-external-browser-validation
```

The browser test checks every recorded cycle, all three 2D projections and the
recorded takeoff/landing sample counts. A completed model route and its graphics
do not establish Native control readiness.

## Resume, inspect and clean

The runner stops at the first failed stage. After addressing its cause, resume
only when the earlier products remain valid:

```bash
./tddt workflow --from datasets
```

This skips the initial reset. To run only a prefix:

```bash
./tddt workflow --through layers
```

`--reset-after` removes the products needed for a later resume, so a subsequent
run must start from a fresh preparation. `RESULT.json` distinguishes actual
success, failure and blocked stages. `--help` and `--dry-run` do not count as
successful build, training or guidance tests.

For final cleanup after a run that retained its results, return to the bundle root.
The reset stage first closes any recorded Native session owned by this bundle:

```bash
./tddt workflow --from reset --through reset
./tddt reset --dry-run
python3 -B tools/test_reset_bundle.py
```

The final dry-run must report zero deletion targets. The delivery inventory and
SHA256 hashes are in `BUNDLE_SOURCE_INVENTORY.json`. To prepare a local Git index:

```bash
git init
python3 -B tools/stage_sources.py
git status --short
```

The staging helper includes delivered sources/licenses hidden by upstream ignore
rules. This workflow does not commit or push. External validation logs are outside
the transferable bundle. The actual test results and final cleanup verification
are recorded in [WORKFLOW_VALIDATION.md](WORKFLOW_VALIDATION.md).
