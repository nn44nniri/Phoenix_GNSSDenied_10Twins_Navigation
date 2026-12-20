# Comprehensive Native Online Guidance Reports

This plugin builds online guidance reports from the actual session data in `reports/online`. The PASS version guidance engine, FMUs, settings, binaries and logic of the 2 to 7 layers have not been changed. The report builder files are located under `scripts/online_reports` and run after the Native command ends; they produce no pilot command or state navigation.

## Perform the main mission with the report

From the `TDOC_v20260911_2052` branch:

```bash
source configs/environment_fixed.sh
"$PYTHON" scripts/run_online_with_reports.py --config configs/tdoc.yaml
```

This input executes the same canonical command as the following in the child process:

```bash
"$PYTHON" -m tddt_tdoc.cli --config configs/tdoc.yaml nav-online \
  --reuse-existing-offline-knowledge --online-episodes 1 \
  --online-max-cycles-per-episode-auto
```

Only the location of the evidence with `--online-realtime-output` is connected to the report session folder. The path and destination of the mission are not shortened. **The canonical command itself keeps its previous behavior without the input accompanying the report**; To automatically generate this set, `run_online_with_reports.py` is used.

The same compatible prior must be available before execution; the report maker does not reset, refresh, install dependencies or auto-training. After accepting prior, the forcing or control code must not be changed to cross the barrier. The wrapper hashs the pre/after model identity, YAML, handoff, KStore, forcing and all `reports/offline` files.

## Output structure

```text
reports/online/
  INDEX.html
  ONLINE_JSBSIM_SUMMARY.json
  ONLINE_VALIDATION.json
  ONLINE_FLIGHT_PERFORMANCE.html
  ONLINE_FLIGHT_PERFORMANCE.json
  latest -> runs/<run-id>/
  mission -> runs/<run-id>/mission/
  evidence -> runs/<run-id>/evidence/
  runs/<run-id>/
    evidence/
      invocation.json
      preservation_before.json
      preservation_after.json
      preservation.json
      native.log
      native/{startup.json,cycles.jsonl,telemetry_wire.jsonl,MISSION_RESULT.json}
      windows/{native_observations.jsonl,...Images and manifestthe Real...}
      native_session/...Copy Log and binding The same after the end...
    mission/
      ...Reports HTML, CSV, JSON and JSON.GZ...
      assets/{plotly.min.js,explorer_data.js,details_*.js}
```

Each run gets a fresh run ID; the previous run will not be deleted or overwritten. `latest`, `mission` and `evidence` are just pointers for the recent run. A pre-existing normal file or folder with these names will not be overwritten without permission. For full report and image transfer, the run folder including `mission` and `evidence` should be moved together.

## Reports and semantic difference with offline

All 28 output names included in `reports/offline/mission` are also covered in the Online set. The `REPORT_EQUIVALENCE.json` file records the matching of each of them. The filename does not mean that the data, control contract, or certificate domain are identical.

| Report | Data from the Online |
| --- | --- |
| `MISSION_MANAGEMENT_DASHBOARD.html` | Route, altitude, destination, climate, commands and timing of the same meeting |
| `MISSION_ROUTE_3D.html` | independent physical path, MESA estimates and selected predictive endpoints |
| `LANDING_ENERGY_TIME_REPORT.html` | Horizontal error of landing site, north/east components, total time and energy and dissociation of steps |
| `LAYER3_DYNAMIC_NETWORK_REPORT.html` | Three-Twin network, full snapshots, times, hash, L4/L5 consumption and previous feedback path |
| `LAYER4_OPTIMIZATION_2D/3D/TIMELINE.html` | All candidates, scalar cost, selection and limited feasibility; FF/Pareto are not claimed |
| `DECISION_ACCURACY_EFFICIENCY_REPORT.html` | Estimation error, residual prediction, control period and separate source energy data |
| `VTOL_PHASE_DASHBOARD.html` | Truly executed phases and evidence of call/disaRM; not certificate all 11 phases |
| `SENSORS_ACTUATORS_REPORT.html` | IMU, mag, baro, pitot, pilot command and real PWM FCU |
| `LAYER7_FEEDBACK_REPORT.html` | Feedback accepted, model version, timed residual and disturbance parameter |
| `EXECUTION_EVIDENCE_REPORT.html` | Independent checks, identity preservation and real six-window images |
| `WIND_CAUSALITY_REPORT.html` | Climate and observed errors; no-wind experiment not executed and causality not claimed |
| `SARG_CRP_TREEMAP.html` | Just context prior offline; active selection/visit count is not made online |

