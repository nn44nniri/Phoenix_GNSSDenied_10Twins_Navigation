# Climate Twin Dynamic N-Twin / TEP v2 build test report

- Base package: `climate_twin_v20260812_0945`
- Independent scenario: `test-senarios/micromet_all_formulas_scenario.py`
- Scenario returns dictionaries for configuration, effective FMI inputs, outputs, semantic outputs and Layer-2 packet.
- Scenario activates the implemented MicroMet core, operational calibration extension and MicroMet-3DW path.
- `formula_valid = 1`
- `wind_3dw_valid = 1`
- TEP cells: 18
- Build perturbation evidence per cell: 24
- Held-out cells/samples: 18
- Mean held-out profile distance: 0.2520792608352309
- Implementation acceptance threshold: 0.30
- Held-out validation: PASS
- Evidence maturity: `TEP_sim`; no field/operational claim.
