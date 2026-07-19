---
title: corpus_v2 percentiles (pass 2, 2026-06-26)
project: rem
kb: motion_research
---

# corpus_v2 percentiles (pass 2, 2026-06-26)
Extended corpus (`~/work/snappiness/data/corpus_v2.csv`, 1382 rows, license-tagged). Clean-humanoid set = 7 SDK pros + Haru Greeter.

## Clean-humanoid percentiles (jerk_rms / max_framedelta)
| group | jr p10 | jr p50 | jr p75 | jr p90 | jr p95 | fd p90 | fd p95 |
|---|---|---|---|---|---|---|---|
| HEAD | 140 | 1436 | 4463 | 8119 | 17293 | 3.06 | 3.89 |
| BODY | 64 | 453 | 1767 | 5129 | 9646 | 1.49 | 2.32 |
| ARM | 35 | 429 | 2667 | 6339 | 11597 | 2.48 | 3.16 |

**The pass-1 `gold_standard.csv` thresholds still hold** (ARM jerk_rms snap line 10684 ~ p90-p95 band; ARM pp_p90 6339 == corpus_v2 ARM p90 6339). Adding Haru Greeter (ARM jerk p95 = 292, the smoothest donor) does NOT raise the bar -> thresholds are robust. No change to gold_standard.csv; this file is the augmented reference.

## Related
[[09_model_ingestion_20260626]] [[02_flatness_diagnosis]] [[auto-80f4f132a1]] [[04_reference_project_data]] [[VC2_BETTER_SOURCE_2026-06-28]] [[EXP_D_E_RESULTS]] [[metrics_and_thresholds]] [[NEXTROUND_clipsfinal_2026-06-28]]
