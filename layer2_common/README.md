# Shared Layer-2 infrastructure

This directory is not a digital-twin owner. The former `twins_layer2_v20260820_1233` name and its domain-source/FMU aliases have been removed.

- [DT1 MESA-NAV](../DT1_MESA_NAV/) owns its C++ domain source, resources, native build and versioned profile FMUs.
- [DT2 WingMPET](../DT2_WingMPET/) owns the equivalent WingMPET products.
- All other twins retain their canonical DT3–DT10 directories and now own their profile build and FMU products as well.

`src/common` contains the shared FMI implementation and headers. `python/twins_fmi` retains the stable host/adapter API. Shared vehicle configuration and signal metadata remain available through the existing `TDDT_TWINS_ROOT` environment key, now pointing here. `resources/tddt_layer2` exposes domain-owned TEP resources through declared directory references, not duplicate domain code. `build/dec_profiles` contains qualification metadata; FMU paths in those reports point to the owning twin. There is no shared `fmus` directory, `src/mesa` or `src/wingmpet`.

The established `scripts/build_all.sh` entry point builds DT1 and DT2 from their canonical source directories and packages their FMUs within those directories. TDOC `dec-build` builds the selected profile with immutable per-owner versioned FMUs. Historical API handbooks are retained as reference; this README is the current ownership description.
