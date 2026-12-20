# Equation–code–test matrix (research DT5, partial)

| Requirement | Code | Executed evidence | Status |
|---|---|---|---|
| E1 terminal voltage, SoC, RC | core.hpp Core::step | numerical_core, bench | numerical verified |
| E2 exact ZOH | Core::step expm1 | analytic RC, Coulomb, step fixture | numerical verified |
| E3 observed power/Wh | Core::step | trapezoid unit test; 11 SITL rows; matching existing integral | diagnostic replay, freshness not verified |
| E4 OCV energy/residual | Params::theoretical, Core::step | OCV integral, synthetic residual | numerical verified; theoretical not deliverable |
| E5 covariance/unknown | Core::step | E5 unit test | power only; state/parameter uncertainty not propagated |
| E6 conditional instantaneous current | Core::step | synthetic bench | implemented, no Phoenix calibration; no load-to-cutoff simulation |
| R12 DT5 → DT6 | CSV and FMI voltage/model outputs | no DT6 live integration | partial |
| R13 DT6 → DT5 | demand+aux ports; balance only if both available | no calibrated DT6 series | unknown replay |
| R16 DT9 → DT5 | per-channel quality gate, monotonic ID/time | duplicate, gap tests | partial, no DT9 adapter or source clock |
| R31 DT5 → DT10 | no integration | none | not evaluated |
| TwinOutput U/Q/V/R, TEP/TCCF | CLI provisional per-port JSONL envelope | test_contract.py | partial field/unknown check; no official schema, TEP or TCCF integration |
| FMI CS 2.0 | src/fmi.cpp, XML | independent ctypes host 301 × 10 outputs | ABI test only, no official validator or third-party master |
| Linux x86_64 | CMake | build/CTest | verified |
| ARM64 | CMake native build path | no compiler/device | not tested; directory compatibility with host not confirmed |
| HTML range/player | CLI report, tests/test_report.py | see browser.log | see log; file URI policy prevented direct file navigation |
| Bench several temperatures | synthetic fixture | 301 samples | numerical only; not bench measurements |
| Replay | GitHub excerpt 11 rows | replay CSV | actual SITL trace excerpt, no independent physical reference |
| Rint/2RC, independent SOC, temperature sensitivity measured, constant-load cutoff | — | — | not evaluated |
| Latency/CPU/RAM | CLI metrics | logs | short sample, not real-time guarantee; latency vector grows with trace |

No proof of integration, deployment, hardware energy budget, BMS, or operational safety. CLI supports configurable piecewise-linear OCV up to 64 nodes with a linear temperature coefficient per node (not general 2-D temperature interpolation). FMI wrapper exposes three fixed SoC knots. Voltage maximum parameter is parsed but not enforced; no charge mode, EKF, SoH, thermal dynamics. No transfer of earlier Native PASS. Source and receive timestamps, evidence correlation, TEP version and full TwinOutput metadata are not available from historical CSV; no fabricated metadata. SI equivalents Wh×3600=J, Ah×3600=C; temperatures K. Scalar frame not_applicable. No flight control.
