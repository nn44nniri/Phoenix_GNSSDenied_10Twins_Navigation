# WingMPET

Canonical domain source, resources and FMU. The existing `layer2_common` package retains shared FMI runtime, Python interfaces, vehicle configuration ; domain-source and FMU links in the common package have been removed. No domain physics was rewritten.

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j2
```
Use TDOC `dec-build` for qualified packaging of all ten twins.

Profile CMake builds are under `build/profiles/<profile>`. Qualified versioned FMUs are under `fmus/profiles/<profile>/<build-id>`. Shared FMI/Python infrastructure is in `../layer2_common`; no duplicate domain source or FMU alias is published there.
