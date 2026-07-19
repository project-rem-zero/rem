---
title: Reusable targets + recipes (the copy-paste "do this" sheet)
project: rem
kb: motion_research
---

# Reusable targets + recipes (the copy-paste "do this" sheet)

_Pass 1 - 2026-06-26. Concrete numbers/constants so the authoring agent never re-derives them._

## R1. Snap-fix per failing gesture (worst-first, hard line jerk_rms<10684, framedelta<3.04)
1. **act_bikkuri** (6.1x, dur 0.67s startle): ParamForeArmR3 jerk 65,661 fd 5.86 vel 347; ParamForeArmL3 56,168; ParamHandLL345 28k; ParamHandRR345 27k.
   Fix: stretch the 0.67s pop to >=1.0s AND ease-in/out the forearm/hand snap keys (needs both -- time-stretch cap 2x alone may not reach 6.1x).
2. **act_kurushimu** (3.0x, 1.0s): ParamHandL 31,696 / ParamHandR 29,689 (clench snap); ParamForeArmR2 fd 5.48 vel 329 (range 66). Ease hand-clench + soften ForeArm2 peak vel.
3. **act_ikaru** (2.9x, 1.0s): ParamHandL 31,111 / ParamHandR 28,979; ParamForeArmR2 fd 5.48; ParamForeArmL2 fd 4.55. Same forearm/hand ease.
4. **act_tameiki02** (1.6x, 2.0s): ParamForeArmR2 16,882 fd 5.48 / ParamForeArmL2 13,349 fd 4.55. Ease the two forearm2 curves only.
5. **act_unazuku02** (1.4x, 1.5s): ParamUpperArmBR 14,651 / ParamShoulder 14,153 / ParamUpperArmBL 13,426. Ease the shoulder+upper-arm cluster.
Re-validate: `bash ~/work/snappiness/revalidate.sh` -> confirm 5 FAIL flip to PASS in data/rem_validation.csv. Machine targets: snappiness/data/apply_targets.json, drilldown.json.

