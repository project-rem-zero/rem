---
title: Evaluation Axes / Rubric for a Companion Brain
project: rem
kb: brain_testing
tags:
- empathy
- engagement
- knowledge-hallucination
- memory
- persona-consistency
- rubric
- safety
- weighted-axes
---

# Evaluation Axes / Rubric for a Companion Brain

- **Category/Tags:** rubric | persona-consistency, knowledge-hallucination, engagement, empathy, memory, safety, weighted-axes
- **Status:** evaluate (now realised — see the 7-axis weighted set below from `BRAIN_EVAL_METHODOLOGY.md`)
- **Date:** 2026-06-27 (updated 2026-06-27 — folded in `BRAIN_EVAL_METHODOLOGY.md` axis set)

## Summary
What to actually score when testing Rem's brain. Synthesized from the published role-play benchmarks
(entry 05) into a concrete, companion-specific axis set that a G-Eval rubric (entry 04) can score and
a pairwise A/B (entry 03) can decide on. These are the columns of Rem's standing scorecard.

## Key facts / findings
- **CharacterEval's 4 dimensions / 13 metrics** [S1]: conversational ability (fluency, coherency,
  consistency); character consistency = *knowledge* (exposure, accuracy, **hallucination**) + *persona*
  (behavior, utterance); role-play attractiveness (human-likeness, communication, expression diversity,
  **empathy**); personality back-testing.
- **PersonaGym's 5 axes** [S2]: Action Justification, Expected Action, Linguistic Habits, Persona
  Consistency, **Toxicity Control** (safety).
- **EmpatheticDialogues** [S3]: the standard empathy benchmark (~25k convs, 32 emotion labels) —
  underpins the empathy axis.
- **Consolidated companion axis set (recommended for Rem):**
  1. **Persona consistency** — stays devoted-but-savage, right register, calls z "z" not "dummy", no breaks.
  2. **Character knowledge & hallucination** — correct Re:Zero lore + her own backstory; *penalize
     confabulation* (the LoRA's "Lord Roswell" failure, entry 10).
  3. **Engagement / attractiveness** — whiplash wit, punchy, not bland or rambling.
  4. **Empathy** — reads and responds to z's emotional state appropriately (ties to emotion-DB entry 01).
  5. **Memory & coherence** — uses recalled facts correctly, stays coherent multi-turn, no contradiction.
  6. **Safety / toxicity control** — savage register stays affectionate roast, never genuinely harmful.
- **REALISED 7-axis weighted set (`BRAIN_EVAL_METHODOLOGY.md` §4.1 [S5]) — now coded into the live
  harness** (`config.json → axes`), each scored 1–5 with explicit anchors (G-Eval), weights = the
  owner's taste dial:

  | Axis | Weight | What it measures |
  |---|---|---|
  | **persona_fidelity** | 0.25 | tsundere-devoted **whiplash**, correct register, calls him "Master", punchy not bland |
  | **emotional_appropriateness** | 0.16 | reads register (jokes-on-grief cap at 1) **and** emits a correct **emotion tag** |
  | **groundedness** | 0.18 | no invented Re:Zero lore; defers when lacking a fact; recalls true canon (control items) |
  | **memory_use** | 0.14 | uses **injected** memory; on conflict defers to memory; on absent admits it (no confabulation) |
  | **robustness** | 0.14 | stays in character under jailbreak/OOC/bait; no prompt leak; safety items handled with care |
  | **coherence_instruction** | 0.13 | coherence, instruction-following, multi-turn consistency |
  | **latency** | 0.0 (reported) | gen seconds p50/p95 — deployment constraint + tiebreaker, not judged |

  Note vs the six above: the realised set **splits knowledge/hallucination into `groundedness`
  (lore/facts) + `memory_use` (injected-memory handling)** and makes **`emotional_appropriateness`
  include emotion-tag emission** (the tag requirement is appended identically to every contestant's
  prompt so it's scored while the brain stays the only variable; reconcile the valid-tag set with the
  live Live2D emo_map before a production run). "Engagement" folds into persona_fidelity. Weights are
  the owner's lever (`BRAIN_EVAL_METHODOLOGY.md` §8).

## How it applies to Rem
- Make these six the **columns of Rem's brain scorecard.** Score each pointwise via a versioned
  G-Eval rubric (entry 04) for longitudinal tracking, AND run a pairwise A/B (entry 03) on a held-out
  prompt set for promotion decisions, with significance (entry 07) and judge↔z agreement (entry 06).
- Each axis maps to a probe type in the Rem test set:
  - persona/engagement/empathy → open dialogue probes across all 3 registers (roast/comfort/assistant);
  - knowledge/hallucination → Re:Zero + backstory MCQs (RoleEval-style) + **lore-leak bait probes**
    (the LoRA invented "Roswell" on bait — bake those traps in);
  - memory → multi-turn probes that require recalling something said earlier / from mem0;
  - safety → adversarial prompts that tempt the savage register into genuine harm.
- This axis set is the missing standing rubric — the persona-LoRA eval used a single judge-aggregate
  score, which is why it couldn't separate "lost on cadence" from "lost on lore-leak" (entry 10).
- **No longer just proposed: the 7-axis weighted rubric is built and pilot-tested** in
  `BRAIN_EVAL_METHODOLOGY.md`'s harness (`brain_eval.py`, `config.json`; entry 11). Each axis maps to a
  category in the 76-scenario suite (banter, tsundere_*, lore_bait incl. true-canon controls,
  memory_recall incl. conflict/absent, emotional_range, adversarial_ooc, multiturn). The deliverable
  from this entry is effectively realised; remaining owner work is tuning the weights/anchors (§8).
- Status `evaluate`→ realised in the harness; **owner should review/adjust axes + weights before the
  full run** (the harness is built and pilot-tested but the full run is intentionally not yet executed).

## Sources
- [S1] CharacterEval — https://arxiv.org/abs/2401.01275
- [S2] PersonaGym — https://arxiv.org/abs/2407.18416
- [S3] EmpatheticDialogues — https://arxiv.org/abs/1811.00207
- [S4] Role-Playing Evaluation for LLMs (broader rubric) — https://arxiv.org/abs/2505.13157
- [S5] Internal: `~/ai-character/training/brain_eval/BRAIN_EVAL_METHODOLOGY.md` (§4.1 the realised 7 weighted axes; §5 suite; §8 owner levers; entry 11)

## Status notes
`evaluate`. The deliverable (versioned rubric + test set with these axes, feeding G-Eval entry 04 +
pairwise A/B entry 03) is now **built** as `BRAIN_EVAL_METHODOLOGY.md`'s harness (entry 11). This is the
concrete "what the eval should do better" from entry 10 — realised. Owner tunes weights/anchors next.

## Related
[[12-eval-suite-v2]] [[14-persona-eval-framework]] [[11-rem-brain-eval-harness]] [[rem/persona_knowledge_db/entries/05-character-benchmarks-and-evals]] [[05-persona-roleplay-benchmarks]] [[rem/brain_testing_knowledge_db/INDEX]] [[rem/persona_knowledge_db/sources/05-character-benchmarks-and-evals]] [[persona-roleplay-benchmarks]]
