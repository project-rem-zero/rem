---
title: Techniques catalogue — motion authoring for Rem (Live2D Cubism)
project: rem
kb: motion_research
---

# Techniques catalogue — motion authoring for Rem (Live2D Cubism)

_Pass 1 - 2026-06-26. Each technique: what it is, when to use, the script/source, gotchas._

## T1. Monotone (Fritsch-Carlson) cubic-Bezier re-author  [PRIMARY snap fix]
- Replace stepped/linear/bezier segments on CONTINUOUS-geometry params with monotone cubic Bezier.
- Produces bell-shaped velocity, NO mid-gesture snap, NO overshoot, full original amplitude preserved.
- Fritsch-Carlson tangents = monotone interpolation (no overshoot by construction). This is WHY it beats Catmull-Rom (which overshoots).
- Script: `~/work/motion_metrics/reauthor_smooth.py` (modes: oneshot / loop).
- Leave DISCRETE/TOGGLE params untouched (blink, brow/mouth presets, teeth/sweat/shadow on-off, eyeball saccade, sprite/hand selectors).

## T2. Time-stretch for snap removal  [amplitude-preserving]
- Jerk scales as 1/T^3. Per min-jerk theory amplitude is just a linear scale on a fixed velocity shape,
  so stretching time = smoother at the SAME size. Stretch factor k = (jerk_observed / TARGET_JERK)^(1/3).
- Defaults: TARGET_JERK 6000, cap k <= 2.0, min duration 1.4 s.
- Multiplies every TIME coord in the Segments list (values untouched), incl Bezier control-point times.
- Script: `~/work/motion_metrics/smooth_gestures_v3.py`. Also restores discrete sprite/selector params to original stepped.

## T3. Loop vs one-shot authoring
- oneshot: Loop=False, gesture ends displaced, engine fade-out cross-fades back to idle (smooth return). Add fade-in/out.
- loop: Loop=True, close end!=start gap on smoothed params so wrap is seamless. Multi-anchor -> force last=first;
  pure 2-anchor one-way -> insert mid peak to make it out-and-back (preserves amplitude); periodic C1 tangents.

## T4. Idle enrichment (sympathetic secondary motion)  [fix "dead below the neck"]
- Add low-amplitude lagged copies of head/body drivers so 20-30 params co-move while staying smooth.
- Hair = lagged+scaled copy of head ParamAngleZ (follow-through). Ribbon/ornament = lagged copy of head/body.
  Chest ParamBreast synced to breath. Micro arm/shoulder = slow 1-cycle-per-loop sines, phase-offset.
- All new curves periodic monotone-Bezier (bell velocity, seamless wrap). Existing drivers untouched.
- Script: `~/work/motion_metrics/idle_enrich.py` (took idle 6 active params -> ~28).

## T5. Affine amplitude scaling about the mean
- Scale idle amplitude per-category (head/body/arm/sec/breast) by an affine transform about each curve mean.
- Preserves: monotone-Bezier shape (no overshoot reintroduced), loop closure (endpoints scale equally),
  and frequency (time untouched). Discrete/face toggles excluded.
- Script: `~/work/motion_metrics/scale_idle.py` (default factors head 2.3 body 2.2 arm 2.6 sec 2.4 breast 1.9).

## T6. Pro-curve transplant (retarget)
- Borrow pro-authored idle/gesture curves from official Live2D sample models and retarget onto Rem by param NAME
  (all humanoid samples share the 9 standard head/body params + arm chain Rem uses).
- Method: sample source curve @60fps, center on mean, scale so peak deviation = Rem-suited cap, clamp to Rem-safe
  absolute ranges. TIMING PRESERVED (pro curve shape kept; only amplitude normalized). Breath synthesized as clean cosine.
- Wins for the idle BASELINE (the pro multi-axis head sway phased vs body lean + eye micro-darts is exactly what Rem lacked).
- LICENSE: Live2D sample data = personal/learning/testing only. For shippable, regenerate own curves via T8.
- Script: `~/work/motion_transplant/retarget.py`.

## T7. Physics constant transplant (tuning, not structure)
- You CANNOT copy physics3.json settings blocks across rigs (output param IDs are model-specific).
- What DOES transplant: the numeric DYNAMICS constants. Keep Rem own physics structure, port pro tuning multipliers.
- See `findings/05` + `recipes/` for the natural/lively profiles.

## T8. Video -> Cubism params bake (license-clean generation)
- Headless CPU pipeline: MediaPipe Face Landmarker (52 ARKit blendshapes + 4x4 head pose + pose) -> map to Cubism params
  (clamp ranges) -> smooth (EMA / one-euro filter + blink stabilize) -> bake to motion3.json (one Curve per param).
- No off-the-shelf video->motion3.json baker exists; you wire tracker -> map -> smooth -> bake. Format is plain JSON.
- Alternative tracker: OpenSeeFace (lighter, BSD-2). Validate baker output vs nizima LIVE / VTS Record (GUI box).

## T9. Live-driven smoothing (for real-time, not baked)
- Per-channel EMA or one-euro filter to de-jitter tracker/audio-driven signals before they hit the rig.
- one-euro = adaptive low-pass (low lag when fast, strong smoothing when slow). Good default for live drive.

## T10. Co-speech / audio2motion (future)
- Drive gross body motion by DISCOURSE/EMOTION gain (roughly constant within an utterance), continuous idle sway underneath,
  and let the voice envelope drive ONLY mouth + small syllable nods (MekaHime finding). 2025-26 SOTA = diffusion models
  (SmoothSync, MDT-A2G, EMoG) trained on BEAT; CPU feasibility TBD. Key smoothness trick: decouple beat timing from motion gen + explicit jerk loss.

## Related
[[07_new_research_animation_principles_idle]] [[rem/motion_research_db/INDEX]] [[08_new_research_audio2motion_smoothmath]] [[metrics_and_thresholds]] [[SUMMARY_FOR_RouterAgent]] [[01_consolidated_prior_work]] [[02_what_worked_what_failed]] [[rem/motion_research_db/QUERY]]
