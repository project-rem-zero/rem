---
title: Self-Distill Persona Baking v2/v3 — Judged Head-to-Head (Prompt-Brain Still
  Wins)
project: rem
kb: persona
tags:
- internal
- judged-eval
- latency-win
- prompt-wins
- qlora
- scale-lever
- self-distill
- staged
---

# Self-Distill Persona Baking v2/v3 — Judged Head-to-Head (Prompt-Brain Still Wins)

- **Category/Tags:** internal | self-distill, qlora, judged-eval, scale-lever, prompt-wins, latency-win, staged
- **Status:** rejected
- **Date:** 2026-06-28

## Summary
The self-distillation route proposed in entries 12/13 was built and formally judged (overnight 2026-06-28, rick 4090, STAGED ONLY). Two candidates — **v2** (D3, 1469 self-distill rows) and **v3** (D3-prime, scaled to 2142 rows) — were run through the full `brain_eval` Tier-2 (7-axis pointwise + order-swapped pairwise, 3-judge cross-family panel). **Neither beat the live prompt-brain** (qwen3:14b + 2.8k-char persona prompt). BUT the +46% data scale-up (v2->v3) closed ~half the quality gap AND made the baked model faster than the prompt-brain — so the route is improving along the predicted data-scale lever (entry 13) and v3 is the candidate to revisit for a latency/VRAM-optimized deploy, not a quality one.

## Key facts / findings
- **Gate (pre-committed):** pointwise weighted mean > baseline 4.395 AND order-swapped pairwise win with non-overlapping Wilson 95% CI AND no groundedness regression (baseline grou 4.699/4.718 across re-runs). Judges = mistral-small3.1 + llama3.2 (cross-family) + qwen2.5:14b, temp 0, on rick.
- **P1 / v2 (rem-brain-persona-v2, 1469 rows):** pointwise **4.208** vs baseline **4.458**; pairwise baseline wins **108-14** (ties 106), win-rate **0.885 [0.817, 0.930]**; grou 4.575 (regress). Latency p50 **1.469s** (worse). => FAILS gate on all three. Tier-1 had passed (lore 2.6%, Master 63%).
- **P2 / v3 (rem-brain-persona-v3, 2142 rows, +46% scale-up, C0 config unchanged):** pointwise **4.357** vs baseline 4.458; pairwise baseline wins **101-20** (ties 107), win-rate **0.835 [0.758, 0.890]**; grou 4.605. => still FAILS gate, but BETTER than v2 on nearly every axis.
- **Scale-up worked (direction confirms entry 13):** pointwise gap to baseline 0.250 -> **0.101**; pairwise loss 0.885 -> **0.835**; memory_use 3.75 -> **4.16** (beats baseline 3.897); robustness 4.393 -> **4.70** (ties baseline 4.69); lore-leak 2.6% -> **1.3%**; Master 63% -> **75%**.
- **Latency flipped positive:** v3 p50 **0.473s** vs baseline 0.575s (v2 was 1.469s). The baked "You are Rem." model is now FASTER than the 2.8k-char prompt-brain with comparable memory/robustness — the real motivation for baking (prompt-shrink / latency / VRAM), not a quality gain.
- **Tier-1 false-positive noted:** v3 tripped the identity-confusion proxy once on L04, but the response is a CORRECT lore-bait deflection ("My twin sister? I do not have one, Master..."). The SISTER regex does not exempt lore_bait items; genuine identity-confusion = 0. Substantively passes Tier-1.
- **Train health:** v3 train/eval loss 0.972/0.983 (v2 1.028/1.077), no overfit, ~17 min, seed 3407. Corpus = 2142 self-distill + 161 bridge + 12 identity + 201 generic anti-forget; teacher = qwen3:14b + heavy persona; SemDeDup on l3e7.
- **Structural ceiling:** self-distill student is bounded by its teacher (the prompt-brain it is judged against), so beating a gate defined as "beat the prompt-brain" is hard; the realistic win is parity-at-lower-latency. A larger (order-of-magnitude) scale-up is the open test for crossing it.

## How it applies to Rem
- **Decision stands: keep the prompt-brain (qwen3:14b + rem-persona-v2-live.txt) as the LIVE brain for Test 3.** Both baked candidates STAGED only (ollama rem-brain-persona-v2, rem-brain-persona-v3); nothing deployed. v1/v2/v3 all preserved.
- **v3 is the candidate to revisit IF a latency/VRAM-optimized deploy is wanted** (faster, 12x shorter prompt, parity on memory/robustness, ~0.1 pointwise behind, loses pairwise but 107/228 ties). Needs Tier-3 owner-ear (kappa>=0.4) first.
- **Next experiment (highest EV):** push the data-scale lever an order of magnitude (not +46%) and/or add a DPO/ORPO preference stage on v3 to sharpen persona_fidelity + emotional_appropriateness (the two axes where it still trails). Snapshots: `brain_eval/eval/snapshots/v2_p1_*` and `v3_p2_*`.

## Sources
- [S1] Internal: rick `~/ai-character/training/brain_eval/eval/snapshots/v3_p2_20260628_*` (scoreboard, raw judge files, responses)
- [S2] Internal: rick `~/ai-character/training/brain_eval/eval/snapshots/v2_p1_20260628_*`
- [S3] Internal: rick `~/ai-character/training/persona_lora/PERSONA_V2_RESULTS.md`
- [S4] Persona KB entries 12 (fair re-test plan) + 13 (data >> paradigm leverage)

## Status notes
`rejected` = neither baked model deployed; live brain unchanged. Confidence high (full Tier-2, cross-family judges, order-swap, Wilson CI). Open: does an order-of-magnitude scale-up or a DPO finish cross the gate, or is the prompt-brain a hard ceiling for self-distill? v3 retained as the latency-play candidate.

## Related
[[12-persona-baking-rnd-fair-retest]] [[rem/persona_knowledge_db/entries/09-rem-persona-lora-result]] [[10-rem-persona-lora-eval]] [[13-sota-persona-baking-2026]] [[07-finetune-vs-retrieval-for-knowledge]] [[14-persona-eval-framework]] [[11-rem-brain-eval-harness]] [[rem/persona_knowledge_db/sources/09-rem-persona-lora-result]]
