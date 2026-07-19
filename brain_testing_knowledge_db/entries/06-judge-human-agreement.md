---
title: Judge–Human Agreement (Kappa, Alpha, Correlation)
project: rem
kb: brain_testing
tags:
- agreement
- cohens-kappa
- gwet-ac2
- krippendorff-alpha
- pearson
- spearman
---

# Judge–Human Agreement (Kappa, Alpha, Correlation)

- **Category/Tags:** agreement | cohens-kappa, krippendorff-alpha, spearman, pearson, gwet-ac2
- **Status:** verified
- **Date:** 2026-06-27

## Summary
An LLM judge is only trustworthy if it agrees with the human it's standing in for. This entry holds
the standard agreement metrics, their thresholds, and the typical values LLM-eval papers report — so
Rem's eval can *quantify* how much to trust the judge instead of assuming. For Rem the human is z; a
periodic agreement check between the judge and z's votes is the validation that keeps the automated
scorecard honest.

## Key facts / findings
- **Cohen's kappa** κ = (p_o − p_e)/(1 − p_e): chance-corrected agreement for **two raters** on
  categorical labels [S1]. **Landis & Koch bands:** 0.21-0.40 fair, 0.41-0.60 moderate, 0.61-0.80
  substantial, 0.81-1.0 almost perfect (bands are contested — κ is sensitive to class prevalence/bias).
- **Krippendorff's alpha** α = 1 − Do/De: generalizes kappa to **any number of raters, missing data,
  any measurement level** [S2]. Cut-offs: α ≥ 0.80 reliable; 0.667-0.80 tentative; < 0.667 reject.
- **Spearman (rank) vs Pearson (linear):** for comparing judge *scores/rankings* to human ones —
  Spearman for ordinal/rank consistency, Pearson for linear association. (G-Eval reports Spearman, entry 04.)
- **How LLM-eval papers define "agreement":** MT-Bench = probability two randomly chosen non-identical
  judges vote the same on a random question; **S1 includes ties, S2 excludes ties** [S3].
- **Typical values (MT-Bench):** GPT-4 vs human **~85% (S2)**; human-human **~81-82% (S2)**; with ties
  (S1) ~70%. Headline: "over 80% agreement, the same level ... between humans."
- **Caveat:** κ/α can mislead under skewed label distributions; recent reliability work recommends
  **Gwet's AC2** + rank correlation; practical target ~κ ≥ 0.65.

## How it applies to Rem
- **Validate the judge against z periodically.** Have z vote on a sample of the same A/B pairs the
  judge scored, then compute Cohen's κ (two raters: judge vs z) on the win/lose/tie labels. κ ≥ ~0.6
  → trust the automated scorecard for that task; lower → the judge isn't capturing what z cares about,
  so re-prompt the judge or rely more on his ear.
- Use **Spearman** when checking whether the judge's *ranking* of multiple Rem candidates matches z's
  ranking (the persona-LoRA eval ranked 8 candidates — a Spearman check vs a few human rankings would
  have quantified judge trust).
- Report agreement alongside any judge result in the scorecard, the way Rem's voice/motion DBs report
  the metric's blind spots — so a future reader knows how much weight the number carries.
- Watch skew: if nearly all pairs are "baseline wins," raw agreement looks high but κ may be low — use
  Gwet AC2 if labels are lopsided.

## Sources
- [S1] Cohen's kappa — https://en.wikipedia.org/wiki/Cohen%27s_kappa
- [S2] Krippendorff's alpha — https://en.wikipedia.org/wiki/Krippendorff%27s_alpha
- [S3] Judging LLM-as-a-Judge (agreement definition + values) — https://arxiv.org/abs/2306.05685

## Status notes
`verified`. Concrete adoption: add a "judge↔z agreement (κ)" line to the standing scorecard, computed
on a small shared-vote sample each eval cycle.

## Related
[[rem/methodology_knowledge_db/entries/02-llm-as-a-judge-methodology]] [[g-eval-and-stats]] [[01-llm-as-judge-foundations]] [[02-llm-judge-biases-mitigations]] [[rem/methodology_knowledge_db/sources/09-human-eval-owner-as-judge]] [[llm-as-judge]] [[03-pairwise-vs-pointwise]] [[04-g-eval-rubric-scoring]]
