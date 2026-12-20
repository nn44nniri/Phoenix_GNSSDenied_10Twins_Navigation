# PT_LIB Externalization Contract — Layer 5 v20260831_0852

`pt_lib_v20260907_0608` is an external dependency and is never embedded in the Layer-5 package.

## Required contract

- Runtime root: `TDDT_PTLIB_ROOT`.
- Default: unset.
- Required only for explicit `ONLINE_JSBSIM` dispatch.
- Expected under the root: `pt_lib/__init__.py`, `pt_lib/config.py`, `pt_lib/controller.py`, `pt_lib/lifecycle.py`, and `config/pt_lib_sitl.yaml`.
- The adapter prepends only the configured root for PT_LIB resolution and verifies every imported `pt_lib` module origin is inside that root.
- A missing or incomplete root fails closed.
- A preloaded/global `pt_lib` whose origin is outside the configured root fails closed.
- No `pt_lib/`, `vendor/pt_lib`, PT_LIB tarball, wheel, zip, or source copy is shipped in this Layer-5 archive.

## Architectural boundary

This externalization preserves the v4 `u* -> PT_LIB -> ArduPlane -> PWM/servo/ESC` integration boundary without allowing Layer 5 to bypass the pilot-domain interface or write PWM directly. PT_LIB remains a separate package managed by deployment configuration.
