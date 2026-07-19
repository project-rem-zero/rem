---
title: Rem Build Methodology Knowledge DB — INDEX
project: rem
kb: methodology
---

# Rem Build Methodology Knowledge DB — INDEX

Persistent knowledge base on **how to RUN this build**: eval-driven/measure-first development, LLM-as-judge methodology, ablation discipline, benchmarking vs prior art, the living research loop, and confirmation-bias guards.

- **Host of record:** `ricksanchez` (headless Linux). DB lives at `~/work/methodology_knowledge_db/`.
- **Browse copy (OneDrive):** `C:\Users\m808b\OneDrive\Desktop\Rem_Review\docs\methodology_knowledge_db\`.
- **Queryable:** Qdrant collection `methodology_kb` on rick (:6333), embedded with `nomic-embed-text` on l3e7. See `QUERY.md` to search / re-ingest.
- **Family:** part of Rem's per-component knowledge DBs (`emotion_knowledge_db`, `brain_testing_knowledge_db`, `vision_knowledge_db`, `memory_architecture_knowledge_db`, `persona_knowledge_db`, `conversation_knowledge_db`, `proactivity_knowledge_db`, `methodology_knowledge_db`, plus `voice_training_db` / `motion_research_db`).
- **Last updated:** 2026-07-05 (updated — 13 entries).
13 [methodology/adopted] Autonomous-loop redundancy post-mortem (2026-07-05) — records existed but weren't queried first; missing registry (entry-08 never built) + Goodhart 'keep GPUs busy'; enforceable guards: records-before-GPU preflight, novelty gate, value>utilization, verify-vs-records, post-run logging, settled-question lock; the 7 OPERATING RULES.

---

## Entries

01 [eval-driven/adopted] Eval-Driven Development — build the eval/scorecard before the change; error-analysis-first; regression sets; don't chase pass rate.
02 [llm-judge/verified] LLM-as-a-Judge — pairwise vs pointwise, position/verbosity/self-enhancement bias + fixes, MT-Bench >80% agreement, length-control 0.94→0.98; verify judge↔owner agreement.
03 [ablation/verified] Ablation discipline — one variable at a time, negative controls + seeds + declared tuning budget; the rem_bd1 base-vs-data confound caught.
04 [benchmarking/adopted] Benchmarking vs prior art — fair baselines, full comparison spec, contamination inflation ~10.8%; MekaHime + previous-version through one harness; clean reference sets.
05 [methodology/adopted] Research-before-build + living cited KB — literature review then build, capture failures, cite-or-it's-an-impression; the five sibling DBs.
06 [methodology/verified] Confirmation-bias guardrails — pre-commit the decision rule, read the whole data, count-mismatch = stop sign; the owner's coin (Molon Labe) lesson.
07 [methodology/adopted] Objective measurement of subjective qualities — prosody/motion numbers as proxies calibrated to owner blind ground truth; pick a domain-valid proxy (jerk_rms not SPARC).
08 [methodology/evaluate] Reproducibility & experiment tracking — log seed/config/data/env per run; lightweight run.json + runs.csv; gaps: seed-pinning, single run index.
09 [methodology/adopted] Human eval / owner-as-judge — blind, randomized, structured (κ 0.04→0.52), binary; N=1 is the spec, calibrate auto-metrics to carry his taste.
10 [eval-driven/rejected] Rejected: speculative eval-first (imagined failures) & pass-rate chasing; a too-easy green metric is the tell — harden it.
11 [methodology/verified] Decision-Grade Significance for Small-N Companion Evals (N~30) — paired test + bootstrap CI for metric deltas, exact binomial for A/B win counts, and the sample sizes (15/34/199) you actually need
12 [eval-driven/verified] Eval-Harness Patterns — promptfoo's declarative YAML (prompts×providers×tests) + deterministic & model-graded (llm-rubric/factuality/similar) assertions, local Ollama, web matrix, CI/red-team; lm-eval-harness = academic benchmarks, wrong tool for persona behavior.


---

## How this DB is structured / how to add
See `SCHEMA.md` for the entry template and full add procedure. In short: new topic -> new `entries/<slug>.md` from the template -> note important citations in `sources/` -> add a line above -> add an object to `MANIFEST.json` -> re-ingest (`QUERY.md`) -> refresh the OneDrive copy.

## Open questions / next research
1. (ANSWERED 2026-06-27 → entry 11) Decision-grade significance for N~30: paired t/Wilcoxon + BCa bootstrap CI for metric deltas, exact-binomial for A/B win counts, pre-commit an effect-size floor; NEXT: wire a scipy wilcoxon/binomtest + BCa-bootstrap helper into the eval harness.
2. A minimal solo experiment-tracking spec (per-run run.json + append-only runs.csv); DVC vs files-only.
3. Standardize the owner blind A/B into a per-dimension rubric; log kappa of owner-vs-auto-metric over time.
4. Periodic proxy-validity re-checks: which acoustic/kinematic metrics still correlate with the owner's ear; retire drifted proxies.
5. A reusable contamination/purity gate for every reference-and-eval set (after the contaminated 'clean Rem' centroid incident).
6. A self-enhancement-safe judge panel policy as model families update (which judges, how often to re-validate agreement).

## Related
[[rem/memory_architecture_knowledge_db/INDEX]] [[rem/brain_testing_knowledge_db/INDEX]] [[rem/latency_knowledge_db/INDEX]] [[rem/methodology_knowledge_db/SCHEMA]] [[rem/proactivity_knowledge_db/INDEX]] [[rem/emotion_knowledge_db/INDEX]] [[rem/methodology_knowledge_db/QUERY]] [[rem/conversation_knowledge_db/INDEX]]
