---
title: LLM-as-a-Judge Foundations (MT-Bench & Chatbot Arena, Zheng 2023)
project: rem
kb: brain_testing
tags:
- bradley-terry
- chatbot-arena
- elo
- human-agreement
- judge
- mt-bench
---

# LLM-as-a-Judge Foundations (MT-Bench & Chatbot Arena, Zheng 2023)

- **Category/Tags:** judge | mt-bench, chatbot-arena, elo, bradley-terry, human-agreement
- **Status:** adopted
- **Date:** 2026-06-27 (updated 2026-06-27 — folded in `BRAIN_EVAL_METHODOLOGY.md`)

## Summary
The foundational result that licenses using a strong LLM as an automated stand-in for human preference
judging. Zheng et al. 2023 introduced MT-Bench and Chatbot Arena and showed GPT-4-as-judge agrees with
humans about as often as humans agree with each other (~80%+). This is the basis of every LLM-judge
eval Rem uses (the persona-LoRA A/B, voice/brain scorecards). Knowing its mechanics — and its biases
(entry 02) — is the price of trusting the results.

## Key facts / findings
- **Paper:** "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena" (Zheng, Chiang, Sheng, Zhuang
  et al., NeurIPS 2023) [S1].
- **MT-Bench:** a curated set of multi-turn, open-ended questions across categories (writing,
  reasoning, math, coding, roleplay, extraction, STEM, humanities) for controlled, fine-grained eval.
- **Chatbot Arena:** crowdsourced live "battles" — anonymous users chat with two models side-by-side
  and vote; generates pairwise human-preference data at scale [S2].
- **Judge–human agreement ~80%+:** "GPT-4 ... achieves over 80% agreement, the same level of
  agreement between humans" — i.e. the judge agrees with humans about as often as humans agree with
  each other [S1]. (Exact: ~85% S2 / GPT-4-vs-human, ~81-82% human-human; see entry 06.)
- **Rating system: Elo → Bradley-Terry.** The Arena ranks models from pairwise votes. It started with
  online Elo, then moved to a **Bradley-Terry (BT) model via maximum-likelihood**, computed offline →
  more stable ratings, tighter confidence intervals [S3]. BT ≈ the MLE of the Elo model under a fixed
  pairwise win-rate assumption.
- **Open data released:** MT-Bench questions, ~3K expert votes, ~30K conversations with human
  preferences.

## How it applies to Rem
- This is the *license* for Rem's eval style: a strong judge LLM scoring/comparing candidate brains or
  voices is a legitimate proxy for human preference — provided biases are mitigated (entry 02) and
  agreement is occasionally spot-checked against z's ear.
- **For ranking multiple Rem brain candidates** (e.g. the 8 persona-LoRA candidates), Bradley-Terry on
  pairwise A/B votes is the principled aggregation — it gives one rating scale + confidence intervals,
  better than raw win counts. Adopt BT (or at minimum exact win-rate CIs, entry 07) when comparing >2 candidates.
- MT-Bench's category structure is a useful template for a Rem-specific test set: include a "roleplay"
  and a "persona-consistency" category alongside reasoning/writing so the eval covers what matters for her.
- **This foundation is now operationalised in `BRAIN_EVAL_METHODOLOGY.md`** (the built Rem brain-eval
  harness, entry 11): it cites this ~80% judge-human result as its license, then hardens it for Rem's
  reality — a **3-judge cross-family panel** (PoLL, to cut single-judge variance/self-enhancement),
  **order-swapped pairwise + pointwise rubrics**, Wilson CI + binomial significance, and an
  owner-blind-sheet → Cohen's κ gate (κ≥0.4) so the judge is anchored to z's taste, not trusted blind.
  The methodology's honest caveat reinforces this entry: a weak judge (the pilot's tiny llama3.2 gave
  all-5s) is exactly why the panel + owner calibration exist.

## Sources
- [S1] Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena — https://arxiv.org/abs/2306.05685
- [S2] Chatbot Arena: An Open Platform for Evaluating LLMs by Human Preference — https://arxiv.org/abs/2403.04132
- [S3] LMSYS blog — Elo update / Bradley-Terry MLE — https://lmsys.org/blog/2023-12-07-leaderboard/
- [S4] Internal: `~/ai-character/training/brain_eval/BRAIN_EVAL_METHODOLOGY.md` (the built Rem brain-eval harness; see entry 11)

## Status notes
`adopted` = LLM-as-judge is already how Rem's brain/voice are scored. Pairs with entry 02 (biases),
entry 06 (agreement), entry 07 (significance). **`BRAIN_EVAL_METHODOLOGY.md` folded in 2026-06-27** —
the built harness that realises this foundation is captured as entry 11; the report was absent at seed
time and is now closed out.

## Related
[[llm-as-judge]] [[rem/methodology_knowledge_db/entries/02-llm-as-a-judge-methodology]] [[rem/methodology_knowledge_db/sources/02-llm-as-a-judge-methodology]] [[02-llm-judge-biases-mitigations]] [[06-judge-human-agreement]] [[rem/brain_testing_knowledge_db/INDEX]] [[rem/persona_knowledge_db/entries/auto-8d87577c13]] [[rem/methodology_knowledge_db/sources/09-human-eval-owner-as-judge]]
