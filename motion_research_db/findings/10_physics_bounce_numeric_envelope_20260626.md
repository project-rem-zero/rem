---
title: 10 — Bouncy-not-glitchy NUMERIC envelope + L/R independence (pass 2)
project: rem
kb: motion_research
---

# 10 — Bouncy-not-glitchy NUMERIC envelope + L/R independence (pass 2)
_Pass 2 — 2026-06-26. Answers open-Q #2 (numeric envelope), #3 (breast bounce target), #8 (bounce-quality metric), and the breast L/R-independent-pendulum technique. License-free generated math._

## Method (honest scope)
Driven **damped harmonic oscillator** (spring-damper) = the model the jiggle/spring-bone literature uses for
"natural vs cartoon" bounce. Integrated with semi-implicit Euler at the **physics frame rate (Rem physics Fps=30)**.
Params: `omega` (natural angular freq, rad/s; fn=omega/2pi Hz) ~ stiffness; `zeta` (damping ratio) ~ damping.
This is an APPROXIMATION of Cubism's internal pendulum solver (not byte-identical) but captures the stability + overshoot
behaviour that the Live2D dials (Acceleration/Radius ~ stiffness; Mobility/Delay ~ damping) control. Tool: `~/work/motion_metrics/jiggle_sim.py`.

## Bounce-quality metric (new — answers open-Q #8)
A spring's step response scored by: **overshoot%** (peak past target), **peaks** (oscillation count before settle),
**settle_s** (time to within 2%), **buzz** (high-freq jerk RMS in the steady tail = the "buzz/jitter" SPARC misses),
**explode** (max|x|/input span; >5 = numerically diverging). This catches glitchy spring ringing that dimensionless
metrics (SPARC/LDLJ) normalize away — same lesson as jerk_rms-for-snap.

## THE NUMERIC ENVELOPE (step-response sweep @ 30fps)
| regime | natural freq fn | damping zeta | result |
|---|---|---|---|
| **NATURAL** (weighty, no glitch) | 1.0-3.0 Hz (omega 6-20) | **0.7-1.0** | overshoot ~0%, settle 0.4-1.3s, no buzz |
| **BOUNCY-ok** (the wanted bounce) | **1.0-1.6 Hz (omega 6-10)** | **0.25-0.45** | overshoot 15-35%, 1-2 bounces, settle ~1.0-1.5s, **buzz~0, no explosion** |
| cartoon / over-bouncy | >=2.4 Hz w/ low zeta | <=0.2 | 50-80% overshoot, 9-20 peaks |
| **GLITCH: buzz** | any fn with **zeta<=0.1** | 0.1 | sustained ringing (buzz 24-34) = endless wobble |
| **GLITCH: diverge (EXPLODES)** | **fn > ~4.8 Hz (omega>=30)** | any | integrator blows up at 30fps |

### The standout reusable rule (open-Q #2 answered)
**At Live2D's 30fps physics tick the integrator goes UNSTABLE once the effective pendulum natural frequency exceeds
~4.8 Hz (omega*dt >~ 1.5).** That is the literal numeric reason "high stiffness + low damping = glitchy/explodes":
it is numerical integration instability, not just aesthetics. **Keep effective fn < ~3.5 Hz for margin.** Pushing
Output Scale / Acceleration up or Delay down moves you toward this ceiling.
=> bouncy-not-glitchy = **fn 1.0-1.6 Hz, zeta 0.25-0.45**; stay well under the 3.5 Hz stability ceiling.

## Breast bounce target (open-Q #3 answered)
Use BOUNCY-ok: fn ~1.27 Hz (omega 8), zeta ~0.30 -> measured overshoot 36%, ~2 bounces, settle 1.57s, buzz 0.2, no explode.
That is a clear, lively-but-clean boing target with a numeric pass/fail (overshoot 20-40%, peaks<=3, settle<1.8s, buzz<5, explode<2).

## Breast L/R-independent pendulum (technique resolved + a correction)
- **Frequency separation ALONE is weak.** Same drive, L omega8 vs R omega16 (fn 1.27 vs 2.55 Hz) -> correlation still **0.97**
  (visually synced). "Give each output a unique pendulum number" (which mostly nudges freq/seed) is NOT enough on a symmetric drive.
- **The strong lever is the INPUT sign:** drive R with **opposite Reflect** on the horizontal X input (ParamBodyAngleX/ParamAngleX)
  -> correlation **-0.999** (anti-phase) = visually independent bounce. So: L Reflect=false, R Reflect=true on X, plus a small
  Radius/freq offset for texture. (Corrects the pass-1 recipe which credited the pendulum number alone.)
- **BLOCKED on Rem's rig:** Rem exposes a SINGLE `ParamBreast` (no ParamBreastL/R deformers). True L/R independence needs a
  Cubism Editor rig edit (split the breast art into L/R deformers) before any physics change can express it. Until then,
  only the single-axis bounce tuning applies. Staged: `rem_physics_breast_bounce_REF.json` (tuned single + L/R template).

## Sources
- S12 (Wayline jiggle), S11 (VRMSpringBone), S05/S07 (Live2D physics dials) — qualitative basis now quantified.
- Generated math (this finding) — license-free; reproducible via jiggle_sim.py.

## Related
[[06_new_research_bouncy_secondary_physics]] [[08_new_research_audio2motion_smoothmath]] [[metrics_and_thresholds]] [[SUMMARY_FOR_RouterAgent]] [[02_what_worked_what_failed]] [[09_model_ingestion_20260626]] [[08-decoding-parameter-control]] [[07_new_research_animation_principles_idle]]
