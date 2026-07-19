---
title: Rem's Own Persona-LoRA Result (Staged, Not Deployed)
project: rem
kb: persona
tags:
- ab-test
- internal
- lore-leak
- persona-lora
- prompt-wins
- qlora
---

# Rem's Own Persona-LoRA Result (Staged, Not Deployed)

- **Category/Tags:** internal | persona-lora, qlora, ab-test, lore-leak, prompt-wins
- **Status:** rejected
- **Date:** 2026-06-27

## Summary
Rem's persona was formally A/B-tested once: a persona/style QLoRA on Qwen2.5-14B vs the live prompt-persona brain. The fine-tune did **not** beat the prompt, so it was staged, not deployed. This is the concrete, in-house confirmation of the field rule in entry 01 — for a single-user companion on a strong base, a good system prompt already captures the voice, and a lore-tainted LoRA *adds* hallucination. `rejected` = the LoRA was not shipped; the live brain is generic qwen3:14b + persona prompt.

## Key facts / findings
- **Setup:** 545 turn-pairs (352 cleaned EN-dub CORE lines + context, 178 synthesized devoted-savage bridge, 15 identity, 55 held-out); 8 QLoRA candidates on the 4090 via Unsloth. Best = **c8: Qwen2.5-14B, rank32, lr1e-4, 3ep, balanced** (eval_loss 2.057). Proven: 14B>7B, balanced>core-heavy, lr1e-4>2e-4 [internal: 10-rem-persona-lora-eval / PERSONA_LORA_REPORT].
- **Result vs live qwen3:14b:** judge aggregate 4.417 (c8) vs 4.438 (baseline) = tie; order-swapped head-to-head **baseline won 15, c8 won 5, 4 ties** → prompt-persona ≥ fine-tune [internal: 10-rem-persona-lora-eval].
- **Significance:** on 20 decided pairs, 15/20 for baseline = win-rate 0.75, Wilson 95% CI ≈ [0.53, 0.89], two-sided binomial p ≈ 0.041 — real but *marginal* [internal: BRAIN_EVAL_METHODOLOGY §3.6].
- **Why the fine-tune lost (the key lesson):** a strong 14B + the persona *system prompt* already nails the modern-companion cadence and stays grounded. The authentic dub CORE lines added an archaic register **and leaked Re:Zero lore on bait probes — every candidate invented "Lord Roswell"/"Roswellia."** Confirms FINETUNE_VS_RETRIEVAL: facts belong in retrieval; the voice was already captured by the prompt [internal: 10-rem-persona-lora-eval][internal: FINETUNE_VS_RETRIEVAL].
- **Eval critique (what to do better next time):** per-axis G-Eval scores (not one aggregate), report significance (Wilson CI + p), judge↔owner κ agreement, pinned decoding+seed, cross-family judge panel — all now built as the `brain_eval` harness (entry 05) [internal: 10-rem-persona-lora-eval].

## How it applies to Rem
- **Decision stands:** keep prompt-persona + retrieval-for-facts; do not deploy the LoRA. Live brain = generic qwen3:14b + `rem-persona-v2-live.txt`; staged artifact only = ollama `rem-brain-persona-v1` [internal: 10-rem-persona-lora-eval].
- If a persona LoRA is ever revisited, train on **style only** (strip lore from the data) and run it through the richer eval (`brain_eval.py --phase all`) with the lore-deflection `ground_examples.json` experiment.
- This entry is the empirical anchor for entry 01's "prompt usually wins for a single-user companion" claim — it's not just literature, it's Rem's measured result.

## Sources
- [S1] Internal: rick `~/ai-character/training/persona_lora/PERSONA_LORA_REPORT.md`
- [S2] Internal: rick `~/work/brain_testing_knowledge_db/entries/10-rem-persona-lora-eval.md`
- [S3] Internal: rick `~/ai-character/staged/mem0/FINETUNE_VS_RETRIEVAL_RESEARCH.md`
- [S4] Internal: rick `~/ai-character/training/brain_eval/BRAIN_EVAL_METHODOLOGY.md` (§3.6 significance; the "do better" harness)

## Status notes
`rejected` = the LoRA was not deployed (the result is verified; the artifact was shelved). The actionable payload is the lore-leak lesson + the now-built eval methodology for any re-run.

## Related
[[10-rem-persona-lora-eval]] [[rem/persona_knowledge_db/sources/09-rem-persona-lora-result]] [[12-persona-baking-rnd-fair-retest]] [[15-self-distill-v2-v3-judged-eval]] [[rem/persona_knowledge_db/entries/01-system-prompt-vs-lora-for-persona]] [[rem/persona_knowledge_db/INDEX]] [[auto-80f4f132a1]] [[05-persona-roleplay-benchmarks]]
