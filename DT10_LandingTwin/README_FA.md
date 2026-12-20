# LandingTwin DT10 — version 0.2.0-bench/packaging-r1 (partial delivery, NOT VALIDATED)

This version builds on the previous `landing_twin_20261209_1106.tar.gz.tar` archive at the destination and was recompiled and tested in 9 December 2026. The previous file was not modified. This version is not a full implementation of Phoenix formalism or validation.

## Modification of FMU packaging (packaging-r1)

Model, equations, CLI, FMI 2.0 convention, model ID, GUID, valueReference and XML numbers, and 0.2.0-bench settings have been preserved without byte changes. Only CMake, wrapper tool, parity test path, and FMU text explanation have been modified. Distributive version is located in `fmu/LandingTwin.fmu`; root duplicates are removed so that two incompatible FMUs do not occur. Normal build on Linux x86_64 generates the new `build/fmu/LandingTwin.fmu` file automatically from fresh binary, XML, and resources. Build is not dependent on pre-existing FMU file.

## Build and run (Linux)

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
ctest --test-dir build --output-on-failure
./build/landing_twin --help
./build/landing_twin bench --config config/bench.cfg --scenario symmetric --output results/contact_bench.jsonl
./build/landing_twin report --case contact_bench: --from 0.1 --to 0.8 --output reports/window.html
```

Independent scenarios symmetric, asymmetric, sliding and settling. Step and time are set in seconds and save rate as step count. `support` in config It has columns of x y z In relation to COM (m), k (N/m^alpha), alpha, beta (s/m), mu and epsilon (m/s) is; `body` The sampling points are the hull; `mass` In terms of kg. Default resolution rate 5 kHz and reserve rate 500 Hz; Maximum force is sampled peak. Cumulative statistics from execution start and current event window statistics/The last event is separate. Zero pass time with two samples bracket It will be; Exact temporal interpolation and numerical bound error not proven. No missing data is converted to zero; In a valid geometric branch without contact, zero force is the result of the model. `null` and `UNKNOWN` The meaning of unknown data. Broadcast rate HTML per sample 100 ms is, Not real physical time.

## FMU

`fmu/LandingTwin.fmu` One FMI 2.0 CS Diagnostic and algebraic with maximum 64 The point of reliance and common level is fixed. The entrance to the situation is supplied from the outside and FMU Integrator plant is not. `support_count` The number of active and `surface_valid=1` Valid only for level; Default `surface_valid=0` is. Setting all inputs to each active point is required; The first point defaults are artificial, No Phoenix. Parameters of points from the second point with prefix p2_ to p64_ in XML are; Inactive or dependent outputs of invalid data NaN are. `total_force_*` and `total_torque_*` the Outcome ENU And around COM are. FMU Just a subset of geometry/The Force/Common instantaneous elastic energy CLI the Presenter; The Event Window, Balance indicator, Uncertainty and the full contract still in FMU They are not. No parameter coding k As a fixed unit, Because you can alpha Variable is. XML Structured examination, but with XSD It's not officially confirmed; Version of version FMI The project is not approved. Two independent hosts written with dlopen and ctypes They were tested. Installation FMPy It was not successful in the environment. Python Only for old tool optional packing and some tests optional, No normal build and no runtime.

```sh
# Automatic target in cmake --build build; Or explicit construction FMU:
cmake --build build --target fmu_package
# New outlet: build/fmu/LandingTwin.fmu
# If you need to update the distribution version in the source tree:
cp build/LandingTwin.so fmu/binaries/linux64/
cp build/fmu/LandingTwin.fmu fmu/LandingTwin.fmu
# Optional testing with Python Roy FMU Fresh:
python3 tests/fmu_cli_parity.py build/fmu/LandingTwin.fmu
# Optional old tool (No need in normal build, It was just x86_64):
# python3 resources/generate_fmu.py
# Optional; Playwright and Chromium To test the browser
python3 tests/report_browser.py
```

Orange Pi 5 / ARM64: CMake No forced attachment GPU/Python is, But cross compiler and hardware ARM It didn't exist in this environment. To build indigenous zinc ARM64 The same orders CMake Run it; Binary binary FMU ARM and host compatibility ARM The door is not closed. Automatic archive creation on unverified architectures is disabled by default; CLI And the library can still be built. Only if the name of the binary folder is verified by the destination host can the `-DLANDING_FMU_PLATFORM=<host-platform>` Enabled the packaging explicitly; This choice does not imply confirmed compatibility.

## Reporting, Validity and Limitations

`results/` holds actual instances **artificial numerical execution**, not physical laboratory data, and logs of the same execution. `reports/` reports offline HTML, slider, series selection, graph, and rotatable view of laboratory rig points with level, normal, and force direction; the Phoenix image is not. Reading the report requires a browser.

`phoenix_replay` not intentionally executed without valid data and command report For that error and cause UNKNOWN It produces. None at all timeline Or artificial data called Phoenix It is not registered. Links MSH and VSPSCRIPT, XML And the project data was identified, But geometry extraction and matching frame/COM, porter call validation and subbase level and aligned time replay have not been done yet. Report Status of this Scenario `reports/phoenix_replay_status.html` is, Not reporting results replay. test T14/T16 and physical validation T02–T09 They are not done. Full compliance TEP, TCCF and TwinOutput, solver Balance, Inert/Periodic Dynamics, Calibration and ground effect They are not complete in this version. `docs/conformance.csv` and `docs/test_matrix.csv` the Division of Execution, Artificial Test and Validation See.

## Reproduction and package health

```sh
sha256sum -c SHA256SUMS
```

in packaging-r1, Binary binary CLI and FMU It was built again and 21 test CTest (Including a new test of the archive itself, Extract and Run Hosts), Rebuild after deleting the file FMU and parity On the 2004 The previous model has been successfully implemented. Simulation reports and benchmark The former are intact and historic; New Logs with Prefix `fmu_packaging_` and `fmu_rebuild_after_delete` in results They have come. This Physical Validation Modification, Official Compliance XSD, Or the test ARM64 Has not created a new. in `docs/source_manifest.md` Origin of the Prior Version and Sources Read/identified and the coverage limit of this turn has come. No original file GitHub or Drive It has not changed.
