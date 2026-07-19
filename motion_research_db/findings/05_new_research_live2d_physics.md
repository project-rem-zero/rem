---
title: 'Finding 05 - NEW research: Live2D physics3.json tuning best practices'
project: rem
kb: motion_research
---

# Finding 05 - NEW research: Live2D physics3.json tuning best practices

_Pass 1 - 2026-06-26. Sources: S05 (Live2D official manual), S06 (official tutorial), S07 (VTuber Model Commissions)._

## The physics3.json model (how a setting flows)
DRIVER param (e.g. ParamAngleX/Z, ParamBodyAngleX/Z) -> Input (type + weight/influence) -> pendulum chain
(Vertices with Mobility / Delay / Acceleration / Radius) -> Output param (e.g. ParamHairFront) with a Scale + weight.
The OUTPUT param IDs are model-specific, which is why settings blocks cannot be copied across rigs -- only the numeric constants transplant.

## Setting-by-setting (official manual, S05)
- **Input type + Influence/Weight**: what drives the swing and how strongly. Low influence = minimal swing, high = pronounced. Relative scale per param.
- **Output Scale**: multiplier on swing magnitude. < 1.0 reduces, > 1.0 increases. Avoid excessive values that cause parameter overflow.
- **Output Influence/Weight**: when the SAME param is output by multiple physics groups, total across all groups must NOT exceed 100% or motion gets jerky.
- **Output Maximum (%)**: how much of the 0..max range the output uses; aim ~100% via the auto-adjust tool.
- **Duration** (physical model): swing SPEED. Smaller = quicker swing, larger = slower pendulum. Does not change range.
- **Reaction time = Mobility**: responsiveness to input. 1 = equal, > 1 more agile, < 1 less agile.
- **Speed of convergence = Delay (damping)**: how fast the swing subsides. 1 = equal, > 1 settles faster, < 1 slower. THE stability knob.
- **Ease of swinging**: swing amplitude from a given input. Recommended range **0.7 to 0.99**. Larger = pronounced swing from minimal input.
- **Multi-stage pendulum presets**: Hair 2-step / 3-step / 10-step / 20-step. Each stage needs a matching output param with its own pendulum number.
  For ~10-stage skinning, scale factor around **20** works well.

## Community policy (S07 - the qualitative envelope)
- **Damping is the single most important stability setting.** Low damping -> endless wobble; high damping -> snappy but stable.
- Per-region defaults: **Hair = medium strength + high damping**; **Accessories = low strength + very high damping**; **Clothing = conservative, avoid full-body physics unless needed**.
- Delay adds a slight lag input->movement = natural follow-through. Test physics inside OBS, not only VTube Studio (idle tests hide problems that appear during motion).
- "Live2D physics are not decoration -- they are engineering." Start conservative, test during movement.

## How this maps to Rem (what we already did + what to do)
- Our transplant tuned exactly these constants: Input Weight x1.25 (-> ~63, matches pro ~58-59), Radius x1.20 (-> ~10.8), Mobility -0.04 (-> ~0.902).
  That aligns with "medium hair strength" + keeping Mobility near 0.9 (slightly less agile = more lag/follow-through).
- ACTION: treat **Speed-of-convergence (Delay)** as the primary stability dial when increasing bounce; keep **Ease-of-swinging 0.7-0.99**.
- ACTION: keep total per-param output weight <= 100% across groups (we have 10 settings / 25 outputs -- audit for overlaps).
- GAP (confirmed by manual): add a **ParamAngleY Input** (weight ~40-50) to hair-front + hair-side settings so up/down nods swing hair.

## Related
[[06_new_research_bouncy_secondary_physics]] [[07_new_research_animation_principles_idle]] [[SUMMARY_FOR_RouterAgent]] [[08_new_research_audio2motion_smoothmath]] [[04_reference_project_data]] [[10-persona-vector-drift-monitoring]] [[09_model_ingestion_20260626]] [[metrics_and_thresholds]]
