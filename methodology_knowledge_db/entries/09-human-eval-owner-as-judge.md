---
title: Human Eval & Preference Data — Owner-as-Judge, Blind, Small-N
project: rem
kb: methodology
tags:
- blind-ab
- human-eval
- inter-rater
- methodology
- n-of-1
- structured-rubric
---

# Human Eval & Preference Data — Owner-as-Judge, Blind, Small-N

- **Category/Tags:** methodology | human-eval, blind-ab, n-of-1, inter-rater, structured-rubric
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
For a private companion the ground truth is one person's taste — the owner. That makes the human eval an N≈1 protocol, which is legitimate *if* you run it like an experiment: blind presentation, randomized order, a structured rubric, and a pre-committed decision rule. The literature's caution is that single-annotator judgments are subjective and a second rater is the standard for trustworthy findings [S1][S3] — but structure dramatically improves even single-rater consistency, and for a product whose only customer is the owner, his preference *is* the target, not a noisy estimate of some population [S2].

## Key facts / findings
- **Structure beats raw judgment:** unstructured rating gave inter-annotator Fleiss' κ = **0.04** (near chance); structured decomposition raised it to **0.52** [S2]. Decompose "is it better?" into named dimensions.
- **Blind + randomized order** is essential: blind the rater to which sample is the new one and to prior scores, and shuffle order between rounds to protect internal validity [S1][S3].
- **Binary/forced-choice** reduces annotation disagreement and needs smaller N for significance than Likert [S4][internal: brain_testing_knowledge_db/entries/03,07].
- **When to trust N=1:** trust it for *this owner's preference* (that's the spec); don't generalize it to "objectively better." Mitigate single-rater noise with repeated trials over time and by calibrating cheap auto-metrics to his ratings so the auto-metric carries between his sessions [S1][internal: emotion_knowledge_db/entries/10].
- A second human rater remains the gold standard for any claim meant to generalize beyond the owner [S1][S3].

## How it applies to Rem
- The project already treats **owner blind A/B as ground truth** and calibrates every auto-metric to it [internal: emotion_knowledge_db/entries/06, MEMORY/mekahime-audio-prosody]. Formalize the protocol: A/B montages (current vs candidate) pushed to phone, the owner picks blind, verdict recorded against the pre-declared gate.
- **N=1 done right is visible across the voice arc:** the owner picking soft-a9 isolation by ear over the data's slight preference, and keeping rem_enp3 live despite pass5's numbers — his ear is the spec, the metrics are advisory [internal: MEMORY/mekahime-audio-prosody]. That is the correct trust boundary, not a methodological flaw.
- **Add structure to his A/Bs:** instead of "which is better," ask per-dimension (identity / expressiveness / clarity for voice; movement / smoothness / naturalness for motion) — borrow the κ-0.04→0.52 result to make even his single-rater verdicts more consistent and diagnostic [S2].
- Keep auto-metrics as the between-session memory of his taste (the calibrated proxy), so not every micro-iteration needs his ear [internal: emotion_knowledge_db/entries/10].

## Sources
- [S1] Inter-Rater Reliability between LLMs and Human Raters — https://arxiv.org/html/2508.14764v1
- [S2] LMUnit: Fine-grained Evaluation with Natural Language Unit Tests (structured decomposition κ 0.04→0.52) — https://arxiv.org/pdf/2412.13091
- [S3] Validity and Inter-Rater Reliability Testing of Quality Assessment Instruments (NCBI) — https://www.ncbi.nlm.nih.gov/books/NBK92281/
- [S4] LLM Evals FAQ (binary over Likert; benevolent-dictator single expert) — https://hamel.dev/blog/posts/evals-faq/
- [internal: emotion_knowledge_db/entries/06,10] owner-as-ground-truth + calibrated proxies
- [internal: brain_testing_knowledge_db/entries/03,07] pairwise/binary + small-N significance

## Status notes
Adopted: owner-as-judge blind A/B is the live decision process. Upgrade: make every A/B per-dimension (structured) and log the verdict against the pre-declared gate so N=1 verdicts are consistent and auditable.

## Related
[[rem/methodology_knowledge_db/sources/09-human-eval-owner-as-judge]] [[06-judge-human-agreement]] [[11-decision-grade-significance-small-n]] [[rem/methodology_knowledge_db/entries/02-llm-as-a-judge-methodology]] [[04-g-eval-rubric-scoring]] [[auto-c6c290f444]] [[09-eval-axes-companions]] [[07-statistical-significance-winrates]]
