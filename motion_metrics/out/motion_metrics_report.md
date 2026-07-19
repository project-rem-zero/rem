# Rem arm/body motion smoothness - metrics report
_Generated 2026-06-26T19:28:26 by ~/work/motion_metrics/compare.py_

TL;DR: Rem's per-gesture arm motion is measured ANALYTICALLY from the .motion3.json
curves (ground truth). The minimum-jerk model + Rem's own idle motions are the HARD
smoothness targets; MekaHime optical-flow is a soft corroborating reference (camera
noise + larger amplitude make her flow look rougher than she truly is).

## 1. Rem analytic arm-motion smoothness (param-curve gold standard)

Sampled .motion3.json Bezier/linear/stepped curves @ 60 fps.
Arm params: ParamArmL, ParamArmR, ParamForeArmL, ParamForeArmR, ParamUpperArmL, ParamUpperArmR, ParamHandL, ParamHandR.
Only params moving > 0.5 units are counted per gesture.

- BEFORE tag `baseline` measured 2026-06-26T19:06:28 (pre-smoothing snapshot)
- AFTER  tag `current` measured 2026-06-26T19:12:36 (current/in-progress)

| metric | BEFORE median | AFTER median | BEFORE mean | AFTER mean |
|---|---:|---:|---:|---:|
| SPARC (arm mean) - less neg = smoother | -2.379 | -2.051 | -2.349 | -2.252 |
| LDLJ-V (arm mean) - less neg = smoother | -13.445 | -10.120 | -14.245 | -11.922 |
| jerk_rms (arm max) - lower = smoother | 8058.765 | 1402.986 | 15129.707 | 4861.276 |
| max frame-delta (arm max) - the 'snap' | 0.681 | 0.845 | 1.030 | 1.142 |
| integrated sq jerk (sum) | 265071282.049 | 7949836.042 | 1275730658.000 | 185195203.600 |

### Per-gesture scorecard (AFTER / current state, sorted by snap)

| gesture | dur | arm SPARC mean | SPARC worst | LDLJ-V mean | jerk_rms max | max framedelta | mtime |
|---|--:|--:|--:|--:|--:|--:|--|
| act_ikaru | 1.00 | -2.729 | -2.901 | -9.774 | 22105 | 3.720 | 19:09:53 |
| act_kurushimu | 1.00 | -1.882 | -2.032 | -9.949 | 21587 | 3.652 | 19:09:53 |
| act_unazuku02 | 1.50 | -3.121 | -4.257 | -10.781 | 4001 | 1.744 | 19:09:53 |
| act_tameiki02 | 2.00 | -3.097 | -4.086 | -13.329 | 7835 | 1.178 | 14:33:53 |
| act_egao02 | 1.00 | -1.988 | -2.117 | -9.052 | 2786 | 1.144 | 19:09:53 |
| act_nayamu | 1.00 | -1.981 | -2.118 | -9.029 | 2776 | 1.144 | 19:09:53 |
| act_suneru | 2.00 | -1.647 | -1.655 | -8.683 | 1101 | 1.116 | 19:09:53 |
| act_hohoemu | 2.00 | -1.634 | -1.634 | -8.879 | 877 | 0.845 | 19:09:53 |
| act_unazuku | 1.67 | -2.510 | -2.833 | -9.643 | 1403 | 0.760 | 19:09:53 |
| act_egao | 1.33 | -1.942 | -2.177 | -10.120 | 1315 | 0.750 | 19:09:53 |
| act_tameiki | 2.00 | -2.051 | -2.086 | -11.404 | 1000 | 0.669 | 19:09:53 |
| act_zerokara | 1.37 | -1.890 | -2.012 | -13.445 | 5858 | 0.376 | 14:33:53 |
| act_normal02_w | 4.00 | -2.436 | -2.436 | -18.246 | 92 | 0.008 | 14:33:53 |
| act_normal03_w | 4.00 | -2.436 | -2.436 | -18.246 | 92 | 0.008 | 14:33:53 |
| act_normal_w | 4.00 | -2.436 | -2.436 | -18.246 | 92 | 0.008 | 14:33:53 |

## 2. Cross-model optical-flow comparison (identical pipeline)

Farneback dense flow on body ROI [0.28, 0.9], 3.0s windows,
speed = mean flow magnitude. SAME pipeline on Rem-rendered video and MekaHime clips.

- MekaHime: 50 clips, 1051 windows
- Rem-rendered: 6 clips, 12 windows

| metric (window median) | Rem-rendered | MekaHime |
|---|---:|---:|
| sparc | -2.315 | -3.083 |
| ldlj_v | -13.873 | -14.852 |
| jerk_rms | 32.577 | 198.030 |
| vel_mean | 0.100 | 0.831 |
| max_framedelta | 0.461 | 1.892 |

