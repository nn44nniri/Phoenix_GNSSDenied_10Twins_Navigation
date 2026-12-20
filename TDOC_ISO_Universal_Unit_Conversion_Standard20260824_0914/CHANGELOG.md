## 2.2.0 - 2026-08-24
- Added DataSemanticAdapter for current_state/prior/reference/truth with explicit provenance-required relabel.
- Completed AttitudeAdapter with six intrinsic Tait-Bryan Euler sequences and body-rates <-> Euler-rates APIs/covariance.
- Added explicit bidirectional WGS84<->ECEF, ECEF<->local ENU, and Body<->Navigation APIs.
- Preserved existing NED<->ENU implementation and edge-light dependency policy.

# Changelog
## 2.1.0 - 2026-08-21
- Completed the TDOC v2 aviation Adapter Registry without changing existing NED/ENU behavior.
- Added optional/lazy pyproj-backed CRS/UTM/datum transformations for edge-friendly base installs.
- Added UTC/GPS/TAI and mission/FMI time-scale conversions with a versioned leap-second table.
- Added convention-aware quaternion/frame conversion and covariance propagation.
- Added QNH/QFE/QNE ISA-lower-layer contracts, True/Grid headings, head/cross/tail wind, log-pressure, and subsonic IAS/CAS/EAS/TAS pressure semantics.
- Added advanced aviation examples and forward/inverse/round-trip/covariance/reject tests.

## 2.0.0 - 2026-08-14
- Initial package generated directly from TDOC v2 requirements.
- Strict quantity-aware unit registry and conversion engine.
- Aviation semantic adapters: NED/ENU, FRD/FLU, vertical references, headings, wind, air data, WGS84/ECEF/ENU and uncertainty/covariance transforms.

## Stage-7 cross-layer contract hardening — 2026-10-09
- Added opt-in strict `CrossLayerEnvelope-v1` for semantic/role/clock/epoch/source/identity checks.
- Added combined unit+frame+covariance transformations, anti-double normalization and diagnostic-only residual pairs.
- Hardened scalar/vector unit conversion against non-finite input and negative uncertainty.
- Added read-only diagnostic CLI and fail-closed tests; old UnitConverter and aviation adapter APIs are retained.
- No integrated ArduPilot predictor, simulation authority, or actuation path is introduced.
