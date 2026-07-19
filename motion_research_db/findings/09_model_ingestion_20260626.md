---
title: 09 — Model ingestion + translation test (pass 2)
project: rem
kb: motion_research
---

# 09 — Model ingestion + translation test (pass 2)
_Pass 2 — 2026-06-26. Ingested 3 new models; tested which curves translate onto Rem._

## Sources / models ingested (license noted)
| model | source | license | format | what it adds |
|---|---|---|---|---|
| **Haru Greeter t03** | guansss/pixi-live2d-display (mirror of official Live2D Haru Greeter) | **Live2D Free Material License** (ship-OK) | moc3 + 5 motion3 + physics3 | richer/cleaner pro idle + gestures; superset of SDK Haru |
| **Senko (Senko_Normals)** | Eikanya/Live2d-model | community fan model — **research/measurement ONLY, do NOT ship** | moc3 + 4 motion3 + physics3 (12 settings / 162 outputs) | very rich multi-stage + L/R-independent hair/tail/ear physics; livelier head idle |
| **Wanko** | Live2D CubismWebSamples (already on disk, was excluded) | Live2D sample license | motion3 + physics3 | non-humanoid (dog) tail/ear physics reference; very controlled multi-stage chain |

Corpus measured to `~/work/snappiness/data/corpus_v2.csv` (1382 rows, license-tagged). Tooling: `measure_corpus_v2.py`.

## Statistical bar (did the gold standard move?)
Clean-humanoid set (7 SDK pros + Haru Greeter): ARM jerk_rms p90=6339, p95=11597; HEAD p90=8119; BODY p90=5129.
**Essentially identical to the pass-1 gold_standard.csv** (ARM pp_p90 was 6339). Haru Greeter is *exceptionally smooth*
(ARM jerk_rms p95 = **292**, the lowest in the corpus) so it does not raise the bar — it CONFIRMS the existing
thresholds are robust and gives us a near-perfect transplant donor. (corpus_v2 percentile dump in metrics-reference note.)

## Translation test results (param-name overlap + value-scale + smoothness)
Rem param universe (130 params, observed safe ranges) cached at `~/work/motion_transplant/rem_param_universe.json`.

### Haru Greeter -> Rem
- **Head/Body/Eye/Breath/Hair-driver: TRANSLATES CLEANLY.** Shares ParamAngleX/Y/Z, ParamBodyAngleX/Y/Z,
  ParamEyeBallX/Y, ParamBreath, ParamBrowL/RAngle, ParamHairFront/Side/Back (as physics OUTPUTs).
- **Arms: INCOMPATIBLE.** Haru's arm rig = `ParamArmLA/LB/RA/RB` + `ParamHandAngleL/R` — Rem uses
  `ParamForeArmL/R(2/3)`, `ParamHandL/R`, `ParamUpperArm*`, `ParamShoulder*`. No name overlap -> arm gestures cannot retarget.
- **Breast: name mismatch.** Haru `ParamBustY` vs Rem `ParamBreast` (would need an explicit remap; not in idle anyway).
- **Idle hair/breath are NOT baked** in Haru Greeter (flat curves) — they come from its physics rig. Correct architecture:
  transplant head/body, let Rem's OWN physics generate hair/breath. This is the right way and what we staged.

**Applied (staged, clean license):**
- `rem_idle_harugreeter.motion3.json` — head sway AngleX/Z +/-5.5, AngleY +/-3, body +/-3.5, eye darts, synth breath.
  jerk_rms 54-174 (ideal), fd <=0.25, loop-closed. Method: affine value transform about mean (preserves pro bezier
  shape+timing) -> clamp to Rem range -> close loop. Script `retarget_idle.py`.
- `rem_gesture_hg_nod.motion3.json` (m05, 2s nod) + `rem_gesture_hg_look.motion3.json` (m07, 3.9s multi-axis look) —
  head+body+eye only, arms dropped, downscaled to Rem caps. Script `retarget_gesture.py`. All in-range, smooth.
- m15 REJECTED for direct use: AngleZ ptp 60 >> Rem safe AngleZ ~21 -> would need >3x downscale (kills the gesture).

### Senko -> Rem
- **Head/Body/Eye/Breath: translatable in principle** (shares ParamAngle*, ParamBodyAngle*, ParamBreath, ParamEyeBall*).
  Its idle head sway is livelier (AngleX/Y/Z ptp 20-23) and snappier (HEAD jerk p90 9362).
- **Hair/tail/ears: INCOMPATIBLE** (foreign names `Param_Angle_Rotation_*`, `ParamTail`, `ParamEarLeft/Right`,
  rig-specific multi-stage chains). No arm rig at all (has legs).
- **License blocks shipping**: Senko is a community/fan model. We use it as a PHYSICS-TECHNIQUE + statistics reference
  only; we do NOT stage Senko curves onto Rem. (If the livelier head feel is wanted, regenerate it license-clean per R7.)

### LESSONS LEARNED (pass 2)
- **The body/head param namespace is the portable layer; arm + secondary (hair/cloth) namespaces are NOT.** Every
  humanoid Cubism model shares ParamAngle*/ParamBodyAngle*/ParamEyeBall*/ParamBreath, so head/body idle+gesture transplant
  is reliable. Arm chains and hair params are author-specific -> expect INCOMPATIBLE there and plan to drive secondary
  motion via the target's OWN physics, not by copying curves.
- **Pick smooth donors.** Haru Greeter's curves are already at our ideal jerk band, so the transplant needs no
  re-smoothing — just amplitude normalization. Measure a donor's smoothness BEFORE transplanting.
- **Idles shouldn't bake hair/breath** — leave those to physics. Confirmed by how the pro Haru Greeter idle is authored.
- **Range-clamp against the TARGET's observed envelope, not the source's.** m15's 60-deg tilt proves a "good" pro curve
  can still be out-of-envelope for a different rig.

## Related
[[corpus_v2_percentiles]] [[04_reference_project_data]] [[model_comparison]] [[EXP_D_E_RESULTS]] [[SUMMARY_FOR_RouterAgent]] [[NEXTROUND_clipsfinal_2026-06-28]] [[rem/methodology_knowledge_db/sources/08-reproducibility-experiment-tracking]] [[local-emotion-perception-models]]