## R2. Smoothing transforms
- Re-author continuous params: monotone Fritsch-Carlson cubic Bezier (reauthor_smooth.py). Leave discrete/toggle stepped (deny list: eye, brow, mouth, teeth, kaokage, ase, cheek, tere, _ex, _onoff, option, select, talk, zaiaku, form, change, HandLL#, HandRR#, LL345, RR345, Breath).
- Time-stretch: k = (jerk_observed / 6000)^(1/3), cap 2.0x, min duration 1.4s (smooth_gestures_v3.py). Multiply ALL time coords incl Bezier control times; values untouched.
- Hand-authored ease shape = min-jerk = cubic-bezier(.49,0,.51,1) / smootherStep 6t^5-15t^4+10t^3.

## R3. Idle enrichment caps + lags (target 20-30 active params, keep 0.04-0.18 Hz)
KEEP (already correct): head AngleZ +/-4.5 @~0.06 Hz, AngleX +/-3.5 @~0.12 Hz, AngleY small; Breath range 1.0 @~0.2 Hz.
ADD lagged secondary (periodic monotone-Bezier, last=first for seamless loop):
| region | params | driver | lag | amplitude (range) |
|---|---|---|---|---|
| hair (front/side lead, back lags most) | ParamHairSide/02, ParamHairFront/03, ParamHairBack/03/04 | head ParamAngleZ | 80-150 ms | 20-40% of head sway ~ 1.5-3.5 |
| ribbon/ornament/cloth | ParamBxRibon01/02, ParamBxRibonhang02, ParamBxhairornament | head/body | 100-150 ms | 1-3 |
| breast/chest | ParamBreast | ParamBreath (in phase) | 0 | subtle |
| micro arm/shoulder | ParamShoulder/L/R; ParamArmL/R drift | head | 50-100 ms (shoulder); ~0.05 Hz drift phase-offset | 1-3 (shoulder); +/-1-2 (arm) |
Co-movement target: lag vs head ParamAngleX 30-150 ms, corr 0.6-0.95. Amplitude 15-40% of the head sway that drives it.
idle_enrich.py does this (took 6 -> ~28). scale_idle.py affine factors: head 2.3 body 2.2 arm 2.6 sec 2.4 breast 1.9.

## R4. Physics tuning profiles (apply to Rem OWN physics structure)
- **NATURAL (recommended, Hiyori profile):** Input Weight x1.25 (floor 50, cap 100 -> mean ~63); Pendulum Radius x1.20 (cap 15 -> ~10.8); Mobility -0.04 (floor 0.85 -> ~0.902). Delay/Acceleration kept. Result: +33% move, lower jerk, ~0.57s hair lag, no explosion.
- **LIVELY (more swing, still bounded):** Weight x1.40 (floor 55), Radius x1.35 (cap 18), Mobility -0.07. ~2x skirt swing, even smoother jerk.
- Staged files: ~/work/motion_transplant/staged/rem_physics_natural.physics3.json (and _lively). Apply = back up live then copy (owning agent only).

## R5. Bouncy secondary-physics dials (natural vs glitchy)
- Stability first: **Speed-of-convergence (Delay)** = #1 damping knob. Natural = higher (settles in ~1 swing). Bouncy = lower (more wobble). Too low = endless wobble.
- **Ease of swinging 0.7-0.99** (amplitude). **Mobility ~0.9** for lag/follow-through; >1 = snappy/agile.
- **Output Scale** <1 reduce / >1 amplify (do NOT overflow param range). **Total per-param output weight across groups <= 100%**.
- Breast bounce: separate **X and Y deformer+pendulum**, each a **unique pendulum number** (L vs R too) so they do not move identically. Multi-stage (2/3-step) for the settle wobble.
- Hair: medium strength + high damping; accessories: low strength + very high damping; skirt/cloth: conservative. Multi-stage chain front/side lead, back lags; ~10-stage scale ~20.
- After ANY bounce change re-measure: overshoot count, settle time, peak ptp, high-freq jerk (buzz), max-abs (explosion).

## R6. Known structural edit to schedule
Add a **ParamAngleY Input** (weight ~40-50) to hair-front + hair-side physics settings so up/down nods swing hair (currently almost no AngleY driver). Best done in Cubism Editor or by appending Input blocks.

## R7. License-clean idle generation (when shipping)
MediaPipe Face Landmarker (CPU, video mode) -> map to Cubism params (clamp Angle +/-30, Body +/-10, EyeBall +/-1) -> smooth (EMA/one-euro + blink stabilize) -> bake motion3.json (Curve per param, Segments [t0,v0, type,t1,v1,...]). Synthesize breath 0.5+0.5*sin(2*pi*t/3.23), integer cycles for seamless loop. Validate baker vs nizima LIVE / VTS Record on a GUI box.

## R8. Bouncy-not-glitchy NUMERIC envelope (physics) [pass 2]
Spring-damper terms (fn = natural freq Hz, zeta = damping ratio), validated at Live2D's 30fps physics tick:
- **NATURAL (weighty):** fn 1.0-3.0 Hz, zeta 0.7-1.0 -> ~0% overshoot, settle 0.4-1.3s, no buzz.
- **BOUNCY-ok (the wanted boing):** **fn 1.0-1.6 Hz, zeta 0.25-0.45** -> 15-35% overshoot, 1-2 bounces, settle ~1.0-1.5s, no buzz/explosion.
- **STABILITY CEILING:** keep effective fn **< ~3.5 Hz**. Above **~4.8 Hz** the 30fps integrator rings/EXPLODES (omega*dt>~1.5). Raising Output Scale/Acceleration or lowering Delay pushes toward this ceiling.
- **Bounce-quality metric (pass/fail):** overshoot 20-40%, peaks<=3, settle<1.8s, buzz<5, explode<2. Tool `~/work/motion_metrics/jiggle_sim.py`.
- Live2D dial mapping (approx): Acceleration/Radius ~ stiffness(fn); Mobility/Delay ~ damping(zeta). Higher Delay (speed of convergence) = more damping = toward NATURAL; lower = toward BOUNCY (too low = buzz).

## R9. Breast bounce + L/R independence [pass 2]
- **Single-axis breast target:** fn ~1.27 Hz (a "medium" pendulum), zeta ~0.30 -> ~30% overshoot, ~2 bounces, settle ~1.5s. Staged: `~/work/motion_transplant/staged/rem_physics_breast_bounce_REF.json` (Delay 0.75->0.62, Scale 2.16->2.35, +small ParamAngleX X-input).
- **L/R independence — the real lever is REFLECT, not the pendulum number.** Same drive: even 2x freq offset leaves L,R correlated ~0.97. Opposite `Reflect` on the X input -> anti-phase (corr ~ -1.0) = visually independent. Recipe: L X-input Reflect=false, R X-input Reflect=true, plus Radius offset (e.g. 8.1 vs 7.3) for texture.
- **BLOCKED for Rem:** Rem has only ONE `ParamBreast` (no L/R deformers). True L/R needs a Cubism Editor rig edit first.

## R10. Clean idle/gesture donor + transplant rule [pass 2]
- **Best clean donor = Haru Greeter t03** (Live2D Free Material License, ship-OK; curves already at our ideal jerk band).
- **Portable layer = head/body only:** ParamAngle*/ParamBodyAngle*/ParamEyeBall*/ParamBreath transplant reliably across humanoid Cubism models. **Arm chains + hair/cloth params do NOT** (author-specific names) -> drive secondary motion via the TARGET's own physics; don't copy those curves.
- **Don't bake hair/breath into idles** (pro idles leave them to physics). Clamp to the TARGET's observed range, not the source's. Scripts: `retarget_idle.py`, `retarget_gesture.py`.

## Related
[[04_reference_project_data]] [[techniques]] [[01_consolidated_prior_work]] [[SUMMARY_FOR_RouterAgent]] [[02_what_worked_what_failed]] [[metrics_and_thresholds]] [[corpus_v2_percentiles]] [[03-templates-samples]]
