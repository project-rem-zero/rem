---
title: Decision-Grade Significance for Small-N Companion Evals (N~30)
project: rem
kb: methodology
tags:
- bootstrap
- methodology
- paired-tests
- power
- significance
- small-n
---

# Decision-Grade Significance for Small-N Companion Evals (N~30)

- **Category/Tags:** methodology | significance, small-n, bootstrap, power, paired-tests
- **Status:** verified
- **Date:** 2026-06-27

## Summary
At N~30 clips/scenarios you can get a defensible "real vs noise" verdict, but only by pairing each test with an effect size and an interval, not a bare p-value. For per-clip metric deltas use a paired test (paired t if differences are roughly symmetric, Wilcoxon signed-rank otherwise) plus a bootstrap CI on the mean delta; for owner blind-A/B win/lose counts use the exact binomial (sign) test. Critically, N~30 only has 80% power to detect a *large* paired effect (Cohen's d~0.8, ~15 pairs) and a *medium* effect (d~0.5, ~34 pairs); it is badly underpowered for small effects (d~0.2 needs ~199 pairs). So a tiny margin like "+0.006 fidelity" over 30 clips is almost certainly underpowered, and the honest verdict is "inconclusive," not "no difference."

## Key facts / findings
- **Bootstrap CIs degrade at small N and run too narrow (over-optimistic).** Simulated 95% BCa interval coverage was only ~81-83% at n=5, ~88-90% at n=10, ~91-92% at n=20, ~93% at n=40, ~94% at n=80 - i.e. at N~30 a "95%" interval really covers ~92-93%, so treat borderline CIs with suspicion [S1]. Percentile intervals were similar or slightly worse; the bootstrap "cannot always salvage" a small sample [S1].
- **Use BCa over plain percentile** when the statistic's bootstrap distribution is skewed (BCa is second-order accurate and corrects for bias/skew), but know BCa itself can be unsatisfactory at small N [S1][S6].
- **Paired t vs Wilcoxon vs sign test:** paired t-test compares mean differences and is most powerful *if* the differences are ~normal, but its statistic collapses under outliers; Wilcoxon signed-rank uses ranks of the differences (assumes symmetry, robust to outliers); the sign test only uses the *direction* of each difference and is the weakest but most assumption-free [S2][S3]. With very few pairs (<~6) you must use exact p-values, not the normal approximation [S4].
- **Win/lose A/B counts -> exact binomial (= sign test).** For paired "which is better" votes, drop ties and test the win count against p=0.5. This is exactly what the prior 15-5-4 persona-LoRA result is: discard the 4 ties, 15 wins out of 20 decisive trials, two-sided exact binomial p~0.041 - a genuine, reportable significant win [S2][S3].
- **Sample size for paired design (two-tailed, alpha=0.05, power=0.80), Cohen's d conventions 0.2/0.5/0.8 = small/medium/large** [S5][S7]:
  - large effect d=0.8 -> ~15 pairs
  - medium effect d=0.5 -> ~34 pairs
  - small effect d=0.2 -> ~199 pairs [S5][S7]
  So N~30 reliably catches only large (and marginally medium) paired effects; small effects are invisible at this N.
- **Report the difference and a CI, not just significance.** For system comparison on small test sets, the NLP-eval community argues bootstrap CIs on the *difference* are more informative than a significance star, because a significant result can be trivial and a non-significant one can hide a real gap [S8]. Paired bootstrap resampling (e.g. 10,000 resamples, threshold p<0.05) is the standard tool for comparing two systems on one test set [S8].
- **Small-N cautions:** low power means a null result CANNOT be read as "no difference" (absence of evidence != evidence of absence); CIs are wide; and testing many metrics (prosody, jerk, fidelity, etc.) inflates false positives - pre-specify the primary metric or correct for multiple comparisons [S1][S8].

## How it applies to Rem
- **Reusable decision rule at N~30.** Per-clip metric deltas (prosody, jerk, fidelity over ~30 clips): compute the paired difference per clip, run a paired test (paired t if the per-clip deltas look symmetric/no big outliers, else Wilcoxon signed-rank), AND report a bootstrap CI (BCa, ~10,000 resamples) on the mean delta. The verdict is decision-grade only if the CI excludes 0 AND the point estimate clears a pre-committed effect-size threshold - not on p alone.
- **Owner blind-A/B win counts -> exact binomial/sign test**, ties dropped. The existing 15-5-4 -> p~0.041 result is already correct practice (15/20, two-sided exact binomial); keep using exactly this for owner-judge A/Bs and pre-register the win-rate threshold.
- **Pre-commit an effect-size floor, not just a p-floor.** A margin like "+0.006 fidelity" should be checked against a pre-set minimum meaningful delta; with N~30 such a small margin is almost certainly underpowered (you'd need a large per-clip effect to clear significance), so the honest call is "underpowered -> inconclusive, gather more clips," not "tie" and not "win."
- **Sizing guidance to bake in:** ~30 clips ~ enough only for large effects (d~0.8, ~15 pairs) and borderline for medium (d~0.5, ~34 pairs). If you expect a subtle improvement, plan for 34+ paired clips; for small polish-level effects accept you cannot prove them at this scale.
- **Multi-seed + honesty:** keep the established multi-seed runs to pin down variance, treat between-seed spread as part of the noise the CI must beat, and continue pre-committing the decision rule (consistent with the kappa 0.04->0.52 blind-randomized protocol already in this DB). When underpowered, log "inconclusive" rather than overclaiming.

## Sources
- [S1] Bootstrap confidence intervals when sample size is really small (simulated BCa/percentile coverage by n) - https://rdoodles.rbind.io/2020/06/bootstrap-confidence-intervals-when-sample-size-is-really-small/
- [S2] Paired T-Test vs Wilcoxon Signed-Rank Test: A Practical Comparison (StatMate) - https://statmate.org/blog/paired-t-test-vs-wilcoxon
- [S3] Wilcoxon Signed-Rank Test for Paired Data (Technology Networks) - https://www.technologynetworks.com/informatics/articles/the-wilcoxon-signed-rank-test-370384
- [S4] Paired t-test / Wilcoxon signed rank on numeric data (Epitools; exact p needed for very few pairs) - https://epitools.ausvet.com.au/paired
- [S5] Sample size determination and power analysis using G*Power (paired t-test, d=0.2 -> 199; Cohen conventions) - https://pmc.ncbi.nlm.nih.gov/articles/PMC8441096/
- [S6] The bias-corrected and accelerated (BCa) bootstrap interval (SAS, The DO Loop) - https://blogs.sas.com/content/iml/2017/07/12/bootstrap-bca-interval.html
- [S7] Statistical Power of t-tests (Real Statistics; noncentrality delta=d*sqrt(n), power method) - https://real-statistics.com/students-t-distribution/statistical-power-of-the-t-tests/
- [S8] Please, Don't Forget the Difference and the Confidence Interval when Seeking SOTA (LREC 2022; bootstrap CIs on the difference for small test sets) - https://aclanthology.org/2022.lrec-1.640.pdf

## Status notes
Verified from statistics/NLP-eval sources. Confidence high on the test-selection rules and sizing numbers (15/34/199 pairs). Open follow-ups: wire a small helper (scipy `wilcoxon`/`binomtest` + a BCa bootstrap) into the eval harness; pre-register primary metric to avoid multiple-comparison inflation across prosody/motion metrics.

## Related
[[07-statistical-significance-winrates]] [[rem/methodology_knowledge_db/entries/09-human-eval-owner-as-judge]] [[g-eval-and-stats]] [[rem/methodology_knowledge_db/entries/06-confirmation-bias-guardrails]] [[06-judge-human-agreement]] [[auto-be19e80337]] [[08-decoding-parameter-control]] [[09-eval-axes-companions]]
