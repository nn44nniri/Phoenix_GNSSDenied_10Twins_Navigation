# FFD-EORT (DT4) — Applicable Research Package, Partial Version 0.3.0

**Status: PARTIAL/NUMERICAL VERIFICATION ONLY.** This package has source and binary executed; it is not a mere schema or pseudocode, but does not claim full compliance with v1 formalism, experimental validation, TDOC integration, or flight qualification. No flight command or route optimization is generated. Two scenarios, independent numerical experiments with real geometry and hypothetical and patented forcing, not actual weather reconstruction or verified CFD. The status of each relationship and each target/gap is set out in `docs/equation_code_test_matrix.csv` and `docs/objective_gap_matrix.csv`.

## 1. Build and test on Linux

Requirement: CMake 3.16+, C++17 compiler, Linux. The kernel, CLI and FMI library have no mandatory dependency on Python, GPU, or external library. Optional tools are geometry preprocessing, FMI wrapper, and Python 3 evidence. `rasterio` and `numpy` are only required to re-receive DEM. `playwright` and Chromium are only required for browser testing. Run from archive root:

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j4
ctest --test-dir build --output-on-failure -V
./build/ffd_eort --help
```

Tests: constant flow and rest temperature; projection divergence and net flux; invalid grid rejection; analytical problem of one-dimensional heat diffusion in three-dimensional grid with spatio/temporal refinement; hybrid interpolation, Smagorinsky, and positive quadratic form viscose stress. Neither means physical validation of atmospheric or Phoenix flow.

## 2. Independent data and execution

Sample DEM: 16×16 the Gang `terrain_elevation_m` In the file `terrain_obstacles.tif` Main tank, Git blob SHA1 `accb700535fb40eaab8b4743261ecad83fea86ec`, EPSG:32613. The separation of samples is approximately 79.87×79.79 Meters; the Vertical Network 25 Meters. Values from binary TIFF and predictor Float extracted and moved with three decimal places manually. Correctness of all samples transmitted by re-reading rasterio In this unconfirmed environment; The Reproduction Path `--refresh-dem` With control Git blob and NoData It is provided. datum It's been kept hidden from the source, but not independently verified. UTM Local with ENU Not exactly the same. Geometry of Complications OSM/DSM And the real roughness in the model has not been entered.

Phoenix instance: Both MSH and VSPSCRIPT files have been kept in `data/phoenix/` without content modification. Gmsh ASCII v2.2, 24,305 node and 48,360 triangles. Lengths meters according to VSPSCRIPT; about XYZ mesh is compatible with the dimensions and position of the wingtip in script; native XYZ device is kept and FRD/ENU conversion or OpenVSP execution has not been performed. Geometry as AABB triangles are voxelized over the 4 cm conservative grid and isolation holes are filled. This model may overestimate volume occupancy; slip wall and fixed object, no grasshopper/ground effect or calibrated aerodynamic model.

Reconstructing existing geometries (optional):

```bash
python3 tools/prepare_geometry.py
# Get it again DEM and the reproduction of samples, Only with the internet:
python3 tools/prepare_geometry.py --refresh-dem
```

Run again without touching the bundled results:

```bash
./build/ffd_eort run --config configs/dem.cfg --root my_results
./build/ffd_eort run --config configs/phoenix.cfg --root my_results
./build/ffd_eort report --case dem --root my_results --from 0 --to 4 --output my_dem.html
./build/ffd_eort report --case phoenix --root my_results --from 0 --to 90 --time-unit ms --output my_phoenix.html
```

`--help` Displays all really implemented parameters. `--config` File file `key=value` is; List of options CLI It is the front. Unknown parameter is rejected. Independent resolution of each axis, Size of the network, Origin of origin, Time, Frame reserve rate, Vis viscosity, diffusivity, θ, Gradient θ, Volumetric Source of Heat, Model SL_LINEAR/SL_HYBRID, laminar/Smagorinsky, Tellerances, Estimated ceiling of memory and mask path is adjustable. Changing the network of the real scenario requires reproducing the compatible mask; The user should not use the previous mask on the changed network. Automatic current configuration file does not resamplify geometry. Wind input only positive direction X, Constant or sinusoidal time variable, With zero reference pressure output and other boundaries impermeable slip is. Configuration arbitrary BC and forcing Three Dimensions MicroMet Not added yet. `heat=0` and θ Primary Primary Primary/Viscosity and wind are controlled scenario values, Not the measured data. To fully implement post-processing evidence closed results, `python3 tools/build_evidence.py` (Steady track `results/`) Run it.

## 3. Offline reporting and data

- `reports/dem.html`: five frames 0,1,2,3,4 seconds; `reports/phoenix.html`: four frames 0,0.03,0.06,0.09 seconds; `reports/dem_subset.html`: sample interval 1–3 seconds with ms representation.
- The HTML file is self-sufficient and does not have an external library or CDN. The 3D view is Canvas interactive projection with rotation, zoom, representation of volume points, vectors, and geometric mask; the original mesh is not rendered as triangular surface. The color is based on the minimum/maximum of the total reporting interval, and the frame selection is based on time actually stored. The interval only displays frames within the interval; there is no artificial temporal interpolation. The frame and layer are calculated from the results. Play/Pause and slider are tested in Chromium with `page.set_content`; the sandbox environment blocks the execution of `file://`, but the HTML has no network resources.
- Stored fields: u/v/w/speed, θ, π kinematics, divergence, updraft/down­draft, buoyancy, vertical shear, vorticity/strain, Jacobin and temporal derivatives of sequential physical copies. The incomplete derivative and the first time derivative is null; physical validity of all these features is unknown. Hypothetical background/diagnostic pressure, dry temperature, N2, Ri instantaneous shear, wall spacing, Sponge and surface flux are added in the frame. Resolved statistics are available in the query file; actual sensor pressure, calibrated subnet turbulence, valid wave, and experimental uncertainty remain unknown.
- `field_manifest.json` Push offline TwinOutput with SHA256 and true provenance, separate U/Q/V/R, unknown value for covariance/TEP/validity/reliability. This Push is not yet TDOC runtime message. `docs/PORT_CONTRACT.md` has TCCF's proposed task division and ports; live connection, lease and full alignment have not been performed.