CAVEAT: MekaHime is REAL camera footage (vel_mean ~0.83, ~8x
Rem-rendered's ~0.10) with compression/lighting noise that inflates
apparent roughness. Rem-rendered scores 'smoother' on flow mainly because it barely moves.
So absolute flow-SPARC is NOT a usable hard target; use sections 1 & 3.

## 3. Reference smoothness anchors (the HARD targets)

Minimum-jerk model: natural limb motion follows x(t)=A(10t^3-15t^4+6t^5), which
MINIMIZES integrated squared jerk (Flash & Hogan 1985). Its scores @60fps are the
theoretical 'maximally smooth' single-gesture anchor:

| reference | SPARC | LDLJ-V | max framedelta |
|---|--:|--:|--:|
| min-jerk 1.0s amp20 | -1.401 | -5.288 | 0.625 |
| min-jerk 1.5s amp20 | -1.396 | -5.299 | 0.417 |
| min-jerk 2.0s amp15 | -1.400 | -5.305 | 0.234 |
| Rem idle act_normal_w (in-engine ref) | -2.436 | -18.246 | 0.0083 |

## 4. Targets for the smoothing agent + gestures still failing

HARD per-gesture arm targets (analytic param curves @60fps):
- max frame-delta < 0.5 units (the literal snap; idle ~0.008, min-jerk ~0.3)
- jerk_rms (max arm param) < 2000 (egao already ~1300; idle ~90)
- arm SPARC mean >= -1.9, SPARC worst >= -2.3 (min-jerk optimum ~ -1.4..-1.6)
- integrated squared jerk: flag any gesture > 5e7

Gestures STILL exceeding targets (current state): 15 of 15

| gesture | mtime | failing metrics |
|---|--|--|
| act_ikaru | 19:09:53 | framedelta 3.72; jerk_rms 22105; SPARC_worst -2.90 |
| act_tameiki02 | 14:33:53 | framedelta 1.18; jerk_rms 7835; SPARC_worst -4.09 |
| act_unazuku02 | 19:09:53 | framedelta 1.74; jerk_rms 4001; SPARC_worst -4.26 |
| act_egao02 | 19:09:53 | framedelta 1.14; jerk_rms 2786 |
| act_kurushimu | 19:09:53 | framedelta 3.65; jerk_rms 21587 |
| act_nayamu | 19:09:53 | framedelta 1.14; jerk_rms 2776 |
| act_unazuku | 19:09:53 | framedelta 0.76; SPARC_worst -2.83 |
| act_egao | 19:09:53 | framedelta 0.75 |
| act_hohoemu | 19:09:53 | framedelta 0.85 |
| act_normal02_w | 14:33:53 | SPARC_worst -2.44 |
| act_normal03_w | 14:33:53 | SPARC_worst -2.44 |
| act_normal_w | 14:33:53 | SPARC_worst -2.44 |
| act_suneru | 19:09:53 | framedelta 1.12 |
| act_tameiki | 19:09:53 | framedelta 0.67 |
| act_zerokara | 14:33:53 | jerk_rms 5858 |

## 5. Research basis & metric selection (citations)

Why these metrics capture 'snapping':
- Minimum-jerk model (Flash & Hogan 1985, J Neurosci 5(7):1688) - voluntary limb
  movement minimizes integrated squared JERK (3rd deriv of position). Lower jerk =
  more natural; snapping = jerk spikes. Primary physical anchor.
- Velocity/acceleration profile - natural reaches have a smooth bell-shaped velocity
  curve; snapping shows velocity spikes / acceleration discontinuities.
- max frame-delta - largest single-frame param change; most literal measure of a
  visible snap at render time.
- SPARC, Spectral Arc Length (Balasubramanian et al. 2015, IEEE TBME 62(4):1089;
  Balasubramanian et al. 2012, J NeuroEng Rehab 9:44) - arc length of normalized
  Fourier magnitude spectrum of the speed profile; dimensionless, amplitude-
  independent, lowest coefficient of variation of common metrics. Less neg = smoother.
- LDLJ-V, Log Dimensionless Jerk velocity-based (Balasubramanian 2015; ref impl
  github.com/siva82kb/smoothness) - dimensionless, amplitude+duration-normalized jerk.
  NOTE: misbehaves for very-low-amplitude long-duration motion (idle sway), so we
  weight SPARC + max-framedelta + raw jerk for cross-type comparison.
- VTuber/animation tooling judges motion by velocity-curve continuity / easing; abrupt
  keyframe transitions (linear/stepped segments, large inter-key jumps) create the
  high-frequency content that SPARC and jerk detect.

Methodology (cross-model): Rem = analytic from curves (no measurement noise). MekaHime
has no accessible rig, so motion is estimated via dense optical flow on video, which
carries a noise floor + larger amplitude that inflates apparent roughness; hence flow
SPARC is a SOFT reference and the HARD targets come from the minimum-jerk model + Rem's
own idle motions. Prior study (MOTION_STUDY_FINDINGS.md, mekahime study_out) established
MekaHime's signature: slow continuous low-frequency sway (~0.04-0.10 Hz), body-as-unit,
emotion-driven amplitude - high TRUE smoothness with continuous motion (the qualitative goal).

## 6. Re-running this measurement (prove the 'after')

```
ssh ricksanchez
cd ~/work/motion_metrics
# after the smoothing agent finishes editing the motion files:
~/pw/bin/python3 measure_rem.py --tag after --fs 60
~/pw/bin/python3 compare.py --before baseline --after after
# (optional) re-render + re-flow Rem for the cross-model view:
~/pw/bin/python3 ~/run_harness_video.py
~/pw/bin/python3 measure_videos.py --glob '/home/redzeplin/rem_gesture_videos/0[1-6]_*.mp4' --tag rem_rendered
```