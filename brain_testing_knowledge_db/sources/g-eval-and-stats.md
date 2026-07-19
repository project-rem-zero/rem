---
title: 'Source: G-Eval + agreement/significance/decoding methods'
project: rem
kb: brain_testing
---

# Source: G-Eval + agreement/significance/decoding methods

- **G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment** — https://arxiv.org/abs/2303.16634
- **Cohen's kappa** — https://en.wikipedia.org/wiki/Cohen%27s_kappa
- **Krippendorff's alpha** — https://en.wikipedia.org/wiki/Krippendorff%27s_alpha
- **Binomial test** — https://en.wikipedia.org/wiki/Binomial_test
- **HF Generation strategies** — https://huggingface.co/docs/transformers/en/generation_strategies
- **Numerical Sources of Nondeterminism in LLM Inference** — https://arxiv.org/abs/2506.09501

## Key takeaways
- **G-Eval:** LLM auto-generates CoT eval steps → fills a per-dimension scoring form → probability-
  weighted scores; Spearman ≈0.514 with humans on SummEval (beats BLEU/ROUGE). Caveat: biased toward
  LLM-generated text. The pointwise rubric engine for Rem's longitudinal scorecard.
- **Agreement:** Cohen κ (2 raters, Landis-Koch bands; 0.61-0.80 substantial), Krippendorff α (n raters,
  any scale; ≥0.80 reliable). Use κ for judge↔z; Spearman for ranking agreement. κ misleads under skew → Gwet AC2.
- **Significance:** exact binomial / sign test for win counts; bootstrap CIs; small-N power is brutal
  (0.5→0.7 needs ~45-50 paired trials; N=20-30 only flags lopsided splits). Report Clopper-Pearson CIs.
- **Decoding:** pin temperature/top_p/top_k/seed (greedy = deterministic; sampling needs seed). Even
  greedy isn't bit-deterministic across batch/GPU/precision → also hold hardware/precision constant.

## Related
[[04-g-eval-rubric-scoring]] [[06-judge-human-agreement]] [[rem/methodology_knowledge_db/sources/09-human-eval-owner-as-judge]] [[rem/methodology_knowledge_db/sources/02-llm-as-a-judge-methodology]] [[rem/methodology_knowledge_db/entries/02-llm-as-a-judge-methodology]] [[rem/methodology_knowledge_db/sources/01-eval-driven-development]] [[llm-as-judge]] [[rem/methodology_knowledge_db/sources/10-speculative-eval-first-rejected]]
