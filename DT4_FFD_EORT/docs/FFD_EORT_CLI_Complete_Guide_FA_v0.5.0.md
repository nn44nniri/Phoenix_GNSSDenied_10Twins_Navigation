# Complete Guide to Command Line Interface (CLI) twini FFD-EORT

- **twin:** DT4 — Fast Fluid Dynamics: Environmental Opportunity and Risk Twin
- ** Software version:** v0.5.0; audit reform package (based on v0.4.0)
- **Date of compilation Help:** 2026-12-08
- **Domain:** All real binary options `ffd_eort` and functional guide inputs, running simulations, restarting and generating reports.
- **Reference:** [original archive of 0.4.0 version](https://drive.google.com/file/d/1QHq7y-ol9oNArpdLtSV12zEmFUAFCsdb/view?usp=drivesdk), source `src/main.cpp`, `include/ffd.hpp`, `include/field_io.hpp`, `include/solver_io.inc`, `docs/INPUT_CONTRACT_FA.md` and report format `tools/report_template.html`.
- **SHA-256 Base Archive** `13f6a6c39e019773c6ef40edabfd04b49ac111e1b25adc41c8ed903ce2d0cde9`

> This manual is written for the existing version, not future proposed facilities. FFD-EORT is a dry and incompressible research solver with a Boussinesq approximation; flight command issuing instrument, locust precision CFD or physical validated model.

## 1. Preparation and construction

All commands in this guide run from the root of the `ffd_eort/` folder. Relative paths are interpreted from the process working directory (cwd), not from the cfg file location.

```bash
tar -xzf <archive-v0.5.0.tar.gz>
cd ffd_eort
sha256sum -c SHA256SUMS
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j4
ctest --test-dir build --output-on-failure
./build/ffd_eort --help
```

`./bin/ffd_eort` ready binary is available for Linux x86-64; it can be used in place of `./build/ffd_eort` if the system is compatible. For ARM64 on Orange Pi 5 native build with C++17 and CMake is possible; the package has `cmake/aarch64-linux-gnu.cmake` file for cross build, but the binary and actual ARM64 execution are not verified in the base version. The C++ and FMU kernels are without Python and GPU; the new CLI requires Python 3 for evidence logging and geometry preparation; numpy for query and rasterio for GeoTIFF.

## 2. Types of commands and purpose of each command

| Order of Order | Target |
|---|---|
| `./build/ffd_eort` | Show general guide if executed without arguments. |
| `./build/ffd_eort --help` | Display internal guide; simulation or report is not run. |
| `./build/ffd_eort run --help` | Display the same general guide to inform execution options. |
| `./build/ffd_eort report --help` | Display the same general guide to inform reporting options. |
| `./build/ffd_eort run [OPTIONS]` | Input validation, initialization or restart, flow field resolution and save frames and checkpoint. |
| `./build/ffd_eort report [OPTIONS]` | Read the saved results, select the time interval and build offline HTML 2D, 3D or hybrid; without re-running the solver. |

Restart, select the numeric backend, and select the report type are sub-optimal to these two commands; the new commands `prepare`, `verify` and `query` have been added to the binary. `restart`, `validate`, `export` and `version` are not independent. `--version` is also not a valid option. Run the `--help` guide alone or immediately after the command name without additional options.

### 2.1. Syntax and priority settings

```bash
./build/ffd_eort run --config configs/verification.cfg --root my_run --duration 0.15
./build/ffd_eort report --case verification --root my_run --from 0 --to 0.15 --view combined --output my_report.html
```

- Options are entered as `--key value` (two separate arguments); `--key=value` and value-free boolean flags are not supported, with the exception of the `--help` independent guide.
- The options are sensitive to letter size and smallness, such as `--Cs`, `--Prt`, and `SL_HYBRID` and `UPWIND`.
- In CFG each line is `key=value`; key without `--`, no extra spacing on either side of `=`; blank row or row starting with `#` is ignored; do not use the end-of-line explanation and the round quotation of CFG value.
- Use in Shell for text or path containing distance from quotation; Example: `--source "controlled test"`.
- Precedence: Default Code → CFG → CLI; The last duplicate value of a key in the same source wins. Exception: Overlapping volumetric inputs give errors and are not replaced by hidden primacy.
- Each command's CFG file should only contain valid keys of the same command; do not use full `run` CFG for `report`.
- Decimal numbers are inserted with dots and into the declared unit; avoid NaN, Inf, or pasting the unit to the number.
- Successful exit of the program has `0` code and exception processing `1` code with the prefix `ERROR:`.

## 3. Reference 75 Previous parameter `run` command (new options in 14 section)

In tables, each parameter has exactly one independent row. Defaults are extracted from the code and may be changed if CFG is used.

### 3.1. General Settings, Scenario and Origin (6 Option)

| Parameter | Type / Unit | Default | Definition and Adverbs |
|---|---|---|---|
| `--config` | File path | It does not | CFG file to load command settings; optional. |
| `--case` | ID | `verification` | Scenario name, only `verification`, `dem` or `phoenix`; determine output path, not auto-load CFG. |
| `--root` | Folder path | `results` | Root save results in `ROOT/CASE/`; select a new name for a fresh run. |
| `--mask` | File path | It does not | A solid cell mask with zero-based `i j k` rows; required for ready geometry; must be next to it geometry_binding.json. With --mesh or --dem the auto-generated mask. |
| `--source` | Text | `controlled numerical scenario` | Description of the origin of the data and the scenario for the metadata; in itself does not make the data valid. |
| `--frame` | Text | `local Cartesian` | The identifier of the network coordinate device; must be exactly equal to the metadata of the field files and does not perform CRS conversion. |

### 3.2. Grid geometry and resolution (12 option)

| Parameter | Type / Unit | Default | Definition and Adverbs |
|---|---|---|---|
| `--nx` | The correct number | 24 | Number of X cells; between 3 and 512; not coincide with `length-x`. |
| `--ny` | The correct number | 20 | Number of Y cells; between 3 and 512; do not coincide with `length-y`. |
| `--nz` | The correct number | 16 | Number of Z cells; between 3 and 512; do not coincide with `length-z`. |
| `--dx` | m | 0.05 | Cell size in line with X; positive. |
| `--dy` | m | 0.05 | Cell size in line with Y; positive. |
| `--dz` | m | 0.05 | Cell size in line with Z; positive. |
| `--length-x` | m | It does not | The requested length becomes X; `nx=ceil(length-x/dx)` and the actual length becomes `nx*dx`; `nx` explicitly prohibited. |
| `--length-y` | m | It does not | The requested length becomes Y; `ny=ceil(length-y/dy)` and the actual length becomes `ny*dy`; `ny` explicitly prohibited. |
| `--length-z` | m | It does not | The requested length becomes Z; `nz=ceil(length-z/dz)` and the actual length becomes `nz*dz`; `nz` explicitly prohibited. |
| `--origin-x` | m | −0.6 | The X-coordinates of the origin corner of the network are defined in the framework. |
| `--origin-y` | m | −0.5 | The Y coordinates of the origin corner of the network are defined in the framework. |
| `--origin-z` | m | −0.4 | Z coordinates of the source corner of the network; not the automatic equivalent of AGL/MSL. |

The `(i,j,k)` cell center is `origin + ((i+0.5)dx,(j+0.5)dy,(k+0.5)dz)`. Speeds on the MAC facets and temperature and pressure are kept in the cell center. Do not determine the length and number of cells even from the combination of CLI and CFG for the same axis; network change requires reproducing the mask, log geometry, volume data, and mapping. Direct DEM/MSH input is not supported in `run`; the mask is read in advance.

### 3.3. Time and save frames (4 option)

| Parameter | Type / Unit | Default | Definition and Adverbs |
|---|---|---|---|
| `--initial-time` | s | 0 | The initial physical time on the simulation clock is non-negative; the time is not UTC; the explicit restart must be equal to the checkpoint time. |
| `--dt` | s | 0.02 | Maximum Internal Step Solver; Positive; Solver for CFL reduces layering, damping and its target time. |
| `--duration` | s | 0.2 | Length of new run after start/restart time; positive, not absolute end time. |
| `--frame-dt` | s | 0.05 | Frame distance stored; positive; duration/frame-dt ratio Max 10000; first and end frames are also stored. |

### 3.4. Initial conditions and atmospheric and physical parameters (17 option)

| Parameter | Type / Unit | Default | Definition and Adverbs |
|---|---|---|---|
| `--wind` | m/s | 0.8 | The constant background/input wind X and the primary X component in the absence of override; nonnegative and in the closed state must be zero. |
| `--initial-wind-x` | m/s | The value of `wind` | Independent component X initial vector; can be marked; not allowed with simultaneous wind file. |
| `--initial-wind-y` | m/s | 0 | The independent component Y of the initial wind, marked; does not change the boundary conditions of Y. |
| `--initial-wind-z` | m/s | 0 | The independent component Z of the initial wind, marked; does not change the boundary condition Z. |
| `--theta0` | K | 300 | Positive reference potential temperature; if `air-temperature` is positive, it is calculated. |
| `--air-temperature` | K | 0 (disabled) | Absolute temperature of reference; positive value is converted to theta0 by p0; zero i.e. use theta0. |
| `--theta-gradient` | K/m | 0 | Vertical gradient of field potential temperature; positive/negative value is possible, but temperature must remain positive. |
| `--p0` | Pa | 100000 | The underlying pressure at the right origin; positive and the hydrostatic profile up to the top of the amplitude should be positive. |
| `--rho` | kg/m³ | 1.2 | The constant reference density of Boussinesq; positive and the basis for calculating pressure and energy. |
| `--nu` | m²/s | 1.5e−5 | Molecular kinematic viscosity; nonnegative. |
| `--kappa` | m²/s | 2.1e−5 | Molecular diffusion of potential temperature; nonnegative. |
| `--sound-speed` | m/s | 0 (unknown) | Speed of sound to calculate and control Mach; Positive value activates Mach control. |
| `--density-deviation` | Dimensionless ratio | −1 (Unknown) | Relative deviation of field density; physical value of nonnegative up to `density-limit`, or −1 for unknown; do not use other negative values. |
| `--mach-limit` | Without a dimension | 0.3 | The positive limit of Mach number; crossing it if sound-speed is active will cause a rejection of the solve. |
| `--density-limit` | Dimensionless ratio | 0.05 | Positive ceiling of relative deviation of density relative to rho for the Boussinesq range. |
| `--feature-length` | m | 0 (disabled) | The spatial scale of the feature for the diagnostic index `length/max(dx,dy,dz)`; not the criterion guaranteeing segregation or network change. |
| `--feature-time` | s | 0 (disabled) | Feature time scale for diagnostic ratio `feature-time/dt_internal`; alone does not determine the time step. |

Base field in the absence of files: uniform initial wind (may become heterogeneous after applying constraints), `theta(z)=theta0+theta-gradient*z` and `p_b(z)=p0-rho*g*z` with local z and `g=9.80665 m/s²`. Convert absolute temperature to potential temperature: `theta=T*(100000/p)^(287.05/1004)`. `pi` kinematic disturbance pressure is the result of Projection, not absolute input pressure.

### 3.5. Boundary conditions and physical forcing (12 option)

| Parameter | Type / Unit | Default | Definition and Adverbs |
|---|---|---|---|
| `--bc` | ID | `open-x` | `open-x`: X− input and X+ pressure output; `closed`: closed impermeable range and wind=0. |
| `--roughness` | m | 0 (disabled) | Surface roughness length z0 for logarithmic and drag rule of horizontal sub-cell surfaces; nonnegative. |
| `--displacement` | m | 0 | The displacement height d0 for the logarithmic rule; nonnegative; with positive roughness must be `dz/2-d0>z0`. |
| `--surface-heat` | W/m² | 0 | Sensible flux of surface heat under the fluid cell; positive heating and negative cooling; assumption is scenario. |
| `--heat` | K/s | 0 | Volumetric source constant potential temperature; is aggregated by forcing the file. |
| `--sponge` | s⁻¹ | 0 (disabled) | Maximum quadratic damping coefficient near output X+; positive only in open-x. |
| `--sponge-width` | m | 0 | The width of the damping zone; with a positive sponge must be greater than zero and the maximum length X. |
| `--inlet-amplitude` | m/s | 0 | The signified amplitude of the sine oscillation of the input X; its absolute magnitude is maximum wind and zero at closed. |
| `--inlet-period` | s | 1 | Positive period of input sine oscillation `wind+A*sin(2*pi*t/period)` per simulation clock. |
| `--external-x` | m/s² | 0 | constant external acceleration in X; with volumetric forcing the same axis is retracted. |
| `--external-y` | m/s² | 0 | constant external acceleration at Y; with volumetric forcing the same axis is retracted. |
| `--external-z` | m/s² | 0 | Fixed external acceleration in Z, independent of buoyancy; retracted by volumetric forcing. |

Do not double-enter heat flux and volumetric source for the same physical source. Normal penetration is prohibited in walls; full roughness model on all surfaces and independent boundary tangential velocity is not yet available.

### 3.6. Numerical Method, Turbulence, Stability and Memory Budget (12 option)

| Parameter | Type / Unit | Default | Definition and Adverbs |
|---|---|---|---|
| `--closure` | ID | `laminar` | Laminar or `smagorinsky` model for algebraic vorticity viscosity. |
| `--advection` | ID | `SL_LINEAR` | Convection backend: `SL_LINEAR`, `SL_HYBRID` or `UPWIND`. |
| `--Cs` | Without a dimension | 0.1 | Smagorinsky coefficient in interval [0,1]; set value, not actual calibration. |
| `--Prt` | Without a dimension | 0.7 | A positive perturbation number for converting vortices viscosity to thermal diffusivity. |
| `--karman` | Without a dimension | 0.41 | von Karmann positive constant, used in wall models and near-surface limits. |
| `--cfl` | Without a dimension | 0.5 | Stability/accuracy limit of displacement and layering; greater than zero and maximum one. |
| `--tol` | s⁻² | 1e−7 | The residual positive tolerance solves Poisson pressure; different from the speed error. |
| `--div-tol` | s⁻¹ | 1e−6 | The positive limit of the maximum acceptable discrete divergence after Projection. |
| `--diff-tol` | Positive number | 1e−9 | Resolution tolerance of implicit transmission/diffusion devices; the remaining quantity depends on the solved device. |
| `--flux-tol` | Ratio | 1e−5 | Equilibrium limit of amplitude flux; greater than zero and maximum one, with absolute flux fallback when no significant boundary flux is present. |
| `--maxiter` | The correct number | 1500 | The ceiling of the number of repetitions of numerical solvers; at least one; reaching the ceiling without convergence is not successful. |
| `--memory-mib` | MiB | 128 | Estimated memory budget from 1 to 4096 MiB; basic limit of 1536 bytes on cell and timed tables control, not hard ceiling RSS firmware. |

| backend | Purpose and Difference |
|---|---|
| `SL_LINEAR` | Semi-Lagrangian linear method; suitable for basic implementation and cost comparison and numerical distribution. |
| `SL_HYBRID` | Fallback-bound higher-order interpolation; to study flow structure preservation, without guaranteeing scalar survival. |
| `UPWIND` | Implicit Scalar transmission/diffusion and Implicit Device of momentum and tension, with separate Projection on MAC/voxel network; not exact cut-cell resolution. |

### 3.7. Initial, Border, Forcing and Restart Files (12 option)

| Parameter | Type / Unit | Default | Definition and Adverbs |
|---|---|---|---|
| `--initial-field` | CSV | It does not | The `FFD_FIELD_V1` combination file contains any valid subset of the initial fields in all fluid cells. |
| `--initial-wind-field` | CSV | It does not | The wind field of the cell center with all three columns u, v and w; does not coincide with initial-wind-x/y/z. |
| `--initial-temperature-field` | CSV | It does not | field theta_K or temperature_K or temperature_C, plus optional background_theta_K; file pressure is necessary for absolute temperature. |
| `--initial-pressure-field` | CSV | It does not | Positive background pressure_Pa in any fluid cell; not dynamic disturbance pressure. |
| `--initial-density-field` | CSV | It does not | Positive background density density density_kg_m3 in all fluid cells; limited to density-limit. |
| `--initial-rh-field` | CSV | It does not | Relative humidity rh_pct in the range 0 to 100; input field only, not transition variable. |
| `--initial-covariance-field` | CSV | It does not | Six independent components of primary wind covariance in (m/s)2; PSD control and not PDE covariance propagation. |
| `--micromet-input` | CSV | It does not | `FFD_FIELD_V1`-aligned initial file with standard/native names allowed; MicroMet raw CSV without matching is insufficient. |
| `--boundary-field-file` | CSV | It does not | Timed table normal and theta speed on selected external funds; open-x only and no prescription of X+. |
| `--forcing-field-file` | CSV | It does not | Timed table of X/Y/Z acceleration and volumetric heat source in all fluid cells. |
| `--restart-state` | File path | It does not | Read the `FFD_RESTART_V1` checkpoint and rebuild full MAC mode with the same compatible inputs and settings. |
| `--checkpoint-out` | File path | `ROOT/CASE/checkpoint.state` | Accepted final status cache location; the parent folder of the custom path must be present. |

## 4. Full reference 10 command parameter `report`

This command does not create new simulations and only places the actual data available in interactive HTML.

| Parameter | Type / Unit | Default | Definition and Adverbs |
|---|---|---|---|
| `--config` | File path | It does not | CFG-specific report with keys of the same table; CFG full run has invalid report options. |
| `--case` | ID | `verification` | Select the scenario subfolder: verification, dem or phoenix. |
| `--root` | Folder path | `results` | The root of the results from the previous implementation must contain `CASE/index.csv` and `CASE/meta.json`. |
| `--from` | The time unit | 0 | Absolute time simulation beginning report interval; non-negative and maximum to; includes existing boundary frames. |
| `--to` | The time unit | 1e30 | Absolute time simulation end of report interval; includes existing boundary frames. |
| `--time-unit` | ID | `s` | Units from/to and display time: `s` (seconds), `ms` (milliseconds), `min` (minutes); data continues to be stored with seconds. |
| `--output` | The HTML Path | `ROOT/CASE/report.html` (new implementation; legacy: `reports/CASE.html`) | Offline report file path; parent folder is built; homonym file may be overwritten. |
| `--template` | The HTML Path | `tools/report_template.html` | Report template with mandatory `/*DATA*/` placeholder for metadata injection and frames. |
| `--view` | ID | `combined` | Starter mode of display `2d`, `3d` or `combined`; the user can change the mode in HTML. |
| `--geometry` | The JSON path | `ROOT/CASE/report_geometry.json` in New Run | The representational reference geometry; the hash must be identical to the geometry_binding of the same execution. |

**Note:** `--geometry` is listed in the internal guide of the new version; for the new execution the JSON hash must be exactly consistent with the geometry convention of the same execution. If no stored frame is in the selected interval, it will report an error; the frame is not built or interpolated at the desired time.

## 5. Select the scenario and configuration file available

| CFG | the Network | Basic model | Start time / Duration / Frame distance (s) | Target |
|---|---|---|---|---|
| `configs/verification.cfg` | 12×12×12, dx=dy=dz=0.1 m | laminar / SL_LINEAR | 0 / 0.15 / 0.03 | Small test without real geometry. |
| `configs/dem.cfg` | 16×16×20, dx≈79.869, dy≈79.785, dz=25 m | smagorinsky / SL_HYBRID | 0 / 4 / 1 | Environmental flow on the actual DEM sample is controlled by forcing. |
| `configs/phoenix.cfg` | 26×26×12, dx=dy=dz=0.04 m | smagorinsky / SL_LINEAR | 0 / 0.09 / 0.03 | Current around Phoenix fixed object with real mesh mask. |
| `configs/dem_fields.cfg` | Same as DEM | smagorinsky / UPWIND | 10 / 4 / 1 | Volumetric input, boundary and trial timed forcing. |
| `configs/phoenix_fields.cfg` | Same as Phoenix | smagorinsky / UPWIND | 20 / 0.09 / 0.03 | Experimental volume/modal inputs near the object. |

Values CFGthe Main DEM and Phoenix for wind In order 3 and 0.5 m/s, for dt In order 1 and 0.015 s And for maxiter Equal 2000 is. Geometry DEM On the net UTM 13N with datum Independently unconfirmed elevation and geometry Phoenix in XYZ Native mesh to meter; these two frameworks without a valid conversion with ENU/NED/FRD Do not take one. The files `data/fixtures/` Controlled dummy data for verification are, Not real observations or data MicroMet.

## 6. contract of file-driven entries

### 6.1. Format of FFD_FIELD_V1

For all field files, the following metadata comes before the CSV header; the initial file requires `#time_s` in addition to the six common lines. CSV numbers are unquoted and separated by commas, indexes are zero-based, and all finite numerical values. In the initial file each fluid cell is inserted exactly once; the solid cell or duplicate row is rejected. The `frame` value must be exactly the same as CFG; shape, spacing, and origin are matched to the grid.

```text
#schema=FFD_FIELD_V1
#frame=local Cartesian
#shape=3,3,3
#spacing_m=0.2,0.2,0.2
#origin_m=-0.6,-0.5,-0.4
#source=controlled numerical fixture
#time_s=10
i,j,k,u_m_s,v_m_s,w_m_s,theta_K
0,0,0,0.3,0.02,-0.01,300
```

The above example is just a template example and a row; For the network 3³ Without a mask, every 27 The cell will enter. The full sample: `data/fixtures/dem/initial.csv`.

| Column or Group | Meaning / Unit |
|---|---|
| `i,j,k` | Correct index of the cell center in the X, Y and Z lines. |
| `u_m_s,v_m_s,w_m_s` | All three components of the wind center of the cell, m/s; aliases of `u,v,w` are also accepted. |
| `theta_K` | Primary potential temperature, K positive. |
| `temperature_K` | Absolute temperature, K positive; alias: `T_air_K`; entails pressure_Pa. |
| `temperature_C` | Absolute temperature to °C; alias: `T_air_C`; entails pressure_Pa and a positive converted temperature. |
| `background_theta_K` | The temperature of the positive field potential, K; constant in time; if the initial temperature is not present, it becomes the basis. |
| `pressure_Pa` | Positive background pressure, Pa; alias: `p_Pa`. |
| `density_kg_m3` | Positive field density, kg/m3; alias: `rho_kg_m3`. |
| `rh_pct` | Relative humidity % [0,100]; alias: `RH_pct`. |
| `cov_uu` | Variance of the component U in m/s2. |
| `cov_vv` | Variance of component V in m/s2. |
| `cov_ww` | Variance of component W in m/s2. |
| `cov_uv` | Covariance U and V in (m/s)2. |
| `cov_uw` | Covariance U and W in (m/s)2. |
| `cov_vw` | Covariance V and W in (m/s)2. |

The covariance must have all six components and construct a positive semidefinite symmetric matrix (PSD). Column replication is the same even with aliases in a few error files. Specialized files accept only their group columns. The pressure/density/covariance of the context in this version will remain as basic information during resolution.

### 6.2. Timed boundary condition file

Six common metadata lines like the example above, then the table below; the time in each row is taken from the time_s column:

```text
time_s,axis,i,j,k,velocity_m_s,theta_K
10,0,0,0,0,0.3,300
11,0,0,0,0,0.4,301
```

- The axis is 0, 1 or 2 for X, Y and Z respectively; on the normal axis is 0 or n; the other two indices follow the index of the cell.
- velocity_m_s is the component marked in the positive direction of the axis, not necessarily the outward velocity; for example, the positive velocity in Y− is into the domain.
- Only external funds adjacent to the fluid are allowed; X+ is reserved for zero reference pressure. Undetermined funds revert to default condition.
- The list of funds is constant, unique and times bullish at all times. Data must cover the entire requested execution interval; linear temporal interpolation and extrapolation are prohibited.
- Actual instance of the file in the package: `data/fixtures/dem/boundary.csv` (test data). Positive boundary temperature and open-x mode are required.

### 6.3. Timed volumetric pressing file

Six common metadata lines and then header:

```text
time_s,i,j,k,ax_m_s2,ay_m_s2,az_m_s2,heat_K_s
```

At any time, all fluid cells are recorded once without solid cells; ax/ay/az is the acceleration in m/s2 and heat_K_s is the source of the potential temperature in K/s. Values are added with constant CLI sources. The order of times is ascending, full time coverage, and memory of tables is finite. Example: `data/fixtures/dem/forcing.csv`.

## 7. Functional Executive Examples

Each block is independent except in the restart example. Run from the closed root and select a new root name to run again.

### 7.1. Basic Simulation and Hybrid Reporting

```bash
./build/ffd_eort run --config configs/verification.cfg --root cli_verification
./build/ffd_eort report --case verification --root cli_verification \
  --from 0 --to 0.15 --view combined --output cli_verification/report.html
```

### 7.2. run DEM and Phoenix with existing geometries

```bash
./build/ffd_eort run --config configs/dem.cfg --root cli_base
./build/ffd_eort run --config configs/phoenix.cfg --root cli_base
./build/ffd_eort report --case dem --root cli_base --view 2d --output cli_base/dem_2d.html
./build/ffd_eort report --case phoenix --root cli_base --view 3d --output cli_base/phoenix_3d.html
```

Both performances can share the same root, because the case is different. The purpose of the Phoenix scenario is to investigate offline the peripheral flow around the stationary object; the model is not an exact aerodynamic/propellant.

### 7.3. Independent network with domain length instead of cell count

```bash
./build/ffd_eort run --case verification --root cli_length \
  --length-x 1.2 --length-y 1.2 --length-z 1.2 \
  --dx 0.1 --dy 0.1 --dz 0.1 --wind 0.3 \
  --dt 0.03 --duration 0.15 --frame-dt 0.03
```

In this example CFG has unused nx/ny/nz. Cell counts are calculated from length and resolution.

### 7.4. Vector and parametric initialization

```bash
./build/ffd_eort run --config configs/verification.cfg --root cli_vector \
  --initial-wind-x 0.3 --initial-wind-y 0.02 --initial-wind-z -0.01 \
  --air-temperature 293.15 --p0 101325 --rho 1.2 --sound-speed 343
```

Initial speed is independent of fixed input speed `--wind`. Applying boundary conditions and Projection may change initial components.

### 7.5. Activation of surface models, Sponge and UPWIND in DEM

```bash
./build/ffd_eort run --config configs/dem.cfg --root cli_extended \
  --advection UPWIND --surface-heat 30 --roughness 0.1 \
  --sponge 0.1 --sponge-width 200 --inlet-amplitude 0.2 \
  --inlet-period 10 --sound-speed 340 --duration 2 --frame-dt 1
```

These numbers are experimental scenarios; values are not calibrated or observed.

### 7.6. File-driven execution with full initial field

```bash
./build/ffd_eort run --config configs/dem_fields.cfg --root cli_fields
./build/ffd_eort run --config configs/phoenix_fields.cfg --root cli_fields
```

Equivalent to implementing DEM in explicit form:

```bash
./build/ffd_eort run --config configs/dem.cfg --root cli_fields_explicit \
  --initial-time 10 --initial-field data/fixtures/dem/initial.csv \
  --boundary-field-file data/fixtures/dem/boundary.csv \
  --forcing-field-file data/fixtures/dem/forcing.csv \
  --advection UPWIND --sound-speed 340 --duration 4 --frame-dt 1
```

For disaggregated fields, instead of `--initial-field` introduce group files with 3.7 section options; columns should not overlap and epoch, frame, and grid all files should be compatible.

### 7.7. Warm Start with save and restore checkpoint

```bash
./build/ffd_eort run --config configs/dem_fields.cfg --root cli_restart_a --duration 2
./build/ffd_eort run --config configs/dem_fields.cfg --root cli_restart_b \
  --restart-state cli_restart_a/dem/checkpoint.state --initial-time 12 --duration 2
./build/ffd_eort report --case dem --root cli_restart_b --from 12 --to 14 \
  --output cli_restart_b/report.html
```

the First Time Performance 10 to 12 And in the second performance 12 to 14 is. checkpoint Includes theta, pi And three speed arrays MAC, The time and epoch is; Primary files and boundary and forcing and the original numeric settings should be the same. Compatibility identifier FNV-1a 64-bit It is controlled (It's not a security signature). If initial-time from CFG or CLI It has to be clear time checkpoint It will be; epoch Original Input Files From checkpoint It is retrieved. Report history and performance indicators start over. Restart requires a compatible version and full modal mode, and the result bitwise Not every step is guaranteed.

### 7.8. Generates 2D, 3D and time subset reports

```bash
./build/ffd_eort report --case dem --root cli_fields --from 10 --to 14 \
  --view 2d --output cli_fields/dem_2d.html
./build/ffd_eort report --case dem --root cli_fields --from 11 --to 13 \
  --view combined --output cli_fields/dem_subset.html
./build/ffd_eort report --case phoenix --root cli_fields \
  --from 20000 --to 20090 --time-unit ms --view 3d \
  --geometry data/phoenix/report_geometry.json --output cli_fields/phoenix_3d.html
```

In the third example, the time 20000–20090 ms is the same as 20–20.09 s. Use the `--frame-dt` option when running to set frame density; report is unable to create new frame.

### 7.9. Independent CFG for reporting

Create the `report_dem.cfg` file at the root of the package with the following content:

```ini
case=dem
root=cli_fields
from=10
to=14
time-unit=s
view=combined
output=cli_fields/dem_combined.html
```

```bash
./build/ffd_eort report --config report_dem.cfg
```

## 8. Guide to Using HTML Reports

Open the HTML file with the local browser. Internet or CDN service is not required. Main interface controls are English.

| Control control | Application |
|---|---|
| `View` | Choose a hybrid, two-dimensional or three-dimensional representation. |
| `Play / Pause` | Play or stop real frames; the speed of the display is not necessarily real-time ratio. |
| `Time slider` | Displacement between the index of frames and the corresponding physical time representation. |
| `Layer` | Selecting one of the 49 output fields with specified units; non-existent data displays unavailable. |
| `Vectors` | Display of velocity vectors; arrows are not streamlines. |
| `Solids` | Display of computational mask solid cells. |
| XY / XZ / YZ Filter in 3D | Limit the show to a specified cut. |
| `Reference geometry` | Representation of reference geometry separate from voxel; disabled in case of incompatibility of network. |
| Threshold of the show | Limit the three-dimensional representation of values based on the absolute value of the threshold selected. |
| Rotate, zoom and reset | Set up 3D vision and restore the camera to its starting position. |
| i/j/k sliders | Select the position of YZ/XZ/XY pages respectively. |
| `Inspect point` | Select the cell with the help of index or click cut and view the point information. |
| `Export slice` | Extract the CSV of the displayed slices; the independent command is not CLI. |

The report includes point histories, vertical profiles, statistical distributions, and diagnostic graphs. `null` data should not be interpreted as physical zero. Derivatives in the invalid stencil and the time derivative of the opening frame can be nonexistent. The report may be too large for the grid/frame; in this case, choose a shorter interval or enlarge frame-dt in future execution.

### 8.1. List of selectable layer 49

The following numbering is a baseline and according to the order of the cell array in the report; 36 fields are preserved from the previous version.

| The number | Layer | Unit and Meaning |
|---|---|---|
| 1 | u | m/s, speed X |
| 2 | v | m/s, speed of y |
| 3 | w | m/s, the speed of Z |
| 4 | speed | m/s, the size of the velocity vector |
| 5 | potential temperature | K, temperature of dissolved potential |
| 6 | kinematic pressure | m2/s2, kinematic disturbance pressure |
| 7 | divergence | s−1, discrete divergence |
| 8 | updraft | m/s, max(0,w) |
| 9 | downdraft | m/s, max(0,−w) |
| 10 | buoyancy | m/s2, buoyancy acceleration |
| 11 | vertical shear | s−1, magnitude of vertical horizontal wind shear |
| 12 | vorticity magnitude | s−1, the magnitude of Tawai |
| 13 | strain magnitude | s−1, magnitude of strain rate |
| 14 | J00 | s⁻¹, ∂u/∂x |
| 15 | J01 | s⁻¹, ∂u/∂y |
| 16 | J02 | s⁻¹, ∂u/∂z |
| 17 | J10 | s⁻¹, ∂v/∂x |
| 18 | J11 | s⁻¹, ∂v/∂y |
| 19 | J12 | s⁻¹, ∂v/∂z |
| 20 | J20 | s⁻¹, ∂w/∂x |
| 21 | J21 | s⁻¹, ∂w/∂y |
| 22 | J22 | s⁻¹, ∂w/∂z |
| 23 | vorticity X | s−1, the X component of Tavai |
| 24 | vorticity Y | s−1, component Y of Tavai |
| 25 | vorticity Z | s−1, the Z component of the Tavian |
| 26 | Eulerian du/dt | m/s2, Eulerian time derivative u between two stored frames |
| 27 | Eulerian dv/dt | m/s2, Time Derivative of Eulery v |
| 28 | Eulerian dw/dt | m/s2, Eulerian temporal derivative w |
| 29 | background pressure | Pa, field pressure |
| 30 | diagnostic pressure | Pa, background pressure plus rho*pi |
| 31 | dry air temperature | K, Absolute Temperature Diagnostic Dry Air |
| 32 | N² | s−2, frequency square Brunt–Väisälä context |
| 33 | local Ri | No dimension, Richardson number with instantaneous cut |
| 34 | wall distance lower bound | m, Lower bound Estimated distance from the wall |
| 35 | sponge coefficient | s−1, local coefficient of damping |
| 36 | surface theta source | K/s, source of potential temperature caused by surface flux |
| 37 | supplied background density | kg/m3, input density in primary epoch; in absence of non-existent file |
| 38 | supplied RH | %, initial input moisture; in the absence of non-file |
| 39 | background potential temperature | K, field potential temperature |
| 40 | input covariance uu | (m/s)2, the initial variance u |
| 41 | input covariance vv | (m/s)2, the initial variance v |
| 42 | input covariance ww | (m/s)2, the initial variance w |
| 43 | input covariance uv | 2 uv primary covariance (m/s) |
| 44 | input covariance uw | (m/s)2, primary covariance of uw |
| 45 | input covariance vw | (m/s)2, the initial covariance of vw |
| 46 | external field acceleration X | m/s2, X acceleration from volumetric forcing table |
| 47 | external field acceleration Y | m/s2, Y acceleration from volumetric forcing table |
| 48 | external field acceleration Z | m/s2, Z acceleration from volumetric forcing table |
| 49 | external field heat source | K/s, volumetric forging table heat source |

The covariances in layers 40 to 45 are input data only and are not considered evolved prediction uncertainties.

## 9. Structure of results and production files

```text
ROOT/CASE/
├── meta.json
├── index.csv
├── frame_0.json
├── frame_1.json
├── ...
├── step_latency.csv
├── run_summary.json
└── checkpoint.state
```

| File file | Target |
|---|---|
| `meta.json` | Network information, initial and boundary conditions, provenance, validity status and configuration; available output is identified with the same file. |
| `index.csv` | Map the physical time of seconds called the stored frame; the basis of the report selection. |
| `frame_N.json` | The field of fluid cells and numerical indices of the same frame; the order of cells is x-fastest. |
| `step_latency.csv` | The calculation time of each accepted internal step is ms; apart from the frame interval. |
| `run_summary.json` | Completed status, frame count, simulation duration, runtime including I/O and RTF. |
| `checkpoint.state` | Openable end state; if given checkpoint-out, it will be written in the custom path. |
| `performance.json` | If any, evidence of supplementary efficiency derived from analysis tools; not mandatory creation of any run. |

### 9.1. Diagnostic indicators of each frame

| Key key | Definition |
|---|---|
| `div_rms_s_inv` | RMS velocity divergence in fluid cells, s−1. |
| `max_div_s_inv` | Maximum absolute value of divergence, s−1. |
| `net_flux_m3_s` | Volumetric net flux of amplitude, m3/s. |
| `relative_net_flux` | Absolute pure flux relative to the sum of the absolute magnitude of the boundary flux; in the absence of significant flux, fallback absolute magnitude of the net flux. |
| `nu_t_max_m2_s` | Maximum viscosity of the vortex, m2/s. |
| `diffusion_iterations` | Index of the number of iterations of the implicit diffusion solver. |
| `upwind_momentum_residual_m_s` | The remainder of the UPWIND momentum device, m/s. |
| `poisson_residual_s_inv2` | The remainder of Poisson, s−2. |
| `iterations` | Number of repetitions of pressure resolution. |
| `cfl` | Internal step CFL indicator. |
| `step_ms` | Delayed last internal step stored in frames, ms. |
| `mach_max` | Mach maximum; in the absence of valid null sound speed. |
| `N2_abs_max_s_inv2` | The maximum absolute value of N2, s−2. |
| `thermal_integral_K_m3` | Volumetric integral of the potential temperature, K·m3; heat energy is not absolute. |
| `thermal_transport_delta_K_m3` | Integral change caused by the scalar transition substep; the perfect balance of energy is not thermodynamic. |
| `kinetic_energy_J` | Kinetic energy of the reference density field, J. |
| `feature_grid_ratio` | The ratio of feature scale to maximum network distance; in the absence of feature-length, non-existent. |
| `feature_time_ratio` | The ratio of the internal feature-to-step time scale; in the absence of non-existent feature-time; in the first frame the accepted step index does not make sense. |

If the solution fails, a portion of the files may remain; the mere presence of a frame or meta does not indicate that the execution is completed. Check the exit code, error message, and the existence of a complete execution summary. `run_summary.json` is created before the checkpoint is written; so check the existence of the checkpoint and the zero exit code for complete verification.

## 10. Command line auxiliary tools (independent of original binary)

These tools are part of the package, but are not `ffd_eort run/report` options. A dependency such as NumPy may be required to run Python analysis; this dependency is not imposed on the C++ kernel.

### 10.1. Matching MicroMet to Initial File

`tools/adapt_micromet.py` converts MicroMet's existing data to `FFD_FIELD_V1` by explicitly mapping cells; CRS change, automatic nearest time selection, and spatial interpolation does not perform. The mapping input has `i,j,k,source_row`; source_row is the number one base of the data row (without header). CFG must have explicit nx/ny/nz and dx/dy/dz.

| Transducer parameter | Definition |
|---|---|
| `--input` | Requirement; MicroMet native CSV route. |
| `--mapping` | Requirement; CSV Map all fluid cells to source rows. |
| `--config` | Compulsory; CFG network, frame, origin and target mask. |
| `--output` | Required; CSV path aligned output and lateral file provenance JSON. |
| `--source-time-column` | Requirement; Time column name in source CSV. |
| `--source-time` | Required; The exact value of the source timestamp, in string form. |
| `--initial-time` | Requirement; nonnegative epoch simulation in terms of s. |
| `--mapping-provenance` | Requirement; Explain the origin of the map and its owner/method of approval. |
| `--column-map-json` | Optional; JSON path mapping standard name to native column names with specified units. |
| `--help` | Show guide argparse and exit. |

Syntactic instance (file names and source times are examples; should be replaced with real user data):

```bash
python3 tools/adapt_micromet.py --input micromet.csv --mapping mapping.csv \
  --config configs/dem.cfg --output aligned_micromet.csv \
  --source-time-column time --source-time '2026-12-05T12:00:00Z' \
  --initial-time 10 --mapping-provenance 'Audited grid mapping from TerrainTwin'
./build/ffd_eort run --config configs/dem.cfg --root cli_micromet \
  --initial-time 10 --micromet-input aligned_micromet.csv
```

Default mapping of columns: `u,v,w,T_air_C,p_Pa,rho_kg_m3,RH_pct`; With custom mapping, all three components of wind, pressure, density, RH and exactly one of the temperature types must be present. This SHA-256 tool records data, mapping and output, but does not prove the spatial accuracy of the mapping independently. Live FMU connection to MicroMet is not implemented in the current version.

### 10.2. Offline Analysis of a Point and Uncertainty

`tools/field_analysis.py` is used for querying a point in stored results, resolved volatility statistics and publishing offline covariance; the internal query command is not CLI.

| Instrument Parameter | Definition |
|---|---|
| `root` | Required positional argument; `ROOT/CASE` path that has index and meta. |
| `--xyz` | Requirement; three point coordinates in the metric coordinate device of the same network. |
| `--from` | The beginning of the interval in s; default zero. |
| `--to` | The end of the interval in s; the default infinite. |
| `--covariance-json` | Optional file with field, position and cross keys (3×3 matrix) for offline propagation of uncertainty; result not calibrated. |
| `--output` | JSON output path; if not determined, will be printed in stdout. |
| `--help` | Show Tool Guide. |

Time statistics are reported for unrecognized irregularly spaced frames. Point and stencil must be valid. Run `python3 tools/field_analysis.py --help` to check the tool version.

### 10.3. Data Reproduction and Preparation Tools

| Helpful order | Purpose and parameters |
|---|---|
| `bash tools/reproduce_runs.sh [ROOT]` | Reproduction of original, extended and file-driven runs and reports; optional ROOT with timed default; rejected if folder is available; requires build/ffd_eort and /usr/bin/time. |
| `python3 tools/grid_refinement.py --help` | Network refinement study guide; use packet copy to execute it. |
| `python3 tools/make_field_fixture.py --help` | Guide to generating artificially controlled data for testing input files. |
| `python3 tools/prepare_geometry.py --help` | Mask preparation guide and CFG; can overwrite geometry and CFG files; work on copy. |
| `python3 tools/prepare_report_geometry.py` | JSON reconstruction of the reference geometry of the existing DEM/MSH data; does not have a defined CLI parameter and overwrites the representation files. |
| `python3 tools/package_fmu.py --help` | FMU Package Guide, independent of CLI implementation. |

Refining Instrument Parameters (`grid_refinement.py`):

| Parameter | Definition |
|---|---|
| `--exe` | Binary path; default `build/ffd_eort`. |
| `--output` | Refine results path; Default `results/grid_refinement`; For new testing select fresh path. |
| `--keep-frames` | Flag Maintain frame files; Default disabled. |

The parameters of the fixture generation (`make_field_fixture.py`):

| Parameter | Definition |
|---|---|
| `--config` | CFG Network Path; mandatory. |
| `--output` | Fixture output folder; required. |
| `--epoch` | Initial testing time to s; Default 0. |
| `--end` | End time of data table to s; mandatory. |

Parameter of the old Geometry Preparation Tool (`prepare_geometry.py`, purely historical; use prepare or run --mesh/--dem for normal use):

| Parameter | Definition |
|---|---|
| `--refresh-dem` | The DEM re-receipt flag from the source defined in the tool; optional; not enabled for reproduction without new data. |

Parameters of the package (`package_fmu.py`):

| Parameter | Definition |
|---|---|
| `--build` | FMU binary build folder; default `build`. |
| `--arm64-build` | Optional path build ARM64 architecture; mere existence of parameter does not mean ARM64 test. |
| `--output` | Output FMU path; default `fmu/FFD_EORT.fmu`. |

All of the above argparse tools also accept `--help`. The `build_evidence.py` and `build_revision_evidence.py` evidence generation tools build project evaluation files based on the available results; they are not original CLI commands and are not required for normal use.

## 11. Common Errors and Solution

| Message or Status | Proposed Action |
|---|---|
| `unknown command` | Just use run and report; to help --help. |
| `expected --key value` | Write the option in two separate arguments with values. |
| `unknown option` | Check the key and uppercase/lowercase; do not give the run settings to report. |
| `config missing` or `config expected key=value` | Check the cwd path, the existence of the CFG file and template. |
| `output exists: use new --root or remove deliberately` | Select a new root name; do not delete previous files without any need. |
| `real case requires explicit geometry mask; no fallback` | Use the corresponding CFG or network-aligned valid mask. |
| `invalid grid` or `length grid out of range` | Check the cell count and positive and consistent resolution. |
| `length mode requires spacing and no explicit n` | On the corresponding axis remove explicit nx/ny/nz from CFG and CLI. |
| `memory budget exceeded` or `time-dependent input exceeds reserved memory budget` | Reduce the grid or time table size or set a proper memory budget; measure RSS separately. |
| `field schema/frame mismatch` or `field grid mismatch` | Match the file metadata and CFG; the frame is not simply the tag and the valid conversion must be done outside of the CLI. |
| `initial field epoch mismatch` | Adapt the initial #time_s time to the actual epoch of the simulation. |
| `duplicate initial field` or `incomplete vector/covariance field` | Remove the overlap of columns and complete the three-component wind or six-component covariance group. |
| `choose initial vector OR initial wind field` | Use the initial vector or wind file, just one. |
| `absolute field temperature requires supplied background pressure` | Add positive and valid background pressure to the combined file or separate pressure file. |
| `initial covariance not positive semidefinite` | Check the input matrix and units; do not replace variance or dummy covariance. |
| `forcing time outside supplied coverage` | Provide boundary/forcing data for the entire requested interval or limit the duration. |
| `boundary-field requires open-x pressure outlet` | Use open-x with the X+ free pressure output or remove the file-driven boundary input. |
| `log-law invalid first-cell height` | Make dz, displacement and roughness compatible with the condition dz/2−d0>z0. |
| `configured Mach gate exceeded` / density out of bounds | Check the validity range of the Boussinesq model and the physical data; blindly increasing the limit is not a validating solution. |
| No Convergence of Pressure/Emission or CFL Error | Check boundary conditions, geometry, dt, grid and tolerance; do not declare the unsuccessful result valid. |
| `restart incompatible configuration or header` | Use the same version, data, mask and numerical parameters of the initial execution. |
| `restart time conflicts with initial-time` | Set the explicit initial-time value in CFG/CLI to the checkpoint time. |
| `no stored frames` or `no saved frames in requested interval` | Check root/case and index.csv, time unit and actual coverage of frames. |
| `template missing placeholder` | Use the original template or template with the `/*DATA*/` placeholder. |
| `requested reference geometry missing` | Check the JSON path of representational geometry; remove the geometry option if you don't need it. |

## 12. Version limits and criteria for research use

- The dry model of Boussinesq, MAC grid and voxel geometry; the model does not have moisture transfer, full compressibility, moving grasshopper/wing and accurate cut-cell CFD.
- The pressure/density/humidity/temperature of the primary file field are fixed; boundary and timing-based forcing are not substitutes for MicroMet live connection.
- Input covariance and offline propagation exist, but the predicted uncertainties evolved by calibrated PDE and TEP have not been confirmed.
- The file-axis boundary model receives normal velocity and theta; generic administration of output pressure or independent tangential velocity has not been implemented.
- Geometry and frame must be aligned from valid sources; there is no implicit geographical/height transformation.
- FMU 2.0 CS uses the Common Core apart from CLI; `docs/PORT_CONTRACT.md` and `docs/INPUT_CONTRACT_FA.md` files are referenced for its ports and interface.
- Numerical and case GCI tests are not equivalent to independent physical validation; independent data is required for true accuracy.

## 13. Control the completeness of this guide

- Open v0.4.0 archive and its SHA-256 were matched to the hash stated in the opening section.
- The `./bin/ffd_eort --help` output really ran and was compared to the `verifykeys()` in the `src/main.cpp`.
- Machine counting keys: 75 run option, 10 report option, 3 common option (config, case, root), in total 82 distinct option name; `--help` separates from the list of executable keys.
- Machine control of the base version was carried out in 3 and 4 sections; additional v0.5.0 options are recorded in 14 section.
- Practical test with binary ready Linux x86-64 in compiling this guide: Run verification, determine independent domain length, initial vector wind, run DEM file until 12 and restart until 14, report hybrid 6 frames, report DEM 2D 3 frames, report Phoenix 3D 4 frames with ms units and explicit geometry; all with zero exit code.
- These tests show the accuracy of the original guide samples, not the implementation of every possible combination or the new test of all physical models. The source, archive and original project files have not been changed.


## 14. New v0.5.0 Options and Commands

| Order of Order | Target |
|---|---|
| `prepare` | Generates internal mask and representational geometry together with the network, without solving PDE and without modifying the original file; generates prepared.cfg for reuse. |
| `verify` | Check SHA-256 all manifest files the same run and recorded reports; not physical validation. |
| `query` | Read the field committed at the time of request (previous frame or contemporaneous), with age rejection greater than the limit and incomplete stencil; conditional calculation of covariance and statistics if valid input. |

### 14.1. Added parameters of run / prepare

| Parameter | Type, Unit and Default | Definition of a linear |
|---|---|---|
| `--mesh` | The path does not have | Original ASCII Gmsh 2.2 file Triangular level, read and auto convert on grid to voxel; not allowed with DEM time. |
| `--dem` | The path does not have | The original GeoTIFF is produced with CRS-projected meters and north-up; an internal mask of maximum pixels in the footprint of each cell. |
| `--mesh-scale` | m/unit; 1 | Conversion coefficient native unit mesh coordinates to meters; for the existing Phoenix file is 1. |
| `--geometry-crs` | The text does not have | Explicit CRS ID; for DEM it must be equal to the actual CRS of the file (e.g. EPSG:32613). |
| `--vertical-datum` | Text; unknown | The name datum is the height that the user declares; the name declaration does not imply validation or conversion of the datum. |
| `--dem-band` | integer; 1 | The band number is a baseline from GeoTIFF that really shows the DTM/DSM in question. |
| `--context-id` | Text; Unknown | The research field identifier in the description; lease or TDOC operational connection does not create. |
| `--stage-id` | Text; Unknown | The test phase identifier. |
| `--transaction-id` | Text; Unknown | External transaction ID for tracking. |
| `--mac-snapshots` | 0/1; 0 | In the event of 1 saves detailed snapshot θ, p and u/v/w modal per frame and independently divergent reconstructions; more reserve costs. |
| `--gradient-mode` | centered/one-sided; centered | centered previous behavior; one-sided in the absence of central stencil uses a second-order unidirectional derivative with two consecutive fluid neighbors; otherwise null. |
| `--source-timestamp` | Text; Unknown | User-declared source time; do not be confused with the physical clock; associated source-timebase is necessary. |
| `--source-timebase` | Text; Unknown | The declared source clock type, e.g. UTC; is not automatically converted/validated. |

`prepare` requires only the geometry and valid grid/physics cfg settings. `--root` is the path of the new folder itself, and in the run of the parent CASE folder. `--mesh` or `--dem` take precedence over the mask in CFG. The original file remains intact. If the new grid is required, specify nx/ny/nz or length of each axis, and dx/dy/dz and origin explicitly; the new mask is generated to fit the same grid.

### 14.2. Installation, Mesh and DEM

```bash
./install.sh --config configs/phoenix.cfg --root prepared_phoenix \
  --mesh data/phoenix/Phoenix_VTOL_MeshMatched_Compare_CenterStackFixed_v4.msh --mesh-scale 1
./build/ffd_eort run --config prepared_phoenix/prepared.cfg --root mesh_run
./build/ffd_eort report --case phoenix --root mesh_run --view combined
./build/ffd_eort verify --case phoenix --root mesh_run
```

Or directly without preparation:

```bash
./build/ffd_eort run --config configs/phoenix.cfg --root mesh_direct \
  --mesh data/phoenix/Phoenix_VTOL_MeshMatched_Compare_CenterStackFixed_v4.msh
```

The original external DEM (instance of command; must be the actual file matching the existing CFG domain):

```bash
./build/ffd_eort run --config configs/dem.cfg --root terrain_run \
  --dem /path/to/terrain.tif --geometry-crs EPSG:32613 --dem-band 1
```

`prepared.cfg` is generated with the absolute path of the mask; set it in the path displacement and keep the `geometry_binding.json` sidecar file and report_geometry.json sidecar. The ready v0.4.0 mask in the package now has sidecar. Any external mask without valid sidecar will be rejected. The recommended solution is to use the original MSH/DEM, not to build a custom format by the user. Do not run the old `prepare_geometry.py` tool for normal installation. The original GeoTIFF file is not in the package; the tested raster entry is made from the existing DEM instance. Do not ENU-approved native mesh and UTM coordinates.

### 14.3. Parameters of the query

| Parameter | Type and Default | Definition |
|---|---|---|
| `--root` | the path; results | The parent of the new execution folder. |
| `--case` | verification/dem/phoenix | Undercover of the results. |
| `--x` | m; necessary | X coordinates are recorded in frame, not geographical degrees. |
| `--y` | m; necessary | The Y coordinates are recorded in the frame. |
| `--z` | m; necessary | Z coordinates are recorded in frame. |
| `--query-time` | s; necessary | physical time of the request, at the same timebase. |
| `--max-age` | s; 0 | Maximum previous frame age; the default only accepts contemporaneous frame. |
| `--covariance-json` | The path does not have | JSON contains field, position, cross matrices (each 3×3) with joint covariance PSD; the conditional result of the 41 relation and not the PDE prediction. |
| `--window-s` | s; 0 | The statistics window saved actual samples; in irregular or inadequate samples unknown. |
| `--detrend` | 0/1; 0 | Remove linear trend before calculating resolved scatter in regular window. |

```bash
./build/ffd_eort query --case verification --root results/v050/reproduction \
  --x -.3 --y -.2 --z -.1 --query-time .15 --window-s .15 --detrend 1
```

`verify` only has `--root` and `--case`. New `Playback` reports have fixed 250 ms or actual frame time difference (1× demonstrative). This is not computational deadline playback time. `initial-time`, `duration`, `dt` and `frame-dt` timing options remain unchanged. `step_timeline.csv` records start/end time and actual step size apart from latency and monotonic clock. New runs must have fresh `--root`; the report is rejected with incomplete manifest. Historical v0.4.0 files lack this convention. 49 previous field remains unremoved.

### 14.4. Acceptance range and dependencies

Python3 stdlib is mandatory for new CLI; rasterio for DEM, numpy for query; C++ solver and FMI independent of Python. `FFD_TOOLS_DIR` specifies the location of Python tools if installed separately. Execution of the command from the packet root is recommended. Numeric outputs are independent of TEP calibration; `valid_from/until` and reliability are null in the absence of evidence. Public wall model, covariance release in PDE, TDOC/MicroMet live connection, and ARM64 implementation are not verified. Table A01–A17 in AUDIT_CLOSURE_FA_v050.md is a reference for constraints.
