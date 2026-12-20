# TerrainTwin / DT7 — Applicable Research Package (Partial Adaptation)

The C++17 kernel is based on T1 to T7 formalism TerrainTwin v1.0.0. This package is for retrieving and evaluating map geometry; not guidance system, position estimation or flight authorization. AGL is geometrical vertical difference and is not an independent measurement. The proposed R01/R02/R18/R19/R34 relations in doc_v3 are not implemented or connected to TDOC.

## Build and run Linux
Run from the root of the package. CMake, C++17 compiler and Linux are required. Python and GPU are not required for CLI or FMU. GDAL is optional for map conversion, Python for supplemental testing and data reception.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j4
ctest --test-dir build --output-on-failure
cmake --build build --target fmu_package
./build/terrain_twin --help
./build/terrain_twin run --case analytic_surface:
./build/terrain_twin run --case dem_replay:
./build/terrain_twin report --case analytic_surface: --from 10 --to 40
./build/terrain_twin report --case dem_replay: --from 0 --to 59
```
The HTML report is placed in reports/<case>/report.html. The intervals include biceps, seconds time, --step, and --save-every are configurable to generate the sample. The slider displays the saved sample. The map is fixed in dem_replay. For analytical three separate fixtures are used and not the time change of the pitch. For bulky data, the current canvas report must be controlled with view sampling before use; the full JSON map file is stored and the browser is not optimized for very large network.

## Data and Configuration
Grid format: first row nx ny e0 n0 de dn, then elevations in order south-north rows and west-east columns, unit m. null for NoData. Max 4 million points, precalculated memory approximately 24 bytes per cell (no overhead). Strict policy Four valid points for height; four valid gradients for gradient interpolation. No extrapolation or extrapolation applies. Determine metric CRS and datum from actual metadata; mere declaration of conversion or independent verification. Define path and datum for DSM separate datum and align horizontal CRS before use. `queries=path.csv` is optional in configuration; rows t,E,N,h or null; exact time and no interpolation; absence of sample at the desired time produces null. Default query is experimental, not recorded trajectory. covariance 16 value and repr_variance only with known analytical origin; the sample remains purely synthetic assumption for the data.

For GeoTIFF if GDAL is installed:
```sh
python3 scripts/fetch_dem.py
./build/terrain_import data/terrain_obstacles.tif 1 data/terrain_full.grid
```
The download script is bound to the exact commit and Git blob; in this environment the direct network was blocked and the TIFF download was not executed. The GDAL conversion was tested on the synthetic TIFF, only projected north-up meter, no datum conversion. Once the grid is ready, change the dem path and crs/datum/hash/epoch in the config according to the actual metadata.

## FMI
`fmu/TerrainTwin.fmu` was created from the source of the same package and CMake, Linux x86_64. profile=0/1/2 flat/slanted/binomial level; profile=3 grid_path absolute and height purely with invalid datum; in this profile covariance and AGL default unknown. Input variables E/N/h and the profile parameter are specified in XML; NaN and flags for unknown values. Lifecycle was tested in C++ dlopen host and in Python ctypes of ZIP itself; these hosts are independent of the compute kernel but not commercial/public FMI standard. FMPy and XSD and ARM64 have not been tested. In Orange Pi 5, native build with the above commands and aarch64-linux wrap; ARM binary ARM is not present in the package. FMU data-driven profiling does not support full CLI configuration; DSM, TEP, all metadata and CLI modifiable covariance are not published in the official XML file.

## Evidence
`reports/ctest.log`, `reports/integration.log`, `reports/browser.log`, `reports/benchmark.log`, `reports/import.log`, `reports/*/metrics.json`, and CSV/JSONL stored. `tests/integration.py` and `tests/browser.py` use Python only as test tools. Chromium rejected file:// due to policy; test was performed with set_content. No validation is claimed on Orange Pi or independent survey. Detailed results and gaps in docs/CONFORMANCE.md. Unknown source_time is null; query time clock experimental. Q/V/R is not numbered; actual TEP is not available.

## Sources checked
- [DT7 formalism](https://docs.google.com/document/d/1cSKDMBBf8Z47mnHxz7dreYiXFKbOR0KX/edit): Full Text, T1–T7 and Appendix A.
- [Registry](https://docs.google.com/document/d/15oy6cRlhsxc5F6C5Qqm14FcYfKjphdRQ/edit): Ownership and Relationships, Full Text.
- [Layer2 v5](https://drive.google.com/file/d/15F7ZxNo0l0FR60yEXxbTi8_byHMV8LVL/view), [Layer3 v5](https://drive.google.com/file/d/1Vk9Q2sfAbg8BMjM-SOrmxO1K1LV7f6YA/view), [TEP v5](https://drive.google.com/file/d/1cN0jOxSSGW3KLuI7cZGnz386TXSBlkN3/view): Related new sections; complete historical appendices not reviewed.
- FFD-EORT, LandingTwin, MicroMet, WingMPET and MESA-NAV: Geometry and datum ownership sections retrieved. Other references and not all doc_v2 documentation have been fully audited.
- Horn (1981) DOI 10.1109/PROC.1981.11918; Wechsler (2007) DOI 10.5194/hess-11-1481-2007; Zevenbergen–Thorne (1987) DOI 10.1002/esp.3290120107 (optional, not executed).
