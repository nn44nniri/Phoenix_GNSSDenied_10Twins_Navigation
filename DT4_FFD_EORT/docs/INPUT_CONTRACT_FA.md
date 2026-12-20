# Field Input Contract, Boundary and Restart — DT4 Version 0.4.0

All paths are related to the cwd of the solver process. No data is received from the web or reconstructed covertly. `data/fixtures` data are built-in tests, neither environmental observations nor actual MicroMet data. The model remains dry, incompressible Boussinesq, laboratory and without issuing flight commands.

## 1. CLI and cfg input

| Parameter | Meaning |
|---|---|
| `--initial-time S` | Initial time on the simulation physical clock (non-negative seconds, not UTC) |
| `--initial-wind-x/y/z M/S` | The initial vector independent of the preceding/input speed `--wind`. If only some axes are determined, the X axis of wind and the rest is assumed to be zero. |
| `--initial-field FILE` | A full CSV or sub-fields allowed; each field in all fluid cells |
| `--initial-wind-field FILE` | All three components of the wind cell center |
| `--initial-temperature-field FILE` | `theta_K` or `temperature_K` or `temperature_C` and as needed `background_theta_K` |
| `--initial-pressure-field FILE` | field pressure Pa; not variable pressure disorder independent of the projection adverb |
| `--initial-density-field FILE` | field density kg/m3; control the deflection of Boussinesq, not solving the variable density |
| `--initial-rh-field FILE` | RH percent [0,100]; input field only, model does not have transitional moisture |
| `--initial-covariance-field FILE` | Six independent components of primary symmetric covariance; PSD controlled; not PDE covariance diffusion |
| `--micromet-input FILE` | FFD_FIELD_V1 aligned file with standard column names or native names allowed |
| `--boundary-field-file FILE` | Normal velocity and θ on selected outer funds, timed table |
| `--forcing-field-file FILE` | Tricomponent acceleration and source θ for each fluid cell at any time |
| `--restart-state FILE` | Full MAC mode refresh from checkpoint with compatible settings and inputs |
| `--checkpoint-out FILE` | write path checkpoint; default `ROOT/CASE/checkpoint.state` |

`--duration` is the length of the interval after the start or restart time; `--frame-dt` is the frame interval. The configuration file has the same parameter name without `--`. CLI values replace cfg values. In case of column overlap between files, instead of hidden priority error is issued. `--initial-wind-*` and simultaneous wind file are not allowed. Negative Y/Z wind is allowed in the initial field; `wind` is the old x and non-negative input speed. Impenetrable and projection walls can change the given initial field; f0 is the accepted result after the ad is applied, not the raw copy of the data.

## 2. Numerical Format FFD_FIELD_V1

CSV without quotes and numeric columns; six metadata lines before header (frame/source values should not have newlines). `i,j,k` is zero-based and free row order. The file must fit exactly with the grid and configuration frame. Each initial file must have each fluid cell exactly once; solid or incomplete cell entry is rejected. The following example is merely template and alone is not the complete network input 3×3×3:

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

| the Group | Columns | Unit and Adverb |
|---|---|---|
| Wind | `u_m_s,v_m_s,w_m_s` | m/s; all three are necessary |
| Temperature | `theta_K` / `temperature_K` / `temperature_C` | K or °C; only one. Absolute temperature requires file field pressure (converted to θ). |
| Heat Reference | `background_theta_K` | K positive, if present apart from the initial θ; fixed in time in this version |
| Pressure | `pressure_Pa` | Pa positive; context for diagnostic temperature and pressure; hydrostatic compatibility of external data should be checked |
| Density | `density_kg_m3` | Positive; relative difference with rho should not exceed density-limit |
| Humidity | `rh_pct` | %, dry primary metadata |
| Covariance | `cov_uu,cov_vv,cov_ww,cov_uv,cov_uw,cov_vw` | (m/s)2, PSD matrix; initial data, output uncertainty still unknown |

