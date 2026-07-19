---
title: Metrics + thresholds reference (the spine of the DB)
project: rem
kb: motion_research
---

# Metrics + thresholds reference (the spine of the DB)

_Pass 1 - 2026-06-26. What each metric measures, its blind spots, and the numeric pass/fail lines._
_Method: sample .motion3.json Bezier/linear/stepped curves @60fps, then `~/work/motion_metrics/smoothness.py`._

## The metric set

| metric | what it is | direction | catches snap? | use |
|---|---|---|---|---|
| `jerk_rms` | RMS of 3rd derivative of the param value series (scale-dependent) | lower=smoother | YES (primary) | PASS/FAIL on arm |
| `max_framedelta` | largest single-frame param change | lower=smoother | YES (the literal visible snap) | PASS/FAIL on arm |
| `integrated_sq_jerk` | sum of squared jerk over the gesture | lower=smoother | yes | flag > 5e7 |
| SPARC | spectral arc length of normalized speed spectrum; dimensionless, amplitude-independent | less neg=smoother | NO (normalizes out amplitude) | cross-rig sanity only |
| LDLJ-V | log dimensionless jerk (velocity-based); amplitude+duration normalized | less neg=smoother | NO (passes everything on Rem) | cross-rig sanity only |
| min-jerk model | x(t)=A(10t^3-15t^4+6t^5); theoretical max-smooth single gesture | reference anchor | - | the optimum to aim eases at |

## THE key metric lesson (do not relearn the hard way)
- **Raw `jerk_rms` + `max_framedelta` detect snap. Dimensionless SPARC/LDLJ-V MISS it.**
- LDLJ-V passes Rem everywhere (Rem ldlj_v -10..-15, all above the -18.6 fail line) because it normalizes out amplitude;
  the visible snap is high-frequency RAW jerk. The jerk_rms comparison is valid because Rem arm value-scales
  statistically match the pro corpus (median arm param range 9.0 vs pro 7.0; p90 ~29 vs ~30).
- => Pass/fail verdicts come from jerk_rms + max_framedelta. SPARC/LDLJ-V are secondary corroboration.

## Gold-standard band (from a 7-model pro Live2D corpus: Haru, Hiyori, Mao, Mark, Natori, Ren, Rice)
66 motions, 297 moving arm param-curves, 58 gestures. Snap threshold = p90 of pro per-motion-worst param.
Full machine-readable: `metrics-reference/gold_standard.csv`.

| group | metric | pro p50 (smooth) | pro p75 | SNAP THR (p90) | strict (p95) | direction |
|---|---|---|---|---|---|---|
| ARM* | jerk_rms | 671 | 4,055 | **10,684** | 23,248 | higher=snappier |
| ARM* | max_framedelta | 0.46 | 1.29 | **3.04** | 4.80 | higher=snappier |
| ARM | ldlj_v | -14.4 | - | -18.6 (fail below) | - | secondary |
| ARM | sparc | -3.34 | - | -11.4 (fail below) | - | secondary |
| BODY | jerk_rms | 1,160 | - | 9,670 | - | higher=snappier |
| BODY | max_framedelta | 0.53 | - | 2.21 | - | higher=snappier |
| HEAD | jerk_rms | 4,200 | - | 18,200 | - | higher=snappier |
| HEAD | max_framedelta | 1.95 | - | 4.19 | - | higher=snappier |

## Hard per-gesture ARM targets (the apply lines)
- `max_framedelta` < 3.04 hard (ideal < ~1.3; min-jerk ~0.3; idle ~0.008).
- `jerk_rms` (max arm param) < 10,684 hard; smooth goal < 4,055 (pro p75); ideal ~671 (pro p50). (Older stricter house line: < 2000.)
- `integrated_sq_jerk`: flag any gesture > 5e7.
- SPARC mean >= -1.9, SPARC worst >= -2.3 (min-jerk optimum ~ -1.4..-1.6) -- secondary check.

## Min-jerk reference scores @60fps (the theoretical "maximally smooth" anchor)
| reference | SPARC | LDLJ-V | max framedelta |
|---|--:|--:|--:|
| min-jerk 1.0s amp20 | -1.401 | -5.288 | 0.625 |
| min-jerk 1.5s amp20 | -1.396 | -5.299 | 0.417 |
| min-jerk 2.0s amp15 | -1.400 | -5.305 | 0.234 |
| Rem idle act_normal_w (in-engine ref) | -2.436 | -18.246 | 0.0083 |

## Physics-output metrics (for jiggle quality, from harness physics.evaluate per frame)
- `total move` = summed peak-to-peak amplitude of physics OUTPUT params (more = livelier).
- `ptp` per region (hairFront, breast, skirt) = peak-to-peak swing.
- `hair lag` = cross-correlation delay hair-vs-head (natural follow-through; Rem ~0.57 s).
- `jerk` (RMS 3rd deriv of output) LOWER = smoother (not jiggly/buzzy).
- `max abs` = explosion check (must stay well inside param range).
- OPEN: a dedicated "bounce quality" metric (overshoot count + settle time + no high-freq buzz) is still TODO -- see INDEX open Q8.

## Soft / not-usable-as-hard-target
- Optical-flow SPARC on rendered video: MekaHime is REAL camera footage (vel_mean ~0.83 vs Rem-rendered ~0.10) with
  compression/lighting noise that inflates roughness. Use frequency + spatial distribution from flow, NOT absolute amplitude.

## Citations
SPARC/LDLJ: Balasubramanian et al. 2015 IEEE TBME 62(4):1089 (S01); ref impl siva82kb/smoothness (S03).
Min-jerk: Flash and Hogan 1985 J Neurosci 5(7):1688 (S02). Dense flow: Farneback 2003 (S04).

## Related
[[techniques]] [[08_new_research_audio2motion_smoothmath]] [[04_reference_project_data]] [[01_consolidated_prior_work]] [[10_physics_bounce_numeric_envelope_20260626]] [[07_new_research_animation_principles_idle]] [[05_new_research_live2d_physics]] [[SUMMARY_FOR_RouterAgent]]
