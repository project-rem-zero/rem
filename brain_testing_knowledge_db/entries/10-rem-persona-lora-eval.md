---
title: The Rem Persona-LoRA Result & What Its Eval Should Do Better
project: rem
kb: brain_testing
tags:
- ab-test
- eval-critique
- internal
- lore-leak
- persona-lora
- qlora
---

# The Rem Persona-LoRA Result & What Its Eval Should Do Better

- **Category/Tags:** internal | persona-lora, qlora, ab-test, lore-leak, eval-critique
- **Status:** rejected (LoRA not deployed) / verified (result)
- **Date:** 2026-06-27 (updated 2026-06-27 — folded in `BRAIN_EVAL_METHODOLOGY.md`)

## Summary
The one time Rem's brain was formally A/B-tested: a persona/style QLoRA vs the live prompt-persona
brain. The fine-tune did NOT clearly beat the prompt, so it was staged, not deployed. This entry
records the result AND critiques the eval against the methods in this DB — because the eval got the
*decision* right but could have been more diagnostic and more rigorous.

## Key facts / findings (the result)
- **Setup:** 545 turn-pairs (352 cleaned EN-dub CORE lines + context, 178 synthesized devoted-savage
  bridge, 15 identity, 55 held-out). 8 QLoRA candidates on the 4090 (Unsloth). Best = **c8:
  Qwen2.5-14B, rank32, lr1e-4, 3ep, balanced** (eval_loss 2.057). Proven: 14B>7B, balanced>core-heavy, lr1e-4>2e-4.
- **Result vs live qwen3:14b:** judge aggregate 4.417 (c8) vs 4.438 (baseline) = tie; **order-swapped
  A/B head-to-head: baseline won 15, c8 won 5, 4 ties** → prompt-persona ≥ fine-tune.
- **Significance re-analysis (`BRAIN_EVAL_METHODOLOGY.md` §3.6 [S4]):** on the 20 decided pairs, 15/20
  for baseline = **win-rate 0.75, Wilson 95% CI ≈ [0.53, 0.89], two-sided binomial p ≈ 0.041** — *just*
  significant at 0.05. So "baseline beats c8" was **real but marginal**; the new 76-scenario suite is
  sized partly to tighten that interval.
- **Why the fine-tune lost (key finding):** a strong 14B + her persona SYSTEM PROMPT already nails the
  modern-companion cadence and stays grounded. The authentic dub CORE lines added an archaic register
  and **leaked Re:Zero lore on bait probes** (every candidate invented "Lord Roswell"/"Roswellia").
  Confirms the FINETUNE_VS_RETRIEVAL verdict: facts belong in retrieval; voice was already captured by the prompt.
- **Live truth:** the live brain is generic qwen3:14b + persona prompt — NOT a fine-tuned brain.
  Staged artifact: ollama `rem-brain-persona-v1`. Data/scripts/report under `~/ai-character/training/persona_lora/`.

## What its eval DID well / SHOULD do better (critique via this DB)
- **DID well:** order-swapped pairwise (position-bias mitigation, entry 02); used both an aggregate
  score and a head-to-head; tested multiple hyperparameter candidates; included lore-leak *bait probes*
  (caught the hallucination — the decisive finding).
- **SHOULD do better:**
  1. **Per-axis scores, not one aggregate** (entry 09). A single "judge aggregate 4.4" can't tell you
     the LoRA lost on *cadence/archaism* and on *lore-leak* separately — the bait probes caught the
     leak qualitatively, but a per-axis rubric (G-Eval, entry 04) would have *quantified* knowledge/
     hallucination vs persona vs engagement, making the failure legible.
  2. **Report significance** (entry 07). 15-5-4 → on 20 decided pairs, win-rate 0.75, **Wilson 95% CI
     ≈ [0.53, 0.89], exact binomial p ≈ 0.041** → the baseline edge is real but **marginal**. State the
     p-value + win-rate CI instead of just the raw count.
  3. **Judge↔z agreement** (entry 06). Have z vote on a sample, compute κ vs the judge — confirms the
     judge is measuring what z values before trusting "baseline wins."
  4. **Pin the decoding profile + seed** for both candidates (entry 08) so the comparison isn't
     confounded by sampling differences between runs.
  5. **Cross-family judge** (entry 02 self-enhancement) — note/avoid judging a qwen candidate with a
     qwen-family judge.

## How it applies to Rem
- The decision (don't deploy the LoRA; keep prompt-persona + retrieval for facts) stands and aligns
  with the field consensus. The improvement is **methodological**: next time run the eval through the
  standing rubric (entry 09) + G-Eval (entry 04) + significance (entry 07) + agreement (entry 06) +
  fixed decoding (entry 08). A pre-built next experiment exists (`ground_examples.json`, lore-deflection/
  identity hardening) — if re-run, evaluate it this richer way.
- **Every "SHOULD do better" item above is now BUILT** as `BRAIN_EVAL_METHODOLOGY.md`'s harness
  (`~/ai-character/training/brain_eval/`, entry 11): 7-axis G-Eval rubric (fixes #1), Wilson CI +
  binomial p (fixes #2), owner blind sheet → Cohen's κ gate (fixes #3), pinned decoding temp 0.7/top_p
  0.9/**seed 1337**/`think:false` (fixes #4), 3-judge **cross-family** panel — mistral-small3.1 + llama3.2
  + a secondary qwen2.5:14b (fixes #5). It is built and pilot-tested end-to-end; the full 76-scenario
  run is intentionally deferred until the owner tunes the axes/weights. **So if the grounding-hardened
  LoRA is re-run, the richer eval already exists — just run `brain_eval.py --phase all`.**

## Sources
- [S1] Internal: memory `persona-lora-result`; `~/ai-character/training/persona_lora/PERSONA_LORA_REPORT.md`
- [S2] Internal: `~/ai-character/staged/mem0/FINETUNE_VS_RETRIEVAL_RESEARCH.md` (the FT-vs-retrieval decision)
- [S3] Internal: `~/ai-character/staged/mem0/COMPETITIVE_AUDIT.md` (live-brain verification)
- [S4] Internal: `~/ai-character/training/brain_eval/BRAIN_EVAL_METHODOLOGY.md` (the built harness realising the "do better"; §3.6 significance re-analysis; entry 11)

## Status notes
`rejected` = the LoRA was not deployed. The eval critique is the actionable payload: it defines the
"do better" that entries 04/06/07/08/09 collectively provide. **`BRAIN_EVAL_METHODOLOGY.md` folded in
2026-06-27** — the harness that realises every critique point now exists (entry 11); the report was
absent at seed time and is now closed out.

## Related
[[rem/persona_knowledge_db/entries/09-rem-persona-lora-result]] [[rem/persona_knowledge_db/sources/09-rem-persona-lora-result]] [[11-rem-brain-eval-harness]] [[12-persona-baking-rnd-fair-retest]] [[14-persona-eval-framework]] [[15-self-distill-v2-v3-judged-eval]] [[12-eval-suite-v2]] [[rem/persona_knowledge_db/entries/01-system-prompt-vs-lora-for-persona]]
