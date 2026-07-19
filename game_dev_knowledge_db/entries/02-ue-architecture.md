---
title: 02 — UE5.8 architecture for our kernel+component approach (verified 2026-07-08)
project: rem
kb: game_dev
---

# 02 — UE5.8 architecture for our kernel+component approach (verified 2026-07-08)
Verdict: kernel+component is CORRECT; engine frameworks = transport/schedule/relevancy only.
- GAS: DO NOT adopt full ASC (untestable headless, fights custom movement per Reznok GAS+GMC, periodic effects unpredictable, no persistence story). BUILD GAS-lite effects component (attribute struct + tags + stacking scheduler) calling our kernels. Lyra pattern: attribute container separate from reactive component.
- Data-driven: UPrimaryDataAsset+AssetManager (items/weapons, Lyra fragment composition) / UDeveloperSettings ini (globals) / CurveTable+FScalableFloat (depth scaling). Parameter-Object pattern: POD USTRUCT into kernels; defaults == golden constants + one round-trip test. DataRegistry NOT needed. Binary uassets = lock/merge pain (Perforce later).
- Mass Entity: sim/LOD production-proven (CitySample), Mass REPLICATION NOT (Epic staff: unlikely production-ready; 30-40% desync at 5k entities). Defer past first-playable; pooled actors first; hydrate-to-actor near players; VAT crowds far. 5.8 landmine: mass.UseProcessingQueue crash.
- Networking (DO FIRST): server-authoritative; CMC prediction (NOT Mover/NetPrediction, experimental); Replication Graph grid (NOT Iris yet, still Experimental-labeled); server-side REWIND hit-reg (Lyra ships client-trusted hits = exploit); Push Model everywhere (4x on hot components); FFastArraySerializer inventory (RemoveAtSwap if Iris later); NetCullDistance + dormancy; network-manager consolidation for low-freq actors (CPU>bandwidth trade).
- Persistence: SaveGame = prototype only (client-disk, blob, hitchy). Player/economy => external DB via backend service (never client creds); economy ledger MUST be relational ACID (dupe-kill = atomic transfer + GUID-keyed items); world = chunked dirty-flag write-behind (Rust 600s); FObjectAndNameAsStringProxyArchive bytes as DB BLOB; FCustomVersion from day one.
Order: networking -> data-driven -> persistence seam -> GAS-lite -> Mass.

## Related
[[05-pipeline-optimization]] [[CHUNK_ASSEMBLY_DOCTRINE]] [[IMPROVEMENT_ROADMAP]] [[emergence-ue5-integration]] [[HOW_TO_PROCEED]] [[DEV_FLEET]] [[FEATURE_STATUS]] [[06-godot-proto-loop]]
