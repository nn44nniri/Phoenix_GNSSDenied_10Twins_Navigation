# PropulsionTwin (DT6) — C++ / DEC-TDDT Research Package

**Status: Executed and tested implementation with analytical data; no empirical validation, no full Native compliance.**

## Build and run

At the root of the extracted folder, on Linux with CMake 3.16+ and the C++17 compiler:

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j2
ctest --test-dir build --output-on-failure
./build/propulsion_twin --help
./build/propulsion_twin run --case motor_bench --config config/motor_bench.cfg
./build/propulsion_twin run --case powertrain_replay --config config/powertrain_replay.cfg
./build/propulsion_twin report --case motor_bench: --from 0 --to 30
./build/propulsion_twin report --case powertrain_replay: --from 0 --to 60
./tools/package_fmu.sh build
```

the Core and CLI to Python or GPU are not dependent. Reproduction fixture and independent test host and JSON with Python The Standard; Optional test of browser interface with Playwright and Chromium. for ARM64/Orange Pi 5 Build it on the machine itself. Binary bundled bundled purely x86_64 the S and S ARM64 Not tested. Package Script FMU to zip He needs. in ARM64 Pathway aarch64-linux For hosts that accept this folder name; Some of the hosts FMI2 They need to adjust differently. the Independent Examination in `tests/fmi_host.py` It was just x86_64 is.

## Data and Model Contract

- Simple CSV (no comma field, CSV quotation not supported), ascending time, missing as empty field or null, output JSON null/FMI NaN. Source and receipt time are identical in relative hours; `--time-unit` converted to seconds. sensor_valid only 1 is acceptable, any other value is unknown/invalid. Optional `sample_id`; in its absence a combined source/case/time identifier is created, not hardware identifier.
- The entrances `schema.hpp` Reference are the names of the ports. Vdc and Idc Relating to the entire thrust boss boundary, No side load; RPM or rad/s, Motor torque and current DC-equivalent for the same chain; Number of chains N, Total Power and Thrust Model N Equal. The entrance Pm The intermediate throughput of the entire chains is by independent measurement. Never put battery current in place of phase current. Conversion RPM=rad/s×30/π, The difference of two simultaneous inputs causes a speed rejection. Ke, Kt, Rm, I0 Just consistent effective contract, No phase RMS/peak; No automatic phase conversion or parity assumption Ke/Kt.
- P2: Vm=Ke ω+Rm Im; τhat=Kt(Im−I0). P3: Power ratio only at positive bottom and valid range. Observational total efficiency if independent torque, otherwise estimated; Pm must be independent, predictive ESC efficiency separate. P4: trapezoidal integral Wh only for two consecutive valid samples; covered_duration_s coverage value, not total duration. P5: residual and uncertainty with torque/speed covariance; in absence of calibration, sigmas are analytical assumptions, not empirical estimates. P6: CT/CP table J, just with calibration flag and coverage of far amplitude, density, axial current; sample data in `data/*TEST_ONLY.csv` only for mathematical testing and not productive activation.
- Specialized frontier: DT5 owner of battery energy and SoC, DT2 owner of mechanics and mechanical demand, DT9 owner of health evidence. R10 demand ≠ investigator power; R13 electric power + side load (not + axis power). No motion model, steering, track generation or flight control is in the package.
- For actual input, provide the calibration and origin CSV file with `--input`, `--source` and valid settings; flag calibrated=1 leaves the user responsible for verifying the external calibration. The default numeric settings are purely analytical and `calibrated=0` default. The scenarios config file is intentionally enabled only in the analytical fixture. No Phoenix parameters have been passed from articles.

## Report and Profile

`reports/<case>/results.csv`, `twin_output.jsonl`, `handoff.jsonl`, `runtime.json`, `report.html`. Offline browser: Select the saved sample with the slider, play/pause, Group and Series Selection, Table of Values, Power Alignment with Common Scale, Unit Unit, Unknown, Time cover; Comparisons in groups with different units with independent scale. HTML It has the data in it. Report interval including two heads; Time in Time `--time-unit` To choose; Save rate with `--save-every N`, Calculate each instance even between saves. `--step` The expected period is not resampling. Report in case of no sample exit=2. CLI To calculate streaming is, latency Maximum 100000 The first sample is recorded; HTML In the browser, it takes up the entire interval. P95/P99 Only core time (No I/O), RSS The total process and CPU User time/System system; this benchmark deadline It is not real.

## FMU

`fmu/PropulsionTwin.fmu` includes modelDescription, units, source, Linux ELF file x86_64. Fixed numeric parameters and calibration flags before init. Map file with configurable absolute path from escMapPath/propMapPath; explanatory sample resource files. Instantiate → setupExperiment → enterInitializationMode → exitInitializationMode → set inputs → doStep → get outputs → terminate → free. Communication point must be source timestamp; output corresponds to the same instance as the beginning of the step (not predicting the end of the step). The first instance of base power is calculated but unknowable pseudo-mana loss. State save/restore, ME, derivatives feature not declared. Structural XML checked, official XSD and third-party tools not executed. `python tests/fmi_host.py` from independent ABI does the actual loading of the zipped FMU and CLI matching. The exact FMI is not verified.

## Test and Limitations

`motor_bench` Segmental Analytical Data, 401 Sample; `powertrain_replay` Two-chain independent analytical data and synthetic offline exchange, 601 Sample, **No SITL Real real**. No real observations or physical calibration parameters in the package. File file `docs/CONFORMANCE.md` Matrix Compliance and Incomplete Items/Show the conditional. TEP, TCCF, Compatibility API Native, External validation, Wind Tunnel Data, And the implementation ARM64 They are not done yet. Result Native PASS the History of DT6 It has not been transferred. `reports/core_tests.log` and `reports/ctest.log` Real results, `reports/fmi_host.log` and `reports/contract_report.log` Extrinsic test details of this package.

## Sources

- DT6 formalism: https://docs.google.com/document/d/1fq_sv8p6MuzPGMdq0u_ZTLs7jpkGkwVK/edit
- Registry: https://docs.google.com/document/d/15oy6cRlhsxc5F6C5Qqm14FcYfKjphdRQ/edit
- References introduced in formalism (in this run the articles have not been independently reviewed): Saemi & Benedict 2024, https://doi.org/10.3390/aerospace11010016 and https://doi.org/10.3390/aerospace11080649.
