---
title: Rem Brain-Testing Knowledge DB — INDEX
project: rem
kb: brain_testing
---

# Rem Brain-Testing Knowledge DB — INDEX

Persistent, growing knowledge base on **evaluating Rem's LLM / persona** ("brain testing"): how to
judge a candidate brain or persona, with what protocol and rubric, and how to know a result is real
(bias-controlled, agreement-checked, statistically significant). A permanent reference base — keep
appending (see `SCHEMA.md`).

- **Host of record:** `ricksanchez` (headless Linux). DB lives at `~/work/brain_testing_knowledge_db/`.
- **Browse copy (OneDrive):** `C:\Users\m808b\OneDrive\Desktop\Rem_Review\docs\brain_testing_knowledge_db\`.
- **Queryable:** Qdrant collection `brain_testing_kb` on rick (:6333), embedded with `nomic-embed-text`
  on l3e7. See `QUERY.md`.
- **Sibling DBs:** `~/work/emotion_knowledge_db/` (companion emotion), `~/work/voice_training_db/`,
  `~/work/motion_research_db/`.
- **Last updated:** 2026-06-27 (12 entries — folded in `BRAIN_EVAL_METHODOLOGY.md`: updated 01/07/09/10, added 11).

---

## Entries

- [LLM-as-a-Judge Foundations (MT-Bench & Chatbot Arena, Zheng 2023)](entries/01-llm-as-judge-foundations.md) — why a strong LLM can stand in for human preference (~80%+ agreement) + Elo/Bradley-Terry  [judge, mt-bench, chatbot-arena, bradley-terry]
- [LLM-Judge Biases & Mitigations](entries/02-llm-judge-biases-mitigations.md) — position / verbosity / self-enhancement bias and the cheap fixes (swap positions, reference-guided)  [bias, position-bias, verbosity-bias, mitigations]
- [Pairwise vs Pointwise Judging](entries/03-pairwise-vs-pointwise.md) — pairwise for promotion decisions, pointwise rubric for longitudinal tracking; pairwise is more manipulable  [protocol, pairwise, pointwise, robustness]
- [G-Eval — Rubric / Form-Filling Scoring with CoT](entries/04-g-eval-rubric-scoring.md) — the pointwise rubric engine: CoT steps + form-filling + probability-weighted scores  [judge, g-eval, rubric, pointwise]
- [Persona / Roleplay Benchmarks](entries/05-persona-roleplay-benchmarks.md) — CharacterEval / RoleBench / PersonaGym / InCharacter / CharacterBench / RoleEval: the blueprint for a Rem test set  [benchmark, charactereval, personagym, incharacter]
- [Judge–Human Agreement (Kappa, Alpha, Correlation)](entries/06-judge-human-agreement.md) — how much to trust the judge: κ/α/Spearman, thresholds, and the judge↔z check  [agreement, cohens-kappa, krippendorff-alpha]
- [Statistical Significance for Win-Rates (Small-N A/B)](entries/07-statistical-significance-winrates.md) — binomial/sign test, bootstrap CIs, and the brutal small-N power floor  [statistics, binomial-test, bootstrap, power]
- [Decoding-Parameter Control for Fair, Reproducible Eval](entries/08-decoding-parameter-control.md) — pin temperature/top_p/top_k/seed (and hardware) so the model is what's measured  [decoding, temperature, seed, reproducibility]
- [Evaluation Axes / Rubric for a Companion Brain](entries/09-eval-axes-companions.md) — the scorecard columns (now the realised 7 weighted axes from BRAIN_EVAL_METHODOLOGY)  [rubric, persona-consistency, hallucination, empathy, weighted-axes]
- [The Rem Persona-LoRA Result & What Its Eval Should Do Better](entries/10-rem-persona-lora-eval.md) — the one real Rem brain A/B (LoRA lost, p≈0.041), and the upgrades now built into entry 11  [internal, persona-lora, ab-test, eval-critique]
- [The Rem Brain-Eval Harness (Methodology v1.0.0)](entries/11-rem-brain-eval-harness.md) — the built, pilot-tested harness: 7 axes, 3-judge cross-family panel, pointwise+pairwise, Wilson/binomial, κ gate, retrieval split, 76 scenarios  [internal, harness, methodology, panel, kappa, significance]
- [Rem Evaluation Suite v2 - Unified 19-Axis, Discriminative, Tagged & Versioned](entries/12-eval-suite-v2.md) - whole-companion test: eval_suite_v2.json = 153 probes across 19 axes (run by persona_eval.py w/ persona_eval_config_v2) + mirrored prompt_suite_v2.json = 164 scenarios for brain_eval.py; every probe tagged by axis + difficulty + owner_blind; both harnesses run unchanged, built/full-run deferred to owner  [internal, suite, 19-axes, discriminability, canon-fidelity, mekahime-bar]

---

## How this DB is structured / how to add
See `SCHEMA.md`. In short: new topic → new `entries/<slug>.md` → note citations in `sources/` →
add a line above → add to `MANIFEST.json` → re-ingest (`QUERY.md`) → refresh OneDrive copy.

## Open questions / next research
1. ✅ DONE (built) — versioned Rem test set (76 scenarios), G-Eval 7-axis rubric, significance + CIs +
   judge↔owner κ + fixed decoding, cross-family judge panel: all realised in `BRAIN_EVAL_METHODOLOGY.md`
   (entry 11). Items 1–5 below are superseded by that harness; remaining work is owner tuning + the run.
2. **Owner:** review/adjust axis weights + rubric anchors + emotion-tag valid set before the full run (entry 11 §8).
3. **Owner:** add a stronger different-family judge (hosted frontier) for the final call (both contestants are Qwen).
4. Execute the full 76-scenario run (`brain_eval.py --phase all`) once tuned, then the owner blind sheet → κ.
5. ✅ DONE — **`BRAIN_EVAL_METHODOLOGY.md`** folded in 2026-06-27 (→ entries 01/07/09/10 updated, entry 11 added).
6. If the persona-LoRA is re-run (grounding-hardened), evaluate it via the built harness (entries 10, 11).

## Related
[[rem/emotion_knowledge_db/INDEX]] [[rem/latency_knowledge_db/INDEX]] [[rem/methodology_knowledge_db/INDEX]] [[rem/brain_testing_knowledge_db/SCHEMA]] [[rem/conversation_knowledge_db/INDEX]] [[rem/proactivity_knowledge_db/INDEX]] [[rem/vision_knowledge_db/INDEX]] [[rem/memory_architecture_knowledge_db/INDEX]]
