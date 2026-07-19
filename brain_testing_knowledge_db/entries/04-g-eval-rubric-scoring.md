---
title: G-Eval — Rubric / Form-Filling Scoring with CoT
project: rem
kb: brain_testing
tags:
- chain-of-thought
- g-eval
- judge
- pointwise
- probability-weighted
- rubric
---

# G-Eval — Rubric / Form-Filling Scoring with CoT

- **Category/Tags:** judge | g-eval, rubric, chain-of-thought, probability-weighted, pointwise
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
G-Eval is the canonical method for *pointwise rubric* scoring with an LLM judge: define criteria, let
the LLM generate chain-of-thought evaluation steps, then fill a scoring form per dimension. It
correlates with humans far better than BLEU/ROUGE and gives finer-grained scores via probability
weighting. It's the right backbone for Rem's *absolute* quality tracking (per-axis scores over time),
complementing pairwise A/B for promotion decisions (entry 03).

## Key facts / findings
- **Paper:** "G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment" (Liu et al., Microsoft) [S1].
- **Method:** given a task definition + criteria, the LLM **auto-generates detailed CoT evaluation
  steps**, then **fills a scoring form** per dimension (e.g. coherence, consistency, fluency, relevance).
- **Probability-weighted scoring:** instead of the single integer the model emits, compute the
  expected value over allowed scores weighted by token probabilities → continuous, finer-grained
  scores and better human correlation.
- **Correlation:** on SummEval, G-Eval-4 reaches **Spearman ≈ 0.514** with human judgments, beating
  prior reference-free metrics; also validated on dialogue (Topical-Chat) [S1].
- **Caveat:** LLM evaluators show **bias toward LLM-generated text** (self-reinforcement risk) — same
  family of concern as self-enhancement bias (entry 02).

## How it applies to Rem
- Use G-Eval as the **pointwise rubric engine** for Rem's longitudinal scorecard: define explicit
  criteria per companion axis (persona consistency, character knowledge, engagement, empathy,
  memory/coherence, safety — entry 09), have the judge generate CoT steps, fill the form, and record
  probability-weighted scores per release. Gives a stable absolute number, not just "won the A/B."
- Define the rubric *once* and version it — G-Eval's quality depends entirely on clear criteria. Store
  the rubric prompt alongside Rem's eval harness so runs are comparable.
- Pair with the bias mitigations (entry 02): use a non-Rem-family judge and a verbosity-neutral rubric.
- Status `evaluate`: G-Eval-style pointwise scoring is recommended for Rem's absolute tracking but not
  yet formalized in a standing harness (the persona-LoRA eval used judge-aggregate scoring, a simpler cousin).

## Sources
- [S1] G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment — https://arxiv.org/abs/2303.16634

## Status notes
`evaluate`. The concrete next step: write a versioned G-Eval rubric for the companion axes (entry 09)
and add it to the brain-eval harness so each candidate gets per-axis absolute scores + the pairwise A/B.

## Related
[[g-eval-and-stats]] [[rem/methodology_knowledge_db/entries/02-llm-as-a-judge-methodology]] [[06-judge-human-agreement]] [[01-llm-as-judge-foundations]] [[09-eval-axes-companions]] [[llm-as-judge]] [[02-llm-judge-biases-mitigations]] [[12-eval-harness-promptfoo-lm-eval]]
