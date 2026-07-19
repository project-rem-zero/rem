---
title: Eval-Driven Development — Build the Measuring Stick Before the Feature
project: rem
kb: methodology
tags:
- error-analysis
- eval-driven
- iterate-loop
- measure-first
- regression-set
---

# Eval-Driven Development — Build the Measuring Stick Before the Feature

- **Category/Tags:** eval-driven | measure-first, regression-set, error-analysis, iterate-loop
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
Eval-driven development (EDD) treats the evaluation suite as the working spec for an LLM/AI app: you define how you will *measure* "better" before you touch a prompt, model, or reference clip, then every change is scored against that suite before it ships [S1][S2]. For a companion build where "better" is fuzzy and the surface area for failure is unbounded, the eval set is the only thing that turns iteration from guessing into a controlled loop — practitioners report spending **60-80% of dev time on error analysis + evaluation**, not on the feature code [S3].

## Key facts / findings
- **Evals are the spec, not an afterthought.** Define quality criteria first, build toward them; regression protection then "falls out naturally" because every change runs the same suite before merge [S1][S5].
- **But evals should come from real failures, not imagined ones.** The strongest guidance is *error-analysis-first*: review real traces, open-code the failures into a taxonomy, and write evaluators only for failure modes you actually observe — "write evaluators for errors you discover, not errors you imagine" [S3][S2]. (Pure write-evals-before-any-feature is the rejected variant — see entry 10.)
- **Concrete loop:** review ≥100 traces, stop a category sweep when ~20 traces yield no new category (theoretical saturation), grow a regression set from **~50 critical cases → 200-500** as bugs are found; add every new bug as a regression case [S3][S4].
- **Prefer cheap deterministic checks** (assertions, regex, structural/execution tests) over LLM-judge where possible; reserve the expensive judge for problems you iterate on repeatedly [S3].
- **Don't optimize the pass rate.** "If you're passing 100% of your evals, you're likely not challenging your system enough; a 70% pass rate may be a more meaningful evaluation" — Goodhart warning [S3].

## How it applies to Rem
- Rem already runs measure-first: the per-pass voice scorecard `~/work/voice_eval/eval_pass.sh` (fidelity + emotion + MekaHime benchmark) is the eval suite that gates every voice training pass; `~/work/snappiness/revalidate.sh` is the regression gate for motion snap; the emotion test harness is built *before* changes [internal: emotion_knowledge_db/entries/10, voice_eval]. Codify the rule: **no lever ships without a re-runnable scorecard that existed before the change.**
- The owner's blind A/B is the top-level eval; auto-metrics are calibrated to it and never trusted alone [internal: emotion_knowledge_db/entries/06, MEMORY/mekahime-audio-prosody]. This is EDD with the owner as the spec.
- Keep regression sets durable and named (`gold_standard.csv`, the 76 brain scenarios) so a future change can't silently regress a fixed defect [internal: brain_testing_knowledge_db/entries/11, snappiness].
- Watch the pass-rate trap: when a voice/motion pass "passes everything," harden the test (add screaming/whisper refs, harder scenarios) rather than declaring victory.

## Sources
- [S1] What is eval-driven development (Braintrust) — https://www.braintrust.dev/articles/eval-driven-development
- [S2] Eval Driven Development: how to do it right (DeepEval) — https://deepeval.com/blog/eval-driven-development
- [S3] LLM Evals FAQ — Hamel Husain — https://hamel.dev/blog/posts/evals-faq/
- [S4] Building LLM Evals That Actually Catch Regressions — https://medium.com/building-with-ai/building-llm-evals-that-actually-catch-regressions-40541b8f4357
- [S5] LLM Evals: the feedback loop behind reliable agents (LangChain) — https://www.langchain.com/resources/llm-evals
- [internal: voice_eval] ~/work/voice_eval/eval_pass.sh (per-pass scorecard)
- [internal: snappiness] ~/work/snappiness/revalidate.sh (motion regression gate)
- [internal: emotion_knowledge_db/entries/10] emotion test/measurement harness
- [internal: brain_testing_knowledge_db/entries/11] Rem brain-eval harness (76 scenarios)

## Status notes
Adopted: the project's existing scorecards/harnesses ARE eval-driven development. The open work is making "no change without a pre-existing scorecard" an explicit, enforced gate rather than a habit.

## Related
[[rem/methodology_knowledge_db/entries/10-speculative-eval-first-rejected]] [[rem/methodology_knowledge_db/sources/01-eval-driven-development]] [[rem/methodology_knowledge_db/sources/10-speculative-eval-first-rejected]] [[rem/methodology_knowledge_db/entries/04-benchmarking-against-prior-art]] [[12-eval-harness-promptfoo-lm-eval]] [[rem/methodology_knowledge_db/entries/06-confirmation-bias-guardrails]] [[04-g-eval-rubric-scoring]] [[rem/methodology_knowledge_db/entries/07-objective-measurement-subjective]]
