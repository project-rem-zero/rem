---
title: Speculative Eval-First & Pass-Rate Chasing — REJECTED Anti-Patterns
project: rem
kb: methodology
tags:
- anti-pattern
- error-analysis-first
- eval-driven
- goodhart
- rejected
---

# Speculative Eval-First & Pass-Rate Chasing — REJECTED Anti-Patterns

- **Category/Tags:** eval-driven | anti-pattern, rejected, error-analysis-first, goodhart
- **Status:** rejected
- **Date:** 2026-06-27

## Summary
Two tempting practices that this build explicitly rejects. (1) **Speculative eval-first**: writing a big matrix of evaluators for *imagined* failure modes before observing the system — sounds like TDD-for-LLMs but wastes effort on failures that never occur and misses the ones that do, because LLM failure surface is unbounded and unpredictable [S1]. (2) **Pass-rate chasing**: optimizing to make the eval number go up, which Goodharts the metric (100% pass usually means a too-easy test, not a great system) [S2]. The accepted alternative is error-analysis-first, real-trace-driven evals (entry 01).

## Key facts / findings
- **Why speculative eval-first fails:** "Eval-driven development (writing evaluators before implementing features) sounds appealing but creates more problems than it solves. Unlike traditional software where failure modes are predictable, LLMs have infinite surface area for potential failures. You can't anticipate what will break" [S1]. The fix: "write evaluators for errors you discover, not errors you imagine" — start from error analysis on real traces [S1][S2].
- **Don't build a giant speculative matrix:** "Rather than creating a massive evaluation matrix covering every query type you can imagine, let your system's actual behavior guide where you invest evaluation effort" [S2].
- **Pass-rate is a vanity metric:** "Be wary of optimizing for high eval pass rates. If you're passing 100% of your evals, you're likely not challenging your system enough. A 70% pass rate might indicate a more meaningful evaluation" [S2].
- **Note the nuance — what is NOT rejected:** building the *measuring stick before the change* (entry 01) is correct and adopted. The rejected thing is fabricating evaluators for hypothetical failures and treating the pass rate as the objective.

## How it applies to Rem
- **Rem already does the right thing**, which is why this is logged as a guardrail: the voice scorecard, snap gate, and emotion harness were built from *measured* gaps (flat prosody, visible snap, contaminated refs) — real observed failures, not imagined ones [internal: emotion_knowledge_db/entries/06,10, snappiness]. Don't drift toward a speculative eval matrix.
- **Pass-rate trap nearly bit us, twice:** dimensionless SPARC "passed" Rem's motion while the owner still saw snap (the metric was wrong/too-easy), and cosine fidelity "passed everything" because reference-echo inflated it — both are exactly the "passing 100%, not challenging the system" failure [internal: MEMORY/avatar-motion-emotion-study, voice_training_db/EXP_D_E_RESULTS]. Response: harden the metric (use raw jerk_rms; add expressiveness + WER), don't celebrate the green.
- **Operating rule:** if a new eval is green on the first try, suspect the eval before crediting the build; add a known-hard/known-negative case.

## Sources
- [S1] Eval-Driven Development overview (the case against pure write-evals-first; error-analysis-first) — https://www.braintrust.dev/articles/eval-driven-development
- [S2] LLM Evals FAQ — Hamel Husain (imagined vs discovered errors; pass-rate caution) — https://hamel.dev/blog/posts/evals-faq/
- [internal: MEMORY/avatar-motion-emotion-study] SPARC passed while owner saw snap
- [internal: voice_training_db/EXP_D_E_RESULTS] cosine fidelity inflated/"passes everything"
- [internal: emotion_knowledge_db/entries/06] evals built from measured real gaps

## Status notes
Rejected as practices. Retained as an explicit guardrail because the project's correct (error-analysis-first) habit could silently drift into either anti-pattern; the tell is a too-easy green metric.

## Related
[[rem/methodology_knowledge_db/sources/10-speculative-eval-first-rejected]] [[rem/methodology_knowledge_db/entries/01-eval-driven-development]] [[rem/proactivity_knowledge_db/entries/09-rejected-maximal-initiative-firehose]] [[rem/methodology_knowledge_db/sources/01-eval-driven-development]] [[12-eval-harness-promptfoo-lm-eval]] [[rem/methodology_knowledge_db/entries/06-confirmation-bias-guardrails]] [[09-rejected-llama32-vision-mllama]] [[08-decoding-parameter-control]]
