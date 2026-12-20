# Build/Test Report — v20260824_0944

## Scope

Prevent historical TEP entry points from overwriting the current 11-output production TEP with the former six-output covariance schema.

## Changes

- `python/build_tddt_layer2_tep_v2.py` is now a deprecated compatibility shim that forwards to `build_tddt_layer2_tep_v3.py`.
- The historical six-output `UOUT` implementation and independent production output path were removed from the v2 file.
- `python/build_tddt_layer2_tep.py` now delegates directly to the v3/current production builder.
- `HOW_USAGE.md` was updated so all documented TEP entry points reflect the safe routing.
- `tests/test_tep_builder_entrypoint_safety.py` guards the routing and required 11-output schema.

## Safety invariant

No executable entry point retained in this package can intentionally rebuild `resources/tddt_layer2/tep` with the obsolete six-output uncertainty schema.

## Runtime accidental-v2 test

Command executed:

```text
python3 python/build_tddt_layer2_tep_v2.py
```

Observed behavior:

- A deprecation warning was emitted.
- Execution forwarded to the current v3 production builder.
- 18 TEP cells were rebuilt.
- Minimum build evidence per cell remained 24.
- Held-out validation remained PASS.
- `covariance_variable_order` remained the current 11-variable order.
- The first-cell covariance matrix remained 11 x 11.

## Embedded-resource consistency

After the runtime test, the rebuilt outer TEP resources were synchronized into `fmu/MicroMetTwin.fmu` so the embedded and package-level TEP files remain identical.
