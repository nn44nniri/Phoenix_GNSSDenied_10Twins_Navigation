# TDOC integration contract for Layer 7

## Ownership

Layer 7 is a TDOC-managed side module:

`TDOC -> Invoke(Layer7) -> candidate/diagnostics -> TDOC -> VersionedRoute(L2/L3.1/L3.2/L3.3)`.

Layer 7 never invokes Layers 2–6 and never actuates. TDOC owns the synchronization boundary, external shadow/stability execution, final network commit and final rollback application.

## Strict input transaction

All execution, prediction, decision (when versioned) and network versions must match. FIELD/HIL execution must carry a valid PT_LIB correlation chain:

- `observation_id == input_observation_id`
- `decision_id == correlates_to_decision_id`
- `command_id == correlates_to_actuator_command_id`

Comparable real/predicted outputs must carry matching TDOC `quantity`, `unit` and `frame` metadata. Unknown evidence types are rejected.

The network packet additionally carries per-Twin `twin_validity`, `twin_quality`, `twin_freshness` and optionally `twin_reliability`. `V_i=0` hard-gates the Twin weight to zero.

## Candidate-specific validation handshake

Structural candidates are fail-closed. After Layer 7 builds a candidate, it computes a stable candidate hash and calls the optional TDOC validation callback with:

```python
{
  "operation": "validate_candidate",
  "transaction_id": "...",
  "base_version": "7",
  "candidate_hash": "sha256...",
  "candidate": {...},
  "shadow_window": 24
}
```

TDOC (or its Layer-4 validation service) returns candidate-bound evidence:

```python
{
  "base_version": "7",
  "candidate_hash": "sha256...",
  "stability_ok": True,
  "active_metrics": {"error": 2.0, "coc": 0.2, "risk": 0.1},
  "candidate_metrics": {"error": 1.0, "coc": 0.1, "risk": 0.1},
  "violation_count": 0,
  "coverage_ok": True,
  "margin": 0.5,
  "sample_count": 6
}
```

Mismatched base version/candidate hash, missing metrics, an unbounded/empty window, insufficient margin, violations, or failed stability all reject persistent commit.

## Two-phase safe commit

1. Layer 7 builds a FIELD/context/TEP-gated candidate.
2. Candidate-specific shadow/stability evidence is checked.
3. Layer 7 atomically stages the candidate and validation record.
4. TDOC commit callback applies it at an allowed synchronization boundary and acknowledges the committed version.
5. Layer 7 writes an active snapshot, stores the last-safe version and begins bounded post-commit monitoring.
6. The next TDOC snapshot uses the committed version.

Without a commit callback, a valid persistent candidate is staged as `STAGED_NOT_COMMITTED` and is not treated as operationally applied.

## Rollback handshake

On post-commit degradation, constraint violation, uncertainty breach, margin failure, stability failure or catastrophic score, Layer 7 locks adaptation and requests restoration of the persisted `last_safe_version`:

```python
{
  "operation": "rollback",
  "current_version": "8",
  "target_version": "7",
  "reason": "post_commit_degradation:..."
}
```

TDOC acknowledges the restored version. Layer 7 atomically updates its active pointer and restores the versioned TEP reliability state. If no rollback callback exists, the request is staged but not falsely reported as applied.

## Python registration

```python
from tddt_layer7 import Layer7SideModule
print(Layer7SideModule.registration_descriptor())
```

The descriptor reports `trigger_owner="TDOC"`, `side_module=true`, `direct_actuation=false`, validation handshake and rollback handshake.