`DATA_AVAILABILITY.json` records all non-existent segments with cause. The non-existent value is not replaced by zero, successful false, or fictitious graph. In particular, FF certificate, old seven-fold costs, Pareto, wind causal effect, and full atmospheric application are not extracted from this profile.

## Accuracy, Energy and Provenance

- The `navigation_*` fields are from MESA estimates and the `physical_*` fields are from SIM_STATE only for evaluation/display. The report maker does not return any to the control.
- Assistive telemetry is selected as-of the consumed IMU message; servo or future battery is not used for the previous cycle.
- Destination accuracy is recalculated independently of MAVLink2's exact pose and mission destination. `error` as a result of the driver is not considered PASS compliant.
- The AP_BattMonitor power in SITL and the WingMPET power are reported separately. The battery model is not a hardware calibration simulator or control energy budget; Wing has input SOC=1 in the current profile. Incompatibility/zero charge is apparent in `ENERGY_DATA_QUALITY.json`.
- The command unit is pilot-domain; the output PWM of the FCU is displayed as independent actuator data and is not confused with the motor command.
- The probe reads all structured data cycles in groups of 64 when needed. `DECISION_POINT_DETAILS.json.gz`, `MISSION_DETAIL_TIMESERIES.csv`, and `RAW_CYCLE_RECORDS.jsonl.gz` are available for full review. The 3D graph samples only the predictive representation endpoints; the CSV and raw archive hold all cycles.
- `REPORT_MANIFEST.json` hash records the outputs, source report maker and inputs of the same session.

## Landing accuracy, energy consumption, and time traveled.

This section is automatically created with the same `run_online_with_reports.py` input on each new run. The independent `LANDING_ENERGY_TIME_REPORT.html` file and `LANDING_ENERGY_TIME_METRICS.json` processable output include:

- **Landing accuracy:** Horizontal geodesic distance WGS84 From defined destination to last raw position `SIM_STATE` After the landing; In addition to the northern divide/the East East, Teleruns 25 Meters, Contact, ON_GROUND and DISARM. The last post-landing sample does not accurately measure the moment of first contact. Physical position is only used for evaluation; GPS Switch off and navigation remain on authorized sensors. Vertical landing error due to lack of valid independent reference, `null` is.
- **Time:** The time interval of the first to last cycle recorded in the FCU source clock, in seconds and minutes. Start-up, calibration, shutdown, or total battery duration are not included in this indicator.
- **Energy:** The trapezoidal integral of the `V × I` SITL battery over the same interval, in Wh and Joules; only intervals with `0 < dt <= 0.5 s` and two valid samples are calculated. Time coverage and average power are also provided. Total consumption value with coverage less than 95% is not present; recorded energy is available on the part with separate data. This energy is not the same as the integral of the WingMPET model or hardware measurement.

The `PHASE_PERFORMANCE.csv` file presents the time and energy of each continuous segment of the take-off, destination move, descent, final descent and contact fixation phases. Each interval belongs to the phase of its initiation cycle; the last instance has a duration of zero. Thus, the sum of the times and energies covered by the steps is consistent with the total value of the same interval. The name of the steps is the same as the actual phases recorded; the dummy phase is not added.

## 3D map of Earth with Plotly

