---
title: 'Finding 06 - NEW research: bouncy secondary physics (spring-bone / pendulum
  jiggle)'
project: rem
kb: motion_research
---

# Finding 06 - NEW research: bouncy secondary physics (spring-bone / pendulum jiggle)

_Pass 1 - 2026-06-26. ACTIVE NEED: natural bounce for hair/cloth/breast. Sources: S08-S13, S05-S06._

## The universal natural-vs-glitchy rule (cross-engine, S12 Wayline / S13 JigglePhysics)
A jiggle is a damped spring: behaviour set by **spring constant (stiffness)** and **damping (resistance)**.
- **Natural / weighty (realistic flesh, heavy hair):** LOWER stiffness + HIGHER damping. Reads as inertia + weight; settles cleanly, 1-2 small overshoots.
- **Cartoon / bouncy boing:** HIGHER stiffness + LOWER damping. More, larger, longer oscillations (exaggerated).
- **Glitchy / buzzy (the failure):** too-low damping (endless wobble), or too-high stiffness/weight + low damping = high-frequency buzz / explosion.
  Even stiff bones should keep a tiny rest-pose oscillation -- fully killing it looks robotic.

## Translation to Live2D physics terms
| spring concept | Live2D control | natural | bouncy | glitchy boundary |
|---|---|---|---|---|
| damping | Speed of convergence (Delay) | higher (settles fast) | lower (more wobble) | too low = endless wobble |
| stiffness/agility | Reaction time (Mobility) | ~0.9 (slight lag) | >1 (snappy) | very high + low delay = buzz |
| swing speed | Duration | larger (slow, heavy) | smaller (quick) | very small = jitter |
| amplitude | Ease of swinging (0.7-0.99) + Output Scale | mid + scale<=1 | high + scale>1 | scale too high = param overflow/explosion |
| follow-through | Delay/lag + pendulum Radius | longer radius = more swing | - | radius too big = unstable |

## Breast bounce build pattern (S08 Toolify, S06 official, S09 video)
- Split breast motion into an **X component and a Y component**, each with its OWN deformer + pendulum.
- Give each output param a **UNIQUE pendulum number** so the two components (and L vs R) do NOT move identically -- identical pendulums look fake/rigid.
- Add pendulums to enhance realism; assign each to a distinct output. Multi-stage (2/3-step) gives the secondary "settle" wobble.
- For natural (non-exaggerated) bounce: keep Output Scale modest, damping high enough that it settles in ~1 swing; for boing, raise stiffness + scale.
- Rem current: breast ptp ~0.1 (deliberately subtle/gentle). To add bounce, raise Output Scale / Radius on the breast pendulum(s) and slightly LOWER
  Speed-of-convergence (more wobble) -- but re-measure jerk + max-abs (explosion check) after each step.

## Hair / cloth jiggle (S05-S07, S09)
- Multi-stage pendulum chain: front/side hair = shorter chain leads; back hair = longer chain lags most (matches our measured "back hair lags most").
- Hair = medium strength + high damping; accessories/ribbon = low strength + very high damping; skirt/cloth = conservative (it was Rem stiffest -> biggest win from radius x1.2).
- Each chain segment = its own output param + unique pendulum number; ~10-stage chains use scale ~20.

## VRM/spring-bone cross-reference (S11, S13)
- VRM SpringBone uses stiffnessForce + dragForce (+gravity); only 2 params makes it HARDER to tune than 3-param dynamic bone -- Live2D pendulum
  (Duration/Mobility/Delay/Radius) gives more handles, use them. JigglePhysics (Unity) confirms stiffness/damping as the two dominant dials.

## Bounce-quality measurement (proposed, ties to metrics doc OPEN Q8)
Measure the physics OUTPUT param over a step/impulse drive: count **overshoots**, **settle time** (to within ~5% of rest),
**peak ptp** (bounce size), and **high-freq jerk** (buzz detector). Natural = 1-2 overshoots, clean settle, low buzz; glitchy = many overshoots or rising jerk.
This is the jiggle analogue of "raw jerk_rms detects snap" -- dimensionless smoothness metrics will NOT catch buzz.

## Related
[[10_physics_bounce_numeric_envelope_20260626]] [[07_new_research_animation_principles_idle]] [[05_new_research_live2d_physics]] [[08_new_research_audio2motion_smoothmath]] [[SUMMARY_FOR_RouterAgent]] [[auto-d0b7453e00]] [[metrics_and_thresholds]] [[01_consolidated_prior_work]]
