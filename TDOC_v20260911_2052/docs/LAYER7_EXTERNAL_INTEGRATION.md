# Layer 7 external integration — TDOC_v20260909_1144

`layer7_v20260901_0921` is external and selected only by `TDDT_LAYER7_ROOT`. TDOC validates version `0.3.0`, contract `tdoc-layer7-v2`, `trigger_owner=TDOC`, `side_module=true`, and `direct_actuation=false`.

## Online closed loop

```text
L2 -> L3 -> L4 -> L5 -> L6 -> L7 -> TDOC VersionedRoute -> {L2,L3.1,L3.2,L3.3}
```

The reverse side is an independent evidence/adaptation transaction, not a reverse direct-call chain.

## Safe commit

Persistent structural adaptation requires candidate-bound validation, governance, a safe synchronization barrier, and TDOC-owned commit. Without external shadow/stability evidence the callback deliberately fails closed.

## Simulator evidence

`ONLINE_JSBSIM` is classified as simulation evidence. It may generate transient corrections and probabilistic learning evidence but cannot authorize persistent operational adaptation that Layer 7 reserves for FIELD evidence.
