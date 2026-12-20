# Equation / implementation / evidence matrix — DT8 research partial delivery

Source: AirDataTwin formalism v1.0.0 (2026-12-03), registry 2026-12-07. Status: code verified locally, not field validated. No project authority or navigation estimates.

| Requirement | Implementation | Actual test / evidence | Status / limitation |
|---|---|---|---|
| A1 q_c = a(q_raw-b) | `src/airdata.hpp` RAW branch | `core_test`; analytical 121 samples | Local algebra verified; calibration fixture only |
| A2 dry ideal gas | `Model::step`, static P and Kelvin bounds | core + 2 bench temperatures | Verified algebra, no humidity/installation calibration |
| A2 incompressible magnitude | `Model::step` sqrt and configured vmax | core, CLI and FMI parity | Configured low-speed bounds; no Mach/installation certification |
| A3 exact discrete ZOH | `Model::step` reference-only state | core step and bench response | No second filter; tau fixture not physical identification |
| A4 covariance | `psd`, `sigma2` | correlated input and non-PSD core checks | Linear Jacobian only, unknown near zero, no physical covariance calibration |
| IAS/EAS/TAS | `Model::step` SCALAR | core and C host | IAS affine-to-EAS explicit; IAS calibration uncertainty not implemented, sigma unknown |
| SCALAR unknown semantics | SCALAR gate | six real bootstrap VFR_HUD records | All six retained as reported, no TAS/raw pressure |
| Repeat / lineage | monotonically increasing IDs and time; CLI SHA map | core duplicate and FMI repeated ID tests | One configured stream; cross-stream persistent dedup and TDOC arbitration not integrated |
| Invalid / missing / quality | NaN internal, JSON null, unknown quality | core and contract tests | Quality input is external evidence, not DT9 detector |
| TDDT TwinOutput / U/Q/V/R | CLI JSONL per-port envelope | `scripts/test_contract.py` | Field presence and null checks only; score/rubric and TEP unavailable; host FMI metadata adapter not implemented |
| TEP | explicitly null, out of coverage | JSON checks | No calibrated TEP cells/reliability updates |
| TCCF | assumption gates, no coupling/flight authority | core / JSON checks | Full formal graph/composition proof and project adapter not executed |
| FMI 2.0 CS | `src/fmi.cpp`, XML, resources | C dlopen lifecycle + extracted archive ctypes parity | XML structural check, not official XSD/FMPy; numerical ports only, no rollback |
| HTML report | CLI `report` | Chromium set_content slider/play/series; range test | file:// navigation blocked by environment policy, page content tested; playback sample-index, not real-time cadence |
| x86_64 build | CMake Release | build.log, ctest.log | Verified in local environment |
| ARM64 / Orange Pi 5 | portable C++17 CMake | None | Not built or tested, no ARM binary |
| pressure bench reference | analytic | metrics.json | Controlled synthetic perturbation, not manometer/tunnel; no repeatability/physical calibration |
| scalar replay | real excerpt | metrics.json | Six bootstrap rows, not entire SITL recording; no independent TAS truth |
| R04 DT3→DT8 | explicit density prior flag | input branch; no runtime source integration | Prior is not new independent observation; source/version metadata adapter pending |
| R05 DT8→DT1; R06 DT8→DT4; R30 DT8→DT10; R33 DT8→DT2 | ownership respected; no dispatch | no downstream integration | Proposed only; never emits navigation/control commands |
| R14 DT9→DT8 | quality input | quality gate | No synchronized DT9 adapter or reliability updates |
| DEM, CRP, SARG | no map dependency in scalar air-data model | repository directories inventoried | No use or download of full datasets; no geometry inference |
| Climate | external density prior interface | repository directory inventoried | no climate dataset conversion or context matching; no synthetic fallback |

## Backend contract review
Project source paths below are from `layer6_v20261007_1032/FlightStack/ardupilot/` in the supplied repository, read-only:
- `libraries/AP_Airspeed/AP_Airspeed.h` blob `290874dfa5b94da7b49b8a2492da8f757c307cdc`: SITL type 100.
- `libraries/AP_Airspeed/AP_Airspeed_SITL.cpp` blob `ea3e13fef2a2c1771bf2d6799e61d92c517d279c`: simulated pressure source.
- `libraries/AP_Airspeed/AP_Airspeed.cpp` blob `e44c6d330e7e3a52ac29fe87f834d4505ac9b865`: pressure correction/filter and ratio-based reported speed; get_differential_pressure returns last_pressure. This is not guaranteed raw pressure, nor an independent observation.
- `ArduPlane/GCS_MAVLink_Plane.cpp` blob `bd912804f4f4397f164a54559c43c2cdfb372953`: VFR_HUD sensor healthy branch, fallback AHRS EAS and literal zero if unavailable; message does not certify branch per record.
- `libraries/GCS_MAVLink/GCS_Common.cpp` blob `40c4b30aae86f4c039649391e293d389f0cc32a8`: AIRSPEED sends same chain, health/using flags, last differential pressure. Adjacent packet in excerpt is not independent DT9 evidence and no exact alignment established.
- No automatic IAS/EAS/TAS claim; no reconstruction of raw pressure or wind. Binary-to-source hash equivalence for the historical SITL backend is not established by this package.

## Architecture/source scope
Read DT8 formalism and registry in full as returned. Retrieved/reviewed relevant excerpts of Layer 2 v5, Layer 3 v5, TEP v5, doc_v3 README, TCCF v2.0, MESA-NAV v5, WingMPET v4, MicroMet v3, FFD, SensorHealth and Landing formalisms. Listed supplied data directories and doc_v2/doc_v3 and other formalism folders. Did not read every historical appendix or every other twin formalism in full; did not download DEM/CRP/SARG/climate artifacts. No claim of complete project conformance. Original repository and Drive source files unchanged.
