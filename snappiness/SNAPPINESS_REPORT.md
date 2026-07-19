# Rem Snappiness / Smoothness Gold-Standard + Validation
Host: ricksanchez (headless Linux, CPU) - Date: 2026-06-26
READ-ONLY on Rem live files (motion-v3 agent owns edits). Method matches `~/work/motion_metrics/smoothness.py` (`position_metrics` sampled @60fps).

## TL;DR
- Built a numeric **snappiness gold standard** from **7 official Live2D Cubism sample models** (Haru, Hiyori, Mao, Mark, Natori, Ren, Rice) = **66 motions, 297 moving arm param-curves across 58 gestures**.
- The operative "snap" signal is **raw `jerk_rms` + `max_framedelta`** (NOT the dimensionless LDLJ-V/SPARC). LDLJ-V passes Rem everywhere because it normalizes out amplitude; the visible snap is high-frequency raw jerk. The jerk_rms comparison is valid because Rem arm value-scales statistically match the pro corpus (median arm param range 9.0 vs pro 7.0; p90 ~29 vs ~30).
- **Recommended ARM snap threshold: jerk_rms <= 10,684** (pro per-motion-worst p90) and **max_framedelta <= 3.04**. Smooth target band is the pro p50-p75: **jerk_rms ~671-4,055**, framedelta ~0.46-1.29.
- **Rem result: 26 arm-moving gestures, 5 FAIL, 21 PASS.** Worst offenders: `act_bikkuri` (6.1x over), `act_kurushimu` (3.0x), `act_ikaru` (2.9x), `act_tameiki02` (1.6x), `act_unazuku02` (1.4x).

## 1. Gold-standard band (per group, from pro corpus)
Snap threshold = p90 of pro per-motion-worst param (i.e. above this, the gesture is snappier than 90% of pro gestures). `*` = primary group for "snap".

| group | metric | pro p50 (smooth) | pro p75 | SNAP THR (p90) | strict (p95) | direction |
|---|---|---|---|---|---|---|
| ARM* | jerk_rms | 671 | 4,055 | **10,684** | 23,248 | higher = snappier |
| ARM* | max_framedelta | 0.46 | 1.29 | **3.04** | 4.80 | higher = snappier |
| ARM | ldlj_v | -14.4 | - | -18.6 (fail below) | -19.x | less neg = smoother |
| ARM | sparc | -3.34 | - | -11.4 (fail below) | - | less neg = smoother |
| BODY | jerk_rms | 1,160 | - | 9,670 | - | higher = snappier |
| BODY | max_framedelta | 0.53 | - | 2.21 | - | higher = snappier |
| HEAD | jerk_rms | 4,200 | - | 18,200 | - | higher = snappier |
| HEAD | max_framedelta | 1.95 | - | 4.19 | - | higher = snappier |

Note on LDLJ-V/SPARC: dimensionless and cross-rig valid, but they PASS all Rem gestures (Rem ldlj_v -10..-15, all >= -18.6 threshold). They reward "smooth per unit amplitude" and miss raw snap. Use them as a secondary cross-rig sanity check; the PASS/FAIL verdict is driven by jerk_rms + max_framedelta.

## 2. Rem validation scorecard (ARM, current live files measured @ mtime 2026-06-26T20:23-24)
VERDICT FAIL = exceeds jerk_rms OR max_framedelta OR ldlj_v gold line.

| gesture | VERDICT | jerk_rms | thr | framedelta | thr | ldlj_v |
|---|---|---|---|---|---|---|
| act_bikkuri | **FAIL** | 65,661 | 10,684 | 5.87 | 3.04 | -11.6 (ok) |
| act_kurushimu | **FAIL** | 31,696 | 10,684 | 5.48 | 3.04 | -12.7 (ok) |
| act_ikaru | **FAIL** | 31,111 | 10,684 | 5.48 | 3.04 | -12.7 (ok) |
| act_tameiki02 | **FAIL** | 16,882 | 10,684 | 5.48 | 3.04 | -14.8 (ok) |
| act_unazuku02 | **FAIL** | 14,651 | 10,684 | 2.85 (ok) | 3.04 | -13.9 (ok) |
| act_egao02 | PASS | 8,756 | 10,684 | 2.86 | 3.04 | -10.5 |
| act_nayamu | PASS | 8,756 | | 2.86 | | |
| act_zerokara | PASS | 5,953 | | 1.50 | | |
| act_tameiki | PASS | 4,038 | | 1.02 | | |
| (17 more) | PASS | <3,000 | | <1.7 | | |
| all 4 idles | PASS | <20 | | <0.03 | | |

