---
title: 'Finding 07 - NEW research: animation principles + idle / motion design applied
  to Rem'
project: rem
kb: motion_research
---

# Finding 07 - NEW research: animation principles + idle / motion design applied to Rem

_Pass 1 - 2026-06-26. Sources: S14 (Adobe 12 principles), S15 (IdeaRocket), S16 (Live2D idle tutorial)._

## The 12 principles that matter for a Live2D companion (S14, S15)
- **Ease-in / Ease-out (Slow in/out):** objects accelerate then decelerate; more frames at start+end. = bell-shaped velocity = our monotone-Bezier / min-jerk eases. Single biggest "smoothness" principle.
- **Follow-through + Overlapping action (drag / lead-and-follow):** parts move at different times and keep moving after the body stops.
  Canonical example: a wave = SHOULDER first, then arm, then elbow, then HAND lags a few frames. This is EXACTLY Rem measured chain
  (shoulder ~117 ms, forearm ~270 ms, hands ~320 ms in bikkuri) and the hair-lag (33-150 ms). Overlapping action IS sympathetic secondary motion.
- **Secondary action:** supporting gestures that add personality/insight (e.g. hair sway, breath, micro-shifts while the main pose holds). = idle enrichment.
- **Anticipation:** a small opposite move before a big one (wind-up). For gestures, a tiny pre-move reads as intent; for snappy startle (bikkuri) it also gives the ease room that kills snap.
- **Arcs:** natural motion follows curved paths, not straight lines. Multi-axis head sway (X+Y+Z phased) reads more alive than single-axis.
- **Timing + Exaggeration:** timing sells weight; slight exaggeration sells appeal. For a calm companion, keep exaggeration low (subtle register).

## Idle / VTuber motion design best practice (S16, + our convergent data)
- Idle motion should be **subtle and continuous, supporting expression without distracting**. Breath parameter is the base layer.
- Layer the idle: (1) breath (always), (2) slow multi-axis head sway in arcs, (3) lagged hair/cloth follow-through (overlapping action),
  (4) micro arm/shoulder drift + eye micro-darts. This is the secondary-action stack that takes Rem from 6 -> 20-30 moving params.
- Keep the slow frequency band (0.04-0.18 Hz). Liveliness comes from MORE simultaneous low-amplitude channels + lag, NOT from speed or amplitude.

## Co-speech / emotion-driven motion (ties to MekaHime finding E + S19 EMoG)
- Gross body motion should be driven by a **discourse/EMOTION register** that is ~constant within an utterance (calm vs hype = 3-6x amplitude),
  NOT by instantaneous loudness. The voice envelope should drive ONLY mouth + small syllable nods.
- This is the animation-principle "staging/timing per beat" expressed as: pick an emotion gain per utterance, ride continuous idle underneath,
  add a gesture (with anticipation + follow-through) on emphasis, return via fade to idle.

## Direct Rem recipe deltas from this finding
- Treat hair/ribbon/cloth curves as OVERLAPPING ACTION of the head driver: same shape, scaled 15-40%, delayed 30-150 ms (front leads, back lags).
- Give head sway an ARC (phase X vs Z vs Y) instead of a single axis.
- For each gesture, ensure ease-in/out on the fast keys (this is the snap fix re-stated as a principle) and let secondary parts lag a few frames.

## Related
[[techniques]] [[08_new_research_audio2motion_smoothmath]] [[rem/motion_research_db/INDEX]] [[01_consolidated_prior_work]] [[SUMMARY_FOR_RouterAgent]] [[04_reference_project_data]] [[06_new_research_bouncy_secondary_physics]] [[05-emotion-driven-avatar-motion]]
