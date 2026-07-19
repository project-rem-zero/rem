---
title: Finding 02 - What worked / what failed (the win-fail ledger)
project: rem
kb: motion_research
---

# Finding 02 - What worked / what failed (the win-fail ledger)

_Pass 1 - 2026-06-26. Keep appending outcomes here so we never repeat a failed approach._

## WORKED
- **Monotone Fritsch-Carlson cubic Bezier re-author** (T1): bell velocity, no snap, no overshoot, full amplitude kept. Core snap fix.
- **Time-stretch (k=(jerk/target)^(1/3), cap 2x)** (T2): drops jerk while preserving amplitude (jerk ~ 1/T^3). Cleanest snap kill for short startle gestures.
- **Idle enrichment with lagged secondary curves** (T4): idle 6 -> ~28 active params, ~3-4x movement, LDLJ-V improved -20.7 -> -13..-16, loops seamless.
- **Pro-curve transplant for the idle baseline** (T6): multi-axis head sway phased vs body lean + eye micro-darts = exactly what Rem lacked; smoother AND livelier in minutes.
- **Physics constant transplant (natural/Hiyori profile)** (T7): +33% movement AND lower jerk, ~0.57s hair lag preserved, no explosion. Biggest gain on the (stiffest) skirt.
- **Affine amplitude scaling about the mean** (T5): scales idle size without reintroducing overshoot or breaking the loop seam.
- **Keeping discrete/toggle params stepped**: blink/brow/mouth presets/sprite selectors stay instant -> no weird morph ramps.
- **Using raw jerk_rms + max_framedelta as the snap verdict**: only metrics that actually flag the visible snap.

## FAILED / DO NOT REPEAT
- **Catmull-Rom (or any non-monotone) smoothing**: OVERSHOOTS -> reintroduces wobble/snap. Replaced by monotone Fritsch-Carlson.
- **Long fade-out / damping to "hide" snap**: mutes the gesture without removing the keyframe snap; the snap is still in the curve. Fix the curve, not the fade.
- **Trusting SPARC / LDLJ-V to catch snap**: they PASS every Rem gesture (amplitude-normalized) while the eye clearly sees snapping. Blind spot.
- **Smoothing discrete/toggle params**: turns intended instant sprite swaps into ugly morph ramps. Exclude them.
- **Speeding up the idle to look livelier**: wrong axis -- frequency is already correct (0.04-0.18 Hz). Enrich sideways (more params), not faster.
- **Copying physics3.json settings blocks across rigs**: output param IDs are model-specific; only the numeric tuning constants transplant.
- **Driving gross body motion by instantaneous TTS loudness (spkEnv)**: MekaHime data shows motion is emotion-driven, ~zero correlation with loudness.

## OPEN / UNVERIFIED
- Whether time-stretch cap 2x is enough for bikkuri (6.1x over) or it also needs per-key easing -- likely BOTH.
- Bounce amplitude the user actually wants (current breast ptp ~0.1 is deliberately subtle).
- one-euro vs EMA for live-driven smoothing on CPU (not yet benchmarked).

## Related
[[01_consolidated_prior_work]] [[techniques]] [[SUMMARY_FOR_RouterAgent]] [[04_reference_project_data]] [[08_new_research_audio2motion_smoothmath]] [[10_physics_bounce_numeric_envelope_20260626]] [[rem/voice_training_db/entries/auto-7b17cb6fba]] [[14-brain-control-plane-tool-gating]]
