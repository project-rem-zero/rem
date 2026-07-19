---
title: SUMMARY for the Router/Authoring Agent — current best-practice motion recipe
project: rem
kb: motion_research
---

# SUMMARY for the Router/Authoring Agent — current best-practice motion recipe

_Pass 2 — 2026-06-26. Distilled actionable state of the motion DB. Full detail in `findings/` + `recipes/`._

## PASS-2 ADDENDUM (newest)
- **Clean idle/gesture donor found: Haru Greeter t03** (Live2D Free Material License, ship-OK, curves already at ideal jerk band).
  Staged ready-to-merge: `rem_idle_harugreeter.motion3.json` (multi-axis head/body sway + eye darts + clean breath; jerk 54-174),
  `rem_gesture_hg_nod`/`_look` (head+body co-speech). See `staged/READY_TO_MERGE.md`.
- **Translation rule:** head/body params (ParamAngle*/ParamBodyAngle*/EyeBall/Breath) transplant CLEANLY across humanoid
  Cubism models; **arms + hair/cloth do NOT** (author-specific names) -> drive secondary motion via the TARGET's physics.
- **Bouncy-not-glitchy NUMERIC envelope:** fn 1.0-1.6 Hz + zeta 0.25-0.45 (bounce); zeta 0.7-1.0 (natural). **At 30fps the
  physics integrator EXPLODES once fn > ~4.8 Hz** -- that's why high-stiffness/low-damping looks glitchy. Keep fn < ~3.5 Hz.
- **Breast L/R independence:** opposite `Reflect` on the X input (NOT just a unique pendulum number) is the real lever
  (anti-phase corr ~ -1.0). BLOCKED for Rem: she has only one ParamBreast (no L/R deformers) -> needs a rig edit.
- AngleY hair driver (old open-Q1) already applied in LIVE physics by the editing agent (ParamAngleY weight 60 on Hair Front).

This is the "do this" sheet. Numbers are data-driven from Rem's own rig + a 7-model pro Live2D corpus + external research. READ-ONLY on live files applies to the DB; the authoring agent applies these.

## The core problem, in one line
Rem's **gestures snap** (high-frequency raw jerk on forearm/hand keys) and her **idles are dead below the neck**
(only ~6 params move; arms flat; no sympathetic hair/cloth motion). Fix = remove snap by easing/time-stretch,
and add lagged low-amplitude secondary motion so 20-30 params co-move.

## 1. Smoothness / snap targets (hard pass lines)
Measure each gesture's per-param arm curves @60fps (`~/work/motion_metrics/smoothness.py`).
- **ARM `jerk_rms` <= 10,684** (hard pass); smooth goal ~ pro p75 **4,055**; ideal ~ p50 **671**.
- **ARM `max_framedelta` <= 3.04** (single-frame snap); ideal <= ~1.3.
- LDLJ-V / SPARC = secondary cross-rig sanity only. **They miss snap** (normalize out amplitude) — do NOT pass/fail on them.
- The operative snap signal is **raw `jerk_rms` + `max_framedelta`**. This is the #1 metric lesson.

### The 5 gestures to fix (current FAIL), worst-first
`act_bikkuri` (6.1x over), `act_kurushimu` (3.0x), `act_ikaru` (2.9x), `act_tameiki02` (1.6x), `act_unazuku02` (1.4x).
Snap lives on **forearm/hand** keys making a near-instant move. Fix = ease those keys (Bezier ease-in/out) and/or
time-stretch the gesture (jerk ~ 1/T^3, amplitude preserved). For `act_unazuku02` it's the shoulder+upper-arm cluster.

## 2. How to make a curve smooth (the method that worked)
- **Re-author continuous-geometry params as monotone (Fritsch-Carlson) cubic Bezier** -> bell-shaped velocity,
  no mid-gesture snap, NO overshoot, full amplitude kept. (`reauthor_smooth.py`)
- **Time-stretch** to hit a jerk target: `k = (jerk/TARGET)^(1/3)`, cap 2.0x, min duration 1.4s. (`smooth_gestures_v3.py`)
- **Leave discrete/toggle params stepped** (blink, brow/mouth presets, sprite/hand selectors, sweat/shadow on-off).
  Smoothing those creates weird morph ramps — keep them instant.
- **Minimum-jerk is the theoretical optimum:** x(t)=A(10t^3-15t^4+6t^5). This equals the `smootherStep` easing and the
  CSS `cubic-bezier(.49,0,.51,1)`. Use that easing shape for any hand-authored ease.