Full machine-readable: `data/rem_validation.csv`.

## 3. Concrete apply-targets (ranked worst-first) - for the motion-v3 agent
Target: bring worst-arm-param jerk_rms under 10,684 (hard pass) - ideally toward pro p75 ~4,055 - and max_framedelta under 3.04. The dominant fix is the same in every case: the snap is on the **forearm/hand** params making a near-instant move; lengthen the ease (more frames / Bezier ease-in-out on the fast keyframes) and/or cap peak velocity. Per-param culprits (the curves to ease):

1. **act_bikkuri** (6.1x) - dur 0.67s, very short startle.
   - ParamForeArmR3 jerk 65,661 fd 5.86 vel_peak 347 (range 36) -> ease to jerk <10k (~6x), cut peak vel ~2.5x
   - ParamForeArmL3 jerk 56,168 fd 5.38 ; ParamHandLL345 28,031 ; ParamHandRR345 27,522
   - Fix: stretch the 0.67s pop to >=1.0s OR add ease-in/out Bezier on the forearm/hand snap keys.
2. **act_kurushimu** (3.0x) - dur 1.0s.
   - ParamHandL 31,696 / ParamHandR 29,689 (hand clench snap) ; ParamForeArmR2 fd 5.48 vel 329 (range 66 - biggest swing)
   - Fix: ease hand-clench keys; soften ForeArm2 peak velocity (range 66 over 1s is the framedelta driver).
3. **act_ikaru** (2.9x) - dur 1.0s (matches the brief's "~31000 -> need lower" exactly).
   - ParamHandL 31,111 / ParamHandR 28,979 ; ParamForeArmR2 fd 5.48 ; ParamForeArmL2 fd 4.55
   - Fix: same forearm/hand ease. Brief's illustrative "<5000" = pro ~p77; the data-driven hard line is <10,684, smooth goal <4,055.
4. **act_tameiki02** (1.6x) - dur 2.0s.
   - ParamForeArmR2 16,882 fd 5.48 ; ParamForeArmL2 13,349 fd 4.55 -> ease the two forearm2 curves; rest already pass.
5. **act_unazuku02** (1.4x) - dur 1.5s.
   - ParamUpperArmBR 14,651 / ParamShoulder 14,153 / ParamUpperArmBL 13,426 -> shoulder+upperarm cluster; ease these three.

Machine-readable targets: `data/apply_targets.json`, per-param drilldown: `data/drilldown.json`.

## 4. Plots
- `plots/1_gold_distribution.png` - pro arm jerk_rms distribution with p50/p75/p90 lines + Rem failing gestures overlaid.
- `plots/2_rem_jerk_scorecard.png` - every Rem gesture's arm jerk_rms vs thresholds (red=FAIL).
- `plots/3_rem_framedelta_scorecard.png` - max single-frame arm jump per gesture vs threshold.

## 5. Re-runnable validation
`bash ~/work/snappiness/revalidate.sh` re-measures the live Rem files, rebuilds the gold standard, re-scores, and regenerates plots. After v3 applies fixes, re-run and confirm the 5 FAIL rows flip to PASS in `data/rem_validation.csv`.

## Sources & licenses
- Models: official **Live2D Cubism Web Samples** (github.com/Live2D/CubismWebSamples, Samples/Resources/): Haru, Hiyori, Mao, Mark, Natori, Ren, Rice. Wanko excluded (dog rig, no standard humanoid params). License: Live2D sample / Free Material data - personal/learning/testing use only; commercial use & redistribution restricted by Live2D terms. We measured only NUMERIC CURVE METRICS for a personal-use quality bar.
- Metric definitions: SPARC & LDLJ-V from Balasubramanian et al. 2015 (IEEE TBME) / Melendez-Calderon, ref impl github.com/siva82kb/smoothness; jerk_rms & max_framedelta are scale-dependent diagnostics from `~/work/motion_metrics/smoothness.py`.

## Files
- Report: `~/work/snappiness/SNAPPINESS_REPORT.md`
- Gold standard: `data/gold_standard.csv` / `.json`
- Corpus (all 3063 per-param rows): `data/corpus.csv`
- Rem validation: `data/rem_validation.csv`
- Apply targets / drilldown: `data/apply_targets.json`, `data/drilldown.json`
- Scripts: `measure_corpus.py`, `analyze.py`, `drilldown.py`, `plots.py`, `revalidate.sh`
