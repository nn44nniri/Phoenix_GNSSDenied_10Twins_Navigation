# Workflow validation — 2026-12-19

The Phoenix bundle is a research prototype. Validation uses its delivered source,
real environmental downloads, an independent Offline model episode and a fresh
Native SITL attempt. No physical aircraft qualification is claimed.

| Stage | Observed result |
|---|---|
| Full factory reset and fresh dependency bootstrap | PASS |
| Source-defined Layer4 qLPV | PASS |
| DT1–DT10 source builds | PASS; all ten current FMU copies independently present in owner fmu directories |
| FMI XSD and independent instantiate/free | PASS for all ten |
| Available CTest | 46 passed; DT1–DT3 have no CTest definitions |
| ArduPlane SITL and JSBSim source build | PASS |
| Native dependency and adapter installation | PASS |
| Python layer compilation and bundle-local imports | PASS |
| Actual environmental acquisition and 27 preparation steps | PASS |
| Resource packaging without compiler calls | PASS for all ten |
| Independent Offline | PASS; full 4,462-sample episode and accepted fresh SETD/handoff |
| Fresh Native Online | PASS; full 2,385.23 m mission, touchdown and normal DISARM |
| Final reset and source-only audit | PASS; repeat reset dry-run has zero targets |

All explicit compilation precedes environmental acquisition. The prototype
uses one representative year of real historical weather: 79,056 hourly rows
from nine spatial points (18 provider chunks). Complete NOAA EMAG2 rasters,
Copernicus DEM and all five OSM feature layers were acquired. No missing
provider measurements were invented. The fifteen-year option remains documented.
Climate statistical quality is advisory; unreadable required inputs and failed
FMU execution remain errors.

Targeted verification: 106 tests passed (one dependency deprecation warning),
including factory reset, workflow failure/cleanup, compilation boundary,
transport/failover, ten-FMU publication, policy admission and complete route
coverage. The model-to-Native mission reference adapter also passed 36 tests,
including five new coordinate/scope tests and existing reference regressions;
these suites overlap and their counts must not be added. A further 96 Native
source-contract, GUI, sensor and client lifecycle tests passed after replacing
the obsolete binary pin with a verified local Waf build receipt. Four new tests
reject missing receipts, binary changes and sender-source changes.

The actual complete Offline route has 4,462 samples over 446.1 logical seconds:
94 vertical-takeoff, 4,187 cruise, 112 vertical-descent, 48 flare and 21 settling
samples. Firefox validated all samples in all three orthographic projections,
94 takeoff samples and all 181 landing samples. Full and isolated panels were
exported as PNG and SVG outside the bundle. The 3D trace retains every phase
boundary at raw MSL altitude, with DEM visibility, phase isolation and aspect
controls. This is model-route evidence, distinct from Native mission completion.

The final Native mission completed 4,485 control cycles and 448.268 seconds of
flight history, with 282 accepted and 281 consumed Layer7 feedbacks. Independent
raw-pose evaluation measured an 8.595 m final goal error (25 m prototype limit).
All required Native report checks passed, including disabled GNSS readbacks,
unchanged Offline knowledge/forcing/model, actual takeoff, physical touchdown,
upright ground settling and normal DISARM. All seven specialist domains
participated alongside navigation, wing dynamics and climate. Desktop window
captures were supplementary and partial; live six-panel health was verified
throughout recorded execution. This is a Native VTOL simulation result.

Firefox also validated the actual Online route: all 4,485 samples, 103 takeoff
samples and 261 landing samples appear in the full top/both side projections and
isolated phase panels. Its complete and isolated panels were exported as PNG/SVG.
The source coordinates remain unchanged. These exports and the Offline exports
are preserved outside the resettable distribution.

Integration corrections included bounded Overpass failover and updated public
providers; the missing Climate FMU-grid/TEP stages; recovery of the original
DT3 FMI semantic schema; Native build interpreter selection; Environment Adapter
package discovery; publication of all ten canonical FMUs as independent copies;
compiler-free post-data resource packaging; optional learned-pilot-policy
absence after independent-model training; and use of the current profile's
model mission reference as objectives without manufacturing on-ground evidence
or using simulator truth for navigation initialization. The Native build now
records a resettable source-build receipt: reviewed sender source pins remain
fixed, while the executable hash comes from the successful local build instead
of a binary from another machine.

