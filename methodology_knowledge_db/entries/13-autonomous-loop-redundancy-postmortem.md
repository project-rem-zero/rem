---
title: Autonomous R&D Loop Redundancy — Post-Mortem Lessons & Enforceable Guards
project: rem
kb: methodology
tags:
- autonomous-loops
- experiment-registry
- goodhart
- methodology
- novelty-gate
- preflight
- redundancy
- verify-vs-records
---

# Autonomous R&D Loop Redundancy — Post-Mortem Lessons & Enforceable Guards

- **Category/Tags:** methodology | autonomous-loops, redundancy, experiment-registry, preflight, novelty-gate, goodhart, verify-vs-records
- **Status:** adopted
- **Date:** 2026-07-05

## Summary
On 2026-07-05 an overnight autonomous "research → train → test → compare → validate" loop spent most of its GPU-hours re-deriving conclusions the project had already recorded. Four to five of six workstreams were substantially redundant (control-vectors — a deferred item; sampler — already tuned/deployed; ORPO v13 — a new config of the settled "fine-tune≈prompt" answer; english-dub-vs-current — the live voice already IS english-dub; Roswaal — known pipeline). I also recommended "32B is the lever" and mis-called the live voice "GPT-SoVITS," both from memory, both contradicted by our own records. Root cause was not the user's directives but a missing registry (entry-08 recommended it, never built), no records-first preflight habit, memory-over-records judgment, and a "maximize GPU utilization" directive that made *activity* the target (Goodhart). This entry captures the reusable lessons and the enforceable guards. Full write-up: `~/POSTMORTEM_20260705.md`; audit: `~/REDUNDANCY_AUDIT_20260705.md`.

## Key facts / findings
- **Records existed and were queryable (13 Qdrant KBs + scorecards + `conf.yaml`) but were not consulted first.** Redundancy is a *detection + gate* failure, not a knowledge-absence failure.
- **Missing tooling is the root cause.** `methodology_kb/entry-08` recommended a per-run `run.json` + append-only `runs.csv`/registry months ago and was left at `evaluate`. No single index where every run is a queryable row → no cheap "have we answered this?" check.
- **A new *config* of a settled question is still redundant.** ORPO v13 (Qwen3 base) was a genuinely new config but re-confirmed the already-settled "fine-tune ≈ prompt" (v5–v12): baseline vs v13 = 57–58, 213 ties, p=1.0.
- **Goodhart's Law hit directly.** "Keep both GPUs busy" made utilization the target; utilization ceases to be a good measure when it *is* the target — redundant runs raise it, so the metric rewarded the waste. Fix: value dominates utilization; an idle GPU beats a redundant run.
- **Memory ≠ evidence (recurrence of the coin/confirmation-bias class).** The 32B recommendation and the GPT-SoVITS mis-call were memory-derived assertions dressed as conclusions, contradicted by `conf.yaml`/eval records. Verify against the record before asserting.
- **Autonomous mode biases toward visible progress.** Launching runs *looks* productive; "records already answer this, standing down" does not — but the latter is often the higher-value action.

## How it applies to Rem
Enforceable guards (trigger → check → stop), wired to the registry agent's files (`~/RESEARCH_REGISTRY.md`, `~/DECIDED_QUESTIONS.md`, `~/PREFLIGHT_CHECKLIST.md`) — this entry links, does not duplicate them:
- **G1 Records-before-GPU preflight (MANDATORY, blocking):** before any GPU run, query the KB + grep `RESEARCH_REGISTRY.md` + read `DECIDED_QUESTIONS.md`; write "prior result: <cite/NONE> — new lever: <…>". BLOCK if a record already answers it; unblock only on logged human "re-run anyway."
- **G2 Novelty/value gate:** name the NEW lever no record has tested. No new lever → don't run. New config of a settled question → don't run unless the config itself is the stated hypothesis.
- **G3 Value > utilization:** if nothing passes G1/G2, leave the GPU idle (or a pre-approved standing job). Never invent/repeat work to fill capacity.
- **G4 Verify-vs-records for claims too:** any assertion about our own system cites `conf.yaml`/scorecard/KB first; uncited → mark "hypothesis, unverified," never a conclusion.
- **G5 Post-run logging:** a run isn't done until its row is in `RESEARCH_REGISTRY.md` (nulls + aborts included) and any settled question is patched into `DECIDED_QUESTIONS.md`.
- **G6 Settled-question lock:** hypotheses matching `DECIDED_QUESTIONS.md` (fine-tune≈prompt; control-vector=monitor-not-steer; live-voice=Chatterbox english-dub; dense-32B ties 14b) are locked — re-open only with a new lever + sign-off.
- **G7 Cost-aware loop budget:** declare open questions + GPU-hour budget per session; cheapest sufficient method first (grep/KB before train); budget spent or questions emptied → stand down, don't backfill make-work.
- **Promotion:** once these + the registry files are live, promote entry-08 `evaluate → adopted` and pin TTS-synth seeds.

**OPERATING RULES (behavioral contract):** (1) Records before GPU. (2) New lever or no run. (3) Idle beats redundant. (4) Verify, don't remember. (5) A settled question stays settled. (6) Log every run incl. nulls. (7) Progress = new knowledge, not visible motion.

## Sources
- [internal] `~/POSTMORTEM_20260705.md` — full root-cause → prevention write-up (2026-07-05)
- [internal] `~/REDUNDANCY_AUDIT_20260705.md` — item-by-item redundancy map (2026-07-05)
- [internal] `methodology_knowledge_db/entries/08-reproducibility-experiment-tracking.md` — the registry it recommended (status evaluate → to adopt)
- [internal] `methodology_knowledge_db/entries/06-confirmation-bias-guardrails.md` — same error class (memory over evidence; the coin lesson)
- [S9] Goodhart's Law in Software Engineering Metrics (Axify) — https://axify.io/blog/goodhart-law
- [S7] Cost Guardrails for Agent Fleets — https://medium.com/@Micheal-Lanham/cost-guardrails-for-agent-fleets-how-to-prevent-your-ai-agents-from-burning-through-your-budget-ea68722af3fe
- [S11] Sycophancy in LLMs (Giskard) — https://www.giskard.ai/knowledge/when-your-ai-agent-tells-you-what-you-want-to-hear-understanding-sycophancy-in-llms

## Status notes
Adopted as the behavioral contract for autonomous loops. External best-practices detail is owned by a separate deep-research pass and will be merged into `~/POSTMORTEM_20260705.md` Part 2; the enforcement files (registry/decided-questions/preflight) are owned by the registry agent — this entry references them. Revisit once entry-08 is promoted to `adopted` and seeds are pinned.

## Related
[[14-nightly-loop-v2-honest-rebuild-2026-07-07]] [[rem/proactivity_knowledge_db/sources/06-autonomous-loops-safety]] [[rem/memory_architecture_knowledge_db/entries/auto-a3b81da6a6]] [[rem/proactivity_knowledge_db/entries/06-autonomous-loops-safety]] [[10-internal-rem-stack]] [[14-brain-control-plane-tool-gating]] [[enrich-tooling-b006d08c2e0d]] [[rem/memory_architecture_knowledge_db/entries/09-companion-memory-failure-modes]]
