# Build/Test Report — Dynamic N-Twin Layer-2 Climate alignment

## Baseline
- Package: `climate_twin_v20260807_1752`
- Domain formalism: `micromet_formalism_v2.md`
- Target: `TDDT_Dynamic_NTwin_Layer2_details_FA_v2.md`

## Results
- MicroMet native equations changed: **NO**
- Existing FMI modelDescription/valueReferences changed: **NO**
- Regression old/new FMU: **93 outputs, max absolute difference 0.0**
- FMI Real variables with explicit unit: **218/218**
- `micromet_formalism_v2.md` embedded in FMU resources: **PASS**
- TDDT Layer-2 resources embedded in FMU: **PASS**
- Initial TEP maturity: **TEP_sim**
- TEP source records: **2160**
- Epistemic operating cells: **18**
- Minimum evidence per cell: **48**
- Runtime TEP lookup + novelty policy: **PASS**
- Layer-2 packet state/U/Q/V/R/context/timestamp/provenance: **PASS**
- Field posterior rejects non-field evidence: **PASS**
- Explicit field-validated posterior version/lineage/rollback test: **PASS**
- Layer-3 topology/coupling/network weights/Center of Consistency implemented here: **NO (intentional architectural boundary)**

## 3DW evidence boundary
The baseline grid dataset has `wind_3dw_valid=0` for its archived records. Therefore the initial TEP does not claim quantified 3DW epistemic uncertainty. Current 3DW validity is reported from the runtime FMU status, while 3DW TEP uncertainty remains explicitly unquantified until a dedicated valid 3DW evidence dataset is built.

## Scientific claim
The packaged TEP is a simulation/forecast-processing prior. It is not field validation and does not establish operational reliability.
