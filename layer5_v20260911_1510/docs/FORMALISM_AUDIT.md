# Formalism Audit — Layer 5 v20260831_0852

## Result

The software implements the complete Layer-5 decision/safety/governance/lifecycle structure in `Formalism_layer5_v4.md` and preserves the base Layer-5 boundaries in `TDDT_Dynamic_NTwin_Layer5_details_FA_v2.md`. The 35 v4 invariants are represented in `CONFORMANCE_MATRIX.json` and regression-tested where an executable assertion is possible.


## PT_LIB externalization audit

`pt_lib_v20260907_0608` is **not vendored or embedded** in this package. The archive contains no `pt_lib/` package, no `vendor/pt_lib` tree, and no PT_LIB tar/zip payload. `configs/environment.sh` leaves `TDDT_PTLIB_ROOT` unset by default. `PTLibJSBSimAdapter` resolves that variable at runtime and now enforces an exact-root contract: the expected `pt_lib` source/config files must exist under that root, already-loaded `pt_lib.*` modules from another location are rejected, and imported module origins are verified to remain under `TDDT_PTLIB_ROOT`. An incomplete root therefore fails closed instead of falling back to a globally installed or previously loaded copy.

This hardening changes dependency resolution only; it does not alter the Layer-5 decision, qLPV, safety, governance, KStore, or Layer-6 contracts.

## Deployment status versus software conformance

Software conformance is intentionally separated from aircraft validation. The current Phoenix source profile is forward-flight-only and does not provide validated transition evidence, servo dynamics, elevon mixer calibration, ESC command-to-speed identification, or a validated 5D Layer-4 hypothetical-action to 4D Phoenix pilot-domain mapping. Therefore the following are **implemented but fail-closed** in the shipped configuration: full-envelope VTOL transition, non-zero Phoenix qLPV correction, direct PWM, and differential-thrust yaw authority.

This separation prevents a mathematical interface from being misrepresented as flight evidence. A full-envelope deployment can be enabled only after the corresponding versioned validation fields and calibrated qLPV/mapping artifacts are supplied.

## Important integration behavior

The real bundled Layer-4 demo produces no full-fidelity verified candidate. Layer 5 correctly returns `HOLD` and baseline fallback for that input. A separate `layer4_result_verified_TEST_FIXTURE.json` exists only for regression; production config refuses to treat it as verified unless the explicit test-only switch is enabled.

The offline environment is exposed through a three-callback adapter rather than guessed operation mappings. The online environment adapter binds `pt_lib_v20260907_0608` through its documented `LifecycleManager.prepare()`, `PTLibInterfaceController.connect_session()`, `persistent_controls_step_session()` and `io_snapshot_session()` APIs, preserving the required pilot-domain/ArduPlane mixer path.


## KStore storage update

The FILE persistence realization now follows the explicit v4 `Segment_m + Manifest_SS` model. `TDDT_KSTORE_ROOT` selects the persistence root. SS-KStore writes only bounded append-only segments and never a global unbounded JSONL stream. SETD-KStore is a verified multi-file package published by staging/durable-sync/hash-verification/atomic-directory-rename, with a small current pointer. Crash tails/staging are quarantined and online mode loads only the latest verified committed package.

The attached `2608.27185v1.pdf` is used as the storage-pattern basis: SS-KStore is append-only/low-memory streaming and SETD-KStore is the compact loadable edge package. The article does not define physical filenames or chunk sizes; those are bounded realization parameters in this package.