`MISSION_ROUTE_3D.html` now has an `Plotly Surface` level of the ground elevation band with alignment lines, color physical path in terms of flight steps, origin, destination, optional MESA estimates and optional endpoints. Clicking the chart guide can turn each layer on/off; rotation, magnification and viewing time/cycle/height is possible with the mouse. The browser must support WebGL; the 2D path remains on the same page.

The first source, **is the raster registered in binding session Native**. The hash file is checked before use; if the file has been changed or deleted, the ground is declared non-existent and not replaced by another file. Only in the absence of binding, the map set with the context label can be used without claiming session matching. The new DEM report maker does not download or change control data.

- `TERRAIN_CONTEXT.json`: Path and source hash, CRS, band, coating, sampling method and validity limits.
- `TERRAIN_SURFACE.json`: Sampled network of elevations in the route and destination range with 250 margin meters; maintainable after reset or transmission of reports.
- `TERRAIN_ROUTE_HISTORY.csv`: MSL height of the object and estimate, DEM height below the object position and their difference for each cycle.

Horizontal coordinates, East/North are the geodesic locality relative to the origin. Ground elevation is read by bilinear interpolation at the center of the pixel; the outside of the cover or nodata is not converted to zero. The object path height is the same as the raw value `SIM_STATE`; the MESA/prediction height is obtained from `origin.altitude_msl_m - down`. **The path on the ground is not draped or displaced and the altitudes are not exaggerated.**

MSL data convention is used, but independent datum/geoid matching is not proven. Dem representation also means applying the same unevenness to physical contact JSBSim, enforcing the ground limit on control, or certifying a safe distance from the ground.

## Review of short steps and wind direction in 3D report

The `MISSION_ROUTE_3D.html` page, in addition to the general terrain map, has a section **3D details and telemetry of each stage**. This view shows the takeoff first. The list above it switches between all the recorded continuous sections, including vertical descent, final descent and contact stabilization. All samples of the same section, even multi-centimeter movement after contact, are kept.

The axes of detail view, Meters are at the start of the same stage relative to the position of the object; Position MSL and the cycle number and the original time hover They remain. The change of origin is only for dramatic enlargement. Raw track or state Control does not change. The four graphs at the bottom of this view at the same time as the selection stage, Height of height, Speed, roll/pitch Body and Layer Commands 5 They will display. Table of steps, Duration, Number of cycles, Range of height, Maximum speed, Body condition, Energy SITL, Distance to destination, ARM observed on receipt and provide the number of feedbacks. Start/End of timeframes same definition `PHASE_PERFORMANCE.csv` It has the; The last sample has zero duration.

The arrow's initial location and time correspond to the same sample. The arrow's length is representative for readability and is not the actual displacement of the drone or the drift prediction. `(E,N,-D)` is used in converting the NED vector to the East/North/Up scene. The round clock angle is calculated from true north; the meteorological direction **FROM** is `(TO+180) mod 360`. Horizontal direction is absent in the calm horizontal wind; dummy zero degrees are not made.

The independent time chart shows horizontal/three-dimensional velocity, FROM/TO direction, and N/E/Down components for all cycles. The displayed wind is **MicroMet** model; the measurement of ultrasonic wind or the complete accuracy of its application is not claimed in the simulator. The arrow views are sampled, but the following output holds all data:

- `ROUTE_WIND_HISTORY.csv`: Wind all cycles, directions, position, time, forcing hash and model age.
- `ROUTE_PHASE_DETAILS.csv`: Details of each continuous mission segment.
- `ROUTE_DETAIL_CONTEXT.json`: Wind direction contract, demonstration samples and cover stages.

These sections are also automated after each run of `run_online_with_reports.py` and do not require a new control or binary execution.

## 3 Layer Dynamic Network Dedicated Page

`LAYER3_DYNAMIC_NETWORK_REPORT.html` is automatically generated in each reporting execution and is accessible from the Report List and the All Pages menu. Its source is the `L3` field itself in the `cycles.jsonl` session; the network or new sensor data is not controlled.

