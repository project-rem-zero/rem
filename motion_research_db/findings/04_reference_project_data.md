---
title: Finding 04 - Reference-project + pro-model measured data
project: rem
kb: motion_research
---

# Finding 04 - Reference-project + pro-model measured data

_Pass 1 - 2026-06-26. The measured numbers we mimic. Sources: motion_tracking_report.md, snappiness, MekaHime study._

## Rem own gold-standard gestures (ground truth, the rich multi-point overlay)
| gesture | dur | curves | active(>1e-4) | regions moving |
|---|--:|--:|--:|---|
| act_bikkuri (surprise) | 0.67s | 130 | 71 | arm, ribbon, head, hair, body, brow, eye, mouth |
| act_egao (smile) | 1.33s | 130 | 63 | ribbon, arm, head, hair, body, eye, mouth |
| act_unazuku (nod) | 1.67s | 130 | 54 | ribbon, arm, hair, head, body, eye, mouth |

Example amplitudes inside act_egao (Live2D units): Head AngleZ 28.1, AngleY 20.2, AngleX 7.7;
Hair HairSide02 7.7, HairBack04 8.0, HairFront03 6.0 (hair ~ 15-30% of head AngleZ); Ribbon BxSleeveL 39,
Bxhairornament 16, BxRibon01 11; Body BodyAngleX 6, Breast 36, Shoulder 14.
Co-movement: chest/stomach ribbon lag head ~117 ms; AngleZ ~83 ms; forearm/hand ~33-50 ms (corr 0.92-0.96).

## Rem current idles (the sparse problem)
| idle | dur | active params | arms | dom freq |
|---|--:|--:|--:|---|
| rem_idle_sway | 9s | 6 | 0 | AngleZ 0.059 Hz, AngleX 0.12 Hz |
| rem_idle_rest | 6s | 6 | 0 | ~0.12-0.23 Hz |
| rem_idle_onehand | 10s | 6 | 0 | AngleZ 0.059 Hz |
Motion is smooth, frequency right; only head+body+breath move. Arms flat. No hair/ribbon/cloth.

## Reference clips tracked (dense-flow grid, frequencies + spatial distribution are the usable signal)
| tag | source | dur | dom freq | RMS speed | distribution | hair-lag |
|---|---|--:|--:|--:|---|---|
| ref_hiyori | Live2D sample (Milk) youtu.be/GHa2cJvGaOc | 23s | 0.059 Hz | 0.13 | face only, rigid | ~0 (block) |
| ref_showcase | Faf 2.0 Live2D Rigging Showcase youtu.be/E_0mOHPDWE8 | 133s | 0.073 Hz | 1.58 | even, hair side 0.55 | ~67 ms |
| ref_vtuber | 2wintails Live2D showcase youtu.be/ZVozdNkLA0E | 43s | 0.66 Hz | 0.55 | talking head | none strong |
| ref_companion | Build Your Perfect AI Companion youtu.be/A6xzpdJAIl8 | 268s | 0.055 Hz | 0.66 | mid+bottom, 61/64 cells active | ~133 ms |
| mh_0001/04/07 | MekaHime capture clips | 25-52s | 0.015-0.18 Hz | 3.9-6.3 | all bands, 64/64 active | n/a (real cam) |

## Convergent findings (what "alive" looks like, numerically)
- FREQUENCY: idle/companion clips cluster 0.04-0.18 Hz; only talking jumps to 0.66 Hz. Rem idle already in band.
- SPATIAL: good idles spread motion across the whole figure (companion lights 61/64 cells, mid/bottom-weighted: torso+hands+hair). Rem is head-only.
- RICHNESS: Rem idles move ~6 signals, Rem gestures 54-71, references 25-64 of 64 grid cells. Idles are the outlier.
- LAG: references show hair lag head 67 ms (showcase) / 133 ms (companion); Rem own gestures 33-120 ms. This lag is what reads as alive.

## Pro physics profiles measured (vs Rem before)
| metric | Rem before | Hiyori | Mao |
|---|--:|--:|--:|
| Input Weight (mean) | 46.6 | 58.8 | 58.1 |
| Pendulum Radius (mean) | ~9 | 10.5 | 7.7 |
| Mobility (mean) | 0.942 | 0.90 | 0.97 |
| AngleY driver | almost none | present | present |

## Related
[[01_consolidated_prior_work]] [[07_new_research_animation_principles_idle]] [[08_new_research_audio2motion_smoothmath]] [[06-rem-vs-mekahime-gaps-measured]] [[SUMMARY_FOR_RouterAgent]] [[09_model_ingestion_20260626]] [[metrics_and_thresholds]] [[02_what_worked_what_failed]]
