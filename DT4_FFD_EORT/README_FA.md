# FFD-EORT (DT4) — 0.5.0 Research Version / Audit Reform

Development Basis: Real v0.4.0 archive with SHA-256 `13f6a6c39e019773c6ef40edabfd04b49ac111e1b25adc41c8ed903ce2d0cde9`. User audit report preserved in `docs/FFD_EORT_v0.4.0_Run_Audit_FA_v1.md`. This release closes part of the A01–A17 revisions; it does not claim full compliance, independent calibration, live connection to TDOC or physical safety. The status of each action is set out in `docs/AUDIT_CLOSURE_FA_v050.md`.

## Quick start

From the root of the package, with Linux and C++17, CMake and Python 3. numpy installation is required for query and rasterio for GeoTIFF; ASCII Gmsh 2.2 mesh and evidence registers only require the Python standard library. C++ kernel and FMU continue to be Python independent. High-level CLI requires Python in run/prepare/report/verify.

```bash
sha256sum -c SHA256SUMS
./install.sh
ctest --test-dir build -j4 --output-on-failure
./build/ffd_eort --help
```

## Direct MSH route (no manual mask build)

```bash
./build/ffd_eort run --config configs/phoenix.cfg --root my_mesh_run \
  --mesh data/phoenix/Phoenix_VTOL_MeshMatched_Compare_CenterStackFixed_v4.msh \
  --mesh-scale 1 --mac-snapshots 1 --gradient-mode one-sided
./build/ffd_eort report --case phoenix --root my_mesh_run --view combined
./build/ffd_eort verify --case phoenix --root my_mesh_run
```

Or build the geometry for reuse during installation after compilation:

```bash
./install.sh --config configs/phoenix.cfg --root prepared_phoenix \
  --mesh data/phoenix/Phoenix_VTOL_MeshMatched_Compare_CenterStackFixed_v4.msh --mesh-scale 1
./build/ffd_eort run --config prepared_phoenix/prepared.cfg --root new_run
```

Pathway `prepared.cfg` It refers to the manufactured mask; with the file `geometry_binding.json` And keep demonstration geometry. After moving the folder, The Absolute Path mask in cfg Adjust according to the new location. Change origin/spacing/shape/frame Rejected without re-preparation. for DEM the Foreign Office GeoTIFF Possession CRS High North Metric, with the network within the coverage range and `--dem /path/to/file.tif --geometry-crs EPSG:...` Take advantage. Exact example in the guide CLI New. File file GeoTIFF The main door is not closed, DEM The sample is available; test GeoTIFF It's made from the same existing sample, and it's not new field data.

## Evidence and Results

- `docs/FFD_EORT_CLI_Complete_Guide_FA_v0.5.0.md`: Full reference of previous and new options.
- `docs/AUDIT_CLOSURE_FA_v050.md`: Action Table, Witness and Limits.
- `results/v050/reproduction/`: Seven reproduced performances and reports; `results/v050/ctest.log`, `fmi_host.log`, `browser.json` and `run_verification.json` new evidence.
- Old results and reports on `results/` and `reports/` (other than `results/v050/`) are historical v0.4.0. Do not attribute them to the new version. Make sure to give a new `--root` for a new implementation.
- Each new run has `effective.cfg`, `input_hashes.json`, `geometry_binding.json`, `step_timeline.csv`, `field_manifest.json`, `performance.json`, `tep_numerical_evidence.json`, and `run_manifest.json`. `verify` checks the authenticity of self-executing files and recorded reports, not cryptographic signatures or real-world authenticity.

To rebuild FMI: `python3 tools/package_fmu.py --build build` and `python3 tests/test_fmi_host.py`. Linux x86-64 tested; ARM64, FMPy/XSD official and TDOC actual integration are still open.
