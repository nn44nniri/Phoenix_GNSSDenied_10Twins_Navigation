# Audit Report of the implementation of FFD-EURT v0.4.0 and compliance with formalism — Edit 1

**Date:** 8 December 2026 — **Domain:** Offline research review DT4; neither physical verification nor operational application verification.  
**Total Result:** Successful numerical execution and reviewable outputs; **Complete compliance with formalism is rejected.** This report is for determining corrective works of the next version; no original files have been changed.

## 1. References and audit procedure

- [User executed archive](https://drive.google.com/file/d/144a6UI4tzN7KXljbpyll3EzZoHSKJNaZ/view) — `ffd_eort_20261205_1824_runed.tar.gz`, 79,227,175 byte, SHA-256: `32055e8dfa5f7ea1aa34292c409df61ad9cee1814afe95536348c5485e22ed1a`. The recovered file hash is identical to Drive. Archive extracted; 559 member (includes folders), no absolute path/parent traverse or symbolic link in the member list.
- [Formalism FFD_EORT_3D_Formalism_FA_v1](https://docs.google.com/document/d/1XBpnLy6hepQnmArc-WYtcwnGSS_QVT6L/edit), version 1.0.0, 4 December 2026, relations (1) to (54), objectives O01–O20, chats G01–G14, profiles P0–P3, validation scheme V01–V15 and contracts §13–14.
- [CLI Guide](https://docs.google.com/document/d/1WUd8MZamg9yNEaHC6O2R5E3fv3JO6FoJ/edit), SHA-256: `569e1088dfc733a6f0eaea6ad04deac718d94b08c919a6eb61124a1516dcbf0b`.
- Internal evidence: `src/main.cpp`, `include/ffd.hpp`, `include/solver_io.inc`, `include/field_io.hpp`, `include/momentum_upwind.inc`, `tools/prepare_geometry.py`, `tools/prepare_report_geometry.py`, `tools/report_template.html`, `docs/equation_code_test_matrix.csv`, `docs/PORT_CONTRACT.md` and `docs/INPUT_CONTRACT_FA.md`, actual configurations and outputs.

Methods: Compare source and documentation; read all index and frames of 13 new execution; control cell/field count, time, finite or null values, identity of multiple diagnostic relationships and compare JSON content inside 8 HTML with original files; checkpoint comparison; read existing CTest log. Historical results of `results/` have been separated from new root runs. CTest or solver has not been re-executed and visual/interaction control of the browser has not been re-executed; HTML data and code have been reviewed.

### 1.1. Package integrity

- From 232 path `SHA256SUMS`, 224 paths were verified without hash discrepancies; 8 file `reports/{dem,dem_extensions,dem_fields,dem_subset,phoenix,phoenix_extensions,phoenix_fields,verification}.html` does not exist in this archive. This archive completion error is relative to the distributed version manifest, not proof of frame failures. `reports/` is empty; 8 reports are new in CLI branches.
- SHA-256 The `build/ffd_eort` and `bin/ffd_eort` files are the same: `ce6812d6c8da8beb0f3bbaa7cdf62672c6fbfb7b47d2811475941c3719b29572`. `build/CMakeCache.txt` represents Release. Absolute CMake paths belong to the user's execution environment; create a new build to move to another system and do not use the previous cache.
- `build/Testing/Temporary/LastTest.log` has recorded the execution of each 9 test at 8 December clock 13:22 EST with Test Passed result (core, invalid_cli, manufactured_thermal_convergence, hybrid_sgs_viscous_stress, physical_extensions, offline_epistemic_math, field_inputs_restart, linear_internal_wave_frequency, micromet_index_adapter). This log is the user's execution, not the retest of this audit.

## 2. Answer to the first question — the actual conformity of the outputs

### 2.1. Quantitative Results New Runs

All 13 `run_summary.json` outside of `results/` report completion. 61 frame, 212,207 fluid cell record, and 59 internal step runtime instance were checked. Each 49 record has columns; JSON time is compatible with `index.csv`, all non-null values are finite.

| the Performance Branch | Method | Physical range (s) | Frame | The step recorded | Maximum RMS Divergence (s−1) | Maximum local divergence (s−1) | Maximum relative flux | wall (s) | RTF | P50/P95/P99 (ms) |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `cli_base/dem` | SL_HYBRID | 0–4 | 5 | 4 | 8.941e-08 | 4.403e-07 | 3.488e-07 | 1.283050 | 3.1176 | 252.33/252.91/252.91 |
| `cli_base/phoenix` | SL_LINEAR | 0–0.09 | 4 | 8 | 1.490e-09 | 6.260e-09 | 1.323e-11 | 1.108460 | 0.0812 | 110.92/117.12/117.12 |
| `cli_extended/dem` | UPWIND | 0–2 | 3 | 2 | 9.919e-08 | 4.321e-07 | 3.488e-07 | 0.349834 | 5.7170 | 94.96/95.64/95.64 |
| `cli_fields/dem` | UPWIND | 10–14 | 5 | 4 | 9.966e-08 | 4.251e-07 | 3.981e-07 | 0.699207 | 5.7208 | 95.96/97.01/97.01 |
| `cli_fields/phoenix` | UPWIND | 20–20.09 | 4 | 9 | 1.288e-09 | 5.836e-09 | 8.264e-12 | 1.774910 | 0.0507 | 133.39/227.53/227.53 |
| `cli_fields_explicit/dem` | UPWIND | 10–14 | 5 | 4 | 9.966e-08 | 4.251e-07 | 3.981e-07 | 0.710483 | 5.6300 | 97.15/97.68/97.68 |
| `cli_length/verification` | SL_LINEAR | 0–0.15 | 6 | 5 | 2.980e-09 | 9.463e-09 | 1.503e-10 | 0.234834 | 0.6387 | 20.05/20.37/20.37 |
| `cli_restart_a/dem` | UPWIND | 10–12 | 3 | 2 | 9.893e-08 | 4.251e-07 | 3.981e-07 | 0.379596 | 5.2688 | 95.58/96.14/96.14 |
| `cli_restart_b/dem` | UPWIND | 12–14 | 3 | 2 | 9.966e-08 | 4.251e-07 | 3.950e-07 | 0.393445 | 5.0833 | 99.90/103.26/103.26 |
| `cli_vector/verification` | SL_LINEAR | 0–0.15 | 6 | 5 | 2.987e-09 | 1.186e-08 | 2.039e-10 | 0.250282 | 0.5993 | 21.41/21.68/21.68 |
| `cli_verification/verification` | SL_LINEAR | 0–0.15 | 6 | 5 | 2.980e-09 | 9.463e-09 | 1.503e-10 | 0.234155 | 0.6406 | 20.23/21.05/21.05 |
| `field_run/dem` | UPWIND | 10–14 | 5 | 4 | 9.966e-08 | 4.251e-07 | 3.981e-07 | 0.702824 | 5.6913 | 95.85/96.86/96.86 |
| `vector_run/verification` | SL_LINEAR | 0–0.15 | 6 | 5 | 2.987e-09 | 1.186e-08 | 2.039e-10 | 0.252336 | 0.5944 | 21.76/21.99/21.99 |

P50/P95/P99 With the method nearest-rank from `step_latency.csv` Each performance is calculated. Sample numbers are too small to sustainably estimate high percentiles. RTF From the summary of the same performance, Includes writing frames and without initialization is; Include all costs TDOC/serialization/checkpoint is not. RSS/CPU Process is not recorded in these new runs; Historical Values `results/*/performance.json` should not be attributed to these performances. in DEM Basic implementation RTF=3.11756 and Phoenix Base RTF=0.081194 is; Execution Phoenix Axis File RTF=0.0507068 It has a. These numbers are capable real-time Hardware does not prove the target.

- Maximum RMS divergence between all new frames: `9.965585845e-8 s^-1`; maximum local divergence: `4.402776493e-7 s^-1`; maximum relative flux: `3.980957631e-7`; maximum residual pressure: `9.965585845e-8 s^-2` and recorded frame CFL: `0.4808898093`. Compatible with typical CFG values (`div-tol=1e-6`, `flux-tol=1e-5`, `tol=1e-7`, `cfl=0.5`). This is only a review of stored frames; current metadata does not fully record effective tolerances, and all internal steps cannot be independently audited.
- Absolute flux DEM is file-driven up to `0.8816176322 m³/s`; due to amplitude size, relative flux and cellular residual must be interpreted at the same time. Small divergence alone does not prove momentum or energy survival or physical correctness.
- Recalculation from 212,207 row: Maximum size difference of `9.97e-10 m/s` speed vector; updraft and downdraft are exactly compatible with max(0,±w); diagnostic pressure with `p_b+rho*pi` to `7.22e-5 Pa`; flotation with `g*(theta-theta_b)/theta0` to `1.64e-9 m/s²`; RMS calculated divergence from cells is compatible with diag to `4.62e-18 s^-1` (JSON rounding). Thus part of the diagnostic relationships were virtually controlled; independent reconstruction of PDE and MAC funds balancing across all frames from the output of the cell center is not possible.
- `cli_fields/dem`, `cli_fields_explicit/dem`, and `cli_restart_b/dem` have the same token-token checkpoint at 14 s; `field_run/dem` has a maximum difference of zero in the state numerical section (after the header). This sees state reproduction and Warm Start. The headers/settings of some iterative runs are different; for example, sound speed is unknown in `field_run/dem`. The first frame of the restart has no time derivative; diagnostic history is not the same as state.

### 2.2. Covers physical output and unknown data

| the Group | Witness | Arbitration |
|---|---|---|
| Square u,v,w, speed, theta, pi, div, w± | any 13 run | Available; Center cell field of MAC mode, numerically not measured |
| Derivatives J, Tawai, Strain and Cut Rates | Per frame DEM only 2459/3715 = 66.19% and Phoenix only 5163/7875 = 65.56% full stencil fluid cell | null near border/solid is correct; this product is not valid for the entire domain |
| Oily Time Derivative | The first frame of each run/restart null; in later frames the difference of two frames is stored | frame-dt dependent, neither internal step derivative nor gust separation guarantee |
| Pressure, absolute temperature, N2, Ri | Available, Ri-based cutting momentary and in invalid stencil null | Ri The mean underlying formalism and hydrostatic test of input is not complete |
| Density and RH and six covariance components | in `cli_fields/*` and existing file-driven runs; in null base | Primary field; passive RH, constant input covariance and not uncertainty forecast |
| Mach and density | In DEM and Phoenix the base are both unknown; in the axis file has sound speed and density | gate Physical Boussinesq domain not verified at all performances; thresholds not calibrated |
| Definition of R_lambda/R_tau | In all 13 run checked null | Physical separation of wave/wind/cut is not proven |
| SGS and νt | Active closure; maximum νt in diag | νt is not equal to TKE or actual TI |
| Forcing and Surface Flux | Controlled Tables or Fixed Parameter | No independent environmental observation or true microMet forcing was observed in file-driven runs |
| Knowledge and uncertainty | `meta.status=RESEARCH_ONLY_UNVALIDATED` and uncertainty/reliability=null | Correct abstinence from falsifying credentials; but TwinOutput contract is not perfect |

The actual data sample solve (not the measured wind): in `cli_base/dem/frame_1.json` w is between −1.247049139 and +1.104281402 m/s; in Phoenix the base in the 1 frame is between −0.2179005331 and +0.2545368314 m/s. This is only the output amplitude of the model with controlled forcing, and the thermal/topographic origin or physical validity of the mark alone have not been proven.

### 2.3. HTML Reports

| File file | Frame times (s) | Data control |
|---|---|---|
| `cli_base/dem_2d.html` | 0, 1, 2, 3, 4 | Full JSON matching with reference frame |
| `cli_base/phoenix_3d.html` | 0, 0.03, 0.06, 0.09 | Full JSON matching with reference frame |
| `cli_fields/dem_2d.html` | 10, 11, 12, 13, 14 | Full JSON matching with reference frame |
| `cli_fields/dem_combined.html` | 10, 11, 12, 13, 14 | Full JSON matching with reference frame |
| `cli_fields/dem_subset.html` | 11, 12, 13 | Full JSON matching with reference frame |
| `cli_fields/phoenix_3d.html` | 20, 20.03, 20.06, 20.09 | Full JSON matching with reference frame |
| `cli_restart_b/report.html` | 12, 13, 14 | Full JSON matching with reference frame |
| `cli_verification/report.html` | 0, 0.03, 0.06, 0.09, 0.12, 0.15 | Full JSON matching with reference frame |

Reports have real frame data in their file. Cut Views Report Code, Profile Profile, Point Time Series, Provides indicators and reference geometry. `report` Selects only the frames stored inside the interval; Doesn't make new frame in mid-time. playback with `setInterval(...,250)` to every frame 250 ms Showtime, Independent of physical time; So not the show real-time Nor is the same timescale for irregular intervals. Time on the axis of the graph is from real data. `--geometry` It's just a show; template It was just shape/origin/spacing It adapts for reference display, No Hash Mesh Identity and Mask. New reports manifest, Calibration Uncertainty, RSS or percentile They are not perfect; Chart production does not mean completing formalism.

### 2.4. Separation of previous and new evidence

`results/field_runs`, `results/extension_runs`, `results/grid_refinement` and `results/ctest.log` Remains of the distributed package. 224 Healthy hash verifies existing listed files with manifest They are also distributed. We did not count them as a new user test. Old Data Refining: DEM On three networks 8×8×10, 16×16×20, 32×32×40 With the criterion of average high speed the trend amplitude is non-uniform and GCI=null; Phoenix with 13×13×6, 26×26×12, 52×52×24 Conditional estimation GCI=1.479% and p=1.80659 for the same criteria. Wave test in new user log: 0.069401 Against 0.0699189 rad/s, Relative error 0.740836%; The controlled problem and not the actual atmospheric wave. This evidence neither proves the accuracy of the actual field, nor is it sufficient for all outputs.

### 2.5. Audit any 54 relationship

The internal matrix of v0.4.0 has 22 IMPLEMENTED_NUMERICAL, 29 PARTIAL and 3 EXTERNAL (two subscribers, one external owner). This count is **the declared classification of the package**, not the percentage of the independent verification of this execution. In the table, "N" is the numerical implementation reported; "P" partial; "E" out/shared. The evidence/restriction column is from the output and source audit; the existence of the offline function does not equal output generation in the user's execution.

| Relationship | The subject | Status Closed | Arbitration Audit / Remaining Work |
|---:|---|---|---|
| 1 | the ENU/NED Framework | P | Native UTM and XYZ; ENU/NED conversion and unverified datum. |
| 2 | MSL/AGL | P | Origin height and available DEM; h_AGL is not valid in query output. |
| 3 | Internal state | P | checkpoint has states; context/lease identity and background refresh are not complete. |
| 4 | Ma and density difference | P | Bases null; file-driven has conditional gate, not calibrated domain credentials. |
| 5 | Continuity | N | RMS and maxdiv frames were controlled; the funds data is not all steps. |
| 6 | Momentum | P | Three methods were implemented; voxel approximation and lack of independent tension/movement equilibrium. |
| 7 | Strain tensor | P | Derivatives are complete only in stencil; coverage 65–66%. |
| 8 | theta and buoyancy | N | Floating relation was controlled on all records; constant reference input. |
| 9 | Heat transfer | P | Existing forcing and boundary table; spatial/temporal flux of general level and equilibrium is not perfect. |
| 10 | Background/Diagnostic Pressure | N | p_diag was controlled; uncontrolled independent external input hydrostatic. |
| 11 | SGS | P | Smagorinsky enabled; wall-distance approximate, does not have independent calibration. |
| 12 | N2 and Ri | P | Ri momentarily instead of cutting mean; real untested layering. |
| 13 | Wave Dispersion | N | Test CTest controlled wave 0.74%; unknown atmospheric open wave. |
| 14 | Network Dimensions | N | shape and count compatible; length mode outputs. |
| 15 | MAC funds | N | checkpoint and source; it does not have a full store of funds in each frame. |
| 16 | Memory Budget | P | Conservative estimate; RSS does not run the existing user. |
| 17 | Geometry Mask | P | Masks with identical meta; voxel not exact level; datum and NoData not perfect. |
| 18 | Characterization breakdown | P | Both ratios are null in all runs; gate credits the absent target-driven goal. |
| 19 | Wall of the Wall | P | Mask infiltration; roughness only horizontal surfaces; general tension and necessary independent control. |
| 20 | The Law of Logarithmia | N | Capability and implementation of extended; necessary reference surface profiles. |
| 21 | Thermal flux | N | Extended execution with trial input; not actual level validation. |
| 22 | Sponge | N | Model X+; incomplete general wave reflection/direction test. |
| 23 | Discrete divergence | N | The RMS relationship was recalculated on numerical output. |
| 24 | Gradient and DG | N | Source projection and CTest; independent funds/operator of all frames are not available. |
| 25 | CFL and buoyancy | P | CFL fewer frames than 0.5; timestamp and dt each step unrecorded. |
| 26 | SL Retracing | P | Linear/Hybrid Run; exact wall intersection is not complete. |
| 27 | Linear interpolation | P | Fallback Normalization of partial stencil differs from the strict condition of formalism. |
| 28 | Cubic interpolation | N | Hybrid test in log; field dem hybrid. |
| 29 | Hybrid bounded | P | Inside the limited stencil; fallback near the wall and its statistics incomplete. |
| 30 | Implicit publication of theta | N | Run and CTest; Perfect heat flux balance cannot be recovered. |
| 31 | Release of tension/momentum | P | UPWIND implicitly coupled; approximate border CV. |
| 32 | Projection | N | Accepted and residual frames are registered. |
| 33 | Boundary Pressure Bet | P | normal face table; X+ constant output; malformed generic tangential/pressure. |
| 34 | Relationship between Residual and Div | N | values reported; field residual is not pre-correction for independent test. |
| 35 | FFD-UPWIND | P | New performances; scalar flux and full momentum near voxel are not auditable. |
| 36 | query and J/omega/dWdt | P | 49 layer; spatial query offline, query freshness/lease does not have runtime. |
| 37 | Cut and w± | N | The mark and value of w± were controlled; physical correctness was not independent. |
| 38 | Welford and k_res | N | Offline tool and CTest; in 13 new root standard output statistics not generated. |
| 39 | TI and total covariance | P | resolved offline; subnet/cross covariance not calibrated. |
| 40 | OU Optional | P | Offline tool; not true prediction or three-dimensional field; not considered basic requirement. |
| 41 | Release of Covariance Query | N | Offline algebraic function; input covariance in frames does not have temporal propagation; query runtime is not complete. |
| 42 | Error bound | N | Offline function, no independent bounds calibrated for new output. |
| 43 | Relative speed | E | Owner of AirData/MESA; DT4 is not independent observation. |
| 44 | wind residual | P | Offline metrics function; new independent reference not available. |
| 45 | Mechanical energy | E | Owner of WingMPET; Computation of flow energy is not equivalent to the energy of the object. |
| 46 | Common Energy Balance | E | Shared responsibility; Derivative data available but not Common test. |
| 47 | Complexity / Memory | P | Registered latency; RSS/CPU and target hardware not. |
| 48 | RTF | N | run_summary for all; includes I/O frames, no init/TDOC. |
| 49 | Age and time | P | There are simulation clock and epoch; UTC/monotonic/lease and actual absent forcing date. |
| 50 | RMS and flux | N | Numerical control and RMS recalculation; balance of all independent funds not. |
| 51 | RMSE/Bias | P | There is no independent reference for new performances. |
| 52 | Sign agreement | P | Reference w is not observed; calibration not performed. |
| 53 | The cover is open. | P | Uncertainty Independent Forecast/reference is not available. |
| 54 | GCI | N | limited historical witness; invalid DEM, conditional Phoenix; new unrefined enforcement. |

### 2.6. Goals and chats and profiles

According to §10 formalism, DT4 owns the field and the environmental evidence, not the common target owner. This run provides only preliminary numerical evidence for O01–O10 (with limited conditions), O18 and part of O19/O20; the objective realization is not proven. O11–O17 and the common part of O04/O19/O20 depend on mechanical/energy/sensor/TDOC twins. O01 has a controlled flux but no independent thermal reference; O02 has a stepped geometry and w available but no independent reference; O03 has a finite derivative; O05 has a linear wave test but no atmospheric reflection/phase; O06/O08 do not have statistics and calibrated spectra; O07 is a numerical mark rather than observational accuracy; O09/O10 is a separate fixed object model and ground effect/propulsion/transition have not been validated. G03/G04/G05/G13/G14 have field infrastructure and forcing, but do not have independent evidence, time range and test.

P0: Offline execution and sensitivity study exist, but not full independent reference. P1: Frame set exists, but no queryable versioned library in terms of forcing/response with out-of-domain control. P2: Solve offline coarse and latency recorded; asynchronous execution with deadline and unconfirmed TDOC. P3: Independent network refinement exists; nested local block with parent boundary and interface test does not yet have.

Of the V01–V15 tests only limited controlled evidence is available including the Solve, Heat, Hybrid, Wave, Change Forcing and Rejecting invalid input; in §12.4 formalism must be specified for each V witness, pre-registered threshold and scope. V09/V13 requires independent reference, V12 common laboratory test, V14 simultaneous 9 twin on target, V15 failure injection are TCCF/TDOC contracts and are not validated in this package as new performances. CTest tests do not replace the entire VVUQ program.

### 2.7. Important gap in evidence generation

In each 13 The New Root `run` It was just `meta.json`, `index.csv`, `frame_*.json`, `step_latency.csv`, `run_summary.json`, `checkpoint.state` He created the; `field_manifest.json`, `performance.json`, `diagnostic_query.json` and `tep_numerical_evidence.json` They are not produced for any. Similar evidence in `results/` They belong to the previous performance. `tools/build_evidence.py` and `tools/build_revision_evidence.py` Fixed paths `results/...` They are aiming at; Simply running them on the current archive is not enough for new origins and may rewrite historical evidence. The next version should produce evidence for any run and actual effective config, hash files and the same epoch Connected. TEP Calibration requires independent data; Numerical records can be generated without new data, but U/V/R It is unknown.

## 3. Answer the second question — Where exactly are mesh and geometry?

### 3.1. Routes in package (relative to `ffd_eort/`)

| The route | Role |
|---|---|
| `data/phoenix/Phoenix_VTOL_MeshMatched_Compare_CenterStackFixed_v4.msh` | Surface mesh Gmsh 2.2 ASCII; 24,305 node and 48,360 triangle; hash with identical provenance |
| `data/phoenix/Phoenix_VTOL_MeshMatched_Compare_CenterStackFixed_v4.vspscript` | Witness unit meter and construct OpenVSP geometry; hash with same provenance; OpenVSP does not run in run |
| `data/phoenix/mask.txt` | Mesh is not computational; index of solid cells in Cartesian MAC network; real input solver |
| `data/phoenix/provenance.json` | Origin, scale, extent, grid and voxelization method |
| `data/phoenix/report_geometry.json` | Schematic reference geometry; HTML input |
| `data/dem/elevation_sample.csv` | 16×16 height sample extracted from DEM source; TIFF is not complete in this archive |
| `data/dem/mask.txt` | Volumetric Mask Ground Stepper; Inlet Solver |
| `data/dem/provenance.json` and `report_geometry.json` | Origin of the DEM and the Triangulated Display Surface |
| `configs/phoenix.cfg` / `configs/phoenix_fields.cfg` | Mask path, origin, spacing, shape and native frame |
| `configs/dem.cfg` / `configs/dem_fields.cfg` | Mask Path, Origin and Specification of UTM Earth |

Chain: `MSH + VSPSCRIPT (Unit Witness) → tools/prepare_geometry.py → mask.txt + provenance + CFG → CLI run → field frames → CLI report + report_geometry.json`. The MSH file is not read directly by `run`. `--mask` is the only computational geometry path; `--geometry` is the only `report` option for JSON reference geometry. `--mesh` parameter or general import MSH is not available in the CLI.

| the Network | shape | spacing (m) | Domain (m) | Solid / Fluid Cell |
|---|---|---|---|---|
| DEM | 16×16×20 | 79.869414×79.785242×25 | 1277.910630×1276.563879×500 | 1405 / 3715 |
| Phoenix | 26×26×12 | 0.04×0.04×0.04 | 1.04×1.04×0.48 | 237 / 7875 |

The masks of both scenarios were independently converted to the linear identifier of the cell, and precisely with `meta.solid` The base was the same. Phoenix About the coordinates x=[−0.15825154,0.18], y=[−0.33628731,0.33628731], z=[−0.04931466,0.04931466] It has a meter; Width y About 0.673 m With about 17 Cell cell cell, Thickness of thickness z About 0.099 m With about 2.47 Cells in the Basic Network. rasterization from AABB Uses triangles and filling isolation holes; May overestimate solid volume. The body is fixed, Real geometry doesn't mean solving precise currents on the real surface. DEM in UTM 13N and datum The altitude is not confirmed; Height of sample 1654.018 to 1885.894 m And there is no DSM/OSM No extra in the mask. Phoenix frame Native XYZ is, No ENU/FRD Confirmed.

### 3.2. Existing execution with pre-ready mesh

```bash
cd ffd_eort
./build/ffd_eort run --config configs/phoenix.cfg \
  --mask data/phoenix/mask.txt --root audit_phoenix_new
./build/ffd_eort report --case phoenix --root audit_phoenix_new \
  --from 0 --to 0.09 --view 3d \
  --geometry data/phoenix/report_geometry.json \
  --output audit_phoenix_new/phoenix.html
```

Paths are relative to cwd. Select new `--root` because the existence of `meta.json` will rule out re-runs. Use for DEM implementation similar to `--config configs/dem.cfg --mask data/dem/mask.txt`.

### 3.3. Change mesh and resolution

Click **Independent Copy** of the Package:

```bash
python3 tools/prepare_geometry.py
python3 tools/prepare_report_geometry.py
```

The first one DEM And also Phoenix the Process and CFG/Musk/provenance Rewrites the base; General Parameter `--mesh`, `--spacing` or `--case` It does not. In the branch Phoenix The first `*.msh` And the first `*.vspscript` from glob It will be selected; To switch geometry, Simply inserting multiple files into the selection folder is not reliable. Explicit name and geometry validation should be added. `--refresh-dem` Download and review Git blob is a source and is not required to reproduce existing data. The only change nx/dx in CLI, mask He will not make it again: Even if the indexes are inside the network, Solid physical position can be silently mistaken. Refining Tools `grid_refinement.py` is an independent study method, No import the Public Public. in the next version preprocessing With explicit direction MSH/DEM, Unit Unit, frame, transform, bounds, Resolution, Control control NoData and hash Joint Joint Joint grid-mask-geometry It is necessary. List of options `report --geometry` It should also be the same hash Connected.

## 4. Answer the third question — Simulation timing

### 4.1. Four independent time in existing CLI

| Parameter | Unit Unit | Meaning |
|---|---|---|
| `--initial-time` | s | Start time on model physical clock, non-negative; default 0; neither UTC nor calendar date |
| `--duration` | s | Solved duration from start/restart; end = effective initial-time + duration |
| `--dt` | s | Inner step ceiling, not fixed step requirement; with CFL, buoyancy, damping and reaching end frames are limited |
| `--frame-dt` | s | The time interval save frame; the first frame and the end frame are also stored |
| `--from` / `--to` | Unit `--time-unit` | Only frame selection interval in report; new simulation is not performed |
| `--time-unit` | s / ms / min | Only for report, not run; from/to is converted to seconds |
| `--inlet-period` | s | sinusoidal forcing period in simple boundary model; independent of duration or frame |
| `--boundary-field-file` / `--forcing-field-file` | column time_s | Boundary schedule and volumetric resources; linear interpolation between table times; out-coverage is rejected |
| `--restart-state` | The route | Start time from checkpoint with compatibility control; initial-time override should equal checkpoint time |

In CFG, the same key without `--` is written with `key=value`. CLI takes precedence over CFG. The primary file path should cover the primary epoch. Effective step according to `Solver::advance` is approximately min(dt_max, time left to frame, 0.98*CFL_limit/rate, 0.98*CFL_limit/sqrt(max)|N²|), 0.98/damping) is for active semesters. The last step may be smaller. The number of internal steps does not necessarily equal duration/dt. Physical time is not the same as computational latency ms.

### 4.2. Real Evidence of User Timing

| Scenario | initial-time | duration | dt_max | frame-dt | Real frames | Steps recorded |
|---|---:|---:|---:|---:|---|---:|
| the Basic DEM | 0 | 4 | 1 | 1 | 0,1,2,3,4 | 4 |
| Phoenix Stand | 0 | 0.09 | 0.015 | 0.03 | 0,0.03,0.06,0.09 | 8 |
| DEM File Axis | 10 | 4 | 1 | 1 | 10,11,12,13,14 | 4 |
| Phoenix File Axis | 20 | 0.09 | 0.015 | 0.03 | 20,20.03,20.06,20.09 | 9 |
| restart A | 10 | 2 | 1 | 1 | 10,11,12 | 2 |
| restart B | 12 | 2 | 1 | 1 | 12,13,14 | 2 |

`data/fixtures/dem/boundary.csv`: two times 10 and 14, each time 409 facet; forcing the same two times, each time 3715 cells. Phoenix: two times 20 and 20.09, 624 facet and 7875 cells at any time. These tables are artificially controlled; values between times are interpolated linearly. Changing `duration` to the outside of the table cover gives errors; changing the start time without the same initial file gives errors. `step_latency.csv` has only step_ms, without t_start/t_end/dt/CFL any steps; cause the number of 8/9 steps cannot be restored independently of the timed output.

### 4.3. Reproducible execution examples according to guide

Parametric example independent of the forcing file (test values, not actual conditions):

```bash
./build/ffd_eort run --config configs/dem.cfg --root demo_60s \
  --initial-time 0 --duration 60 --dt 0.5 --frame-dt 2
./build/ffd_eort report --case dem --root demo_60s \
  --from 0 --to 1 --time-unit min --view combined \
  --output demo_60s/dem_60s.html
```

Waiting: 31 frames If solved completed, 0 time to 60 s; new example 60 seconds in this audit have not been implemented. For available file-based data:

```bash
./build/ffd_eort run --config configs/dem_fields.cfg --root demo_field \
  --initial-time 10 --duration 4 --dt 1 --frame-dt 1
./build/ffd_eort report --case dem --root demo_field \
  --from 11 --to 13 --time-unit s --view 2d \
  --output demo_field/dem_11_13.html
```

Report Frames: 11,12,13, not all solved frames. For Phoenix with ms units only report in:

```bash
./build/ffd_eort run --config configs/phoenix_fields.cfg --root demo_phx
./build/ffd_eort report --case phoenix --root demo_phx \
  --from 20000 --to 20090 --time-unit ms --view 3d \
  --output demo_phx/phoenix.html
```

Sample of the Restart:

```bash
./build/ffd_eort run --config configs/dem_fields.cfg --root demo_a --duration 2
./build/ffd_eort run --config configs/dem_fields.cfg --root demo_b \
  --restart-state demo_a/dem/checkpoint.state --initial-time 12 --duration 2
```

In `dem_fields.cfg` the initial time of 10 is explicit; to restart in 12 it must be overrided. The same input files and compatible physical settings are required. Time is not manipulated/retimed in the forcing table. To build the new test with different time, `tools/make_field_fixture.py --config ... --output ... --epoch ... --end ...` only produces a test fixture and does not replace the actual meteorological source.

### 4.4. difference with formalism timing §11.3 and §13

The proposed step_to API with compute_budget, query time and freshness, publish time, deadline/lease, and TDOC/L3 connection is not yet operational. In the next version, the source timebase/epoch/UTC register (if indeed known), monotonic processing/receiving, actual dt, step/frame identifier, valid_at and age and deadline, without mixing clocks. For playback reporting, add the display speed and state option according to the time difference of frames; the current default of 250 ms display is fixed.

## 5. List of proposed amendments and the criteria for later version acceptance

Priority P0 = compliance barrier/tracking; P1 = essential improvement of accuracy and numerical evidence; P2 = architectural development/conditional validation. These priorities are the decision of this audit and are not the same as the P0–P3 formalism profiles.

| ID | Priority | Problem / Location | The proposed amendment | Testable Acceptance Benchmark | New data? |
|---|---|---|---|---|---|
| A01 | P0 | `run` does not have a per-root number manifest/TEP | Automatic generation of FieldDescriptor/TwinOutput, effective field hash and config, origin, U/Q/V/R isolated, null reason, version/context/stage | Refer each new run to the same file and epoch; hash all frames checked; unknown reference not falsified | Good |
| A02 | P0 | `meta.json` does not register full effective settings | Save full snapshot CFG+CLI, tolerances, build hash, source/forcing/geometry hash, model/timebase | Command reconstruction and numerical acceptance without guessing | Good |
| A03 | P0 | `--mask` lacks binding geometry and grid | Hash+shape+origin+spacing+frame, fail-closed when changing grid or mask | Modification of dx/mobs without remask should be rejected; mesh/geometry mismatch test | True transformation may require owner information. |
| A04 | P0 | `prepare_geometry.py` Select glob first, hard-coded and overwrite CFG | General preprocessing CLI with explicit file input, unit and grid and new output; Scale Control/NoData | Two same-name/different mesh files are rejected without explicit selection; generate repeatable masks and hash | Good |
| A05 | P0 | ENU/datum and AGL not perfect | Terrain/TDOC contract, CRS conversion and datum with provenance and validation gate; local XYZ stay independent | Known transformation test/roundtrip; unknown datum reject or label invalid | Valid datum/gram information is required |
| A06 | P0 | `step_latency.csv` Only latency, completion before writing checkpoint | Record t0/t1/dt/CFL/residual/flux/accept and monotonic time; write atomic file and completion after checkpoint | Any refactorable step; failure injection Write checkpoint should not be completed=true | Good |
| A07 | P0 | Deleted reports and inconsistent distribution manifest | Separate manifest for version and run, inventory reports and hash; evidence tool with --root | The executed packet passes all of its manifest paths; historical and new file do not mix | Good |
| A08 | P1 | frame only the center of the cell; perfect balance is not possible | Optional storage of MAC face snapshots and boundary flux, momentum and heat/energy balance with unit and residual | D/G, rP and flux, scalar/tension balance in analytical problems | Good |
| A09 | P1 | SL partial stencil fallback and geometry voxel | Strict validity or documented boundary method with fallback count; wall intersection test and sensitivity | No invalid value to be published as valid; wall testing and non-penetration | Good |
| A10 | P1 | Fixed X+ boundary, tangential and incomplete general roughness/flux | BC Multimodal Compatible, Wall Model with Normal, Surface Table and General Sponge | Couette/Poiseuille, heat flux and controlled reflection; mass survival | No for verification; actual conditional calibration |
| A11 | P1 | Ri moment, feature ratios all null | Ri corresponds to mean field, independent separation limit of each axis and time, gate attribute and output unknown | Unresolved scale not declared valid; test changes resolution and time | Good to build; physical thresholds require evidence |
| A12 | P1 | covariance input not prediction; stat resolved out run | query time-aware, propagate with input and cross-term specified; window/detrend, coverage and provenance; unknown for unknown covariance | PSD test, stale, unknown covariance, difference TKE with SGS; output comes with uncertain type | No for algorithms; calibration requires independent reference |
| A13 | P1 | GCI DEM invalid and Phoenix conditional; wave frequency just plain issue | Refine network/time apart with multiple QoI and record non-uniformity; Amplitude/phase/wave reflection test | GCI only with valid conditions, explicit non-convergence and specified test scope | Good for numerical verification |
| A14 | P1 | HTML lacks physical playback time units and new evidence | connect manifest same run, geometry hash, dt and gate graph, null coverage stats, P50/P95/P99 and actual time playback | HTML every time same frame, test subset and resume, mismatch geometry rejected | Good |
| A15 | P2 | P1/P2/P3, MicroMet and TDOC live connection, TCCF | field library versioned, step_to/query/read diagnostics with time convention and failure injection; ownership of layers be maintained | Contract testing mismatch, out-of-domain, deadline and lease; lack of mock refresh | code and contract of other components; new data necessarily not |
| A16 | P2 | ARM64 and FMI Official | Cross fabrication, independent FMI/XSD/FMPy testing and profiling target hardware with simultaneous load | Binary and Log Platform, P50/P95/P99 Enough, RSS/CPU/Publish Time/query | Tools/hardware, not environmental data |
| A17 | P2 | Independent validation and calibrated TEP | Separate testing with wind/heat reference/layering and split independent; RMSE/Bias/sign/coverage and validity domain | Criteria §12.5 preset, independent evidence and lack of validation | Yes, in the absence of a valid reference. |

### 5.1. Priority of implementation of corrections

First A01–A07 (Contracts, Geometry and Time and Record Evidence); then A08–A14 (Numerical Correctness and Auditable Output); then A15–A17 with access to complementary contracts, hardware or independent reference. None requires the removal of CLI, FMU, current scenarios or 49 previous fields.

## 6. Summing up three answers

1. **Compatibility is not perfect.** Healthy and consistent numerical outputs have been examined in tests, but 29 are common/out of ownership according to partial package matrix and 3; even completed numerical relationships have not necessarily been physically validated. Lack of per-run evidence, incomplete spatial/temporal framework, uncertainty and feature separation are the most important obstacles.
2. **Mash is in `data/phoenix/*.msh`; the solver reads `mask.txt`.** CFG or `--mask` determines the computational geometry. `--geometry` is for representational JSON reporting. Changing the network/mash requires the generation of a compatible mask.
3. **Timing is done with initial-time/duration/dt/frame-dt and border/forcing table times.**From/to/time-unit are for reporting only.The TDOC operational timing log and any internal steps still need to be complete.

**Final audit status:** Numerical success within the scope of available evidence; denial of full compliance claims or physical validation. This file is the only audit report and the original input and packet data are intact.
