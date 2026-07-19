---
title: 09 — Fidelity reviews round 3 (2026-07-17)
project: rem
kb: game_dev
---

# 09 — Fidelity reviews round 3 (2026-07-17)

Third batch ([[07-fidelity-reviews]], [[08-fidelity-reviews-2]]). All 3 rated **2/5**. Injury + noise enrichments HAND-LANDED same day (104/104, 115/115); inventory enrichment authored + queued (10b).

## INJURY vs Tarkov (2/5 -> pass 1 landed)
- **Penalties are STATE-based, not HP-lerps (biggest miss):** a leg at 1 HP runs at FULL speed; penalty snaps in at blacked/fractured. One blacked leg ~**x0.5** speed; **both legs -> x0.1**; sprint impossible without painkillers; sprint/jump on blacked leg under painkillers **damages the body**.
- **Fracture = "same negative effects as destroyed limbs until healed"** (official). Causes: bullets to arms/legs, falls, blunt; chance NOT publicly documented (tunable). Splint treats; painkiller MASKS (sprint on broken legs).
- **Pain -> tremor pipeline:** untreated pain = screen blur + hand shake; painkiller tiers: Analgin 4x/1:20, Ibuprofen 15x/4:20, Vaseline 6x/5:00, Golden Star 6x/5:50, Morphine 1x/5:00.
- **Bleeds:** light −0.8HP/6s + 5 energy/min; heavy −0.9HP/4s + 6 energy/min. Fresh-wound state after tourniquet: 240s, reverts to heavy bleed on re-hit. (For damage-system pass 2, not injury.)
- **Surgery caps max HP:** CMS restores to 25–45% of max; Surv12 60–72%; elite Surgery = 100%; head/thorax not surgery-eligible; repeat surgery lowers cap further.
- Blacked arms: more sway, faster stamina drain, slower handling. Concussion 30–60s muffle. Blacked stomach: drastic energy/water drain.
- **LANDED (04b, hand):** InjuryStatus — state steps 1.0/0.5/0.1, sprint gate, fracture equivalence + splint, painkiller masking + 1.0 HP/s masked-sprint-on-blacked cost, structural arm sway 2.0 + handling 1.25, InPain->Tremor. Old lerp spec amended (InjuryTests). TODO pass 2: surgery caps, painkiller item tiers, concussion.

## NOISE vs PZ (decompiled WorldSoundManager B41) + Tarkov/SAIN (2/5 -> pass 1 landed)
- **WorldSound = {radius, volume} SPLIT:** radius = reach, volume = attractiveness (siren 100/60). Falloff: `attract = volume x (1 − occl x d²/effR²)` clamp [0,volume]; zombies chase HIGHEST attract (argmax, not nearest).
- **Hearing traits scale effR: Poor 0.45 / Normal 1.0 / Pinpoint 3.0.**
- **Occlusion is room-based:** different rooms x1.2 on the distance term; indoor<->outdoor x1.68. No per-wall raycast.
- **Base radii (B42.13, tiles):** sneak 3.5 / walk 7 / sprint 14 (0.5x/2x walk invariants), construction 15, shout 30, pistol 100/V30, magnum 120/V75, rifle 150/V200, shotgun 200/V200, carhorn 150, alarm 600, helicopter 500 (meta).
- Zombie-made sounds NEVER attract zombies (feedback-loop guard). `zombieIgnoreDist` inner deadzone (same floor only). Sounds have life/decay; repeating sounds (alarms) re-stamp every tick — why alarms empty districts. Meta: FollowSoundDistance default 100 [10–1000].
- **Tarkov/SAIN suppression classes: suppressed x0.6, +subsonic x0.33** (vanilla suppressed shot audible ~100m); caliber audible table 9x19 110m … 7.62x54R 225m; occlusion ray x0.65–0.8; rain x0.5.
- **LANDED (08b, hand):** full model above in NoiseSystem (115/115). TODO pass 2: sound lifetime/decay events, caliber-specific radii, rain modifier.

## INVENTORY vs Tarkov (2/5 -> 10b authored+queued)
- **Tree of filtered grids, not one grid:** pockets(4x 1x1 + 3 special + armband) / rig / backpack / secure / stash (10x30..10x72). Nesting legal; **cases have inner grids LARGER than outer footprint** (ammo case 2x2->7x7; THICC 5x3->14x14).
- **Per-grid filters:** backpacks deny Port.-container cases; secure containers deny Armor/Ammo/AmmoContainer/Magazine/Throwable/PortableContainer (0.16.8) with small-container id whitelist (docs case, wallets, keytool...).
- **Stacks:** 9x19=100, 5.45/5.56=80, 7.62x39/9x39=70, .338=30, 12/70=25; roubles 1,000,000 (in-raid cap 1.5M), USD/EUR 50k. Merge-to-cap + split; 1x1 regardless of count.
- **Weight recursive** (contents count): thresholds **26 kg overweight / 63 sprint-blocked / 67 critical**; Strength +0.6%/level (+30% elite, ~100 kg); elite = slung weapons weigh 0.
- **Search-to-reveal:** Attention +2%/level looting speed, elite +100% + 50% instant-reveal. **Footprints are state-dependent:** attachments extend, folded stock shrinks (AKS-74U 4x2->3x2).
- **QUEUED (10b):** ContainerItem inner-grids + filters + StackOps merge/split + CarryWeight recursive/tiered + fold revalidation. TODO pass 2: search-reveal, auto-sort, pockets/special slots, secure-on-death.

## Loop-process lessons (this round)
- **Golden-spec self-contradiction is the #1 blocked-cause** (06b ctor empty-vs-full; UE-side 21/23 blocked = bogus test_filter making WIN unreachable). Author checklist: every constructor/API used in >=2 tests must have ONE consistent semantic; new specs must run inside the oracle's filter.
- Model-superseding passes (lerp->state, binary->falloff) can't go through the loop (it can't edit landed tests) — spec author amends + hands-implements, loop keeps additive passes.

## Related
[[10-fidelity-reviews-4]] [[07-fidelity-reviews]] [[08-fidelity-reviews-2]] [[09_model_ingestion_20260626]] [[10_physics_bounce_numeric_envelope_20260626]] [[01-genre-systems]] [[SUMMARY_FOR_RouterAgent]] [[14-nightly-loop-v2-honest-rebuild-2026-07-07]]
