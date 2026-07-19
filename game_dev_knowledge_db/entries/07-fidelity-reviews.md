---
title: 07 — Fidelity reviews vs Tarkov/PZ/DayZ (2026-07-17)
project: rem
kb: game_dev
---

# 07 — Fidelity reviews vs Tarkov/PZ/DayZ (2026-07-17)

Post-build fidelity audits of the Godot-proto systems ([[06-godot-proto-loop]]) vs the REAL games. All 3 rated **2/5** (correct skeleton, missing the body). Drives the enrichment convergence loop (research->enrich->rebuild until matched). Encode THRESHOLDS + MONOTONICITY as invariants; coefficients as tunables (community numbers drift).

## DAMAGE vs Tarkov (2/5)
- Limb HP (datamined, ours MATCHES): Head35/Thorax85/Stomach70/Arms60/Legs65.
- **OVERFLOW-TO-THORAX (biggest miss):** hitting a BLACKED (0hp) limb spills damage×coeff to remaining parts (incl thorax->death): **Arm ×0.49, Leg ×0.70, Stomach ×1.05** (blacked stomach kills FASTER than healthy). Head/Thorax = instant death, no overflow. This is HOW limb fire kills — ours wrongly stops at "crippled".
- **Penetration = S-curve** of Pen vs effective armor (=f(class, durability%)); cap ~95%, floor 0%; damaged armor pens easier. **Post-pen damage reduction 0-40%** (barely-pen=-40%, overkill~0). Ours lacks the curve + reduction.
- **Blunt-through = per-armor BluntThroughput ~0.14-0.40** (soft aramid .30-.40, C4 plate .22-.30, C6 .14-.28) NOT our flat 0.20; higher-class hard plate = less blunt (helmet one-taps).
- **Armor durability dmg = PenPower × ArmorDamage% × Destructibility(material)**: Aramid .25/UHMWPE .45/Combined .50/Titan .55/Alu .60/Steel .70/Ceramic .80. EffDur=Dur/Destructibility. Penetrating hit does ~10-15% LESS dura dmg than a blocked hit.
- **Bleeds (missing entirely):** pen flesh hits roll bleed; Light 0.8hp/part/6s, Heavy 0.9hp/part/4s (VERIFIED official Arena docs 2026-07-17; earlier 1.36/1.53 was community drift) + energy drain; untreated blacks a limb -> overflow -> death.
- Priority: overflow -> bleeds -> material-durability -> blunt/post-pen -> fragmentation.

## SURVIVAL vs PZ/DayZ (2/5)
- **Moodle EFFECTS (biggest miss):** each tier applies stacking MODIFIERS, not just health drain. Hunger: Hungry −1 carry, VeryHungry −2, Starving health-drain, WellFed heal ×7.5. Thirst: Thirsty heat-dissipation −10%, VeryThirsty regen −35% +−1 carry, Parched regen −60% −2 carry, Dehydrated regen −100% + health −22%/game-hr. Endurance: Panting@25% block−2%, Winded@50% NO SPRINT, VeryTired@75% NO RUN.
- **TWO infection tracks (we conflate):** (1) wound-infection = treatable (antibiotics), NEVER fatal, only slows healing; (2) Knox virus = incurable, roll on wound **Bite 100% / Laceration 25% / Scratch 7%**; Queasy ~12h -> death 48-72h.
- **Bleed tiers by #wounds: 1->0.2× / 2->0.4× / 3+->0.6×**; bandage power fresh=4, dirty=0.5.
- **Temp tiers (~7 not 2):** hyper >37.5/>39/>40 (dehydration+fatigue); hypo <36.5 Chilly/<35 Cold/<34 Freezing (move −50%, awareness down)/Hypothermic (health drain). **Wetness = cooling-rate MULTIPLIER** (Damp15%/Wet40%/Soaking/Drenched), not a subtraction.
- **Endurance vital missing entirely.** Optional PZ calorie/weight layer (>1600 gain/<0 loss; obese sprint×0.85; protein surplus strXP×1.5).
- **DayZ blood-VOLUME option (richer anatomy):** 5000 units, shock@3000, death@2500; blood-regen GATED by energy+hydration (0.9-3/s); health-regen scales with blood (0.005@2500 -> 0.03@5000).
- Priority: moodle-effects -> split-infection -> bleed-tiers -> temp-tiers -> endurance.

## WEAPON vs Tarkov (2/5) — WRONG MODEL (heat-spread), pivot to:
- 2-axis recoil (vertical dominates) + dispersion + **convergence** (recovery-to-center), **ergonomics-scaled**; camera vs weapon recoil separate; full-auto blooms. Base V/H e.g. AK74 58/30.
- **Accuracy = FIXED weapon-MOA ⊕ ammo dispersion cone, range-scaled** (1 MOA≈291mm@100m as RADIUS ~2× intuition); NOT heat. Rifle dispersion .02-.065.
- **Malfunctions: NONE above 93% durability** (except overheat); rises as dura falls; **magazine dominates FTF** (overfill worse); types misfire/FTF/FTE/jam.
- **Heat = staged overlay** (slight=none, medium=accuracy penalty+malfunction, severe=RoF, max=forced bolt jam) NOT baseline spread.
- **Ergonomics** -> ADS (>70=<300ms, <50=>400ms) + sway + recoil control.
- v2 spec authored + queued (loop rebuilding to this model).

## Related
[[10-fidelity-reviews-4]] [[09-fidelity-reviews-3]] [[08-fidelity-reviews-2]] [[01-genre-systems]] [[SOURCE_MAP_DAYZ]] [[gear-item-systems]] [[GUNPLAY_FEEL]] [[REFERENCE_ANALYSIS_stealth-devlog]]
