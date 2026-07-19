---
title: Game Dev (Project Emergence) Knowledge DB — INDEX
project: rem
kb: game_dev
---

# Game Dev (Project Emergence) Knowledge DB — INDEX

Persistent knowledge base for the UE5.8 survival-extraction game: verified research on genre systems,
engine architecture, reusable content, and the build pipeline. Sibling of the Rem per-component DBs.

- **Host of record:** `ricksanchez`. DB lives at `~/work/game_dev_knowledge_db/`.
- **Browse copy (OneDrive):** `C:\Users\m808b\OneDrive\Desktop\Rem_Review\docs\game_dev_knowledge_db\`
- **Queryable:** Qdrant collection `game_dev_kb` on rick (:6333) (ingest.py to refresh).
- **Norm:** research lands HERE the day it happens (query-records-first applies to game work too).
- **Last updated:** 2026-07-17 (8 entries).

## Entries

01 [design/verified] Survival-extraction genre systems — 15 ranked missing systems vs Tarkov/DayZ/Hunt/PZ w/ deterministic kernel sketches; noise-propagation = #1; per-limb HP #2; build order.
02 [architecture/verified] UE5.8 architecture for kernel+component — DON'T adopt GAS/Mass-replication/Mover; POD tuning structs; RepGraph+PushModel+FastArray+server-rewind; persistence tiering; kernels compute, engine transports.
03 [content/verified] Templates & samples reuse — GASP motion matching (reparent CBP to our C++), 5.8 mannequin ships rifle/pistol/hit-react/death anims; Lyra weapons; migration mechanics; UE-only licenses.
04 [content/verified] Free assets + community tools + test level — claim-forever pack list (Downtown West=test level, Factory, City Sample x3, Project Nature); ALS-Refactored ADOPTED (4.18=5.8); Cog debug; Mixamo zombie pipeline; no headless Fab path.
05 [pipeline/verified] Build/test pipeline optimization — LLT/Catch2 = structural win (needs source engine); parallel worktree lanes 2-3x; adaptive-unity already optimal; RAD linker TESTED-FAILED on ALS DLLs (9006) + kills Live Coding; boot-flag bundle TESTED-FAILED (0/0 discovery); Zen DDC when content lands.

06 [prototype/verified] Godot-C# prototype track + autonomous loop — build mechanics in Godot 4.7-mono/C# first (10x10km world = the bottleneck), migrate proven /core logic to UE; the emerge-proto-builder loop (golden xUnit spec->Opus->dotnet-test gate->push, $10/day) built #3 damage/#5 weapon/#7 raid autonomously; systems mirror entry-01 fidelity; query-records-first (entry 01 already had the numbers).

07 [fidelity/verified] Fidelity reviews vs Tarkov/PZ/DayZ — all 3 built systems rated 2/5 w/ the real numbers to close the gap: damage OVERFLOW-to-thorax (arm.49/leg.70/stomach1.05)+bleeds+destructibility table+blunt.14-.40; survival moodle-EFFECTS+two-infection-tracks(bite100/lac25/scratch7)+temp-7-tiers+endurance; weapon PIVOT off heat-spread to recoil/MOA/malfunction/ergo.

08 [fidelity/verified] Fidelity reviews round 2 (raid/ammo/director) — extract types+run-through+FiR+Hunt-contested-pause; ammo FIFO round-stack+reload-kinds+check-mag-uncertainty+MagDrills; Booth director intensity-inputs+phase-timings(Sustain3-5s/Relax30-45s)+mob90-180s/size20-30+PZ-meta-pop(respawn72/redistribute12/peakday28).

## Related
[[rem/methodology_knowledge_db/INDEX]] [[rem/memory_architecture_knowledge_db/INDEX]] [[_index]] [[rem/vision_knowledge_db/INDEX]] [[rem/home_ai_knowledge_db/INDEX]] [[rem/conversation_knowledge_db/INDEX]] [[rem/persona_knowledge_db/INDEX]] [[rem/proactivity_knowledge_db/INDEX]]
