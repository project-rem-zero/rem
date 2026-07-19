---
title: Finding 01 - Consolidated prior project work (digest)
project: rem
kb: motion_research
---

# Finding 01 - Consolidated prior project work (digest)

_Pass 1 - 2026-06-26. One-page digest of all prior motion reports on rick. Sources are the reports themselves._

## A. Smoothness metrics study (`~/work/motion_metrics/out/motion_metrics_report.md`)
- Measures Rem arm motion ANALYTICALLY from .motion3.json curves @60fps (ground truth, no noise).
- Established the metric set + that min-jerk model + Rem own idles are the HARD targets, MekaHime optical-flow is a SOFT reference.
- BEFORE->AFTER smoothing snapshot: arm jerk_rms max 15,130 -> 4,861 mean; LDLJ-V -14.2 -> -11.9; integrated sq jerk 1.28e9 -> 1.85e8.

## B. Snappiness gold standard (`~/work/snappiness/SNAPPINESS_REPORT.md`)
- Built numeric snap gold standard from 7 official Live2D sample models (66 motions, 297 arm curves, 58 gestures).
- KEY INSIGHT: raw jerk_rms + max_framedelta detect snap; dimensionless LDLJ-V/SPARC miss it (see metrics doc).
- ARM snap threshold jerk_rms <= 10,684, max_framedelta <= 3.04. Smooth band pro p50-p75 = jerk 671-4,055.
- Rem current: 26 arm-moving gestures, 5 FAIL (bikkuri 6.1x, kurushimu 3.0x, ikaru 2.9x, tameiki02 1.6x, unazuku02 1.4x), 21 PASS, all 4 idles PASS.
- Snap is on forearm/hand keys making a near-instant move. Re-validate via `~/work/snappiness/revalidate.sh`.

## C. Pro-curve transplant + physics tune + tracking tools (`~/work/motion_transplant/REPORT.md`)
- TASK1 tracking tools: only MediaPipe (Apache-2.0) + OpenSeeFace (BSD-2) run headless CPU from a video file. No off-the-shelf
  video->motion3.json baker. VTube Studio/VSeeFace/nizima LIVE are GUI apps needing webcam/phone (not headless Linux).
- TASK2 transplant: retargeted pro idles/gestures onto Rem by param name. AFTER idles deliver ~3-4x more movement AND lower
  dimensionless jerk (LDLJ-V -20.7 -> -13..-16). Adopt rem_idle_haru (rich) + rem_idle_mao (calm). Gestures need light hand-finishing.
- TASK3 physics: cannot 1:1 transplant settings blocks (output IDs model-specific); ported pro TUNING constants onto Rem own structure.
  rem_physics_natural (Hiyori profile): Weight x1.25 floor50 cap100 -> ~63; Radius x1.20 cap15 -> ~10.8; Mobility -0.04 floor0.85 -> ~0.902.
  Result vs BEFORE: total move 2.745 -> 3.65 (+33%), hairFront jerk 51.1 -> 42.2 (smoother), hair lag ~0.57s kept, skirt ptp +79%, no explosion.
  GAP: Rem physics has almost no ParamAngleY driver -> nods do not swing hair (add AngleY inputs weight ~40-50 to hair-front/side).

## D. Multi-point tracking + reference mimicry (`~/work/motion_metrics/out/motion_tracking_report.md`)
- The "50-60 motion values" memory is real: Rem ORIGINAL-rig gestures animate 130 curves, 54-71 actively moving (bikkuri 71, egao 63, nod 54).
- Rem NEW idles are ~10x too sparse: only 8 curves, 6 active (head X/Y/Z + body X/Z + breath). Arms literally flat (0 motion).
- Frequency is already CORRECT: idle base sway 0.06-0.12 Hz, breath ~0.2 Hz; all reference idle/companion clips 0.04-0.18 Hz. Do NOT speed up.
- Missing ingredient = sympathetic LAGGED secondary motion. In Rem own gestures hair/ribbon/cloth lag head 30-120 ms at 15-50% of head amplitude.
- Co-movement examples (egao): chest/stomach ribbon lag head ~117 ms; AngleZ ~83 ms; forearm/hand ~33-50 ms (corr 0.92-0.96).
  bikkuri (big throw): shoulder ~117 ms, forearm ~270 ms, hands ~320 ms (deliberate whip).

## E. MekaHime / Amika motion signature (`~/ai-character/staged/avatar/MOTION_STUDY_FINDINGS.md`)
- corr(whole-frame motion, voice RMS) ~ ZERO (median +0.03). She does NOT move proportionally to loudness.
- Motion is CONTINUOUS, amplitude set by EMOTIONAL REGISTER (calm 0.3-1.3 flow units vs hype/roast 2.6-5.8 ~ 3-6x), roughly constant within an utterance.
- Dominant freq ~0.04-0.10 Hz base sway + 0.16-0.26 Hz bursts (head bobs ~1/5s). 71% of motion upper-frame, head+hair dominate, torso quiet.
- Eye open<->closed transitions ~130-200 ms fast crossfade. Hair (twin-tails/ahoge) lags head sway (spring-bone-like).
- IMPLICATION for Rem: drive gross body motion by discourse/emotion gain (not instantaneous TTS RMS); voice envelope drives only mouth + small syllable nods.

## F. v2/v3 motion-fix lineage (from script headers + live backups .bak.smooth / .bak.v2 / .bak.v3)
- smooth (phase1): monotone Fritsch-Carlson re-author of continuous params.
- v2: oneshot/loop authoring + fades.
- v3 (smooth_gestures_v3.py): restore discrete sprite/selector params to stepped + time-stretch to hit jerk target (k=(jerk/6000)^(1/3), cap 2x).
- idle_enrich.py took idle from 6 active params -> ~28 (the "6->28" enrichment). scale_idle.py affine-scaled amplitudes.

## Related
[[04_reference_project_data]] [[07_new_research_animation_principles_idle]] [[08_new_research_audio2motion_smoothmath]] [[techniques]] [[SUMMARY_FOR_RouterAgent]] [[02_what_worked_what_failed]] [[metrics_and_thresholds]] [[rem/motion_research_db/INDEX]]