Accepted native names: `u,v,w,T_air_C,T_air_K,p_Pa,rho_kg_m3,RH_pct`. Automatic conversion of WGS84/NED/FRD/AGL to the network is not performed. For MicroMet native CSV that is not aligned, `tools/adapt_micromet.py` is used with `--mapping` (CSV including `i,j,k,source_row`, a base data row number), `--source-time-column` and `--source-time` exact, `--initial-time` and `--mapping-provenance`. The mapping must be verified from the framework/response owner. This SHA-256 tool records data, mapping and output, but does not prove the spatial integrity of the mapping. `--column-map-json` allows explicit naming of native columns with known units. For details of `python tools/adapt_micromet.py --help`.

## 3. Boundary and timed forcing

The metadata of schema/frame/shape/spacing_m/origin_m/source is the same.

```text
time_s,axis,i,j,k,velocity_m_s,theta_K
10,0,0,0,0,0.3,300
11,0,0,0,0,0.4,301
```

`axis=0,1,2` is for X,Y,Z. The index is on the MAC facet: on the normal axis the value 0 or n. `velocity_m_s` is the symptomatic component on the coordinate axis (e.g. at Y- positive inward velocity). Only the adjacent outer facets of the fluid; X+ is reserved for pressure output and not prescriptible contemporaneous. Facet set constant and unique for all times; funds not designated the same default condition. `bc=open-x` is necessary; `closed` mode for closed amplitude. Zero reference output pressure, normal velocity condition and prescriptive input temperature, independent boundary tangential components are not yet supported. Input temperature is used for scalar entry (SL backtrace/UPWIND) and appropriate flux. Order times, no hidden extrapolation or refresh. Between two table times, linear interpolation; if the run-end is out of coverage the CLI refuses ahead of the frame execution. FMU maintains the accepted state in step failure.

Volume forging file:

```text
time_s,i,j,k,ax_m_s2,ay_m_s2,az_m_s2,heat_K_s
```

The terms are aggregated by constant cfg forcing; the same physical resource is avoided twice counting; the boundary and forcing are read by memory limit; the maximum 10000 time and the estimated ceiling of 1536 B/cell for the kernel plus the reserved budget of the tables. The actual RSS differs from the OS. The initial file's pressure/density/θ context is constant during execution; the forcing table does not replace the timed MicroMet direct resolution.

## 4. Restart and maintain structure

```bash
./build/ffd_eort run --config configs/dem_fields.cfg --root run_a --duration 2
./build/ffd_eort run --config configs/dem_fields.cfg --root run_b --restart-state run_a/dem/checkpoint.state --initial-time 12 --duration 2
```

Open the door, If `--initial-time` It is explicit, We need time checkpoint It will be; Time epoch the Main Entrance of checkpoint Read and the same files are checked with it. If `initial-time` in cfg There is no, from checkpoint Auto start time is read. In the example cfg Include time 10 is, So then, override to 12 It is necessary. Same initial files/The Border/forcing And physical configuration is required. Compatibility ID FNV-1a 64-bit It is made of numerical settings and the content of files (To detect inconsistency, Not a security signature); The state MAC and θ and π Carefully 17 The figure, The time and epoch They are stored. Functional variables and history The report begins anew; Previous output does not change. To accurately match continuous execution, The stop boundary should be identical to the comparison temporal pacing. Pressure and speed at the start again projection Not if they are valid; Incompatibility caused by error. Format checkpoint The new version is not compatible with old archives that lack full modal mode.

## 5. FMI 2.0 CS

All previous VR are preserved; new parameters `*_path`, `frame`, `source`, `origin_*`, `use_initial_wind_vector` and `initial_wind_*` are set before initialization. Time is taken from `fmi2SetupExperiment`. The fluid cell index query includes wind, θ, field/diagnostic pressure and, if present, initial density/RH/covariance. `input_*_available` and `input_epoch` help separate the initial field and the new field. It is file-driven, not the standard FMI volume array, not the MicroMet/TDOC live connection; the unknown state remains `field_validated=false`. Host independent ctypes tested; official XSD/FMPy and ARM64 have not been tested in this environment.