Testing was iterative and resumed after documented corrections. Earlier failed
and interrupted attempts remain recorded as such; they are not counted as an
uninterrupted successful end-to-end invocation. Accepted Offline/Online experiments
use unchanged model identities; no old handoff was re-sealed after source changes.
Logs and report snapshots remain outside the source-only bundle in
`../_validation/Phoenix_GNSSDenied_10Twin_Navigation_v1/`.

The root `docs/` and `doc_v2/` directories remain intentionally absent. Retained
Markdown documents are English. Final reset intentionally removes FMUs, binaries,
virtual environments, downloaded/generated datasets and learned/execution state.
The documented workflow recreates them. No GitHub push was performed during workflow validation; repository transfer is a separate user-authorized step.

## Evidence locations

- `20261219_070416_48512`: cold reset, bootstrap, reference, all twins, Native and Python builds passed; acquisition was interrupted and resumed.
- `20261219_193929_14407`: all 27 preparation steps passed using real sources; initial integration failure retained in its RESULT.json.
- `20261219_202551_37371`: successful Native source rebuild, local build receipt and Python compilation; 96 relevant tests passed.
- `20261219_202623_38326`: prototype, fresh independent Offline and full Native Online all returned zero; RESULT.json is PASS.
- The same final attempt contains ten-FMU/source-build receipts, actual Native result and qualification, preservation checks, portable route snapshots, and Firefox PNG/SVG exports for both Offline and Online.
- Final cleanup and source staging evidence are recorded alongside these attempts outside the bundle.

## Final source-only audit

The final ownership-aware reset (`20261219_205810_52665`) returned zero. A second
factory-reset dry-run reported **zero deletion targets**, and all seven reset
unit tests passed after cleanup. The final tree contains 27,175 source files and
links, 784 English Markdown files and 14 valid internal relative symlinks. No
compiled code, FMU, dataset-format file, nested Git metadata, missing baseline
source or file over GitHub's 100 MiB limit was found. Both intentionally deleted
root documentation directories remain absent. The transferable source payload
is approximately 1.01 GB including its SHA256 inventory; filesystem allocation
can be larger because this source tree contains many small files.

`BUNDLE_SOURCE_INVENTORY.json` was refreshed only after the final reset and final
source/documentation edits. Audit and disposable Git-index staging evidence are
kept outside the bundle under `20261219_205810_52665/`. Source staging does not
create a root Git repository, commit or push. All tested current/versioned FMUs
and Native/Python build products were intentionally removed; the ordered CLI
recreates them from the delivered sources.

## Local folder relocation — 2026-12-19

The working directory was renamed to `Phoenix_GNSSDenied_10Twins_Navigation`
to match the GitHub repository. The atomic rename preserved every inventoried
source byte, baseline directory, all 14 internal relative symlinks, and the Git
repository before the current-path documentation was updated. That relocation
checked agreement between the two metadata release fields, but omitted the
actual runtime requirement that they also equal the directory name. This caused
the later Offline failure corrected in the identity section below.

The workflow dry-run and dependency-free TDOC factory-reset CLI resolved the
new root. The actual `environment_fixed.sh` used by the workflow resolved all
ten twin and layer roots beneath that directory. Its temporary bootstrap
environment was removed by factory reset, followed by a zero-target dry-run.
No compilation, download or training was needed for this directory relocation.
New workflow logs use `../_validation/Phoenix_GNSSDenied_10Twins_Navigation/`;
historical validation evidence remains at the original locations listed above.

## Root executable launcher — 2027-01-01

`run_all.sh` now starts the complete canonical ten-twin sequence directly from
the bundle root. It delegates to the existing workflow runner, including the
existing Offline report builder and Native Online reporting wrapper. The
normal invocation retains generated reports; `--reset-after` performs the
existing final cleanup. Compilation remains ahead of environmental downloads.

Launcher verification passed: executable permission and Bash syntax; the full
ten-stage dry-run from another working directory; forwarding resume and cleanup
options; dependency-free help; and propagation of an invalid-order exit code.
All three existing workflow control-flow tests passed, including stopping after
a failed stage and running requested final cleanup. These are launcher and
control-flow checks; the full build/download/training/Native mission was not
repeated for this wrapper addition. The complete mission results above remain
historical execution evidence.

The source inventory includes the new launcher. Final source-only checks retain
all 14 relative internal links and a zero-target factory-reset dry-run. No data,
virtual environment or compiled products were created by the launcher checks.
Their receipts are outside the bundle under
`../_validation/Phoenix_GNSSDenied_10Twins_Navigation/root_launcher_20270101/`.

## Editable shell stages — 2027-01-01

