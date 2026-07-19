---
title: 10 — Fidelity reviews round 4 (2026-07-17)
project: rem
kb: game_dev
---

# 10 — Fidelity reviews round 4 (2026-07-17)

Fourth batch ([[09-fidelity-reviews-3]] prior). All 4 rated **2/5**; all 4 enrichment specs authored + queued same night (13b/14b/15b/16b — 16b landed in 26s).

## ITEM-USE vs Tarkov/DayZ (2/5)
- **HP-pool medkits (biggest miss):** pool / maxHealPerUse / per-cure costs — Salewa 400/85 (LB 45, HB 175), IFAK 300/50 (30/210), AFAK 400/60 (30/170), Grizzly 1800/175 (LB 40, HB 130, fracture 50), AI-2 100/50 HP-only. Pool < cure cost => cannot cure (but can still heal the sliver).
- **Use times:** aseptic bandage 2s, Esmarch 5s, CAT 3s, alum splint 3s, **CMS 16s, Surv12 20s**, Salewa 3s, Grizzly 5s. Surgery skill +0.4% speed/lvl, −1% HP-penalty/lvl, Elite = full-HP limbs.
- **Interrupt semantics BOTH games: cancel = zero cost + zero effect** (atomic consume-on-complete). Tarkov: walk-yes/sprint-cancels; DayZ: any movement aborts + restart from zero.
- **Partial consumption:** Tarkov units (water 0.6L = 60 units, 1 hydr each; interrupted bottles persist + trade); DayZ ml (canteen 1000ml) in sips/bites.
- **DayZ sterility:** infection rolls disinfected 0.00 / bandage 0.05 / rags 0.15; disinfected flag lost on condition damage. Condition ladder gates use (ruined = sickness).
- Keys charge-based: Factory exit 20, Dorm214 40, marked 10, Labs keycard 1.

## HORDE vs Days Gone/PZ (2/5)
- **DG cluster architecture:** horde = 25–500 Swarmers (Sawmill 500; Remastered 800) in small CLUSTERS; near player, clusters SPLIT OFF (difficulty valve + perf). Only 8 unique models, mesh scale 0.9–1.1. Garvin: "water flowing between objects"; terrain-driven flanking, never straight lines.
- **DG ecology (Freak-O-System):** hibernate by day (caves), night feed/drink at water, migrate at night, pheromone trails replenish numbers. GDC: AI lead Darren Chisum.
- **PZ rally (sandbox):** GroupSize 20, TravelDistance 20, GroupSeparation 15, GroupRadius 3 (inter=5x intra); one LEADER per group; groups form only idle, never in buildings/forest.
- **PZ thump decompile:** construction dmg/tick = min(n/8, 1) strength-AGNOSTIC (saturates at 8); world doors need >=2 zombies then sum(strength 1/3/5); barricades ~24x wall damage; B42 targets weakest perimeter point. Player door 300 HP, walls 400–1400, plank 1000, metal 5000.
- Chase persistence: aggro re-stamp resets memory window; DF: perf cost is streaming, not crowd count.

## STEALTH vs SAIN/Blacklist/PZ/MGSV/Thief (2/5)
- **SAIN gain-sight stack (source code):** VisibleDistance 150m (easy 150→impossible 275), cone 160° (half 80°); time-to-spot = product stack: prone x1.75, crouch x1.25 (slower), sprint => x0.5 (lerp by velocity), peripheral penalty from 30° to x2 at edge, center <3° x0.66, close-range collapse 25m→1m => x0.01 (point-blank ≈ instant), partial exposure 2–6 parts x2→x0.9, white light x0.75, laser x0.95, under-fire x0.5; weather = fog x rain x clouds [0.01,1].
- **NoBushESP: foliage = BINARY occlusion** (name-match raycast => unseen AND unshootable) — a concealment CLASS, not a multiplier.
- **Blacklist (GameAIPro2 ch28):** 8-bone raycasts, stance-gated minimum visible bones (deadband — no slow trickle), then integrator; distant vision uses BOXES not cones; tiers suspicion→investigate→alert at bar fractions.
- **PZ:** ~18-tile zombie sight; sneak = 40% base spot-chance x Sneak-skill 114%→48%; Inconspicuous x0.5 / Conspicuous x2; crouch-behind-fence = full LOS block.
- **MGSV night thresholds:** ~20m prone / 40m crouch / 55m stand undetectable — stance shifts DISTANCE thresholds. **Thief:** lightmap value at player = the detection input (the honest "no magic markers" mechanism — matches pillar 7.1).

## MELEE vs PZ/DayZ/Vermintide (2/5)
- **PZ weapon goldens (B42 scripts):** bat 0.8–1.1 dmg/MaxHit 2/crit 40%x2.0/oneIn 20; crowbar 0.6–1.15/**3**/20%x2.5/**oneIn 70**; axe 0.8–2.0/2/20%x**5.0**/35, Door 35 (blunt 5–8 — the "axe opens doors" 7x identity); spear 1.0–1.4/2/20%x5.0/**oneIn 2** + MinRange 0.98 deadzone (risk triangle).
- **Endurance cost/swing ∝ weight:** wt1 0.3% / wt2 0.7% / wt3 1.0% (skill 0); EnduranceMod stab x0.5, sledge x4; 2H-in-1H x2; overkill rebate −80%.
- **Exertion tiers 25/50/75/90% used:** damage x0.5/0.2/0.1/0.05, attack speed −7/14/21/28%, block −2/4/6/8%.
- **Crit (decompiled):** clamp(base + 3/skill-lvl − 5/exert-tier − floor(1.3 x panic), 10, 90); 2H-in-1H keeps 2/3 base. Aim-hold ~0.5s = charged.
- **Condition loss:** roll(0, oneIn + 2M)==0; M = ((maint + skill/2)/2)*2 (goldens 0/2/10/14).
- **DayZ:** heavy = hold, needs >=25 stamina, penetrates block; blunt=shock (KO route), blades=health+bleeds. **Vermintide:** windup→block cancel only for light attacks; chains reset on pause/block.

## Ops (same night)
- **API root causes fixed:** (1) 529s had NO retry => features parked as error — added 5-try exponential backoff both builders; (2) "Remote end closed connection" = non-streaming Opus calls idling 60–120s on the WireGuard/NAT path => switched both builders to SSE streaming (payload-size test: 400KB fine; idle-time was the killer).
- **Loop upgrades:** near-miss preservation (best compiling candidate -> candidate/<id> branch on give-up) + grounded retries (model sees its own failing code). First streaming WIN: 16b-melee in 26s.

## Related
[[09-fidelity-reviews-3]] [[07-fidelity-reviews]] [[08-fidelity-reviews-2]] [[01-genre-systems]] [[SOURCE_MAP_DAYZ]] [[15-self-distill-v2-v3-judged-eval]] [[gap-list]] [[gear-item-systems]]
