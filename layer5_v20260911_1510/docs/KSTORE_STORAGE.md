# Layer 5 KStore Storage Realization

## Scope

This document specifies the physical persistence realization used by `layer5_v20260907_0608`. It does not change the logical Layer-5 decision architecture, Layer-7 ownership of persistent online adaptation, or the single-offline-episode invariant.

## Root selection

`TDDT_KSTORE_ROOT` is authoritative when set. Otherwise `paths.TDDT_KSTORE_ROOT` and finally `knowledge.directory` are used through `Layer5Config` resolution. The root is reported by `KStore.status()` together with `root_source`.

## FILE layout

```text
$TDDT_KSTORE_ROOT/
  ACTIVE_EPISODE.json                 # only while OFFLINE_SE is active
  OFFLINE_EPISODE_COMPLETED.json      # one-episode completion marker
  MANIFEST.json                       # small current committed root manifest
  SETD_KSTORE.json                    # small pointer only; never full knowledge
  ss/
    SS_MANIFEST.json                  # segment hashes/order/checkpoint
    segments/
      segment_000000.jsonl
      segment_000001.jsonl
      ...
    checkpoints/
      checkpoint_00000128.json
      ...
  setd/
    staging/                           # NOT_VISIBLE; quarantined after crash
    packages/
      SETD_<episode>_<timestamp>/
        header.json
        manifest.json
        components/
          decision_weights.json
          Theta5.json
          MRG_history/
            part_000000.json
            part_000001.json
          ...
  quarantine/
```

## SS-KStore

Each persistent record contains monotonic sequence, episode/cycle identity, kind, payload, schema/model/data versions, payload hash, previous-record hash, provenance and committed state. The FILE backend appends each record to exactly one bounded segment. It never rewrites the entire history and never mirrors the history into a monolithic JSONL file.

Segment rotation is controlled independently by record count and byte budget. A separate per-record byte ceiling prevents a single oversized record from defeating the segment budget; such a critical persistence failure is fail-closed and prevents successful completion of the offline episode. `SS_MANIFEST.json` stores first/last sequence, record count, bytes, SHA-256 and previous-segment SHA-256 for every segment. Verification reconstructs the record hash chain across segment boundaries.

## SETD-KStore

The terminal episode is reduced to Layer-5 knowledge (policy, decision weights, CRP/SARG/TEP references, MRG history/episode summary, provenance and supplied domain knowledge); raw SS trajectory records are not embedded in SETD.

The package is built in a staging directory, all component hashes and the logical content hash are verified, files/directories are durably synchronized, and the staging directory is atomically renamed into `setd/packages`. Only then are the small current pointer and root manifest committed.

Large list/dictionary components are sharded by both item-count and byte budget. If one logical value cannot be safely divided at list/dictionary boundaries, its canonical UTF-8 JSON representation is divided into bounded binary shards. `load_setd()` verifies every shard and logical object hash before reconstructing the same logical object expected by `PolicyAdapter`, so the physical layout is transparent to the decision pipeline.

## Shard limits

The shipped defaults are `256` SS records per segment, `1 MiB` maximum SS segment size, `256 KiB` maximum single SS record, `128` SETD items per semantic shard, and `1 MiB` maximum SETD data-part size. These are deployment defaults, not theoretical constants; they can be reduced on a smaller edge target without changing the logical KStore contract. Safety, record hash-chain verification, and Layer-7 ownership are not relaxed when the storage budget is reduced.

## Crash recovery and fail-closed behavior

Incomplete staging directories are quarantined and are never visible to the online loader. A damaged SS tail is quarantined at the segment boundary and the manifest is rebuilt from the last valid record chain. A damaged current SETD pointer/manifest triggers search for the latest verified committed package. If no valid committed package exists, online execution that requires SETD fails closed.

Persistence failure never relaxes PSF/RTA/safety bounds. Critical offline experience loss prevents successful episode finalization.

## Relation to the sources

`Formalism_layer5_v4.md` §24A.3 explicitly requires SS-KStore to be append-only, chunked and bounded-RAM. §24B.8 defines a FILE backend as bounded append-only `Segment_m` files plus `Manifest_SS`, and requires SETD staging -> durable sync -> hash verification -> atomic publish -> manifest commit. §24B.10-12 require recovery, quarantine of incomplete tails and fail-closed persistence.

The attached article `2608.27185v1.pdf` describes SS-KStore as append-only and low-memory streaming memory and SETD-KStore as the compressed/loadable knowledge package used by the edge controller. It does not prescribe a filesystem naming or shard-size standard. The segmented/sharded layout here is therefore the bounded FILE realization of that memory pattern, not a claim that the article mandates these exact filenames.