The initial root wrapper was replaced with a self-contained Bash pipeline.
`run_all.sh` now contains `RUN_*` switches and all numbered stage command
functions. The legacy Python workflow remains a separate interface; the edited
shell script does not delegate its orchestration to it or to `tddt`.

Eleven controlled execution tests passed: full selected order and logging; manual
Offline/Online/cleanup disabling; resume without re-enabling disabled steps;
fail-fast behavior within and between stages; final cleanup after failure;
cleanup failure propagation; independently editable final-reset commands; a CLI
override disabling configured cleanup;
command-body dry-run; rejection of logs inside the bundle; and compilation-gate
and reset-environment selection. Controlled commands in these tests are labeled
fixtures, not application training or flight measurements. A real reset-only
run also verified the dependency-free cleanup path. Full compilation, downloads,
Offline training and Native guidance were not repeated for this orchestration
change. The earlier actual mission validation remains historical evidence.

English instructions document direct editing, prerequisite reuse, report paths
and optional cleanup. Final source-only checks and test receipts are outside
the bundle under
`../_validation/Phoenix_GNSSDenied_10Twins_Navigation/editable_pipeline_20270101/`.

## Release identity correction after rename — 2027-01-01

Actual execution `20270101_085301_19964` passed reset, dependencies, reference,
all FMU/Native/Python builds, all dataset preparation and prototype packaging.
Offline then stopped before training with `run_provenance_invalid`: the directory
was `Phoenix_GNSSDenied_10Twins_Navigation`, but both root metadata release fields
still named `Phoenix_GNSSDenied_10Twin_Navigation_v1`.

`MANIFEST.json` and `PROVENANCE_POLICY.json` now use the current directory name.
The existing mismatch rejection remains active. A cheap equivalent check in
`run_all.sh` catches this condition before expensive or destructive stages when
Offline/Online is enabled. Twelve shell tests and eight provenance tests passed,
including rejection of a mismatched identity and agreement of the actual root,
manifest and policy. Actual `_pin_run_provenance` and the orchestrator's Offline
preflight both passed using the user's prepared products.

This repair did not reset, rebuild or download data, and did not re-label the
failed execution or seal old learned knowledge. Full training/Native guidance
was not re-executed during this identity repair. The supported continuation is
`./run_all.sh --from offline --no-reset-after`. Runtime/data products remain in
the local working tree; only known source-file inventory entries were updated,
so generated products were not added to the transferable source inventory.
Receipts are outside the bundle under
`../_validation/Phoenix_GNSSDenied_10Twins_Navigation/release_identity_fix_20270101/`.

## Repeated executions and independent full reports — 2027-01-01

`run_all.sh` supports positive `OFFLINE_RUNS` / `ONLINE_RUNS` counts and CLI
counter overrides. Preparation runs once; Offline episodes finish before the
Online batch, which reuses the final accepted knowledge. Optional cleanup runs
once after the sequence. Online failure continuation is explicit and never
turns a failed mission or overall failed batch into PASS.

Nine controlled repetition tests and twelve existing shell tests passed.
Coverage includes three distinct complete Online report/evidence trees and
logs; continuation after a middle failure; configurable early stop; two Offline
summaries retained separately; Offline fail-fast; full report survival after
in-bundle cleanup; invalid counters; preservation of older runs/internal and
external assets; and unchanged Offline preservation-hash coverage after report
relocation. These tests use labeled temporary fixtures, not simulated missions
reported as actual guidance. The existing real Offline handoff was separately
verified READY after the reporting-only changes.

New completed run trees are preserved in the external invocation log directory,
with compatibility links at their original paths and an all-attempt HTML/JSON
index. Existing user datasets, builds, learned knowledge and reports were not
reset or relocated during implementation. No new full training or Native
mission was executed to test these counters. Source inventory updates include
only named source files, not the current generated data. Test receipts are in
`../_validation/Phoenix_GNSSDenied_10Twins_Navigation/repeated_runs_20270101/`.

## Publication of edited stage selection — 2027-01-01

The user's latest stage switches are preserved: initial reset enabled, all nine
preparation/training/Online stages disabled, final reset disabled. README.md and
SETUP.md explicitly identify this reset-only selection and explain how to enable
the complete sequence or Online-only repetitions. Help describes selection from
actual switches rather than claiming a full run. Controlled test fixtures enable
the stages under test explicitly, independent of editable user settings. All
nine repetition tests and twelve shell tests passed again; only controlled
fixtures and dry-run previews were executed, with no real reset or mission.

## v1.1.0 release preparation — 2027-01-01

