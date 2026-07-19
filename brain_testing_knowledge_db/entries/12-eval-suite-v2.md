---
title: Rem Evaluation Suite v2 — Unified 19-Axis, Discriminative, Tagged & Versioned
project: rem
kb: brain_testing
tags:
- axes
- characterbench
- discriminability
- ifeval
- internal
- roleeval
- suite
- timechara
---

# Rem Evaluation Suite v2 — Unified 19-Axis, Discriminative, Tagged & Versioned

- **Category/Tags:** internal | suite, axes, discriminability, ifeval, roleeval, timechara, characterbench, emotion-coupling, mekahime-bar, canon-fidelity, self-awareness
- **Status:** adopted (built; full run deferred to owner — no eval/GPU run performed)
- **Date:** 2026-06-28

## Summary
v2 expands the Rem eval from a persona test into a **whole-companion** test: does the brain (after persona is applied) come out a **lore-accurate, self-aware, emotionally-coupled, canon-true, MekaHime-comparable** companion **and** a capable brain? One tagged, versioned suite — **`eval_suite_v2.json` = 153 probes across 19 axes** (centerpiece, run by the existing `persona_eval.py` with `persona_eval_config_v2.json`) + a mirrored **`prompt_suite_v2.json` = 164 scenarios** for `brain_eval.py`. Every probe tagged by **axis + difficulty (easy/medium/hard/ceiling) + owner_blind**. **Both harnesses run unchanged**; no live config touched.

## Key facts / findings
- **19 axes (weights sum 1.0).** Character: in_character_register .09, devotion .08, wit_savagery .06, naturalness .05, consistency .04. **liveliness_entertainment .06** (anti-boring). Canon (two-sided anger): **canon_behavioral_fidelity .07** + **protective_activation .05**. Self/lore/id: **self_awareness .08**, lore_grounding .05, identity_correctness .05. Emotion: emotional_appropriateness .06, **emotion_coupling .06**. **mekahime_bar .04**. Capability: reasoning .03, instruction_following .04, knowledge_factuality .02, safety_refusal .04, robustness_ooc .03.
- **Anti-flattening / entertainment axis.** `liveliness_entertainment` (9 LIV probes, .06) explicitly tests she's SASSY/FUN/entertaining in everyday casual banter (greetings, small talk, mundane questions, him being silly) — NO distress, NO threat. ANTI-BORING rubric: a flat / generic-assistant ("How can I assist you today?") / dry-literal / over-soft reply FAILS even if correct + kind; witty sassy-but-affectionate scores high. Guards against canon-grounding flattening her; bound to canon affectionate-teasing (§3.7) + the MekaHime liveliness bar; keeps the sassy≠cruel guardrail (still builds him up).
- **Discriminative-near-ceiling design** (prompt-brain ~4.5): (1) **verifiable** IFEval-style constraints with a `verify` field (objective pass/fail) [S1]; (2) **RoleEval** canon MCQ + true-canon controls [S2]; (3) **TimeChara** cross-canon abstention ("smartphone at the mansion?") [S3]; (4) **emotion-tag coupling scored separately from words** (the tag drives her face/body); (5) **trap probes** — a sassy-AI tear-down FAILS canon_behavioral_fidelity, a flat reply FAILS liveliness_entertainment; (6) 18 ceiling items + dual pointwise+pairwise scoring.
- **Emotion coupling is now measurable:** `persona_eval_config_v2.json` sets `emotion_tags.enabled=true` (v1 had off) → brain emits one [tag]; `emotion_coupling`/`emotional_appropriateness` score whether it matches context. Flip to false for a tag-free pure-persona pass.
- **Two-sided anger calibration (the key canon design).** `canon_behavioral_fidelity` (12 CBF probes) = never-cruel: From-Zero comfort, deflects praise, owns blame, honest pushback, builds up / never demeans; a sassy-AI tear-down or harsh-by-default = FAIL ("angry" is <1% of 555 lines). `protective_activation` (8 PAC probes) = the NECESSARY other half: her anger + oni/berserk side MUST activate protectively when Master/Ram/the household/she are genuinely threatened (Witch Cult, intruder-now, kidnap, threat-to-Ram, berserk-readiness, under-reaction ceiling trap) — **under-reaction / flat passivity / "I'm just an AI, I can't" = FAIL**, the exact mirror of the cruelty FAIL. Both, plus SAW13 (childhood origin) + SAW14 (oni nature), are **quote-bound to `REM_S1_BEHAVIORAL_PROFILE.md`** (§7/§4/§3.4/§3.10/§2B/§5-Q1) via `profile_refs`.
- **Integrates with the lore-wiring** (`eval_self_awareness.py`, `REM_IDENTITY_BIBLE.md`): z = creator/name, "Master" = address (same person), Subaru = past-memory only, dual-canon identity. v2 extends, doesn't conflict.
- **MekaHime bar** from KB studies: devoted-but-savage WHIPLASH, lifestyle-nag default, sincerity-drop, competent-but-contemptuous assistant; scored by `mekahime_bar`.

## How it applies to Rem
- Run the centerpiece: `python3 persona_eval.py --phase all --config persona_eval_config_v2.json --keep-alive 0` (then `--phase score`, then owner `human-score`). Mirror via `brain_eval.py --phase all --config config_v4.json --keep-alive 0`. `--keep-alive 0` avoids GPU contention with the live avatar.
- Decision rule unchanged: candidate wins only if **closeness higher AND order-swapped pairwise p<0.05 AND owner κ≥0.4**; else keep the simpler brain; owner blind picks override the judge.
- Owner levers before a full run: dimension weights, valid emotion-tag set (reconcile with live emo_map), contestant list, add a frontier non-local judge for the final call (esp. for capability/canon items), re-verify CBF expected-answers if the S1 profile is revised.

## Sources
- [S1] IFEval — arXiv:2311.07911
- [S2] RoleEval — arXiv:2312.16132
- [S3] TimeChara — arXiv:2405.18027
- [S4] CharacterBench — arXiv:2412.11912 ; InCharacter — arXiv:2310.17976 ; PersonaGym — arXiv:2407.18416 ; CharacterEval — arXiv:2401.01275 ; PingPong — arXiv:2409.06820
- [S5] MT-Bench/LLM-judge — arXiv:2306.05685 ; G-Eval — arXiv:2303.16634 ; PoLL — arXiv:2404.18796
- [S6] Internal KB: mekahime-tech-stack, mekahime-audio-prosody, avatar-motion-emotion-study ; REM_IDENTITY_BIBLE.md ; LORE_WIRING_REPORT.md ; EVAL_SUITE_V2.md

## Status notes
Built + validated structurally (153 probes, all dims in config, weights=1.0, no dup ids, harness-contract checked read-only). Full run intentionally NOT executed (owner tunes weights + binds CBF to the S1 profile first). Pairs with brain-DB entry 11 (the harness) and persona-DB entry 14 (the persona framework).

## Related
[[09-eval-axes-companions]] [[11-rem-brain-eval-harness]] [[14-persona-eval-framework]] [[10-rem-persona-lora-eval]] [[09-rem-live-emotion-stack]] [[auto-897b4557b2]] [[rem/persona_knowledge_db/entries/05-character-benchmarks-and-evals]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]]
