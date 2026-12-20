# EnergyTwin / DT5 — Independent Research Package (Partial Delivery)

This package has C++17 execution core, CLI, FMU trial FMI 2.0 and offline reporting. This delivery is not full implementation of the TDDT contract or Phoenix battery validation; it is for numerical simulation and accounting diagnostic replay and generates no flight command. No Drive or GitHub source files have been modified.

## Build and run
From the root of this package, in Linux:

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j2
ctest --test-dir build -V
./build/energy_twin --help
./build/energy_twin run --case battery_bench
./build/energy_twin run --case energy_replay
./build/energy_twin report --case battery_bench: --from 0 --to 300
./build/energy_twin report --case energy_replay: --from 0 --to 1
```

`build/EnergyTwin.fmu` It is made. Binary binary x86_64 in bin and FMU in fmu Existing. Zinc native build Orange Pi 5 to CMake And the compiler C++17 He needs; the Device and cross compiler were not available in this environment. Binary folder compatibility ARM64 with the host should be checked. Python To generate independent test and test data only ABI and browser optional; CLI and FMU to Python or GPU are not dependent. Reports HTML Can be opened with browser. Time bar shows stored samples without interpolation; All times are seconds. Each series has an independent scale. File file config and input and output With the options CLI They can be changed. Parameters in the config and entries in the CSV They have been determined.

## Meaning and limits
Positive flow of discharge, Temperature K, Energy Wh, 1 Wh=3600 J. Only valid pairs of samples are integrated with the appropriate interval of time. In The Gap, Model status is lost and not restored silently; The empty cell means UNKNOWN. Cumulative observational energy is only the contribution of accepted intervals. Energy OCV No guarantee of delivery. Conditioned flow ceiling is valid only in model and with constant polarization. Configuration coefficients bench Hypothetical and purely for numerical testing. in replay Model SoC And voltage and capacity remain unknown. The Old Power WingMPET Saved for descriptive comparison, Not as an outlet PropulsionTwin. The side load is unknown, So the battery balance difference–Propulsion is not reported. Replay coverage does not mean definitive sensor quality.

## Test and Limit
`reports/ctest.log`, `reports/fmi_host.log`, `reports/browser.log`, and metrics files have actual execution environment results. `docs/CONFORMANCE.md` is the equation–code–test matrix and shortcomings; `docs/SOURCES.md` specifies sources and origin of data. FMU testing was run by independent host ctypes, not FMPy or FMU checker. Formal XSD validation and third-standard host implementation have not been performed. Complete TEP/TCCF formalism, official TwinOutput connection, source and reception synchrony, SoC/energy uncertainty propagation, discharge test to cutoff, Rint/2RC comparison, and independent laboratory data are still required.

To reproduce the fixture: `python3 data/generate_fixtures.py`. For a full replay, take the original ENERGY_HISTORY.csv file from the repository and give its path to the script; after checking the origin and novelty of the data. Do not use old SOC=1 values or climate data instead of the calibrated parameter.

`reports/*.csv.jsonl` files are TwinOutput's proposed overlay for each port; unknown fields are null and the quality of the synthetic sample is known. `tests/test_contract.py` checks the presence of fields, non-replication and retention of unknown values. This is not the official schema/TEP/TCCF compliance test.