The user's subsequent stage edits re-enable all nine preparation/training/Online
stages while retaining initial reset and disabling final reset. The earlier
reset-only publication above is historical; README.md and SETUP.md now describe
the current complete sequence. Counters remain one Offline and one Online run
by default, with configurable repetition and external full-report retention.
Nine controlled repetition tests and twelve shell tests passed for this release
candidate, together with Bash syntax and source-inventory checks. No full
training, Native mission or real reset was executed during release preparation.

## Persistent Online adaptation and failed-episode reporting — 2027-01-01

The user's real three-episode batch recorded 4,500 cycles in episode 1, then
failed on episode 2's first cycle: the measured precommand observation age was
0.380214 s, including 0.272310 s in specialist models. The 0.300 s freshness
limit is unchanged. Specialist lazy initialization now runs with measured
stationary inputs while DISARMED, before ARM. Startup ownership is retained
through GUI readiness timeouts so the existing cleanup path stops only the
owned Native session. Episode 3 also logged JSBSim control-socket startup failure,
which explains its missing FCU heartbeat; that simulator startup race has not
been independently reproduced or changed by this patch. This addresses the observed cold-start delay; a new full
Native mission has not yet established the resulting flight timing.

Qualified Layer7 electrical and bounded sensor-only disturbance updates now
persist only after actual Layer2/model consumption. Online records include
parent hashes, generations, phase values and consumption receipts, bound to
Offline knowledge hash, model ID and forcing hash. Empty failed episodes never
replace accepted knowledge. The immutable Offline SETD/handoff is preserved.
The current source change invalidates old model compatibility: one new Offline
training invocation without reset is needed before Online. Historical knowledge
and reports remain stored; incompatible state is not silently applied.

The initial reset default is now zero; the user's three-Online-run count is
preserved. Subsequent batches should use `--from online` to avoid rebuilding,
replacing forcing or retraining Offline. Per-run archives retain learning
snapshots; the all-attempt index displays goal error and consumed/published
knowledge generations. This is model adaptation, without a claim of guaranteed
monotonic flight improvement, sensor-pose transfer or physical qualification.

Forty-four targeted learning, prototype, sensor-contract and Native-session tests
passed, as did nine repetition tests and twelve shell tests (65 total controlled
tests). Zero-cycle failed-prototype reporting is covered. The broader historical
reporting suite could not complete because the source export lacks
`tests/fixtures/online_native_report_cycle.json`; an unrelated legacy fake Layer5
adapter test also rejects current model compatibility. Neither limitation was
bypassed. No real reset, Offline training or Native flight was run for this fix.

Episode 2's diagnostic report was regenerated from the original archived raw
Native evidence into `mission_repaired/`. Its Native MISSION_RESULT hash was
verified unchanged, its qualification remains FAIL, and the original batch's
RUN_REPORTS.html now links the repaired report. Batch evidence remains outside
the bundle under `../_validation/Phoenix_GNSSDenied_10Twins_Navigation/`.

## Numbered report views and reuse audit — 2027-01-01

Inspection of the user's actual `20270101_160646_217394` batch confirmed that
all three Online reports and the Offline report were already retained in the
external invocation archive. Only `mission`/`latest` shortcuts showed the last
run. The first flight recorded 4,493 cycles, published Online generation 1 and
had a 27.167385 m actual goal error. The second attempt recorded no flight cycles
and failed at ground commissioning with ENVIRONMENT_APPLICATION_PENDING. It did
not replace the learned state. The third flight recorded 4,492 cycles, consumed
the exact generation-1 hash and published generation 2 with that parent hash.
Its actual goal error was 17.686098 m. Native flight completion was PASS, but
report qualification remained FAIL because the model-feedback trace changed at
phase boundaries. These two flights do not establish a causal learning benefit.

The affected raw rows confirm phase-prior disturbance reseeding while retaining
a previous feedback route hash. Motion warm-start is now applied once; qualified
live feedback owns the model afterward. Electrical phase priors remain intact.
Ground calibration reacquires only transient pending environment application
within the existing duration-plus-ten-seconds deadline. All returned samples
still require validated forcing and a disarmed, grounded lifecycle. Persistent
failure, changed lifecycle or expired deadline is still rejected.

