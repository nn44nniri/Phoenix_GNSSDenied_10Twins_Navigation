# Stage-3 changes, scope and explicit blockers

See `README_STAGE3_REPAIR_AND_SITE_VALIDATION_FA.md`.

Modified: `src/layer3/alignment.py`, `src/layer3/engine.py`, `src/layer3/stores.py`.
Added: `src/layer3/state_authority.py`, `tests/test_stage3_authority_and_atomicity.py`, `scripts/validate_stage3_state_authority.py`, example JSON, testing instructions.

No changes to Layer-2/Layer-6 or stored runtime data. The contract requires attached evidence but does not by itself cryptographically authenticate the live producer. Missing FCU controller and spool observations remain unobserved; native model and true-RPM certification deferred.
