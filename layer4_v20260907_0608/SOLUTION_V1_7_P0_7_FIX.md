# P0-7 authoritative AGL fix

Layer4 no longer uses a permissive 1e9-m AGL fallback. Operational AGL is resolved from MESA/STD + canonical DEM; missing AGL is explicit `AGL_UNAVAILABLE` and Full-Fidelity remains fail-closed.
