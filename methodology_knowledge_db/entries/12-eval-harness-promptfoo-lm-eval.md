---
title: Eval-Harness Patterns to Borrow — promptfoo (and lm-eval-harness)
project: rem
kb: methodology
tags:
- assertions
- ci
- eval-driven
- llm-rubric
- lm-eval-harness
- promptfoo
- red-team
---

# Eval-Harness Patterns to Borrow — promptfoo (and lm-eval-harness)

- **Category/Tags:** eval-driven | promptfoo, lm-eval-harness, assertions, llm-rubric, ci, red-team
- **Status:** verified
- **Date:** 2026-06-27

## Summary
A concrete, borrowable eval-harness reference for testing a custom companion: **promptfoo** — an open-source, local-first CLI/library driven by a single declarative `promptfooconfig.yaml` that runs a matrix of prompts × providers × test cases and scores each output with assertions (deterministic + model-graded), renders a side-by-side web comparison, and plugs into CI. It supports local Ollama directly. The contrast is **EleutherAI lm-evaluation-harness**, a standardized *academic* few-shot benchmark framework (60+ benchmarks, the backend behind HF's Open LLM Leaderboard) — great for ranking base-model capability, wrong for validating whether Rem's persona behaves correctly. This entry exists to give Rem's already-built `brain_eval` a battle-tested structure to steal (assertion taxonomy, matrix view, thresholds, CI) rather than reinvent.

## Key facts / findings
- **One declarative YAML** (`promptfooconfig.yaml`): top-level `prompts`, `providers`, `tests`, `defaultTest`, plus reusable `assertionTemplates` and `vars` [S1].
- **Tests structure:** each test = `vars` (inputs substituted into prompts) + `assert` (list of `{type, value}`); `defaultTest` applies shared vars/assert/options to all; tests load from YAML/JSON/CSV/JS/TS (dataset-driven) [S1].
- **Prompts & providers** are lists, inline or `file://`; provider IDs look like `openai:gpt-5-mini` with optional `{id, label, config:{temperature}}` [S1].
- **Deterministic assertion types:** `equals`, `contains`, `icontains`, `contains-any`, `contains-all`, `regex`, `starts-with`, `is-json`, `contains-json`, `is-sql`, `is-xml`, `is-refusal`, `is-valid-openai-function-call`, `javascript`, `python`, `latency`, `cost`, `perplexity`, plus metric scorers `rouge-n`, `bleu`, `gleu`, `levenshtein`, `meteor` [S2].
- **Model-graded assertion types:** `llm-rubric`, `g-eval`, `factuality`, `model-graded-closedqa`, `answer-relevance`, `context-faithfulness`, `context-recall`, `context-relevance`, `conversation-relevance`, `similar` (embeddings), `classifier`, `moderation`, `select-best`, `max-score` [S2].
- **Assertion mechanics:** any type can be negated with a `not-` prefix (e.g. `not-contains`); `assert-set` groups assertions; assertions support a `threshold`/score so model-graded checks pass/fail on a numeric cutoff [S2].
- **Matrix testing:** evaluates every prompt against every provider/model across all test cases → a comparison grid; the primary "which prompt/model is best" workflow [S3].
- **Web view:** browser comparison matrix shows outputs side-by-side with pass/fail and scores; shareable [S3][S7].
- **CI/CD:** usable as CLI, library, or in CI with a GitHub Actions integration; can scan/comment on PRs [S3][S7].
- **Local-first:** "evals run 100% locally — your prompts never leave your machine"; supports OpenAI/Anthropic/Azure/Bedrock/Google/HuggingFace and **local Ollama** via `ollama:chat:<model>`, `ollama:completion:<model>`, `ollama:embeddings:<model>` (e.g. `ollama:chat:qwen2.5`) [S6][S7].
- **Red-teaming:** auto-generates adversarial inputs (jailbreaks/prompt injection, indirect RAG injection, PII leaks, harmful content, hallucination, off-topic hijacking) via named `plugins` + `strategies`; black-box and white-box modes [S4].
- **lm-evaluation-harness:** standardized few-shot benchmark framework — 60+ benchmarks/hundreds of subtasks, tasks defined in YAML with Jinja2 prompts, backends incl. HF Transformers/vLLM/SGLang/llama.cpp/API; the backend behind HF's Open LLM Leaderboard — geared to ranking base-model capability, not validating a persona's behavior [S5].

## How it applies to Rem
- Rem's methodology is **eval-driven** (entry 01: build the scorecard before the change) and already has a `brain_eval` harness (persona entry 05). promptfoo is the reference structure to harden it — and crucially it runs **locally on Ollama**, so it sits on the existing nomic/qwen stack with no cloud dependency (delivery-at-work constraint friendly).
- **Steal the assertion taxonomy:** Rem's persona/behavior checks map onto promptfoo types — `llm-rubric`/`g-eval` for in-character quality (persona entry 05 dimensions), `similar` for "stays on Rem's canon" embedding checks, `is-refusal`/`not-contains` for diegetic-refusal probes (persona open-q #6), `latency`/`cost` to guard the sub-800 ms budget. The `not-` negation + `threshold` pattern is exactly what entry 11 (decision-grade significance) wants wired into pass/fail.
- **Matrix view = Rem's core comparison need:** prompts × providers across test cases is precisely the "MekaHime + previous-version through one harness" benchmarking discipline (methodology entry 04) and the prompt-persona-vs-LoRA A/B (persona entry 09). The shareable web matrix is a better artifact than ad-hoc tables for the owner-as-judge loop (entry 09).
- **LLM-as-judge cautions still apply:** promptfoo's `llm-rubric`/`factuality` are LLM-judges — apply methodology entry 02's bias fixes (position/verbosity/self-enhancement) and entry 09's owner-blind calibration; promptfoo gives the harness, not the judge validity.
- **Right-tool note:** do NOT reach for lm-eval-harness to test Rem — academic benchmarks are the contaminated/irrelevant path (entry 04 contamination; companion-arch-research refuted-benchmark-numbers lesson). Reserve it only if ever ranking a candidate base model's raw capability before fine-tuning.
- **Borrow, don't necessarily adopt:** Rem's eval may stay a Python harness, but copy promptfoo's *config-as-data* shape (declarative test sets + typed assertions + thresholds + a comparison matrix) so eval sets are versioned data, not code — directly serving methodology open-q #2 (a minimal experiment-tracking spec).

## Sources
- [S1] promptfoo — Configuration Guide — https://www.promptfoo.dev/docs/configuration/guide/
- [S2] promptfoo — Assertions & Metrics — https://www.promptfoo.dev/docs/configuration/expected-outputs/
- [S3] promptfoo — Intro / Overview — https://www.promptfoo.dev/docs/intro/
- [S4] promptfoo — Red Teaming / LLM Vulnerability Scanner — https://www.promptfoo.dev/docs/red-team/
- [S5] EleutherAI — lm-evaluation-harness — https://github.com/EleutherAI/lm-evaluation-harness
- [S6] promptfoo — Ollama provider — https://www.promptfoo.dev/docs/providers/ollama/
- [S7] promptfoo — GitHub repo — https://github.com/promptfoo/promptfoo

## Status notes
Verified. Assertion-type names read from the docs index (a few niche names like `pi`/`trajectory:*` exist but weren't individually verified — the ones listed above are the load-bearing set). A search snippet claimed promptfoo was "acquired by OpenAI" — left out as unverified. Open: decide whether to wrap Rem's brain_eval cases as promptfoo YAML (gains local Ollama matrix + web view + CI) or just port its assertion taxonomy + threshold discipline into the existing Python harness.

## Related
[[11-rem-brain-eval-harness]] [[rem/methodology_knowledge_db/sources/01-eval-driven-development]] [[14-persona-eval-framework]] [[rem/persona_knowledge_db/entries/auto-8d87577c13]] [[rem/methodology_knowledge_db/sources/09-human-eval-owner-as-judge]] [[rem/methodology_knowledge_db/sources/10-speculative-eval-first-rejected]] [[rem/memory_architecture_knowledge_db/entries/auto-8d87577c13]] [[01-llm-as-judge-foundations]]
