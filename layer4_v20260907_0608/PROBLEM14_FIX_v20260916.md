# Problem 14 Fix — Layer 4 bounded-memory accounting

The historical offline evidence charged `resource.getrusage(RUSAGE_SELF).ru_maxrss` directly to every Layer-4 invocation. `ru_maxrss` is the lifetime peak RSS of the whole TDOC Python process, so it cannot decrease after an earlier process peak and includes memory owned by other layers/reporting. This made `within_memory_budget=false` for every cycle even when the current Layer-4 invocation did not allocate 192 MiB.

The fix keeps `edge.memory_budget_mb=192.0` unchanged and changes the accounting scope to the Layer-4 per-invocation incremental peak working set. A low-overhead sampler records process RSS at Layer-4 entry and the maximum current RSS during that invocation; `invocation_peak_increment_mb = max(0, peak_process_rss_mb - baseline_process_rss_mb)` is the value charged to `M_L4`. Absolute process RSS remains in the budget record as diagnostic evidence only.

The scenario-reduction codebook cache is also an LRU cache with a fixed maximum (`scenario.reduction_cache_entries`, default 8) so repeated mission invocations cannot create an unbounded in-memory dictionary.

No CPU, energy, memory threshold, feasibility gate, full-fidelity gate, or safety condition is relaxed. If a Layer-4 invocation itself grows by more than 192 MiB, `within_memory_budget` and `C_bounded` still fail closed.
