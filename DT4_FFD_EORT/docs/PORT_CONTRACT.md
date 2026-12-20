# Proposed DT4 Connection Contract — Not yet Operational Integration

Reference: FFD-EORT formalism v1 and Layer 2 v4, Layer 3 v4 and TEP v4. `results/<case>/field_manifest.json` is TwinOutput's proposed overlay with content and actual hash of frames; offline generation after execution of CLI. Timestamp is simulation physical time, not UTC or sensor time. No reliability prior/posterior or uncertainly calibrated is generated. Provenance and U/Q/V/R are separate. No unknown value has been replaced by zero (evidence_count=0 is really the number of independent evidence used).

| Port/Task | Owner | Current Code Status |
|---|---|---|
| DTM/mesh geometry, CRS, datum, map error | TerrainTwin | File mask and metadata separate; complete ENU conversion and datum accuracy not performed |
| ambient forcing, T/p/rho/time | MicroMet | Fixed input controlled scenario; no connection to MicroMet FMU |
| Volumetric field W/θ/π, gradient, time derivative, divergence | DT4 | Frame file and descriptor offline, no formal location query |
| The relative speed/calibration of the Pitot | AirDataTwin | Out of DT4; no conversion of airspeed to independent wind |
| Health/Independence of Evidence | SensorHealthTwin | Out of DT4 |
| Mode and position covariance | MESA-NAV | Out of DT4 |
| Mechanical / Energy / Power | WingMPET/PropulsionTwin/EnergyTwin | Out of DT4 |
| Alignment and unit/time/frame conversion and binding model | TDOC/L3.1/Semantic Adapter | It has not been done. |
| Relationship Network and CoC, epistemic weighting | Layer 3.2 | It has not been done. |
| aggregate/snapshot/lease | Layer 3.3 | It has not been done. |
| Decision / Forecast / Implementation / Feedback | L4–L7 | It has no executive direction or command |

TCCF proposed studs: `geometry_ref` (Terrain → DT4), `forcing_ref` (MicroMet → DT4), `field_ref` (DT4 → L3), `unit`, `frame`, `timestamp`, `validity`, `quality`, `uncertainty`, `provenance`, `lease` (owner of TDOC).

## Added version 0.3
`docs/tccf_offline_contract.json` proposed machine reader contract; `results/<case>/tep_numerical_evidence.json` numerical evidence record not TEP calibrated; `diagnostic_query.json` strict offline query instance; FMI has mask_path, query_index_x/y/z and query_valid. X sine forcing and new parameters are available; TDOC and MicroMet runtime are not yet connected.

## Added version 0.4.0
Contract `FFD_FIELD_V1` For Aligned Data, Primary Volume File, Pressure/Density/RH/Primary covariance, Modal Border Table and Table forcing The volume of time was added. `tools/adapt_micromet.py` Conversion CSV Performs audited external mapping. FMI Path Parameters and query It also offers the primary field; It's file-driven integration, No binding Live live. TDOC Owner of Conversion CRS/datum, Received hours, lease And the same song N-Twin It remains. primary covariance of the field data and not uncertainty Calibrated is a predictive field. Detailed Description: `INPUT_CONTRACT_FA.md`.