## 4. FMU and ARM64 architecture

Reference version MicroMet The Project FMI 2.0 Co-Simulation is. `fmu/FFD_EORT.fmu` Includes `modelDescription.xml`, Sources and ELF Linux x86_64 is. CLI and FMU from `include/ffd.hpp` They use the common. Interface FMI In addition to the previous ports, Host Geometry Mask Path, The convection method, closure, New parameters and query Has the Cell Index. Volumetric Array Port and forcing There is no 3D public. Host test, Rejects the solid cell. FMI 2.0 C ABI With Independent Host ctypes It was really executed; FMPy And the validator XSD They were not officially installed; Full standard compliance and enforcement TDDT Unproven. XML well-formed and reference variables from the host have been read.

```bash
python3 tools/package_fmu.py
python3 tests/test_fmi_host.py
# Roy Orange Pi 5 with Linux ARM64 (Not tested):
cmake -S . -B build_arm64 -DCMAKE_BUILD_TYPE=Release
cmake --build build_arm64 -j4
ctest --test-dir build_arm64 --output-on-failure -V
```

ARM64 binary, cross-toolchain and Orange Pi 5 device were not available in the test environment. FMU x86_64 does not run on ARM64. Due to `linux64` designation in FMI2 for ISA separation, ARM64 archives must be created separately and destination host metadata/loader checked.

## 5. Numerical model and limitations

Near-wall stencil strain causes a zero-numeric νt in that stencil; this value is not a physical zero turbulence claim. Near-wall interpolation is performed with local renormalization or fallback, and therefore strict compliance of the reference stencil is partial. Default wall slip is the wall; log-law and optional surface flux on horizontal funds, X output Sponge, vector constant forcing and scalar implicit UPWIND are added along with split momentum. CFL and divergence limit are controlled; adaptive and accepted time step only after projection. The RAM ceiling is estimated and hard limit is not OS; the operating system's reporting mechanism is dependent on the selective number of frames/regulation, however, and no formalized EPWIND is generated by the TEPV function.

## 6. Evidence and reproduction

