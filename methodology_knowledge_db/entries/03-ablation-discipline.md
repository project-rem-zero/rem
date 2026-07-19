---
title: Ablation Discipline — Change One Variable, Attribute the Gain Honestly
project: rem
kb: methodology
tags:
- ablation
- attribution
- confounds
- negative-control
- one-variable
- seeds
---

# Ablation Discipline — Change One Variable, Attribute the Gain Honestly

- **Category/Tags:** ablation | one-variable, confounds, negative-control, seeds, attribution
- **Status:** verified
- **Date:** 2026-06-27

## Summary
An ablation isolates the contribution of one component by changing exactly one thing while holding everything else constant [S1][S2]. The discipline is easy to state and easy to violate: the most common way a build fools itself is changing two things at once (e.g. new data *and* a new base model) and crediting the wrong one. A result is only "decision-grade" if it has negative controls, multiple seeds on noisy settings, and a declared, fixed tuning budget [S3].

## Key facts / findings
- **One variable at a time, all else constant** — the definition of a controlled ablation; otherwise the outcome is confounded and unattributable [S1][S2].
- **Top failure modes** [S3]: (1) compute/parameter confounds; (2) **hyperparameter-tuning asymmetry** — removing a component while keeping the original learning rate/regularization can make the loss reflect bad tuning, not the component's true value; (3) data leakage; (4) offline↔online mismatch.
- **Negative controls + multiple seeds** are required for noisy settings, plus a **pre-declared tuning budget**, or "your ablation story is usually not decision-grade" [S3].
- **Pre-register the constants** (seeds, splits, hyperparameters, decoding params) and cross-check each ablation against the full system spec so the ablation actually corresponds to the live config [S2][S3].
- A real margin must clear noise: report it against the same-condition variance / a significance test, not as a single point delta.

## How it applies to Rem
- **Live example of the confound caught:** `rem_bd1` (BD audio) trained on the **v2ProPlus** base scored *lower* fidelity than the live `rem_enp3` on **v2** — but base + data changed together. Re-running apples-to-apples on the **v2 base** (`rem_bd1v2`) flipped the result to a win (0.8949 > 0.8889) and the unexpected-keys log was the smoking gun for the base mismatch. That is textbook one-variable-at-a-time recovering the truth [internal: MEMORY/mekahime-audio-prosody, voice_eval].
- Standing rule for voice/motion passes: change **either** base **or** data **or** reference handling per pass, keep epochs/clip-spec/eval fixed, keep all prior weights for rollback [internal: MEMORY/mekahime-audio-prosody].
- Pin decoding/seed for brain ablations so the model — not sampling noise — is what's measured [internal: brain_testing_knowledge_db/entries/08].
- Negative control to add: a held-out "no Rem" input (e.g. BD ep1 with no Rem → filter must keep ~0 clips) is already used as an acceptance test; generalize that pattern (every filter/feature gets a known-negative it must reject) [internal: MEMORY/mekahime-audio-prosody].

## Sources
- [S1] Machine Learning: What Is an Ablation Study? (Baeldung) — https://www.baeldung.com/cs/ml-ablation-study
- [S2] Controlled Ablation Study: Methods & Applications — https://www.emergentmind.com/topics/controlled-ablation-study
- [S3] Ablation Studies: The Operating System for Trustworthy AI Decisions (A. Masood) — https://medium.com/@adnanmasood/ablation-studies-the-operating-system-for-trustworthy-ai-decisions-b99300d3bd32
- [internal: voice_eval] fid_3way.py / scorecards (rem_bd1 vs rem_bd1v2 vs current)
- [internal: brain_testing_knowledge_db/entries/08] decoding-parameter control for fair eval

## Status notes
Verified. The project has both a clean win (caught a base-model confound) and an explicit per-pass one-variable rule; the gap is multi-seed reporting on the small-N audio metrics.

## Related
[[rem/methodology_knowledge_db/sources/03-ablation-discipline]] [[08-decoding-parameter-control]] [[rem/voice_training_db/entries/auto-1418982028]] [[auto-b9550b4b85]] [[rem/methodology_knowledge_db/entries/06-confirmation-bias-guardrails]] [[auto-d73ab05f04]] [[rem/voice_training_db/entries/auto-ce5bfec688]] [[rem/methodology_knowledge_db/entries/04-benchmarking-against-prior-art]]