## 3. Idle enrichment (fix the "dead below the neck")
- **Keep the frequencies — they're already correct.** Head sway 0.06-0.12 Hz, breath ~0.2 Hz. Do NOT speed up; enrich sideways.
- **Add lagged secondary motion** as low-amplitude periodic monotone-Bezier curves (seamless loop, last=first):
  - **Hair** drives off head `ParamAngleZ`, **lag 80-150 ms**, amplitude **20-40% of head sway** (range ~ 1.5-3.5).
    Side/front hair lead, back hair lags most. Params: `ParamHairSide/02`, `ParamHairFront/03`, `ParamHairBack/03/04`.
  - **Ribbon/ornament/cloth** lag ~100-150 ms, range ~ 1-3: `ParamBxRibon01/02`, `ParamBxRibonhang02`, `ParamBxhairornament`.
  - **Breast/chest** in phase with `ParamBreath` (subtle).
  - **Micro arm/shoulder** so the figure isn't frozen: `ParamShoulder/L/R` range 1-3 lag 50-100 ms; slow +/-1-2 arm drift @~0.05 Hz, phase-offset per arm.
- **Target >= 20-30 simultaneously-moving params** in idle (vs 6 now), all low-amplitude. Co-movement lag 30-150 ms, corr 0.6-0.95.
- Amplitude scaling is **affine about each curve's mean** (preserves monotone shape + loop seam + frequency). (`scale_idle.py`)

## 4. Physics (hair / cloth / breast jiggle) — natural, not glitchy
Apply tuned constants to Rem's OWN physics structure (can't copy settings blocks across rigs — output IDs differ).
- **Recommended: `rem_physics_natural.physics3.json`** (Hiyori profile): Input Weight x1.25 (floor 50, cap 100, -> mean ~63),
  Pendulum Radius x1.20 (cap 15, -> ~10.8), Mobility -0.04 (floor 0.85, -> ~0.902). Result: +33% movement, LOWER jerk, ~0.57s hair lag, no explosion.
- **Natural vs glitchy rule (external):** natural/weighty = **lower stiffness + higher damping**; bouncy/cartoon = **higher stiffness + lower damping**.
  In Live2D terms: **Speed-of-convergence (Delay) is the #1 stability knob** — too low = endless wobble, higher = snappy+stable.
  Keep **Ease-of-swinging 0.7-0.99**. Multi-stage hair pendulums (2/3/10/20-step) each need a UNIQUE pendulum number so segments don't move identically.
- **Breast bounce technique:** split into **X and Y components, one deformer + pendulum each**; give each a distinct pendulum so they don't sync.
  Current Rem breast ptp ~0.1 (subtle, gentle) — increase Output Scale / Radius for more boing, but watch overshoot/buzz.
- **Total output weight across physics groups for one param must stay <= 100%** or motion gets jerky.
- **Known gap to close:** add `ParamAngleY` inputs (weight ~40-50) to hair-front/side settings so nods swing hair.

## 5. What NOT to do (failure ledger)
- **Don't use Catmull-Rom** for smoothing — it overshoots (reintroduces snap/wobble). Use monotone Fritsch-Carlson.
- **Don't "fix snap" with long fade-out damping** — it mutes the gesture without removing the keyframe snap.
- **Don't trust SPARC/LDLJ-V to catch snap** — they pass everything; use raw jerk_rms + max_framedelta.
- **Don't speed up the idle** — frequency is already in the correct 0.04-0.18 Hz band.
- **Don't smooth discrete/toggle params.** Don't let any single param's summed physics output weight exceed 100%.

## 6. Tooling shortcuts
- Trackers (headless CPU, video->curves): **MediaPipe** (Apache-2.0, 52 ARKit blendshapes + pose) recommended; **OpenSeeFace** (BSD-2) lighter cross-check. No off-the-shelf video->motion3.json baker — wire tracker->map->smooth->bake yourself.
- Smooth live-driven signals with EMA or one-euro filter per channel.
- Re-validate after edits: `bash ~/work/snappiness/revalidate.sh` (re-measures live files, re-scores PASS/FAIL).

> Read `recipes/reusable_targets_and_recipes.md` for the full copy-paste constants and `findings/` for the why + sources.

## Related
[[07_new_research_animation_principles_idle]] [[techniques]] [[08_new_research_audio2motion_smoothmath]] [[01_consolidated_prior_work]] [[04_reference_project_data]] [[05_new_research_live2d_physics]] [[05-emotion-driven-avatar-motion]] [[rem/motion_research_db/INDEX]]
