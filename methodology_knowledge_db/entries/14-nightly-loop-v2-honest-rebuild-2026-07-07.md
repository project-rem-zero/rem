---
title: Nightly Loop v2 — Honest Autonomous R&D Rebuild (2026-07-07)
project: rem
kb: methodology
tags:
- autonomous-loops
- deep-research
- fabrication-guard
- honest-verdicts
- map-elites
- mechanism-novelty
- methodology
- sandbox-validation
---

# Nightly Loop v2 — Honest Autonomous R&D Rebuild (2026-07-07)

- **Category/Tags:** methodology | autonomous-loops, honest-verdicts, mechanism-novelty, sandbox-validation, fabrication-guard, deep-research, MAP-Elites
- **Status:** adopted
- **Date:** 2026-07-07

## Summary
Rebuilt the nightly autonomous R&D loop per a deep-research synthesis (74/75 claims adversarially confirmed; full doc: `Rem_Review\docs\Nightly_Loop_Research_Synthesis_2026-07-07.md` + rick `~/work/night_loop/v2/LOOP_RESEARCH_SYNTHESIS.md`). Killed a live fabrication, root-caused the crash-loop, and added five REAL modules so the loop runs continuously with trustworthy verdicts.

## Key facts / findings
- **Fabrication recurs in disguise.** `research_probe.py` (body of ~85% of runs) synthesized `baseline`/`candidate`/`delta` from a HASH of the experiment text and emitted them as real `baseline_compare` — fabrication even after the earlier P1a relabel to "EXPLORATORY." Fix: honest default = verdict `DEFERRED`, `baseline_compare=None` ("hypothesis logged, not measured"); real numbers ONLY from a real sandbox measurement.
- **Crash-loop root cause was a contract violation, not a race.** `EXPLORATORY` is not a valid `AdapterResult.verdict` (allowed: WIN/LIVE/NULL/DEFERRED/REJECTED/SUPERSEDED/MARGINAL) — every generated probe failed `run_adapter` type-check → logged as crash → `consecutive_failures` spiked → halt. One-word fix (DEFERRED) resolved it.
- **Mechanism-aware novelty beats embedding-cosine.** Cosine conflates *same-topic* with *same-method*, so it false-rejects a new mechanism on a saturated pillar. MEASURED on the real corpus: mechanism-judge F1 0.857 vs cosine 0.571; keep cosine as the cheap prefilter, mechanism-judge as the accept/reject decision (gray zone 0.75-0.92).
- **Honest WIN protocol (never fabricate a pass).** No verdict from one run: seed-replicate (mean/std) -> three-axis score (task-outcome / mechanism-fidelity / epistemic-honesty) -> regime-shift honesty check -> Benjamini-Hochberg FDR across the night's batch. The gate ONLY demotes (WIN->MARGINAL/NULL), never inflates; fails closed on judge/infra error.
- **Where-to-explore = coverage, not distance.** MAP-Elites archive over {module x mechanism-family x method-type}, target EMPTY cells. From the real registry: saturated = persona/memory/vision/latency/emotion/voice; true empty gaps = home, methodology; thin = proactivity/conversation/facetime. A non-stationary bandit reallocates off saturated pillars automatically.
- **Direct-implementation autonomy is sandboxed + gated (DGM pattern).** Generated ideas carrying a `change_spec` are implemented + measured for real in an isolated sandbox (real embeddings), validated by the honest gate, then STAGED for human approval — never deployed to live Rem.

## How it applies to Rem
The loop now: runs forever without crash-looping; generates diverse gap-inclusive ideas (mechanism-novelty gated, no re-saturation); logs un-measured ideas honestly as DEFERRED; really implements+measures the idea-types it has recipes for (first: memory recency/retrieval-blend); produces honest verdicts (WIN survives rigor, else NULL); and only human-gates the final live deploy. Immutable gate/log untouched. This entry + the synthesis are the reference for all future loop work.

## Decisions ratified 2026-07-07
Keep loop running (auto-pause during live use); build voice+latency sandbox recipes next; keep the honesty gate strict (a missed win is cheaper than a fabricated one); trust mechanism-novelty with cosine-vs-mechanism logging for confirmation; focus gap work on companion-central modules (proactivity/conversation/persona/emotion) not home/methodology; keep live-deploy human-gated; stay on qwen3:30b-a3b (35b spills a 24GB card).

## Related
[[13-autonomous-loop-redundancy-postmortem]] [[IMPROVEMENT_ROADMAP]] [[05-pipeline-optimization]] [[rem/proactivity_knowledge_db/sources/06-autonomous-loops-safety]] [[auto-0cda386e21]] [[HOW_TO_PROCEED]] [[rem/persona_knowledge_db/entries/auto-2dc509adcb]] [[rem/vision_knowledge_db/entries/auto-2dc509adcb]]
