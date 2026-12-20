# DT7 — equation/code/test conformance (research, partial integration)

| Requirement | Code | Evidence | Status |
|---|---|---|---|
| T1/T2 four-node bilinear interpolation | terrain.hpp `query` | test_core; analytic run 60 | verified in fixtures |
| T3 Horn derivatives precomputed, strict 3×3 | `Grid::prepare` | test_core planar and bilinear exactness, border and NoData | verified in fixtures |
| T4 slope and ENU normal | `query` | test_core slope and unit normal | verified in fixtures |
| T5 downslope azimuth clockwise from north, flat undefined | `query` | test_core | verified in fixtures |
| T6 correlated four-corner covariance, representativeness variance | `Cov::valid`, `query` | correlated covariance at center, invalid PSD, missing covariance | verified for configured stationary 4×4 model; no real map calibration |
| T7 geometric AGL, common datum, cross covariance | `query` | test_core datum gate and numerical reference | verified synthetic; no datum transform or actual altitude evidence |
| DSM separate | CLI `dsm`, `dsm_datum` | report unavailable test | implemented optional CLI, not real DSM validated; assumes same horizontal metric coordinates; not FMU |
| DEM path, CRS, mask | `Grid::load`, `terrain_import` | import_test; CLI replay | north-up projected metre only, no arbitrary reprojection |
| curvature | none | none | optional extension deliberately excluded (formalism v1) |
| gradient uncertainty and query position covariance | none | none | NOT_EVALUATED; output uncertainty unknown |
| source time separate from query time | envelope and map metadata | integration.py | local check; receive time null; no TDOC timebase binding |
| TwinOutput and U/Q/V/R | CLI envelope | integration.py required keys and unknown scores | partial local check; no authoritative schema validation, no calibration |
| TEP | docs/TEP_status.json | no lookup test | out-of-TEP, no empirical prior, no posterior |
| TCCF assume/guarantee | docs/TCCF_DT7.md | core and local envelope checks | partial; no formal TCCF conformance engine |
| FMI 2.0 CS | fmi.cpp, XML, CMake | separate dynamic ABI host, extracted FMU ctypes test 1320 scalar values | verified subset; official schema/FMPy not executed; custom mode covariance/DSM/metadata parity incomplete |
| Report interval and slider | CLI report, HTML | integration.py, browser.py | tested offline HTML via content load; not file:// due sandbox policy |
| Reference field validation | analytic fixtures only | analytic metrics | no independent survey; replay is map retrieval, not ground truth |
| Query cost | test_core benchmark | benchmark.log | x86_64, not Orange Pi; no hard real-time deadline certified |
| Source integrity | PROVENANCE.md and fetch_dem.py | GitHub connector blob identity | crop from derived DEM; original TIFF not downloaded here; retrieval script unexecuted |

R01 (DT3), R02 (DT4), R18 (DT1), R19 (DT10), R34 (DT2) are design-only interfaces. No consumer code or coupling modified. No flight, position estimation, terrain clearance guarantee, contact model, actuator or control command. No inference of independence from repeated map queries.
