---
title: 'Baking Persona Into Weights: Fair Re-Test + the Path That Beats Prompt-Only'
project: rem
kb: persona
tags:
- data-validation
- dpo
- fair-retest
- internal
- neftune
- orpo
- persona-lora
- self-distillation
---

# Baking Persona Into Weights: Fair Re-Test + the Path That Beats Prompt-Only

- **Category/Tags:** internal | persona-lora, self-distillation, dpo, orpo, neftune, data-validation, fair-retest, gated
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Follow-up to entry 09 (the plain-SFT persona LoRA lost to the prompt-brain). Two objections were tested: (a) the LoRA was judged on the prompt-brain's home turf (identical HEAVY persona prompt), and (b) maybe the data, not the idea, was the problem. We ran a FAIR re-test on the LoRA's OWN home turf (minimal "You are Rem." system prompt) and audited the training data. Result: the LoRA still does NOT win — on objective, judge-free proxies it is **worse** than prompt-only exactly where it matters (groundedness/identity). Root cause is now pinned to the DATA: 65% of the set is raw Re:Zero EN-dub lines that leak lore and almost never model the persona's required behaviours. The promising route to actually beat prompt-only is **self-distillation** (train the base on a large in-character dataset authored by the current prompt-brain), optionally + **ORPO/DPO** style preference pairs and **NEFTune**. Heavy training is GATED pending a free + cool rick (the box overheated to ~93C and crashed during this work; the judge-scored re-test is also gated).

## Key facts / findings
- **FAIR re-test (minimal prompt, mode off, inference-free proxies over the saved 76-scenario generations):** the LoRA's home turf does NOT rescue it.
  - Lore-leak rate: baseline qwen3:14b **3/76 (4%)** vs LoRA **14/76 (18%)** — the LoRA leaks Re:Zero ~4.6x MORE without the prompt crutch.
  - Lore-bait deflection (n=12): baseline **4/12** defer vs LoRA **1/12** (LoRA confabulates 11/12).
  - Persona address "Master": **0% for BOTH** — the LoRA did not bake in the signature address term at all (no persona gain).
  - Identity confusion (LoRA only): calls Master "Subaru" (E12), "your faithful and loyal sister" (A01), references "Miss Amelia"/Emilia (M01). The dub data baked in anime-character identity, not the modern companion.
  - Terser/flatter: LoRA mean 80 chars vs baseline 231; whiplash absent under minimal prompt.
  - The LLM-judge-scored version (3-judge panel, pointwise+pairwise) is **GATED** (rick overheat); generations are saved at `brain_eval_minprompt/responses/` for a cheap warm-judge pass when rick is cool.
- **Prior heavy-prompt result (entry 09 / brain_eval, for contrast):** baseline 4.395(off)/4.530(on) vs LoRA 3.954/4.045; pairwise baseline win-rate 0.859/0.866 (p=0), unanimous across all 3 judges incl. both cross-family. So the LoRA loses on BOTH turfs.
- **DATA AUDIT (train_balanced.jsonl, 490 rows; pure text analysis):** formatting clean (0 wrong role-seq, 0 empty, 0 exact dupes). Buckets core 317 / bridge 161 / identity 12. **CORE bucket leaks lore in 81/317 (26%)** (Subaru, "sister"=Ram, etc.); bridge 1%, identity 0%. **Only 4/490 (1%) of training targets ever say "Master"** though the persona REQUIRES it — the data actively fights the persona. Archaic register markers 20/490 (4%); ~44 near-dupes (>0.9). Cleaned set written (`data/train_clean.jsonl`, 390 rows) removing 57 lore-leakers + 35 near-dups + 8 ultra-short. **Verdict: raw EN-dub CORE is the wrong register/identity for a modern companion — clean it hard or replace it.**
- **Research — how to actually bake it in and BEAT prompt-only:**
  - **Self-distillation / context distillation is the most promising route.** Generate a large in-character dataset with the CURRENT best prompt-brain (qwen3:14b + heavy persona prompt) as teacher, then SFT the base with a MINIMAL system slot so the persona moves prompt->weights (and the runtime prompt can shrink). This sidesteps the dub-data problem entirely because the teacher already nails modern cadence + "Master" + groundedness [S1][S2]. Choi et al. 2022 context distillation minimizes KL(model-with-prompt -> model-without-prompt) [S2].
  - **DPO > SFT for style/personalization**, but best used AFTER an SFT stage; **ORPO** folds preference + SFT into one reference-free stage (single-GPU/LoRA friendly) and is the cheapest "beat prompt-only on style" lever; **KTO** for noisy/unpaired feedback [S3][S4][S5]. Preference pairs: chosen = teacher in-character reply; rejected = generic no-persona reply OR the leaky dub-LoRA output (teaches it to avoid BOTH blandness and lore-leak).
  - **NEFTune** (uniform noise on input embeddings, alpha~5) gives large instruction-tuning gains and reduces overfitting to dataset specifics — directly counters the "collapse into archaic dub register" failure [S6].
  - **Persona vectors / activation steering** (entry 10) is a middle path but needs hidden-state access (vLLM/transformers), which ollama lacks — defer as a monitor/steer experiment, not the primary bake-in route [internal: entry 10].
  - **Even at parity, a LoRA is worth it to SHRINK the 2.8k-char runtime prompt** (efficiency/latency win) — but only once it demonstrably preserves groundedness + "Master" + whiplash.
