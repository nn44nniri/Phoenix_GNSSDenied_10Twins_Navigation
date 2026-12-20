# VALIDATION — layer6_v20261007_1032

This revision extends the independent TDDT demo without changing the core Layer-6 architecture.

## Main fix

The previous `demo_tddt_l5_l7.py` submitted only one static Layer-5 packet and immediately reconstructed Layer-7 evidence.  It therefore did not exercise ARM/takeoff/cruise/landing and could capture `MANUAL`, `armed=false` and zero applied pilot inputs.

The new default behavior is dynamic:

1. Read the supplied Layer-5 JSON as a contract/template.
2. Generate a fresh canonical Layer-5 `D_exec` for every flight phase.
3. Submit every transaction via `Layer6Client` and the normal Layer-6 intake.
4. Apply the same mode/ARM/landing/DISARM verification used by `demo_layer6.py`.
5. Reconstruct execution evidence only after each phase has executed/verified.
6. Emit one canonical `Layer7Input` per phase.
7. Keep the latest Layer7Input as JSON and the complete mission as JSONL trace.

The legacy one-transaction mode remains available via `--single-decision`.

## Automated tests

`pytest -q`: **49 passed**.

Additional regression coverage verifies:
- dynamic Layer-5 transactions preserve constraints/safety metadata;
- each dynamic transaction gets fresh timing/transaction identity;
- `FINAL=true`, first-move and execution intent are generated per phase;
- the dynamic phase list matches the flight demo sequence;
- legacy `--single-decision` remains available.
