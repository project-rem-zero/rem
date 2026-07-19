---
title: Decoding-Parameter Control for Fair, Reproducible Eval
project: rem
kb: brain_testing
tags:
- decoding
- determinism
- greedy
- reproducibility
- seed
- temperature
- top-k
- top-p
---

# Decoding-Parameter Control for Fair, Reproducible Eval

- **Category/Tags:** decoding | temperature, top-p, top-k, seed, greedy, determinism, reproducibility
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
If two Rem candidates are sampled with different temperature/top_p/seed, a score difference may come
from the decoding config, not the model — silently confounding the eval. Reproducible brain testing
requires pinning all decoding parameters (and, for true determinism, hardware/precision too). Cheap to
do, expensive to forget.

## Key facts / findings
- **Greedy** (`do_sample=False`, `num_beams=1`): argmax each step — deterministic, reproducible, but
  can be repetitive on long outputs [S1].
- **Sampling** (`do_sample=True`): draws from the distribution — diverse but **non-deterministic**;
  needs a fixed **seed** for reproducibility [S1].
- **temperature** (default 1.0): rescales logits; →0 sharpens toward greedy, higher flattens.
  `temperature=0` ≈ greedy [S2].
- **top_k** (default 50): keep the k highest-prob tokens before sampling (fixed count) [S2].
- **top_p / nucleus** (default 1.0): keep the smallest set whose cumulative probability ≥ p [S2].
- **Why fix all of them:** differing temperature/top_p/top_k/seed confounds comparisons — pin every
  one plus a seed so score differences reflect the model, not the config.
- **Determinism isn't guaranteed even at greedy/temp=0:** floating-point non-associativity + changes
  in **batch size, GPU count, GPU model** cause divergent outputs even greedily — up to ~9% accuracy
  variation in one study; fix via consistent precision/hardware (e.g. LayerCast) [S3].

## How it applies to Rem
- **Standardize a fixed "eval decoding profile"** and use it for every candidate in a comparison:
  pin temperature, top_p, top_k, repeat_penalty, and seed in the Ollama/OLV call. Document the profile
  in the scorecard. Two reasonable choices:
  - **Greedy / temp 0** for maximally reproducible, apples-to-apples comparison of *capability*.
  - **Fixed sampling profile + fixed seed** if you want to evaluate her *in the persona's natural
    register* (Rem runs with sampling live), but hold the profile identical across candidates.
- Recommended: evaluate at the **live serving profile** (so the test reflects how she actually talks)
  but with a **fixed seed**, and note that the brain runs on rick's 4090 — keep the same hardware/
  precision across a comparison to avoid the determinism trap (entry [S3]).
- This was an implicit confound risk in past Rem A/Bs (different runs, no seed pinned); make it explicit.

## Sources
- [S1] HF — Generation strategies — https://huggingface.co/docs/transformers/en/generation_strategies
- [S2] HF — Text generation main class (parameters) — https://huggingface.co/docs/transformers/en/main_classes/text_generation
- [S3] Numerical Sources of Nondeterminism in LLM Inference — https://arxiv.org/abs/2506.09501

## Status notes
`adopted` as a standing rule: pin a documented decoding profile + seed for every comparison. Open: add
the profile to the brain-eval harness config so it's enforced, not remembered.

## Related
[[11-rem-brain-eval-harness]] [[rem/voice_training_db/entries/auto-7b17cb6fba]] [[rem/methodology_knowledge_db/entries/04-benchmarking-against-prior-art]] [[auto-062f9e192b]] [[experiment_matrix]] [[NEXTROUND_clipsfinal_2026-06-28]] [[auto-c4aadf993a]] [[auto-37fdaf907f]]
