# AirDataTwin — DT8, Partial Research Delivery 0.1.0

This package contains actual C++17 code, CLI, FMU version 2.0 Co-Simulation, actual execution results and local tests. Laboratory offline simulation only; not for flight, location estimation, command, wind estimation or actual sensor validation. No historical PASS is generalized to DT8.

## Build and run
From the root of the package in Linux:

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j2
ctest --test-dir build --output-on-failure
# Optional: Repackaging FMU
cmake --build build --target package_fmu
mkdir -p results
./build/airdata_twin --help
./build/airdata_twin run --case pressure_bench:
./build/airdata_twin run --case scalar_replay:
./build/airdata_twin report --case pressure_bench: --from 0 --to 6
./build/airdata_twin report --case scalar_replay: --from 0 --to 1
```

in `bin/` Executive file CLI for x86_64 And in the `fmu/AirDataTwin.fmu` File file FMU Packaged in stock. By running the default build (`cmake --build build -j2`), Target `package_fmu` It runs automatically and FMU in `fmu/AirDataTwin.fmu` Be produced or replaced at the root of the project; Separate performance `package_fmu` It is not necessary. Roy Orange Pi 5 Build native with GCC/CMake And the same orders are in place, but they're not really executed. File file FMI 2.0 With the track linux64 Must be packed separately according to architecture. No binary ARM It has not been delivered. Run and build C++ The mandatory requirement of Python/GPU It does not; Only test scripts develop and receive data Python They want discretion.

## Data, Profile, Settings
- `pressure_bench` is the labeled analytical input, not the registration of the manometer test. Initially zero pressure, then stepping 100 and 250 Pa, two temperatures, and finally negative pressure. Controlled turbulence of 0.5 Pa at positive points. Reference in the A3 evaluation and prediction path is separate from observation. tau controls the prediction model and does not apply filters on the measurement again.
- `scalar_replay` Six records VFR_HUD The Beginning of the Meeting 20 is; It's not a replay of the whole flight. The reported data is retained, But the definite meaning IAS/EAS/TAS And independent health has not been proven. Output TAS And raw pressure is unknown. `data/provenance.json` Origin of origin, blob hash And the explanation backend It has the. Optional receipt script `scripts/fetch_scalar.sh` Not implemented at the time of delivery, the Data Center CSV Pack of Readings GitHub It has been extracted.
- `config/*.cfg` files are overrideable with `--key value` options. `--time_unit s|ms|min` and `--from`/`--to` and `--step`; `--save_every N` saves any N instances; SCALAR execution maintains the original received cadence. Bench execution of `--from` is initialized again; use `report` command to report a interval of full results. The report only shows saved instances and does not interpolation.
- The model accepts scale and offset, rho0, R_d, pressure/temperature/speed, tau, error propagation speed limit, calibration IAS →EAS, covariance and quality. 0 quality unknown, 1 witness nominal, 2 suspect, 3 invalid. Meaning of 0 unknown, 1 IAS, 2 EAS, 3 TAS. Calibration/semantic validity flags should be set only for analytical fixture or if there is valid evidence. covariance in RAW has Pa×kg/m3 units and SCALAR units (m/s)×kg/m3. Missing data is converted to null in CSV/JSON and NaN in FMU; near-zero uncertainty is unknown.
- External CSV RAW input has six `time,raw,ps,temperature,refq,refv` columns and quality/variance configured; external CSV SCALAR three-column `receive_monotonic_s,airspeed_reported_m_s,wire_sha256`. The source timestamp is not available in the SITL instance; the chart time is relative to the first receive. External origin and full source time for this adapter are not yet supported; external physical data should not be confused with the provenance fixture.

## Results and tests
`results/` includes CSV, JSONL overlay TwinOutput, interactive HTML, metrics, build/CTest logs, contract tests, CLI/FMU comparison and browser. Latency criterion is only core calculation with steady_clock clock and does not include I/O; RSS is the entire process and its cumulative CPU. P95/P99 with 6 or 121 instances, does not witness deadline or real-time. Core model is fixed memory; CLI consumes data for instance hashs and proportional memory reports, a hard ceiling for replay is not defined. 3D reports are not generated because data is scalar only. `docs/CONFORMANCE.md` is equation matrix–code–test and resource status.

Supplementary Development Tests, if installing optional dependencies:
```sh
python3 scripts/test_contract.py
python3 scripts/test_parity.py
python3 scripts/test_reports.py "$(pwd)/build/airdata_twin"
```

## Delivery restrictions
XML has been checked with structural test and host C/ctypes, official XSD and FMPy have not been installed/executed. TDDT is in CLI and there is no complete metadata mapping to FMI/TDOC. No physical manometer data, no meaning accuracy of any backend message, no IAS calibration or independent covariance, no TEP calibrated, no full TCCF proof provided.

## Reference sources
- [AirDataTwin v1.0.0](https://docs.google.com/document/d/1JQPvVRxa7azfYGUjyS6lNSD-Vp0Qjrk-/edit)
- [Register of Relationships](https://docs.google.com/document/d/15oy6cRlhsxc5F6C5Qqm14FcYfKjphdRQ/edit)
- [doc_v3](https://drive.google.com/drive/folders/1mEQ-tJeWeCIwJ4V5AOg9vTyqHYGLJIFv)
- [doc_v2](https://drive.google.com/drive/folders/1Kamvf-Aa3ZL_GDqqQoErC1dfHs76WWNj)
- [TCCF v2](https://docs.google.com/document/d/1PLh1uHOMhTmaX0Rs_3DrEGdiTzYUtEE_/edit)
- [GitHub source](https://github.com/nn44nniri/TDDT_phoenixdrone_navigation_GPSdenied)
