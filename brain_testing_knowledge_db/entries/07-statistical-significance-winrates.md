---
title: Statistical Significance for Win-Rates (Small-N A/B)
project: rem
kb: brain_testing
tags:
- binomial-test
- bootstrap
- confidence-interval
- power
- sign-test
- small-n
- statistics
- wilson
---

# Statistical Significance for Win-Rates (Small-N A/B)

- **Category/Tags:** statistics | binomial-test, bootstrap, sign-test, confidence-interval, power, small-n, wilson
- **Status:** adopted
- **Date:** 2026-06-27 (updated 2026-06-27 — folded in `BRAIN_EVAL_METHODOLOGY.md` worked example)

## Summary
When Rem's eval says "candidate A won 15, B won 5," is that a real difference or noise? With the small
sample sizes a single-user companion eval uses (20-50 comparisons), the answer is usually "only
lopsided splits are significant." This entry holds the right tests (exact binomial / sign test,
bootstrap CIs) and the sobering power numbers, so promotion decisions aren't made on noise.

## Key facts / findings
- **Exact binomial test** = the correct tool for a head-to-head win count (H₀: p = 0.5), exact for
  small samples. For paired preferences with ties excluded, the **sign test is exactly a binomial test
  on the win count** [S1].
- **Bootstrap confidence intervals** — resample the comparisons (e.g. 1,000 rounds) for nonparametric
  CIs on win-rate / rating; the leaderboard standard [S2][S3].
- **Bradley-Terry** turns pairwise win-rates into one rating scale; significance = **non-overlapping
  confidence intervals** [S2].
- **Chatbot Arena/LMSYS (confirmed practice):** Bradley-Terry MLE + **bootstrap of BT scores (1,000
  resamples) for 95% CIs**, ranking by CI non-overlap; they note needing ~6,800 random (or ~4,400
  adaptive) votes for tight coefficient precision — i.e. tight CIs are vote-hungry [S2][S3].
- **Small-N power (the hard truth):** to detect a 0.50→0.70 win-rate shift at α=0.05 / 80% power needs
  ~45-50 paired trials; 0.50→0.60 needs several hundred. At **N=20-30 you can essentially only flag
  lopsided splits** (e.g. ≥18/20). Report **exact (Clopper-Pearson) CIs**, **exclude ties before the
  test**, and prefer bootstrap/model-based inference once N is large.

## How it applies to Rem
- **Apply a binomial/sign test to every A/B promotion decision.** The persona-LoRA result (baseline 15
  / c8 5 / 4 ties) → on the 20 decided pairs, 15/20 for baseline gives **win-rate 0.75, Wilson 95% CI
  ≈ [0.53, 0.89], two-sided exact binomial p ≈ 0.041** — *just* significant at 0.05, a **real but
  marginal** edge for baseline, matching the "don't promote the LoRA" call. (This worked example is the
  one carried in `BRAIN_EVAL_METHODOLOGY.md` §3.6 [S4]; the new 76-scenario suite would tighten that
  CI.) Compute it explicitly rather than eyeballing the count.
- **Know the floor:** with ~20-30 test prompts, only big effects are detectable. So for close calls,
  either (a) gather more comparisons, or (b) defer to z's ear — don't promote on a 12-8 split, which is
  not significant (exact binomial p ≈ 0.50).
- Report a **Clopper-Pearson CI on the win-rate** in every scorecard so the uncertainty is visible.
- For >2 candidates, use Bradley-Terry + bootstrap CIs (entry 01) and rank by non-overlapping intervals.

## Sources
- [S1] Binomial test — https://en.wikipedia.org/wiki/Binomial_test
- [S2] Chatbot Arena (Bradley-Terry + bootstrap/sandwich CIs) — https://arxiv.org/abs/2403.04132
- [S3] LMSYS blog (bootstrap of BT, 1,000 resamples, 95% CIs) — https://lmsys.org/blog/2023-12-07-leaderboard/
- [S4] Internal: `~/ai-character/training/brain_eval/BRAIN_EVAL_METHODOLOGY.md` (§3.6 worked example: 15/20, Wilson [0.53,0.89], p≈0.041; entry 11)

## Status notes
`adopted` in principle (the LoRA decision is consistent with the test); make it explicit by adding a
binomial p-value + win-rate CI to the standing scorecard. Small-N power numbers are standard binomial
calculations offered as guidance.

## Related
[[11-decision-grade-significance-small-n]] [[g-eval-and-stats]] [[rem/methodology_knowledge_db/entries/09-human-eval-owner-as-judge]] [[08-decoding-parameter-control]] [[11-rem-brain-eval-harness]] [[rem/methodology_knowledge_db/entries/06-confirmation-bias-guardrails]] [[auto-d73ab05f04]] [[auto-2bccd32531]]
