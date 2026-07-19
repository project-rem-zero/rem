---
title: Benchmarking Against Prior Art — Pick Fair Baselines, Reproduce Honestly
project: rem
kb: methodology
tags:
- baselines
- benchmarking
- contamination
- fair-comparison
- mekahime-benchmark
---

# Benchmarking Against Prior Art — Pick Fair Baselines, Reproduce Honestly

- **Category/Tags:** benchmarking | baselines, fair-comparison, contamination, mekahime-benchmark
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
A number means nothing without a baseline. Good benchmarking means choosing a baseline that is genuinely comparable, reproducing its conditions fairly (same prompt format, decoding, scoring), and guarding against the silent inflation that comes from evaluating on data the system has effectively seen [S1][S2]. For a companion build the natural prior art is the best community/commercial reference (MekaHime/Amika) plus the project's own previous version — both must be measured the same way as the candidate.

## Key facts / findings
- **Specify the comparison fully.** A benchmark must fix prompt format, temperature, sampling strategy, and scoring methodology or variance swamps the signal [S2][S3].
- **Contamination inflates results.** Contaminated models beat clean baselines by an average **~10.8%**; on fresh problem variants top models can drop dramatically (e.g. <5% on newly released competition math). Prefer newly-released/proprietary/held-out eval items; verify eval items aren't in training data [S1][S4][S2].
- **Contamination propagates** through derived datasets (lineage leakage), so "it's a standard benchmark" is not a safety guarantee [S5][S1].
- **Match capability/compute** when comparing models, and **measure the candidate and the baseline with the identical harness** — a different metric or clip set on each side is not a comparison [S3][internal: ablation entry 03].
- **Beware home-field and apples-to-oranges:** a candidate trained/tuned on the eval's own distribution will look better for reasons unrelated to quality.

## How it applies to Rem
- The **MekaHime benchmark is built in**: voice passes are scored against her measured prosody (`~/mekahime/prosody_results.json`, ~15-18 ST) and motion against her optical-flow register swing — the candidate, the live version, and the prior art all go through the same `eval_pass.sh` / `revalidate.sh` [internal: emotion_knowledge_db/entries/06, voice_eval, snappiness].
- **Fairness fix already learned:** comparing `rem_bd1` to live on *different bases* was unfair; the fair benchmark is same-base same-eval (`rem_bd1v2`) [internal: MEMORY/mekahime-audio-prosody]. Also noted: cosine fidelity is a timbre-only metric and can be *inflated by reference-prompt echo* (the model re-speaks real Rem) — a fairness trap where the metric rewards the wrong thing [internal: voice_training_db/EXP_D_E_RESULTS].
- **Contamination guard for our own metrics:** the voice "fidelity" centroid must be built from clean, speaker-verified real-Rem clips — the project already hit this (the "340 clean" set was contaminated with Subaru/Emilia lines, poisoning the matcher) [internal: MEMORY/mekahime-audio-prosody]. Treat the reference/eval set's purity as a first-class benchmark concern.
- Don't off-the-shelf "trust the leaderboard": the off-the-shelf Live2D-Rem search proved community claims (a "96 motions" rig) were the same recycled rip — verify prior art is what it claims [internal: MEMORY/avatar-motion-emotion-study].

## Sources
- [S1] On the Fragility of Benchmark Contamination Detection — https://arxiv.org/pdf/2510.02386
- [S2] Pitfalls of Evaluating Language Models with Open Benchmarks — https://arxiv.org/html/2507.00460v2
- [S3] ML benchmarks and their pitfalls (D. MacKinlay) — https://danmackinlay.name/notebook/ml_benchmarks.html
- [S4] Quantifying the Effect of Test Set Contamination on Generative Evaluations — https://arxiv.org/pdf/2601.04301
- [S5] A Taxonomy for Data Contamination in LLMs — https://arxiv.org/pdf/2407.08716
- [internal: emotion_knowledge_db/entries/06] measured Rem-vs-MekaHime baseline
- [internal: voice_training_db/EXP_D_E_RESULTS] fidelity-metric inflation via reference echo

## Status notes
Adopted: MekaHime + previous-version baselines are run through one shared harness. Open improvement: state the full comparison spec (decoding/clip-set/metric) in each scorecard header so a future reader can reproduce it.

## Related
[[rem/methodology_knowledge_db/sources/04-benchmarking-against-prior-art]] [[08-decoding-parameter-control]] [[rem/methodology_knowledge_db/entries/06-confirmation-bias-guardrails]] [[rem/methodology_knowledge_db/entries/01-eval-driven-development]] [[rem/methodology_knowledge_db/entries/05-research-before-build-living-kb]] [[12-persona-baking-rnd-fair-retest]] [[02-llm-judge-biases-mitigations]] [[auto-2472b36ed9]]