Both profile and public `reports/online/` / `reports/offline/` directories now
expose cumulative numeric links to independent archived run trees, plus a full
INDEX.html and profile RUNS_INDEX.json. Each run exposes KNOWLEDGE.json; Online
attempt receipts also have matching numbers in knowledge/online/attempts/.
Existing timestamped directories, external archives and latest shortcuts remain.
The user's current batch was indexed as Online 1/2/3 and Offline 1. SHA256 checks
confirmed that the current Online generation-2 state and immutable Offline
handoff were unchanged. Original Native results and qualifications were retained.
The initial-reset switch was found manually set to one and restored to zero in
accordance with the requested preservation of knowledge. Failure continuation
remains controlled by the existing editable switch and is now explicit in logs.

Forty-seven targeted learning, prototype, sensor and Native-session tests passed,
including pending forcing retry/deadline and live-feedback ownership. Eleven
repetition tests and twelve existing shell tests passed (70 controlled tests).
Numbered aliases, public/profile views, failed-attempt knowledge receipts,
idempotent indexing and cross-batch retention are covered. No new full Offline
training, Native flight, download or real reset was performed for this update.
The small control-source corrections change model identity, so one Offline
revalidation without reset is required before the corrected Online code starts.
Stored historical knowledge is retained; compatibility checks are not bypassed.
Receipts are in `../_validation/Phoenix_GNSSDenied_10Twins_Navigation/numbered_reports_20270101/`.

## Complete three-episode Online validation — 2027-01-01

The preceding user batch contained a startup failure with no recorded cycles,
a full flight with an erroneous phase-prior consumption receipt, and a flight
interrupted at cycle 751. All three report manifests had been produced, but only
one report described a complete flight. The startup failure had a missing GUI
status response misclassified as binding-identity mismatch. The interrupted
flight had a 0.308 s observation age before MPC submission, including about
0.266 s before computation. At phase boundaries, same-tick live electrical
feedback had overwritten a phase prior after its consumption receipt was issued.

Missing GUI responses now have a distinct transient classification and are
reacquired during ground commissioning within the existing deadline. The
control loop selects a fresh IMU observation before computation while retaining
its full integration interval. The existing 0.300 s submission-age limit
remains in force. Phase prior initialization is deferred when a qualified live
correction owns the tick, so consumption receipts reflect the actual predictor
input. Numbered indexes distinguish full mission, partial mission and startup
diagnostic reports. All advertised pages in zero-cycle diagnostic reports are
available with explicit missing-data content. `ONLINE_RETRIES=2` permits bounded
extra attempts for transient incomplete SITL missions after verified cleanup;
each attempt retains its own report, log and learning receipt. Earlier failures
remain visible in overall status.

An initial actual retraining attempt revealed the Layer5 one-episode KStore
admission limit. The launcher now preserves the previous KStore and knowledge
version before explicit retraining, creates a new per-episode store and restores
the previous version if training fails. The original KStore admission rule
remains intact. The successful actual validation used existing data and builds,
no factory reset, one complete Offline training invocation and three full Native
Online invocations. The previous knowledge version is archived externally.

| Online iteration | Report number | Recorded cycles | Actual goal error (m) | Qualification | Published generation |
| --- | --- | ---: | ---: | --- | ---: |
| 1 | 4 | 4498 | 66.440 | FAIL | 1 |
| 2 | 5 | 4498 | 12.145 | PASS | 2 |
| 3 | 6 | 4510 | 9.931 | PASS | 3 |

All three flights recorded touchdown, normal DISARM and successful Native
cleanup. Every full Online report contains 38 HTML pages and 370 manifest-listed
files, and the Offline report contains 36 HTML pages and 261 manifest-listed
files. All report-file sizes and SHA256 hashes were verified after archiving.
All advertised page links exist. No retry was needed during the successful
three-flight execution. The exact parent hashes and actual first-cycle motion
and power model values establish that iterations 2 and 3 consumed the preceding
Online generations. The observed decrease in goal error is an experimental
result, not a guarantee of monotonic improvement. The first flight exceeded the
unchanged 25 m goal-error criterion, so the overall batch correctly remains FAIL
despite all three reports and missions being complete. Iterations 2 and 3 passed
the independent required qualification checks. Supplementary desktop screenshot
verification was incomplete; this did not change any mandatory check.

Seventy-six controlled tests passed (51 learning/prototype/realtime and
Native-session tests, 13 repetition tests, 12 shell tests). The previous user's
zero-cycle startup report was regenerated as a separate 38-page diagnostic
report with the original raw result hash unchanged. Actual validation evidence,
archived previous knowledge and the new batch report index are outside the
bundle under `../_validation/Phoenix_GNSSDenied_10Twins_Navigation/complete_online_fix_20270101/`.
