# R4.05 — current binding acceptance and rejection

Readiness requires a present, structurally valid and semantically approved TDOC
publication, exact current model and input hashes, matching live identity, and
fresh R4.03/R4.04 evidence. A valid hash on a record is insufficient to establish
that its origin, epoch or timezone agrees with the accepted handoff/dataset.

`layer6.binding.BindingGuard` first calls the full `load_context` gate. It keeps
an immutable serialized copy of that approval. Every complete check rereads the
publication, rehashes every accepted input and captures all current model
dependencies, including newly discovered source files. File-version checks span
the model verification. Model hashes, input hashes, readback, freshness and
readiness are never obtained from a cache.

A bounded cache holds approved semantics only, keyed by authoritative TDOC root
and publication path. Changed content under the same binding ID rejects. A new
publication ID requires full semantic validation; a running provider's retained
guard rejects any replacement. Missing or retargeted publication links reject.
Returned binding dictionaries are copies, and in-memory provider mutation is
also rejected. This cache is unrelated to learned control or Offline coverage.
The approved configuration and resolved data addresses are sealed as well:
changing an in-memory config or KStore/map/SARG/CRP/forcing address cannot reuse
the approval for a different context.

The Environment Adapter checks publication/input bytes before the isolated FMU
query and performs complete model/input validation immediately after the query,
before PARAM_SET, and again after readback. The query-only guard cannot grant
readiness. This avoids a duplicate model scan before the query while retaining
complete checks at execution/publication boundaries. Freshness limits remain
one second; an expensive check never extends a deadline or rewrites source time.

GUI `environment_status`, TDOC's native environment gate and Layer3's native time
projection all consume current guarded context. TDOC also requires the actual
publication to equal its own prepared binding, even when a cached GUI payload
is still within its timestamp budget. Explicit producer `ok=false` cannot be
promoted by the GUI. The actual MicroMet query timestamp must equal the declared
clock projection; a `Z` relabel in a different field cannot hide behind a correct
top-level timestamp. An unsupported absolute synchronization claim rejects.

`timezone_status=unspecified` is valid when kept in its accepted dataset domain.
Implicit UTC conversion, unsupported rebase, contradictory offset labels and
inconsistent source/query times reject. The accepted forcing epoch is not the
host wall clock. Staleness means changed current dependencies/inputs or expired
live evidence, not merely an older simulation-calendar date.

Acceptance tests exercise missing/malformed records, legacy versions, bad policy
or content hashes, different forcing/prior/origin, structurally rehashed UTC and
epoch changes, stale actual model identity, missing/stale/future state, foreign
host boot, publication changes during query/readback and cached-context faults.
Protected files are never mutated: unit fault injection uses private publication
copies or scoped read/model doubles. Real native evidence is recorded separately.

`scripts/audit_r4_05_binding_acceptance.py` runs the existing disarmed native clock
and wind audit on the current code, then ages the real receipt timestamp without
editing it. It checks rejection of that stale state and deletion of a private
publication, plus an invalid-binding matrix at context, guard, projection,
launcher-plan, GUI and actual CLI boundaries. No ARM/DISARM or pilot command is
sent. Unknown atmospheric fields retain explicit unavailable/unverified status.

The hash-pinned canonical Environment Adapter overlay remains installed by
`install_flightstack_rev1.sh`. Rebuilt TDOC, Layer3, Layer6 and Environment wheels,
bytecode loading and a private reset must retain these checks. No accepted-data
refresh, active reset, FMU/native rebuild, KStore cleanup or training is needed.

R4 acceptance covers the documented environment/forcing scope. Offline remains a
prior; current Layer2–Layer7 state and evidence retain decision authority. This
step does not grant FINAL, ARM, controller qualification or flight readiness.
