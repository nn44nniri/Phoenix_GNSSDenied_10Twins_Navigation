# DT9 compliance matrix — 1.0.0 version

Status: Independent and offline research execution; not integrated DEC-TDDT implementation. `VERIFIED` for test run only and `CONDITIONAL` for unauthenticated assumptions. No historical Native PASS was ported to DT9.

| Reference | Implementation | Test / Witness | The situation |
|---|---|---|---|
| S1: y=x+b+epsilon; b'=b+w | `health.hpp: measurement,bias_next`, co-closed noise generator with tuning covariance in `main.cpp` | CTest, two independent seed | VERIFIED for synthetic data; real parameters not calibrated |
| S2: range/freshness | `Health::step`, source age and independent receipt, saturation and frame flag | CTest stale, saturation, unaligned; fault scenario | VERIFIED in Aligned Clock; Replay Aligned Clock → unknown |
| S3: residual, S and e | `Health::step`; Bivariate PSD check and S>0; lineage and reference time | CTest S=3, invalid covariance and lack of reference; FMI comparison | VERIFIED Subject to the correct declaration of independence and calibration by the host |
| S4: C+ and C− | `Health::step` | CTest positive/negative direction and one million samples | VERIFIED |
| S5: alert and status | `Health::step` | fault_injection and holdout; tentative threshold | Computational VERIFIED; Sensor validation not real |
| S6: EWMA Alternative | `Health::step`, `--method ewma` | CTest and reports/ewma | VERIFIED; CUSUM is null in this state |
| The uniqueness of evidence. | high-watermark the ascending numeric ID of each channel, check back timestamp; separate local and residual counter | CTest duplicate, count, 1e6 | VERIFIED Under ascending ID convention, neither unlimited dedup arbitrary ID nor co-dependency between multiple instances/channels |
| Reset Diet/Calibration | `regime`, `calibration` Core Input and FMU | CTest reset | VERIFIED Core; CLI synthetic regime any 10 seconds reset, replay fixed; profile change in CLI execution is not dynamic |
| missing/no reference | `unknown` No conversion to zero; JSON null and FMU NaN output | CTest, replay and dropout | VERIFIED |
| TwinOutput / UQVR | JSONL output contains state, shared metadata and unknown uncertainty/quality/validity/reliability; separate S | View JSONL and local schema test | PARTIAL: envelope subscribes a channel record; adapter complete per-port, rubric and prior/posterior uncalibrated |
| TEP | `tep_version`, prior/posterior null; independent test metrics | JSONL/metrics | CONDITIONAL: True independent TEP and unavailable calibration |
| TCCF | boundary authority, assumption/guarantee in this file; name/ID/unit/time in JSONL | Local Contract Review | PARTIAL: True TDOC connection and full TCCF machine matching not implemented |
| R14 DT9→DT8 | Evidence of air duct quality; not automatic correction | the Registry | DESIGNED: Live adapter and connection test not performed |
| R15 DT9→DT1 | Health evidence; gate and covariance in MESA | the Registry | DESIGNED |
| R16 DT9→DT5 | Evidence V/I/T; Unique Sample | the Registry | DESIGNED |
| R17 DT9→DT6 | RPM/ESC evidence; was not → unknown | the Registry | DESIGNED |
| R25 DT9→DT10 | Quality of call witness not counted as common | the Registry | DESIGNED |
| FMI CS | `fmi.cpp`, `package_fmu.py` | `tests/fmi_host.py`: 3001 Row | VERIFIED LIMITED: FMI 2.0 pressure, XML parse; XSD and FMPy/project host and FMI3 not verified |
| CLI/report | `main.cpp`, `report.html` | `tests/report_test.py` with Chromium and set_content | VERIFIED DOM behavior; file:// was blocked in sandbox; direct view outside untested sandbox |
| ARM64 | CMake Standard C++17 | ARM64 compiler not in environment | NOT_EVALUATED; native build command in README |

## TCCF Assumption/Guarantee (Local Range)
Assumptions: unique ascending numerical identifier in each channel's session, aligned source/receipt clock for age, unit and frame matched, range and variance of calibrated profiles, timed reference with lineage and valid independence flag. Assurance: health evidence only and conditional values S1–S6; absence of assumption leads to unknown/invalid, no command, gain, estimator covariance, truth reference data or calibration correction applied to the consumer model. Current Q quality, V domain validity, U uncertainty and independent R reliability; absence of rubric or TEP → null. This test is not a safety certificate or flight verification test.

## Reviewed references
- Formalism [DT9](https://docs.google.com/document/d/12MbfgTvBiIi0jeACwL5PFkmiZvJNFM-M/edit), all sections S1–S6 and Appendix A.
- [Registry](https://docs.google.com/document/d/15oy6cRlhsxc5F6C5Qqm14FcYfKjphdRQ/edit), Ownership and R14–R17/R25.
- Related sections Layer2 v5, Layer3 v5, TEP v5 and README doc_v3, README executable doc_v2, related sections TCCF v2 and AirData/Energy/Propulsion/Landing/MESA formalism. All historical appendices, all other sources and all GitHub files have not been checked. TCCF names FMI3 as the package standard, but matching the existing binary of the project to the FMI2 version has not been verified in this run.
