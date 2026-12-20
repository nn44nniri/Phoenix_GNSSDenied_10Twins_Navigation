# Diagnostics Contract of Layer 6 — R1.04

Schema version Preflight details: `TDOC-Layer6-preflight-diagnostics-v1`; summary version of workflow: `TDOC-online-preflight-diagnostics-v1`.

This review evaluates package/API readiness. `READY` is not ARM license, fresh telemetry guarantee or flight verification; `flight_ready=false` and `actuation_executed=false` are explicit. `cancel` and actual history/status are implemented in stages R6 and R5.

In the `Layer6OnlineAdapter.preflight().layer6_client`:

| Field | Meaning |
|---|---|
| `expected_package`, `actual_package`, `root` | Expected package name, real name of root and path |
| `expected_version`, `actual_version`, `version_match` | config version, metadata version and comparison result; unknown actual is null |
| `version` | The old alias is the real version for the compatibility of existing readers. |
| `missing` | package paths absent; separated from the absent API |
| `required_api`, `checked_api` | Previous preflight and level-checked list of R1.03 matrix |
| `api_inspected` | Was the class checkable? false means API not checked; no API error in this case is not proof of compatibility |
| `missing_api` | Names of all absent/uncallable methods; absence of class itself is reported with `Layer6Client` |
| `actual_signatures` | Real signatures extracted; no client build or method call |
| `signature_mismatches` | method, expected_call, required arguments, actual_signature and bind error text |
| `api_inspection_errors` | Unchecked signature or reflection error; undisclosed review is not deemed successful |
| `failures`, `failure_reasons` | All independent causes of failure, with code and details; check with first absent API is not interrupted |
| `error`, `error_stage` | import/root error and stage of occurrence, if any |

Main failure codes: `missing_api`, `signature_mismatch`, `api_inspection_error`, `version_mismatch`, `version_metadata_error`, `package_root_unavailable`, `package_root_mismatch`, `layer6_must_be_external`, `missing_package_paths`, `api_import_error` and `module_origin_mismatch`. Origin error also has the module name, expected path and actual path.

`inspect_client_api` checks all distinct forms of TDOC calls in adapter and bridge with `inspect.Signature.bind`; the annotation and return value are not executed at this validation stage. The coverage test matches these forms to the actual R1.03 calls. A new signature that adds incompatible forced arguments is also rejected.

The workflow summary uses the common `online_preflight_diagnostics` function. `layer6_missing_api`, `layer6_signature_mismatches`, `layer6_expected_version`, `layer6_actual_version`, errors and full probe remain in the console output and summary files. In `--debug-log` mode, the `layer6.preflight` and `online.preflight.failed` events also carry the same details. Without debug enabling, the preflight does not create a new file for log log log.

In the bundle basis of this modification, versions are both `2026.10.7.0937`; `cancel` is absent and `gui_status(timeout=..., include_imu_samples=...)` is incompatible with the current signature. The correct output is `ONLINE_NOT_READY`. Replacing this result with READY or removing the method from the gate is not considered a diagnostic fix.

To reproduce the limited and unbuild orchestrator check, after source environment and from TDOC folder:

```bash
PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -B \
  reports/online/R1_04_20261029_diagnostics_v1/REPRODUCE_PREFLIGHT.py
```

exit code This check is in the current state of 2; the causes are printed in JSON. For future execution of the canonical path, `--debug-log PATH` option on `nav-online` activates the log; the mission itself has not been executed in R1.04 reception.

Offline prior is still the guide. None of these diagnostics replaces the 2 to 7 loop decision or the integrity, version, hash, forcing, and freshness check.