This page contains the following:

- Selecting all cycles with the list and time bar, going to the start of the stage and going to apply the next fresh feedback; selecting the cycle is synchronized with the general explorer reporting.
- Directional diagram of the dependencies recorded in `couplings`; three Twins are displayed inside the shared box and the L4/L7 nodes outside it. Click Twin to open the full package of the same snapshot; click the edge to see the witness and its validity range.
- Transaction information, snapshot hash, time of each Twin, NED reference, navigation ownership, reference, stated constraints and prior role.
- Independent hash review, L2 content parity with snapshot, MESA/Wing source time, connecting climate time/forcing to Wing, referring L4/L5 and candidates to the same snapshot, and connecting the model to the previous feedback path.
- Matching/inconsistency/data non-existent across all cycles, climate age trends, model versions, fresh feedback and number of snapshot consumer candidates.

MESA/Wing are contemporaneous, but age-restricted MicroMet is consumed; the climate age limit in Native monitoring is three seconds and is not confused with `max_navigation_age_s`. MicroMet's connection to MESA is primary in couplings, prior, and current wind observation is not for navigation.

The topology is calculated from each cycle's own couplings. In the recorded execution, the structure of the five dependencies is fixed; the observed dynamics occur in the state of Twins, climate, reference and model parameters. Adaptive edge weights, automatic rearrangements, distinct transition delays for each edge, and complete formalism certificates are not present and cannot be constructed in this data.

For feedback, the accepted output of L7 is recorded in the report memory only after checking the snapshot of the same cycle. Therefore, the feedback of the same cycle cannot be verified as prior to that cycle. Keeping a route hash in subsequent cycles does not count as fresh consumption. Version changes and model parameters are adapted to the previously accepted output.

The accompanying outputs:

- `LAYER3_NETWORK_SUMMARY.json`: Coverage, review result of each condition, number of topologies and feedback paths.
- `LAYER3_NETWORK_TIMELINE.csv`: All cycles, times, hash, downstream referrals and feedback status.
- `LAYER3_NETWORK_EDGES.csv`: All the declared dependencies of each cycle with the witness domain.
- `LAYER3_SNAPSHOTS.jsonl.gz`: Full content of original snapshots without creating a replacement state.
- `assets/layer3_index.js` and `assets/layer3_*.js`: Details of the cyclic 64 groups read locally when selecting the cycle; CDN or Internet are not required.

The network evaluation is separate from the native result: incomplete data, `BLOCKED`, and detectable inconsistencies are reported as `FAIL`; the presence of PASS as a result of the driver alone does not make this page PASS.

## Independent details of 3.2 substrate on the same network page

The section "3.2 substrate — network coupling separately" at the beginning of the network screen synchronizes with the snapshot public explorer. The cycle selection in each shows the same cycle information in both sections. This section does not run the full `Layer3Engine.plan_network/step` engine; the actual fields in `L3` read the same session.

The terms are the 5 to 10 sections of the `doc_v2/TDDT_Dynamic_NTwin_v6/TDDT_Dynamic_NTwin_Layer3_details_FA_v4.md` document and the 43 contract in `TDDT_Dynamic_NTwin_TDOC_details_FA_v5.md`. The path and hash of these documents and reference sources are recorded in the `LAYER32_COVERAGE.json` output.

The main breakdowns of the report:

