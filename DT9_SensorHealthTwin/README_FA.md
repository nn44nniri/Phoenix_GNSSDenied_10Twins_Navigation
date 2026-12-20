# SensorHealthTwin Guide (DT9) — DEC-TDDT

This package is a C++17 executable core for monitoring **offline** scalar channel health evidence, a CLI and an FMU Co-Simulation 2.0 with Pa pressure unit. It has no connection to hardware, controller, gain or flight command. Nominal_evidence output is failure to detect defects in the active model not health verification; dispute suspect no definitive cause; invalid breach of contract; unknown lack of credible witness or domain.

## Build and run
From the root of the folder:
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j 4
ctest --test-dir build --output-on-failure
./build/sensor_health_twin --help
./build/sensor_health_twin run --case fault_injection: --to 60 --dt 0.02 --seed 8129
./build/sensor_health_twin report --case fault_injection: --from 0 --to 60
./build/sensor_health_twin run --case sensor_replay: --to 1
./build/sensor_health_twin report --case sensor_replay: --from 0 --to 1
```
Open the HTML report with the browser. CLI and kernel do not need to run Python/GPU; Python is just FMU wrapper and stand-alone tests. To rebuild FMU:
```bash
python3 scripts/package_fmu.py build fmu/SensorHealthTwin.fmu
python3 tests/fmi_host.py
```
Optional browser test: Python + playwright and Chromium; `python3 tests/report_test.py` (binary x86_64 included in bin). For Orange Pi 5 the same CMake run on Debian/Ubuntu arm64, g++ and cmake. Do not run x86_64 binary on ARM. The FMU generated ARM64 package should be separated and distributed under a specified architecture name; the linux64 path is the common FMI2 convention and architecture detection requires a host. ARM64 is not compiled or executed in this environment.

## CLI
| Switch | Explanation and quantities |
|---|---|
| `run` / `report` | Run offline or generate HTML from stored JSONL |
| `--case` | fault_injection: or sensor_replay: (two optional dots) |
| `--config` | File path key=value; default config/fault.cfg or replay.cfg |
| `--data` | CSV replay with same format data/replay.csv; only replay scenario |
| `--channel` | pressure in fault; accel_x or gyro_x in replay; run each independent channel |
| `--output-dir` | Output path, default reports; local namesake file is overwritten |
| `--from`, `--to` | interval contains two ends, from zero; replay relative reception time; fault simulation time; report only stored data |
| `--time-unit` | s or ms, just convert from/to; HTML axis always s |
| `--dt` | Positive simulation step in terms of s, default .02 |
| `--save-every` | Positive integer; store each N sample in interval; statistics on all interval samples |
| `--seed` | 32-bit Integer, Default 8129 |
| `--method` | Cusum or ewma (exclusive) |
| `--lo`, `--hi` | Physical limits per channel unit, lo<hi |
| `--max_age`, `--max_receive_age` | Maximum age valid in seconds, non-negative |
| `--var_y`, `--var_ref`, `--cov` | Variance and covariance in unit2; NaN i.e. unknown; PSD and S>0 necessary |
| `--k`, `--h` | Nonnegative allowance and threshold positive CUSUM, dimensionless |
| `--lambda`, `--ewma_h` | EWMA coefficient in (0,1) and dimensionless positive threshold |
| `--bias0`, `--bias_walk` | Initial bias in channel units, standard deviation random walk upon units/√s; only generator S1 |
| `--calibrated` | 0 or 1; at zero default replay; 1 only in case of actual calibration/labeled scenario |
| `--sensor_id`, `--unit`, `--frame` | Sensor ID, unit, text frame (must be SI and correct; automatic conversion is not performed) |
| `--calibration_version`, `--regime_id` | Version label and context |
| `--source_chain`, `--correlation_group` | Provenance string and affinity group |
| `--help` | Help |

The default synthetic configuration is experimental only; its values are not characteristic of the actual sensor. Current CLI restricts replay to the existing CSV format and two channels; public reference and covariance ports in C++/FMU are host-fed; public and multichannel CSV input simultaneously has not yet been implemented. FC boot source time and monotonic host reception time are separate in replay; no estimated offset is made.

## Scenarios and Interpretation of Results
Fault: Artificial pressure with independent generative reference and regulated noise, from 0 to 60 s. Windows 10–20 bias, 20–30 drift, 30–40 dropout, 40–50 stale, 50–51 outlier; other times nominal, common real change environment from 55 s. Windows are repeated in long run; delay the metrics file is the first discovery of any kind, not any iteration. Reset the synthetic regimen of any 10s is the design choice. Test thresholds are for statistical comparison, not actual sensor thresholds. The truth tag is only report/assess; it does not enter into the health algorithm. independent seed 47031 in reports/independent. Sample-driven detection rate, alarm=suspect or invalid; unknown in fault is a missed detection, especially not guaranteed in real-world alerts.

Replay: 30 real HIGHRES_IMU message recorded from SITL project (not physical flight data); two independent execution of accel_x and gyro_x of the same messages; evidence of these two channels are closed and independent count stacking is not allowed. Independent reference, clock mapping and verified calibration is not available; residual/variance/alert unknown and status unknown. Raw pressure values are also retained in CSV but not selected for monitoring, because repeat/hold instances and independent barometer rate identity are not verified. Short replay is bootstrap, not the whole mission. See `data/PROVENANCE.md` for source and re-receipt.

## FMI and metadata
FMU One instance For a pressure channel with unit Pa and Pa² It has a; For the other unit XML and semantic adapter It must be reproduced. Input IDs Integer Limited to 31 bit They are non-negative; The entrances boolean validity for missing, alignment and lineage They are essential. lifecycle and doStep the Host Test ctypes Independently reviewed; Capability serialization, rollback And the derivative is not active. Model FMU Not productive fault And not the report file, but the same Health core is. String metadata, unit/frame/lineage and TEP In the host must be accompanied by the contract; FMU All in all envelope doc_v3 It does not issue alone. NaN For the numeric port unknown, Numerical Status 0 unknown/1 nominal_evidence/2 suspect/3 invalid; Flags tri-state -1 unknown, 0 false, 1 true. test XSD the Official Official Official, FMPy And the real version FMU The project is not approved in the current environment. Especially the document TCCF FMI3 the Name of the; Choice FMI2 This package should be paired with adapter The Host Matched Project.

## Reports and Limitations
`reports/*_metrics.json` has benchmarks, CPU time, wall time, max RSS and P50/95/99 latency; time is just running `Health::step` with steady_clock, not latency FMI/TDOC communication. RAM from ru_maxrss the entire process and contains report buffers and time vectors; each channel's state memory is fixed but the benchmark and HTML vector grows proportional to the sample count. `platform.txt`, `ctest.log`, `fmi_host.log`, `report_test.log` factual evidence. JSONL output has a common-channel envelope, not complete separate records for each port; UQVR and prior/posterior are null with no calibration. The model does not zero any incomplete data. TDOC connection, full regression doc_v3, physical calibration, ARM64, full mission replay, official XSD and independent external FMI product have not been tested.
