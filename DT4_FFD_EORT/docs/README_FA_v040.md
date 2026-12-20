# FFD-EORT (DT4) — 0.4.0 version, research package with volumetric input and 2D/3D reports

This edit is made from the actual version of `ffd_eort_20261205_1735.tar.gz` (v0.3.0; SHA-256 `5356234c4125f923aef73d7a9115b5198e35cc65edd8bfc7a03f215294a88547`) and preserves the folder structure, all previous 36 columns and CLI conventions and value references of previous FMI. The original repository/Drive code and data have not been changed. New reports and execution results have been generated in the previous position; the README history and matrices have been preserved in `docs/*_v030.*`.

**Reception Range:** Non-operational research and simulation of Boussinesq dry field. No new experimental data, assumed dummy autonomy, calibrated TEP, navigation, command or flight safety are claimed. The actual geometry of DEM/Phoenix is the same as the sources of the previous version. Data-driven fixtures are explicitly fictitious/analytic, not actual observation or actual MicroMet output. This version covers all relationships up to the code or calculation level, but does not claim full compliance of 54 relation and 20 target/14 Gap. See current and historical matrices.

## 1. Build and test

From the root of the package:

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j4
ctest --test-dir build --output-on-failure
./build/ffd_eort --help
python3 tools/package_fmu.py
python3 tests/test_fmi_host.py
```

Core and CLI and FMI are purely C++17/CMake; Python for optional preparation/test/analysis/packaging tools; numpy and scipy for analysis and refinement; Chromium and playwright for browser testing. `bin/ffd_eort` and `fmu/FFD_EORT.fmu` binaries are built and tested on Linux x86-64. FMU uses the same kernel; independent host ctypes, not official FMI or FMPy/XSD certificates. Optional tools if installed:

```bash
python3 -m pip install numpy scipy playwright
python3 tests/test_report.py
python3 tests/test_report_extended.py
```

Build ARM64 (in a compiler/library environment):

```bash
cmake -S . -B build-arm64 -DCMAKE_BUILD_TYPE=Release -DCMAKE_TOOLCHAIN_FILE=cmake/aarch64-linux-gnu.cmake
cmake --build build-arm64 -j4
python3 tools/package_fmu.py --arm64-build build-arm64
```

The package checks the ELF type and separates the ARM64 archive; FMI2 `linux64` alone does not specify ISA. ARM64 and Orange Pi 5 are not compiled/executed in this environment. On ARM you can run CMake native directly, then run CTest and FMI host on the same place.

## 2. Run with previous and new settings

```bash
./build/ffd_eort run --config configs/dem.cfg --root custom_run
./build/ffd_eort run --config configs/phoenix.cfg --root custom_run
./build/ffd_eort run --config configs/dem_fields.cfg --root field_run
./build/ffd_eort run --config configs/phoenix_fields.cfg --root field_run
```

`*_fields.cfg` runs use 3D, timed closed test CSVs; DEM time 10 to 14 s and Phoenix 20 to 20.09 s. For independent initial vector:

```bash
./build/ffd_eort run --config configs/verification.cfg --root vector_run --initial-wind-x 0.3 --initial-wind-y 0.02 --initial-wind-z -0.01
```

For separate files or a combined file, Parameters `--initial-field`, `--initial-wind-field`, `--initial-temperature-field`, `--initial-pressure-field`, `--initial-density-field`, `--initial-rh-field`, `--initial-covariance-field`, `--micromet-input`, `--boundary-field-file`, `--forcing-field-file`, `--initial-time`, `--restart-state`, `--checkpoint-out` They exist. File file cfg Exactly the same keys without `--` He will accept. Format, Units, Ownership of data, Obligation and perfect example in **`docs/INPUT_CONTRACT_FA.md`**. Background pressure and density/RH/Primary data covariance contextual are; The kinematic pressure of projection It is achieved, Reference constant density in momentum and dry model, RH Metadata only; Primary covariance is not published as predictive uncertainty. Nonexistent source for density/RH/Covariance `null` is; Data Incomplete or Out of Time Cover Rejected. Sample inputs generated with `tools/make_field_fixture.py` They have tentative origins. Native format MicroMet Requires approved mapping or file FFD_FIELD_V1 It is aligned; Raw conversion with `tools/adapt_micromet.py` and explicit mapping, No CRS Hypothetical.

Restart: `--duration` is the length of the new interval. The same parameters and files are required. If there is an initial time in cfg, override it to the stop time:

```bash
./build/ffd_eort run --config configs/dem_fields.cfg --root part_a --duration 2
./build/ffd_eort run --config configs/dem_fields.cfg --root part_b --restart-state part_a/dem/checkpoint.state --initial-time 12 --duration 2
```

## 3. Reports

HTMLThey are completely offline and contain real frames and geometry data. Extract the file and open it in the local browser. From the menu View One of the `2D + 3D`, `2D only` or `3D only` Select the. All views are a slider And they have a common color unit. View 3D Points of real cell centers, Pick up the wind, Solid mask, Cut XY/XZ/YZ, Filter absolute magnitude and mesh reference/DEM (wireframe Demonstrative sampling, Apart from the solver mask). 2D Three cross sections with coordinates, Color/Unit Unit, Pictured vectors, Cell selection and extraction CSV. Vertical profile, History of the Point, Average and Scope, Spatial distribution, Survival of crime, Pressure, Kinetic energy, Heat, CFL, iterations And the delay. Data `null` With special color/Lack of custom and status unavailable They are clear. Fields covariance Label **input epoch — not propagated** They have; Current Diagnostic Data, Not the actual field confirmed.

| File file | Scenario |
|---|---|
| `reports/dem.html` | Base Dem, 5 Frame |
| `reports/phoenix.html` | Phoenix Stand, 4 Frames |
| `reports/dem_extensions.html` and `phoenix_extensions.html` | Optional physics UPWIND/Sponge/Sine boundary condition |
| `reports/dem_fields.html` and `phoenix_fields.html` | Volumetric/Timed Data Trial; 49 Layer |
| `reports/dem_subset.html` | interval 1–3 s, sample ms report |
| `reports/verification.html` | Controlled scenario |

Rebuild reports from stored data:

```bash
./build/ffd_eort report --case dem --root field_run --from 10 --to 14 --view 2d --output field_dem_2d.html
./build/ffd_eort report --case phoenix --root field_run --from 20 --to 20.09 --view 3d --output field_phoenix_3d.html
./build/ffd_eort report --case dem --from 1000 --to 3000 --time-unit ms --view combined --output subset.html
```

`s/ms/min` time units; out-of-frame, upside down or blank is rejected. No time interpolation in the report. Frame storage rate is determined by `--frame-dt`. Reports with large volume input require browser memory proportional to frames; select small time ranges for long runs. Optional `tools/prepare_report_geometry.py` tool makes representation level available from MSH/DEM. Disabled for non-conforming reference display network. `--geometry FILE` allows explicit selection of aligned reference file.

## 4. New numerical method

MAC, Implicit Emissions, Variable Viscose Stress, Boussinesq, Smagorinsky, SL_LINEAR/SL_HYBRID and previous Projection have been preserved. UPWIND now has implicit donor-cell scalar and simultaneous resolution of donor-cell momentum and stress with frozen flux and free matrix BiCGSTAB; separate Projection pressure, real residual in `diag.upwind_momentum_residual_m_s`. Modal CV flux is approximated in voxel geometry and outer boundary; not cut-cell resolution or exact model of the object surface. Selective boundaries of normal velocity and θ variable in time; X+ is constant pressure output; tangential independent bet and spatial/temporal output pressure is not complete. Accelerated and timed θ volumetric with temporal interpolation and coverage control; constant pressure/density/θ primary constant. Wind input of the cell center is converted to MAC funds and project boundary after the project is applied. Estimated memory 1536 bytes/cell and budget tables, not hard limit RSS. `step` takes rollback error; FMI accepts step transposition.

## 5. Results and audit

`results/ctest.log`, `fmi_host.log`, `report_browser.log`, and `report_extended_browser.log` are true logs. `results/grid_refinement/summary.json` six real runs on three grids of each geometry; DEM representations of the same sample tiles and Phoenix voxelization of MSH; comparisons of the mean velocity of the upper quarter by volumetric weight. GCI is reported only in monotonic sequence and positive order; this is conditional estimation, not asymptotic range proof. `tests/test_wave.cpp` internal standing wave frequency test in linearized closed box. `results/<group>/<case>/field_manifest.json` and `tep_numerical_evidence.json` contain hash frames, origin and numerical evidence (no dummy validation). `--initial-time` non-UTC physical clock. `checkpoint.state` contains the entire MAC field, θ, π and compatibility identifier.

Reproduction of scenarios in fresh path: `bash tools/reproduce_runs.sh fresh_results`. Refinement: `python3 tools/grid_refinement.py --output results/refinement_new` (optional `--keep-frames`; package has summary results, mask, cfg and study logs, not all major refinement frames). Query and covariance calculation tool: `python3 tools/field_analysis.py --help`. File `docs/equation_code_test_matrix.csv` 54 row; `docs/objective_gap_matrix.csv` 34 row. Versions v0.2 and v0.3 are reserved.

## 6. Restrictions that are not yet closed

- Accurate ENU/NED/FRD conversion, vertical datum and MicroMet/Terrain mapping verification by data owner; real MicroMet data aligned and live TDOC connection have not been implemented.
- Independent general boundary conditions of all components/pressure, roughness and surface flux non-horizontal and location/time dependent, cut-cell model and internal stencil are quite strict; SGS near-wall and separation of physical cause of flow remain approximate.
- The atmosphere context of the full time variable T/p/rho/RH, the diffusion of the field covariance in the PDE and the experimental calibration of U/Q/V/R/TEP/SGS; the uncertainty is uncertain, not zero.
- Linear wave and conditional GCI experiments, not actual wind/wave validation or all features; non-uniformity of the DEM study is reported.
- TCCF live binding, L3, Lease dynamic network and mission analysis are left to the original owners; FMU does not have a standard volume array/live port. There is no command connection.
- ARM64/Orange Pi 5 not implemented; official FMPy and XSD tools were not available in the environment. Latency indicators on short run x86-64 and sample count are limited.

Archive accuracy: `sha256sum -c SHA256SUMS` after extraction (file does not hash its index). Geometry details and previous references in `data/*/provenance.json` and `docs/README_FA_v030.md`.