- **Internal graph of three Twins:** In the recorded execution, there are three declared relationships between MESA, WingMPET and MicroMet; one of them is merely the primary prior. Wing→L4 and L7→Wing are boundary relationships and do not fit into the matrix of three Twins.
- **Declaration matrix D:** row, origin, and column, destination. One is the relationship declared in `couplings`; zero means undeclared. This matrix is not the actual gate `a`, the intensity matrix `K`, or the numerical execution of the transition. The second matrix only shows relationships other than the initial prior.
- **Official Outputs:** Actual status and value of `STD`, `G`, `W`, `K`, Six Intensities, `Φ`, `C*`, `J_C`, `Ω`, Stability Assessment, `X_E`, `LCI`, Margin and Policy Version are independently checked. The listing of `couplings` in the Native Profile, `K` is not numeric.
- **Mane Details:** The value visible in the source packet, timestamp, packet age are displayed in snapshot, destination binding, and matching witness. Values `a`, `K`, six intensities, and `τ` are filled only with the explicit field of the same record; hash or timestamp matching is not sufficient to generate hypothetical coefficients.
- *Inference boundaries: **Closed age or feedback acceptance cycle interval is not edge transfer delay. MicroMet current wind is not assumed to be the initial value consumed in MESA. `quality_score` and covariance are not epistemic weight W; residual layer 7 is not J_C; and the noncyclicity of the declaration graph does not result LCI=0.

In the PASS implementation used, the complete numerical outputs of the 3.2 substrate have not been published in the Native profile snapshot. The report shows them as `NOT_RECORDED` or for K, `DECLARATION_LIST_ONLY`. The Native historical result does not change with this data coverage declaration, nor is the complete formalism execution certificate created. If zero, false, null, or empty field is explicitly in the source, it is kept separate by status.

Added outputs:

- `LAYER32_COVERAGE.json`: Number of records, cover each quantity and reference documentation/sours with hash.
- `LAYER32_TIMELINE.csv`: Number of nodes, inner/border edges, declaration graph and state of each field in all cycles.
- `LAYER32_FIELD_COVERAGE.csv`: Count recorded, non-existent, null, empty states and list notifications.
- `LAYER32_DETAILS.jsonl.gz`: Complete description of all cycles; this is the output file of the report maker and does not replace the original snapshot.

3.2 cycle details are in the same groups as `assets/layer3_*.js` and its general catalog is in `assets/layer32_catalog.js`. These files are automatically generated after each run of the reportator. The source layers of control, FMUs, offline knowledge and forcing are not changed for this feature.

## Reproduction of reports from available evidence, no fresh flights

```bash
"$PYTHON" scripts/report_online_realtime.py \
  --config configs/tdoc.yaml \
  --source-dir reports/online/runs/<run-id>/evidence/native \
  --evidence-dir reports/online/runs/<run-id>/evidence \
  --output-dir reports/online/runs/<run-id>/mission
```

This command does not trigger the simulator or GUI. Reports must be written outside the raw evidence folder and outside of `reports/offline`. Changing reports does not change the log or the original flight result.

## The result of the plugin test

In the `20261105_095929_eac3f73b` implementation, the original mission was executed with the same model ID as the PASS version:

- model ID: `14e38c50ad391ce77e80c1bd316c7785438e61b7afa3ba5062541fae8999c73c`.
- Native session: `f93e205443694a76b98fd07cb8ff5b02`.
- 4458 cycle and 1665 unique feedback consumed.
- Physical error ending approximately 7.27 m; vertical contact, ON_GROUND and DISARM were confirmed.
- Control interval time 445.08 seconds; SITL battery energy is on the same interval as 58.56 Wh with time coverage 100%. The separate integral of the Wing model is about 9.76 Wh; the difference between the two models does not mean calibration or verification of energy budget.
- The DEM level of the same meeting was placed in 3D view with the confirmed hash, 90×90 network and elevations from about 1625.95 to 1913.05 meters. The report is reproduced from the evidence of the same flight and does not imply a fresh flight or a resolution of the ground contact model discrepancy.
- Model, binary, handoff, forcing, KStore and offline reports were equal before/after.
- Reporting does not claim control improvements or lifting restrictions on formalism. The result is still specific to tested VTOL profiles and time-off artificial drift.

The report builder tests are in `tests/test_online_reporting.py`; they cover incorrect data foresight, raw manipulation, error-ridden PASS, independent computed destination, data-free input, non-rewrite source/offline, time/energy summation of steps, height reference, and DEM rejection with incompatible hash.