`results/ctest.log` (Six Tests CTest Successful), `results/fmi_host.log`, `results/report_browser.log`, `results/*_time.log` and `results/convergence.json` The results are real. `results/<case>/performance.json` Includes RTF, RSS, CPU, The Last latency Internal is in frame storage and mass detection time; P50/P95/P99 Based on all the steps accepted in these short performances (Ceiling 100000 The first example) It has been measured. Spatial refinement convergence has only been measured on simple thermal analysis and temporal convergence in the fixed network; GCI And refining studies haven't been done on real geometries. Primary Outlet t=0 The result projection The initial bet is. Short experiments meaning mode steady, Accuracy LES Or are they not predictive?.

```bash
python3 tests/test_report.py  # Needed playwright and /usr/bin/chromium
```

## 7. References reviewed and scope of review

- [FFD-EORT formalism](https://docs.google.com/document/d/1XBpnLy6hepQnmArc-WYtcwnGSS_QVT6L/edit): Reference text and relations (1) to (54), targets/gaps were retrieved and used for the matrix.
- [Formalisms](https://drive.google.com/drive/folders/1X_0mPFwrzlv4wWhk0xVD82U7XkypWCyc): Retrievable texts of five other twins and ownership contracts were reviewed; their codes were not implemented.
- [doc_v2](https://drive.google.com/drive/folders/1Kamvf-Aa3ZL_GDqqQoErC1dfHs76WWNj): List, README, and Layer2/3/TEP contract sections reviewed; not all subfolders and files were audited. Native contract is distinct from the proposed architecture.
- [GitHub repository](https://github.com/nn44nniri/TDDT_phoenixdrone_navigation_GPSdenied): README, project metadata, XML MicroMet, and the DEM file used were checked. The entire multigabyte repository was not cloned and audited; DNS of the execution environment did not access GitHub, TIFF file was extracted from the recovery connector and sample band. The entire TIFF is not available in the archive; the refresh script and Git SHA are provided for re-receiving.
- [Phoenix geometry](https://drive.google.com/drive/folders/1f2Tv_zOYgaKf-1BKmCeCTmG4EfgjwriY): Two original files were retrieved and registered with hash. The original Drive/GitHub file was not changed.

## 8. Added 0.3.0 version (no new data)

Base version: `ffd_eort_20261204_2132.tar.gz` with SHA256 `e12a5f1450ea77ed1fb945cfa28b49778044fd4a59740ccb660acf2acfd230e5`. Folders, settings format, 28 first field, valueReferences FMI and initial geometries have been preserved. 8 frames have additional fields. `docs/*_v02.csv` retains the previous matrix. New parameters are disabled by default except for the test reference pressure 100000 Pa (not the actual location pressure).

```bash
./build/ffd_eort run --config configs/dem.cfg --root new_extension --advection UPWIND --surface-heat 30 --roughness 0.1 --sponge 0.1 --sponge-width 200 --inlet-amplitude 0.2 --inlet-period 10 --sound-speed 340 --duration 2 --frame-dt 1
./build/ffd_eort report --case dem --root new_extension --output dem_extension.html
python3 tools/field_analysis.py results/phoenix --xyz -0.42 -0.42 -0.16 --output query.json
python3 tools/build_evidence.py
python3 tools/build_revision_evidence.py
```

Example values are merely forcing They are controlled. `results/extension_runs/` Two independent performances are new options. `reports/*_extensions.html` The report is the same. `diagnostic_query.json` Temporal statistics are a valid point with Welford, TKE and TI resolved It has the; It doesn't mean independent turmoil. for input covariance `--covariance-json` With the keys field, position, cross the Matrix 3×3 to be used. PSD The joint is controlled; covariance Nonexistent null is. Tool Python It is optional for analysis and core C++ He does not need it.

The `tep_numerical_evidence.json` record only records numerical evidence and provenance, with no calibrated certainty/lease probability. `docs/tccf_offline_contract.json` is the proposed contract of the machine reader, not the runtime connection.

Remaining important constraints: UPWIND is not the perfect contemporaneous resolution momentum (35); wave merely analytical relation, no PDE spectral test; GCI merely function and analytical test, no refinement of actual geometry; general forcing location time, valid datum/ENU, arbitrary boundary conditions, completely strict internal stencil, calibration, TCCF runtime and TDOC are not performed. ARM64 binary and XSD/FMPy validation are not available in the test environment. The status of each relation in CSV is more accurate than the general title of the version.
