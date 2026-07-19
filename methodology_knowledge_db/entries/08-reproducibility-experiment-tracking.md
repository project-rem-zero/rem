---
title: Reproducibility & Experiment Tracking for a Solo Build
project: rem
kb: methodology
tags:
- manifests
- methodology
- run-logs
- seeds
- tracking
- versioned-config
---

# Reproducibility & Experiment Tracking for a Solo Build

- **Category/Tags:** methodology | seeds, versioned-config, run-logs, manifests, tracking
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
If you can't re-run a pass with the same inputs, you can't verify the result or attribute a regression. Reproducibility = logging code version, data version, seed, environment, and config alongside metrics — not just the final score [S1][S2]. Heavyweight platforms (MLflow, W&B) exist, but a solo build can get most of the value from a disciplined lightweight pattern: a per-run manifest + versioned config + kept artifacts [S3][S4]. The point is not the tool; it's that every run is a row you can reconstruct.

## Key facts / findings
- **Log config + seed + data version + environment, not just metrics** — parameters are the inputs to reproducibility; without them a result can't be re-run [S1][S3].
- **Set seeds for every source of randomness** so results are consistent across runs [S2].
- **Runs are the unit:** each run records params, metrics, start/end, and artifacts (weights, plots) — MLflow's model; you can replicate the structure with files [S3].
- **DVC/Git-native versioning** for datasets+models suits a Git-centric solo workflow; W&B is the smoothest researcher UX; MLflow is the self-hosted no-vendor-lock default [S4][S3].
- **The discipline matters more than the platform:** "log what you need, store it where you want, query it when you need it" [S3].

## How it applies to Rem
- Rem is *partway* there: per-pass scorecards (`pass5_scorecard.md`, `rem_bd1v2_scorecard.md`), `_manifest.json` / `MANIFEST.json` in each KB, `manifest_final.csv` for the voice dataset, kept-all-prior-weights for rollback, and versioned reference banks (emotion_bank → v2 → bd) [internal: voice_eval, MEMORY/mekahime-audio-prosody]. That is a hand-rolled run log.
- **Gaps to close (why `evaluate`, not `adopted`):** seeds are not consistently pinned/recorded for training and TTS synth; configs are described in prose (MEMORY) rather than a versioned config file per run; there's no single index where every voice/motion run is a queryable row with {base, data hash, epochs, seed, decoding, metric, verdict}.
- **Lightweight recommendation:** adopt a per-run `run.json` next to each scorecard capturing exactly that tuple + the git/commit or script hash, and an append-only `runs.csv` index per DB — same ethos as the existing manifests, just made mandatory and seed-inclusive. Pin decoding/seed for brain eval is already specified [internal: brain_testing_knowledge_db/entries/08]; extend it to voice/motion.
- The dataset pipelines are already idempotent/resumable (extract.sh) — that's reproducibility of *data*; mirror it for *runs* [internal: MEMORY/mekahime-audio-prosody].

## Sources
- [S1] Model Versioning and Experiment Tracking — A Practical Guide — https://www.evoart.ai/blog/model-versioning-and-experiment-tracking-organizing-ml-development-at-scale
- [S2] Reproducibility in Machine Learning (GeeksforGeeks) — https://www.geeksforgeeks.org/machine-learning/reproducibility-in-machine-learning/
- [S3] ML Experiment Tracking (MLflow docs) — https://mlflow.org/docs/latest/ml/tracking/
- [S4] MLflow vs W&B vs Neptune comparison (2026) — https://reintech.io/blog/mlflow-vs-weights-and-biases-vs-neptune-experiment-tracking-comparison
- [internal: voice_eval] per-pass scorecards + fid_3way_results.json
- [internal: brain_testing_knowledge_db/entries/08] pin decoding/seed for fair, reproducible eval

## Status notes
Evaluate: the project has manifests and scorecards but not consistent seed-pinning or a single per-run config/index. Recommend a minimal `run.json` + append-only `runs.csv` before adopting a heavier tool.

## Related
[[rem/methodology_knowledge_db/sources/08-reproducibility-experiment-tracking]] [[08-decoding-parameter-control]] [[05-pipeline-optimization]] [[rem/methodology_knowledge_db/sources/05-research-before-build-living-kb]] [[enrich-coverage-6e27311b8fe5]] [[rem/methodology_knowledge_db/entries/05-research-before-build-living-kb]] [[auto-b9550b4b85]] [[rem/methodology_knowledge_db/entries/04-benchmarking-against-prior-art]]
