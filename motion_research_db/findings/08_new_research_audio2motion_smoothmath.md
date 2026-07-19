---
title: 'Finding 08 - NEW research: audio2motion / co-speech pipelines (2025-26) +
  smooth-motion math'
project: rem
kb: motion_research
---

# Finding 08 - NEW research: audio2motion / co-speech pipelines (2025-26) + smooth-motion math

_Pass 1 - 2026-06-26. Sources: S17 SmoothSync, S18 MDT-A2G, S19 EMoG, S20 BEAT, S21 min-jerk easing, S02 Flash and Hogan._

## Smooth-motion math (the reusable core)
- **Minimum-jerk profile** (Flash and Hogan 1985, S02): natural point-to-point motion is x(t)=A(10t^3-15t^4+6t^5), which minimizes integrated squared jerk.
- **It equals smootherStep** (6t^5-15t^4+10t^3) and is closely approximated by **CSS cubic-bezier(.49,0,.51,1)** (S21).
  => For any hand-authored ease, use this curve. For per-key Bezier control points in motion3.json, set tangents to approximate this S-shape.
- 5th-order Bezier gives continuous velocity AND acceleration (C2) -- preferred over cubic when you need accel continuity across segments.
- Jerk scales as 1/T^3: doubling a gesture duration cuts jerk ~8x at the same amplitude (basis of our time-stretch T2).

## audio2motion / co-speech state of the art (2025-26)
- Dominant approach = **diffusion models** over audio for co-speech gesture. Key papers:
  - **SmoothSync (2026, S17):** the directly relevant one for SMOOTHNESS. Jitter comes from timing misalignment between predicted frames and beat.
    Fix = (1) **quantize audio into discrete beat tokens** for precise alignment, (2) **smoothness losses** that penalize abrupt acceleration,
    (3) **velocity/acceleration temporal filtering** to suppress high-freq joint noise. Core lesson: **decouple timing sync from motion generation** -- do not let beat-chasing inject jitter.
  - **MDT-A2G (2024, S18):** masked diffusion transformer, holistic co-speech gestures.
  - **EMoG (2023, S19):** EMOTION-conditioned co-speech gesture -- matches our MekaHime finding that motion is emotion-driven.
  - **BEAT dataset (S20):** large semantic+emotional multimodal gesture corpus (training/reference).
- These are GPU-trained models; running inference on rick (CPU) is unproven -- flagged as open question. They are not needed to ship the
  rule-based emotion-gain + idle + gesture approach; they are the upgrade path for richer conversational gesture.

## What to borrow even without the models
- **Explicit jerk / acceleration smoothness loss + post-filter** is the same idea as our jerk_rms target -- if we ever learn curves, add a jerk penalty.
- **Separate the timing channel from the motion channel:** beat/syllable timing drives mouth + micro-nods; a slower emotion-register channel drives body amplitude; idle runs underneath. Mixing them is what causes jitter.
- **one-euro filter** for any live (non-baked) signal: adaptive low-pass, low lag when moving fast, strong smoothing when slow.

## Related
[[07_new_research_animation_principles_idle]] [[01_consolidated_prior_work]] [[techniques]] [[SUMMARY_FOR_RouterAgent]] [[04_reference_project_data]] [[metrics_and_thresholds]] [[06_new_research_bouncy_secondary_physics]] [[06-rem-vs-mekahime-gaps-measured]]
