# DT6 — equation / code / test matrix (research, NOT flight validation)

Reference: [PropulsionTwin Formalism v1](https://docs.google.com/document/d/1fq_sv8p6MuzPGMdq0u_ZTLs7jpkGkwVK/edit), [DEC registry](https://docs.google.com/document/d/15oy6cRlhsxc5F6C5Qqm14FcYfKjphdRQ/edit).

| Requirement | Implementation | Evidence / status | Limit |
|---|---|---|---|
| P1 DC and shaft power | core.hpp Model::step | core_tests; both CLI/FMU replays | Identical chains only; input bus excludes auxiliaries; analytical inputs |
| P2 equivalent DC model | core.hpp | P2 voltage and torque test | No electrical switching, winding-temperature model or rotational dynamics; calibrated effective convention required |
| P3 efficiencies | core.hpp | independent intermediate analytical test; missing Pm; ESC lookup and bounds | Separate efficiencies conditional on independent metered Pm; if shaft torque absent motor efficiency estimated; one-dimensional ESC map by input power per chain |
| P4 trapezoidal Wh | core.hpp | P4 and transient test | Valid consecutive intervals only; coverage duration; no inference across gap |
| P5 residual and uncertainty | core.hpp | residual, covariance rejection | Input sigma assumptions not calibrated; model torque sigma assumed; conservative loss upper bound; no complete parameter covariance or map uncertainty |
| P6 propeller coefficients | core.hpp lookup, loadMap | analytical unit tests: J, interpolation, zero RPM, out of range | Production disabled unless calibrated map supplied; no real propeller data; 1D J table; no Reynolds-number table or independent force validation |
| RPM/rad/s | schema.hpp, core.hpp | core_tests both input forms/conflict | No phase/line/RMS conversion; reject mixed conventions upstream |
| Thermal / quasi-steady | core.hpp | first-sample, step, thermal fixture, missing health | configured heuristic bounds not independently qualified; requires motor current for steady-state gate |
| TwinOutput U/Q/V/R | io.hpp envelope, main.cpp | contract_report.log | Partial shape, no calibrated quality rubric, scores/prior/posterior unknown; source-chain simplified, no real TEP lookup or native schema integration |
| R10,11,12,13,17 | handoff.jsonl | contract test for no double counting | Offline exchange schema only, not actual DT2/5/9 co-execution, no R24 adapter; no control |
| TCCF assume/guarantee | docs + core checks | structural tests | NOT_EVALUATED against independent TCCF validator; no proof of full conformance |
| FMI Co-Simulation 2.0 | fmi.cpp, xml.cpp, package_fmu.sh | fmi_host.log, archive integrity | independent custom ctypes ABI host, not FMPy/third-party reference host; XSD not validated; baseline project's exact FMI version not confirmed |
| Linux x86_64 | CMake, bin, FMU | ctest.log, platform.txt | ARM64 native build instructions only; not built/run; aarch64-linux folder convention host dependent |
| Offline report range and interaction | main.cpp + tools/report.html | contract_report.log | Chromium set_content (local file navigation blocked); report only samples persisted; no actual 3D required |
| Bench physical validation | data fixture | NOT_EVALUATED | no independent dynamometer data |
| SITL actual replay and co-simulation | analytical powertrain_replay fixture | NOT_EVALUATED actual SITL | no actual motor telemetry log or integrated EnergyTwin/WingMPET execution |
| TEP reliability | null, 0 evidence | no fabricated posterior | no independently validated TEP cell available |

Other source review: [Layer 2 v5](https://docs.google.com/document/d/15F7ZxNo0l0FR60yEXxbTi8_byHMV8LVL/edit), [Layer 3 v5](https://docs.google.com/document/d/1Vk9Q2sfAbg8BMjM-SOrmxO1K1LV7f6YA/edit), [TEP v5](https://docs.google.com/document/d/1cN0jOxSSGW3KLuI7cZGnz386TXSBlkN3/edit), [EnergyTwin](https://docs.google.com/document/d/1-0ZF7EMDDNvcAsK1FkuxU3L6YIf-HArf/edit), [SensorHealthTwin](https://docs.google.com/document/d/12MbfgTvBiIi0jeACwL5PFkmiZvJNFM-M/edit). Relevant portions inspected; complete historical appendices, all seven other formalisms and separate TCCF specification not exhaustively reviewed. Google Docs quota initially returned 429. No historical Native PASS carried forward.