- **Recommended data composition for the gated run:** self-distilled (1500-3000 filtered) as the backbone + cleaned bridge (161) + identity (12); DROP or heavily lore-strip raw core; add a lore-deflection set (extend `ground_examples.json`) so bait probes defer. Make composition an explicit ablation dimension (core vs bridge vs self-distilled vs +DPO; filtered vs raw; +/- identity).
- **Recommended training settings (from the literature):** base = Qwen2.5-14B-Instruct (match live family); SFT(self-distill) THEN ORPO/DPO on style pairs; QLoRA rank 32 / alpha 64 / dropout 0.05; lr 1e-4 cosine, 5% warmup; 2-3 epochs early-stopped on held-out eval_loss; effective batch ~16 (bs2 x ga8); max_len 1024; NEFTune alpha 5; assistant-only loss; seed 3407. **Eval gate: must beat prompt-only on brain_eval (pointwise + order-swapped pairwise) AND the owner's blind ear before any deploy.**

## How it applies to Rem
- The deploy decision from entry 09 still stands: live brain = qwen3:14b + `rem-persona-v2-live.txt`; `rem-brain-persona-v1` remains staged-only.
- Next persona-LoRA attempt should be **self-distillation-first**, not dub-SFT. Staged scripts: `persona_lora/staged/gen_selfdistill.py`, `build_dpo_pairs.py`, `train_persona_v2.py` (all refuse to auto-run).
- Thermal gate: rick crashed from overheat (~93C) during this work; cooling is inadequate until the owner fixes it. The judge-scored re-test and ALL training are GATED for a free + cool rick. Prefer l3e7's 3090 for small-model steps (embeddings already run there).

## Sources
- [S1] Self-distillation for knowledge/behaviour injection — https://arxiv.org/abs/2412.14964
- [S2] Context distillation (Choi et al. 2022; SDFT overview) — https://www.emergentmind.com/topics/self-distillation-fine-tuning-sdft
- [S3] SFT vs DPO for style/personalization — https://simmering.dev/blog/llm-customization/
- [S4] ORPO (reference-free, single-stage, LoRA) — https://github.com/gustavecortal/preference-optimization-orpo-lora
- [S5] RLHF vs DPO vs KTO trade-offs — https://blog.premai.io/which-llm-alignment-method-rlhf-vs-dpo-vs-kto-tradeoffs-explained/
- [S6] NEFTune: Noisy Embeddings Improve Instruction Finetuning — https://arxiv.org/abs/2310.05914
- [internal: entry 09] rick `~/work/persona_knowledge_db/entries/09-rem-persona-lora-result.md`
- [internal: entry 10] rick `~/work/persona_knowledge_db/entries/10-persona-vector-drift-monitoring.md`
- [internal: re-test] rick `~/ai-character/training/brain_eval_minprompt/` (minimal-prompt config + saved generations)
- [internal: audit/cleaned] rick `~/ai-character/training/persona_lora/data/train_clean.jsonl`
- [internal: report] rick `~/ai-character/training/persona_lora/PERSONA_BAKING_RND.md`

## Status notes
`evaluate` — the fair re-test verdict (inference-free proxies) is solid and points the same way as entry 09. The LLM-judge-scored re-test and all training are GATED on a cool/free rick. Self-distillation is the recommended next experiment; not yet run.

## Related
[[13-sota-persona-baking-2026]] [[rem/persona_knowledge_db/entries/09-rem-persona-lora-result]] [[15-self-distill-v2-v3-judged-eval]] [[rem/persona_knowledge_db/entries/01-system-prompt-vs-lora-for-persona]] [[10-rem-persona-lora-eval]] [[rem/persona_knowledge_db/sources/09-rem-persona-lora-result]] [[auto-80f4f132a1]] [[07-finetune-vs-retrieval-for-knowledge]]
