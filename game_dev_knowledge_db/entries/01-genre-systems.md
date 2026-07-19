---
title: 01 — Survival-extraction genre systems (verified 2026-07-08)
project: rem
kb: game_dev
---

# 01 — Survival-extraction genre systems (verified 2026-07-08)
15 ranked missing systems from Tarkov/DayZ/Hunt/STALKER/Zero Sievert/PZ research (impact-vs-effort, all deterministic-kernel-able):
1. NOISE emission->propagation->AI detection (THE gap: eff_radius = base x env x depth - occlusion; unsuppressed = exact localization by ALL in radius; suppressed = LOS-gated investigate; horde attraction ∝ volume/dist). BUILT.
2. Per-limb HP + blackout + overflow (Tarkov: head35/thorax85/stomach70/arms60/legs65=440; overflow arm .49/leg .7/stomach 1.05; blacked leg = stagger floor). BUILT.
3. Armor durability degrades protection (EffDur = Dur/MaterialDestructibility; pen does 15% LESS dur damage; repair lowers max; blunt-through feeds stagger). BUILT (v1).
4. Dual-pool stamina (arm/leg) x encumbrance; PZ: zero endurance = fatigue 3x. Single-pool BUILT.
5. Weapon heat + malfunction (0% above 93% durability; mags dominate FTF; jam mid-horde = terror). BUILT (v1).
6. DayZ Central Economy loot respawn {nominal,min,lifetime,restock} batched cycles; player-proximity pause (1km heli rule). Kernel BUILT.
7. Tiered status-effect framework (stat->band->tier->multiplier table; PZ moodle bands; painkiller-with-tradeoff FSM).
8. Temperature/wetness/insulation (wet clothing loses insulation; hypo = dual drain; rain masks noise - Hunt Thundershower). Kernel BUILT.
9. Wound-state + staged infection FSMs (DayZ: s1 disinfectant-only ~20min -> s2 antibiotics -> fatal; PZ dual-track: mundane vs zombie-bite roll bite100%/lac25%/scratch7%). Kernel BUILT.
10. World events on one scheduler: heli-crash loot (<=N, lifetime 2100s, 1km pause), STALKER emission => HORDE SURGE reskin (depth+2), Hunt carrier broadcast (value-at-risk => map visibility). Kernels BUILT.
11. A-Life offline sim (SquadPower=Σrank; power-weighted seeded roll; 2-plane 150m switch; emergent frontlines). Endgame differentiator.
12. Trader loyalty AND-gate (level ∧ rep ∧ lifetime-commerce) + task DAG w/ rival-rep tradeoffs. Kernel BUILT.
13. Tarkov flea fee = superlinear in ask/value ratio (anti-manipulation, take for free). Kernel BUILT (simplified).
14. Use-based skill XP + fatigue caps (PZ banks 75..9000; Tarkov elite@51; zeroed on death).
15. Hideout production-over-time (fuel-gated, storage caps halt production; standing barter demand).
Vitals upgrade path: DayZ gating chain — energy+hydration gate blood regen (0.9/s), blood gates health regen, blood<60% = shock. Fresh-wound state: 240s post-bandage sprint reopens bleed.
Key epistemics: most numbers are community-reverse-engineered; encode THRESHOLDS+MONOTONICITY as test invariants, coefficients as tunables.

## Related
[[FEATURE_STATUS]] [[emergence-product-vision]] [[07-fidelity-reviews]] [[PROJECT_EMERGENCE_SPEC]] [[OVERVIEW]] [[rem/game_dev_knowledge_db/INDEX]] [[REFERENCE_ANALYSIS_stealth-devlog]] [[UI_DOCTRINE]]
