---
title: LLM-Judge Biases & Mitigations
project: rem
kb: brain_testing
tags:
- bias
- calibration
- mitigations
- position-bias
- self-enhancement
- verbosity-bias
---

# LLM-Judge Biases & Mitigations

- **Category/Tags:** bias | position-bias, verbosity-bias, self-enhancement, calibration, mitigations
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
LLM judges are systematically biased, and ignoring it produces confident-but-wrong eval results. The
three classic biases (position, verbosity, self-enhancement) plus a longer tail are well-catalogued,
and each has a concrete mitigation. For Rem's small-N A/B comparisons these mitigations are cheap and
mandatory — especially position-swapping, which alone prevents a large fraction of false wins.

## Key facts / findings
- **Position bias** — the judge favors an answer by its slot/order, independent of content [S1].
- **Verbosity bias** — preference for longer responses regardless of quality [S1].
- **Self-enhancement bias** — the judge favors outputs from its own model family/style [S1].
- Plus limited math/reasoning grading ability, and a broader tail. The survey [S2] frames trustworthy
  judging around three goals: improve **consistency**, **mitigate biases**, **adapt to scenarios**.
- **Bias benchmark CALM** [S3] identifies **12 bias types** and quantifies each via automated
  perturbation; even advanced judges retain significant biases on specific tasks.
- **Mitigations (from Zheng + follow-ups):**
  - **Swap/randomize positions** — run each pair in both orders; count a win only if consistent across
    both orders (otherwise call it a tie). The single highest-value fix for pairwise eval [S1].
  - **Reference-guided judging** — give the judge a reference/ideal answer to anchor scoring [S1].
  - **Few-shot / chain-of-thought** prompting for consistency [S1].
  - **Calibration at inference** (e.g. CalibraEval) corrects selection/position bias by adjusting the
    judge's prediction distribution [S4].
- **Self-enhancement caveat for us:** don't judge a Rem candidate with the same base model that
  generated it where avoidable; if unavoidable, note it and lean on z's ear for the tiebreak.

## How it applies to Rem
- **Mandatory for Rem A/B (adopted):** the persona-LoRA eval already did order-swapped head-to-head
  (baseline won 15 / c8 won 5 / 4 ties) — that swapping is exactly the position-bias mitigation; keep it.
- Add a **verbosity guard**: when comparing brains, either length-match candidates or instruct the
  judge to ignore length and not reward verbosity — Rem's persona prizes punchy whiplash, so a
  verbosity-biased judge would wrongly favor rambling.
- Use **reference-guided** judging where a gold answer exists (e.g. lore questions: judge against the
  canonical fact, which also catches the lore-leak failure mode the LoRA showed).
- Prefer a **judge model from a different family** than Rem's brain to dodge self-enhancement; if the
  same family, disclose it in the scorecard.

## Sources
- [S1] Judging LLM-as-a-Judge (bias list + mitigations) — https://arxiv.org/abs/2306.05685
- [S2] A Survey on LLM-as-a-Judge — https://arxiv.org/abs/2411.15594
- [S3] Justice or Prejudice? Quantifying Biases in LLM-as-a-Judge (CALM, 12 biases) — https://arxiv.org/abs/2410.02736
- [S4] CalibraEval — https://arxiv.org/abs/2410.15393

## Status notes
`adopted` = position-swapping is already in Rem's A/B practice. Open: add an explicit verbosity guard
and cross-family judge selection to the standard scorecard.

## Related
[[rem/methodology_knowledge_db/entries/02-llm-as-a-judge-methodology]] [[rem/methodology_knowledge_db/sources/02-llm-as-a-judge-methodology]] [[01-llm-as-judge-foundations]] [[llm-as-judge]] [[06-judge-human-agreement]] [[auto-d73ab05f04]] [[rem/methodology_knowledge_db/entries/06-confirmation-bias-guardrails]] [[g-eval-and-stats]]
