# Build and verification report — v20260803_1823

## Findings from v1803

The previous package contained a native FMI-looking wrapper, but it was not fully standards-oriented:

- the Python client passed an empty GUID and skipped the formal FMI initialization sequence;
- `fmi2SetDebugLogging` was absent;
- lifecycle states were not enforced;
- reset did not restore the same defaults as instantiate;
- output variables could be written by value reference;
- terrain slope/aspect equations existed as C++ helper functions but the main FMU calculation used direct slope/aspect inputs instead;
- RH700 defaulted to local RH rather than being derived at the 700-hPa level;
- the article-described second Barnes correction pass was not implemented.

## Corrections

- FMI 2.0 Co-Simulation GUID validation and lifecycle state machine added.
- Standard initialization/termination sequence added to the Python importer.
- Missing common FMI function and status handling added.
- XML variables and ModelStructure regenerated and checked.
- Eqs. (12)–(13) moved into the main FMU path using DEM gradients.
- Two-pass Barnes successive correction added.
- RH700 internal calculation added.
- Seven FMI diagnostic outputs added.

## Tests

- Native CMake build: PASS.
- FMU ZIP structure: PASS.
- XML parse, unique value references and output indices: PASS (82 inputs, 57 outputs).
- Exported FMI symbols: PASS.
- Wrong GUID rejected: PASS.
- DoStep before initialization rejected: PASS.
- Standard lifecycle and DoStep: PASS.
- Instantaneous estimate via Python/FMI: PASS.
- 72-record grid/time smoke dataset via FMU: PASS.
