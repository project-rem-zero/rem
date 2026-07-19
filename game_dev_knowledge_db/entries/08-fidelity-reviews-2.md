---
title: 08 — Fidelity reviews round 2 (2026-07-17)
project: rem
kb: game_dev
---

# 08 — Fidelity reviews round 2 (2026-07-17)

Second batch of post-build fidelity audits ([[07-fidelity-reviews]] was round 1). All 3 rated 2/5. Enrichment specs authored + queued.

## RAID vs Tarkov/Hunt (2/5)
- **Extract TYPES** (not one generic zone): Free stand-timer ~5-7s; Transit (unlocks 60s in, 20s hold, moves to another map); Vehicle (60s hold, **5000 roubles/player**); conditional (key/switch/flare/fee); guaranteed vs potential(random, green-smoke when live); PMC vs Scav have distinct extract sets.
- **Per-map raid duration** ~20-60min (Factory 25, Customs 45, Shoreline/Reserve 50, Labs 35-45).
- **Run-through**: extract with **<200 in-raid XP OR <7 min** in raid -> "Run Through" (not Survived) -> no FiR, reduced standing.
- **Found-in-Raid (FiR)** flag granted ONLY on "Survived"; secure-container items KEPT on death but LOSE FiR.
- **Secure container (Gamma 3x3)**: kept on death, cannot be insured.
- **Insurance**: returned only if body NOT looted; Prapor ~24-36h/~4%, Therapist ~12-24h/~10%; 96h collect window.
- **Hunt contested extract**: enemy in radius PAUSES (not resets) the 30s timer; bounty tokens tracked on map = combat magnet.
- Enrichment queued 07b-raid-extract (extract types + run-through + FiR + contested-pause).

## AMMO vs Tarkov (2/5)
- **Magazine = ordered ROUND STACK** (mixed ammo, last-loaded on top feeds/fires first), NOT a scalar count. Chamber = a Round (which cartridge), not a bool.
- **N+1** + UnloadChamber (R+Ctrl) feeds next, conserves total.
- **Reload kinds**: Tactical (keeps partial mag in rig) / Speed=double-tap R (DROPS partial mag on ground, faster) / Empty (bolt locked back -> slower to combat-ready). Timing scales with ergonomics.
- **Per-round mag load time**; Mag Drills skill: load/unload **+0.6%/level, +30% at Elite(51)**; drums load slower + ergo penalty + check-speed penalty.
- **Check-mag UNCERTAINTY**: skill 0 = fuzzy bands (Full/Nearly full/About half/Fewer than half/Almost empty/Empty); skill>=10 = "Approx N"; skill>=20 = exact. Band always contains truth.
- **Malfunctions**: none above 93% durability (except overheat); hard jam only <=5% dura; FTF magazine-dominated (drums worst); max overheat = forced bolt jam.
- Enrichment queued 06b-ammo-depth (FIFO stack + reload kinds + check-mag bands).

## DIRECTOR vs L4D Booth + PZ (2/5)
- **Intensity inputs (weighted)**: +damage-taken (proportional), +incap, +ledge-shove, +nearby-infected-death (INVERSE distance); **MAX over all 4 survivors** (not sum/avg); decay-to-zero BUT frozen while actively engaged. (We have the skeleton right.)
- **4-phase timings**: BuildUp -> **SustainPeak 3-5s** -> **PeakFade** (hold minimal pop UNTIL intensity decays out of peak range — a natural break, not a timer) -> **Relax 30-45s** or distance-to-safehouse.
- **Mobs**: interval **90-180s**, size **20-30 ramping** min->max; Boomer-vomit forces a mob + resets interval.
- **Active Area Set**: wanderer count N ZEROED when an area becomes visible; **no-spawn-in-view** (PVS test); **~75% of mobs from behind**.
- **Amplitude vs frequency**: difficulty scales amplitude (per-hit damage), intensity scales frequency — orthogonal. MaxAlive + per-category ticket budgets (engine convars).
- **PZ meta-population**: cells 300x300, **RespawnHours 72, RespawnUnseenHours 16, RedistributeHours 12** (migration), RallyGroupSize 20, FollowSoundDistance 100, population multiplier + **PeakDay 28** ramp.
- Booth PDF: steamcdn-a.akamaihd.net/apps/valve/2009/ai_systems_of_l4d_mike_booth.pdf (primary, text-extracted). Enrichment queued 09b-director-depth.

## Related
[[10-fidelity-reviews-4]] [[09-fidelity-reviews-3]] [[07-fidelity-reviews]] [[01-genre-systems]] [[14-nightly-loop-v2-honest-rebuild-2026-07-07]] [[09_model_ingestion_20260626]] [[REFERENCE_ANALYSIS_stealth-devlog]] [[rem/persona_knowledge_db/entries/05-character-benchmarks-and-evals]]
