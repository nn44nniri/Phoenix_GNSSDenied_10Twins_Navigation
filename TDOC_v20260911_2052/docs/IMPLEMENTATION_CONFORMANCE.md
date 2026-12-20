# TDOC implementation conformance

This release maps `TDDT_Dynamic_NTwin_TDOC_details_FA_v4.md` and the external `layer7_v20260901_0921` contract to the runtime implementation.

| Formal/runtime element | Implementation |
|---|---|
| Invocation ownership | `TDOCOrchestrator.OWNER = TDOC/RuntimeScheduler` |
| Layer 2 | external `Layer2Adapter` |
| Layer 3 | external `Layer3Engine.step`; Layer3FMURuntime is not an owner |
| Layer 4 | external `Layer4Engine.run` on one atomic snapshot |
| Layer 5 | external `layer5_v20260911_1510` |
| Offline return | `Layer5 -> TDOC -> Layer2`; Layers 6/7 absent |
| Layer 6 | online-only PT_LIB/ArduPilot/JSBSim execution boundary |
| Layer 7 | external `Layer7SideModule` 0.3.0 / `tdoc-layer7-v2` |
| Online feedback | `L6 -> TDOC -> L7 -> TDOC VersionedRoute -> {L2,L3.1,L3.2,L3.3}` |
| Structural validation | candidate hash + base version, external shadow/stability evidence, fail-closed |
| Safe Commit | TDOC callback -> `Layer3Engine.commit_layer7` at synchronization barrier |
| Rollback | TDOC callback -> `Layer3Engine.rollback`, target-version acknowledgement |
| Direct actuation | prohibited for TDOC and Layer 7 |
| Non-vendoring | Layer 7/PT_LIB/all external Layers remain outside TDOC |

## Evidence classification

The current Layer-6 backend is JSBSim through PT_LIB/ArduPilot, therefore TDOC labels Layer-7 execution evidence as `simulation`. Persistent Layer-7 operational updates require FIELD evidence and cannot be enabled by relabeling simulator data.

## Feedback routing

Layer 7 publishes typed corrections but never calls recipient layers. TDOC persists versioned route records, injects them in the next cycle, and applies only recipient-supported transient corrections directly. Persistent network changes must pass Safe Commit.

## MPC participation / Offline→Online SETD conformance extension

- Layer-4 optimizer/tube-MPC participation is measured from external Layer-4 conformance evidence, not inferred from candidate existence.
- Layer-5 MPC participation is measured from `only_first_mpc_move`; FINAL and actuation are independent evidence.
- Explicit online training requires a verified SETD package finalized through the external Layer-5 API.
- TDOC stores only a package/hash/version handoff descriptor and never substitutes for SS/SETD KStore.
- The SETD package ID loaded at online entry must match the offline handoff package ID.
- PT_LIB remains external and Layer 6 remains online-only.
- Layer 7 receives execution/observation evidence and remains the persistent online learning authority; direct actuation by Layer 7 is prohibited.

## Online episode/session conformance extension — v20260904_1216

- `--online-cycles` is defined as a consecutive iteration safety limit, while `--online-episodes` / `--online-missions` is the complete mission repetition count.
- Each online episode resets only the TDOC Layer6/PT_LIB session boundary; PT_LIB retains ownership of ArduPilot/JSBSim lifecycle commands.
- Episode admission verifies the authoritative origin from live runtime position evidence; episode completion requires destination/touchdown evidence.
- Explicit negative PT_LIB readiness may trigger one bounded adapter/session recovery; metadata-only readiness is never treated as execution evidence.
- Online success is coverage-based across every requested cycle and every requested episode. The former `any Layer6 + any Layer7` criterion is prohibited.
- Online route reports use all online transactions and distinguish live Layer6/PT_LIB trajectory, Layer2/MESA fallback state, offline reference route and line-of-sight reference.
