---
title: 'SOTA Persona-Baking 2025-2026: Methods, Data Recipes & the Anti-Lore-Leak
  Stack'
project: rem
kb: persona
tags:
- data-curation
- dora
- dpo
- lora
- neftune
- orpo
- self-distillation
- simpo
---

# SOTA Persona-Baking 2025-2026: Methods, Data Recipes & the Anti-Lore-Leak Stack

- **Category/Tags:** lora | self-distillation, simpo, dora, orpo, dpo, neftune, data-curation, dedup, persona-vectors, inoculation, anti-lore-leak, ablation, gated
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Deeper follow-up to entries 09/12: a literature sweep for the NEWEST (2024-2026) techniques to bake Rem's persona into weights so it BEATS prompt-only WITHOUT leaking Re:Zero facts. The single biggest reframing: **the loss function is the lowest-leverage knob**. A controlled study quantifies the hierarchy as scale (~50pp) >> training paradigm/having-an-SFT-stage (~10pp) >> online/offline (~9pp) >> loss variant (~1pp), and found SimPO was the *only* significant outlier and it was -11.5pp WORSE at one scale [S4]. So effort belongs in DATA (source, diversity, dedup, scale) and in doing a clean SFT stage first — not in chasing DPO vs ORPO vs SimPO. For STYLE specifically, LoRA == full fine-tuning when applied to ALL linear layers (incl. MLP) on small data [S6], low rank suffices [S6][S10], and "less is more" holds (~1k high-quality examples can match much larger sets; doubling data at fixed quality did not help in LIMA) [S5][S13]. The anti-lore-leak answer is now concrete: QLoRA only memorizes FREQUENT facts so rare canon must go to RAG [S25]; FT on facts the base doesn't know raises hallucination [S26]; and Anthropic's persona-vector **inoculation** (steer toward the unwanted trait during training so the data stops dragging the weights, then drop it at deploy; preserves MMLU) directly targets the "baked-in Subaru/sister identity" failure from entry 12 [S32]. This entry records the methods + the pre-committed ablation matrix; all heavy runs remain GATED on a cool/free rick.

## Key facts / findings

### Method leverage (the reframing)
- **Loss variant is low-leverage.** Controlled multi-scale study: scale ~50pp > paradigm ~10pp > online/offline ~9pp > loss ~1pp; "0 of 20 DPO variants beat vanilla DPO"; SimPO the only significant outlier, -11.5pp at one scale, with scale-dependent ranking inversions (SimPO best at 7B, degrades at 1.5B) [S4]. Implication: spend on data + the SFT stage; treat SFT->DPO vs ORPO as a cheap A/B, not the main bet.
- **SimPO** = reference-free (half the memory of DPO, good for 24GB) + length-normalized reward + target margin gamma; kills DPO's length-reward-hack. Needs a MUCH larger beta than DPO (2-10 vs ~0.1), gamma set as ratio gamma/beta~0.3-0.8, and lr is the most sensitive knob (3e-7-1e-6; 1e-5 collapses). Reported +up to 6.4 AlpacaEval2 / +7.5 Arena-Hard over DPO, BUT the repo warns it can hurt structure-following (JSON), and the controlled study above tempers the win [S1][S2][S6-simpo][S4].
- **Likelihood displacement** (DPO failure where the CHOSEN log-prob also drops, shifting mass to a 3rd output; dropped a Llama-3-8B refusal rate 74.4%->33.4%): root cause is chosen/rejected pairs being too similar (measured by CHES = Centered Hidden Embedding Similarity). Fixes: filter pairs by CHES, SFT on chosen first, DPO-Positive penalty, length-norm/margin (SimPO gamma>0), 1 epoch + modest lr [S-disp].

### PEFT method choice for STYLE
- **LoRA == full FT for small post-training data IF you LoRA all linear layers** (attention-only underperforms even at matched params) and rank > info content of the data; style on 1-3k examples is exactly that regime [S6]. "LoRA Learns Less and Forgets Less": LoRA forgets less than full FT - a FEATURE for persona (don't overwrite base knowledge) [S5b].
- **Rank for style is LOW**: start 8-32 (16 default); high rank only needed for knowledge and on a tiny set just overfits; all-linear coverage matters more than raw rank [S6][S10]. alpha=2*rank is a fine standard; if you raise rank, switch to rsLoRA (effective alpha/sqrt(r)) [S7][S8].
- **DoRA** (weight-decomposed LoRA, magnitude+direction): inference-free quality bump, gains largest at LOW rank (+4.4 Llama3-8B commonsense), but ~1.5-2x slower training and awkward under 4-bit (needs QDoRA path, not plain use_dora on bnb-quantized). Not required for style; A/B it SECOND [S-dora][S6].
- **Sample/sequence packing**: throughput-only; for a 1-3k set (minutes on a 4090) it's NOT needed; if used, MUST use DataCollatorWithFlattening + position-id resets so FlashAttention masks across example boundaries, and it composes with assistant-only loss. Default OFF for this build [S-pack].
- **Overfitting on small sets**: best val typically at 2-3 epochs; early-stop patience 2-3 + load-best; Unsloth red flag = train loss < ~0.2 = overfitting; mix in 5-10% generic instruction data to preserve base capability [S-of][S10].

### Self-distillation = "context distillation" (the method has a name)
- Askell et al. 2021 coined **context distillation**: teacher = model conditioned on the heavy prompt p(.|[C,X]); student = model on bare input p(.|X); train student via KL(teacher||student) so the prompt's behavior moves into weights and works WITHOUT the prompt [S-cd]. Snell et al. generalize to distilling any in-context info [S-cd2].
- **Soft-KL vs hard-SFT-on-text**: hard = SFT on teacher-sampled text (black-box, simple, narrows tails); soft-KL = match the teacher's full next-token distribution (higher fidelity, preserves diversity) - and we CAN do soft-KL because teacher==student==qwen3-14b (we have the logits, just toggle the prompt). On-policy (student samples, teacher scores) often beats off-policy teacher text [S-cd][S-gkd].
- **SDFT (ACL 2024)**: have the seed model REWRITE targets in its own distribution before SFT -> avoids catastrophic forgetting (vanilla SFT crashed AlpacaEval 23.4; SDFT held 66.7 vs seed 66.0 while improving task acc). Since teacher==student here this is natural [S-sdft].
- **Diversity levers for the generated USER turns** (ranked): (1) condition each example on a varied SIMULATED-USER persona (Persona-Hub: personas as distributed carriers of knowledge) [S-ph]; (2) high temp (~1.0) at the user-turn step, keep the ASSISTANT voice consistent; (3) novelty gate (Self-Instruct ROUGE-L<0.7, or embedding cosine) during generation; (4) Magpie-style template sampling (prompt only the chat user-prefix, let the model author the turn) - 300k Magpie matched official Llama-3-8B-Instruct [S-magpie][S-si].
- **Scale for STYLE**: LIMA - 1,000 curated examples competitive with GPT-4; doubling data at fixed quality/diversity did NOT help; recipe = hold output STYLE uniform, keep INPUTS diverse (exactly persona transfer) [S5]. SCAR style-consistency ranking matched full data with 0.7% of it [S-scar]. So target a few hundred to ~1-2k, quality/diversity >> size.
- **Dedup (two layers)**: MinHash-LSH for verbatim/near-dup (Jaccard ~0.8 on n-grams, per SlimPajama/FineWeb) + SemDeDup (embed -> k-means -> drop intra-cluster cosine-similar) for paraphrase-dups MinHash misses (~50% removable on LAION with no loss) [S-dedup][S-semdedup]. Then SELECT for diversity/coverage as a scored axis (Deita 6k beats 10x; AlpaGasus 52k->9k beats full; InsTag) [S-deita][S-alpagasus].
- **Model collapse caution**: recursive training on own output loses distribution tails first (Curse of Recursion), BUT it's NOT inevitable if you ACCUMULATE (keep real/human data + add synthetic) rather than REPLACE; few rounds; monitor diversity/tail metrics not just accuracy [S-collapse][S-accum].

### Anti-lore-leak stack (train STYLE, retrieve FACTS) - the entry-12 failure fix
- QLoRA only memorizes FREQUENTLY repeated facts; rare/single-occurrence facts are NOT reliably learned -> put canon in RAG; "fine-tune exclusively for stylistic patterns and voice, maintain factual info through retrieval" [S25]. FT on facts the base doesn't know INCREASES hallucination on pre-existing knowledge [S26].
- RP-trainer template: Pygmalion trains GENERAL RP register (not any one character's canon); the character is injected at inference via prompt; canon lives in SillyTavern World-Info/lorebooks (keyword-triggered, separate from weights) [S-pyg][S-st]. character.ai's documented failure = identity drift over long chats (base model dominates persona) + RLHF "preference collapse" flattening personalities - argues for voice-in-weights + facts-refreshed-externally [S-cai].
- **Persona-vector INOCULATION (Anthropic Aug 2025)** - the direct fix for "baked-in Subaru/sister identity": during training, deliberately steer the model TOWARD the unwanted trait/identity (a "dose" of the Re:Zero-character or default-assistant direction) so the data no longer pressures the WEIGHTS to shift; remove the steering at deployment. Causes little-to-no capability loss (MMLU preserved), unlike inference-time subtraction. The same vectors also SCREEN training samples that would drag the model before training [S32][S33]. Needs hidden-state access (transformers/vLLM), not ollama - a separate side-run (see entry 10).

### DPO/preference PAIRS for style (if used, after SFT)
- chosen = in-character teacher output; rejected = same prompt with persona STRIPPED / off-character (PAL builds exactly this; PersoDPO auto-scores from diverse LLMs) [S-pal]. SFT->DPO ordering standard: SFT installs voice, DPO sharpens contrast.
- **The trivially-distinguishable trap**: length is the #1 reward hack - if chosen is systematically longer, DPO learns verbosity not voice; also surface tells (emoji/punctuation/catchphrases). Mitigations: LENGTH-MATCH chosen/rejected (or length-debiased SamPO), plausible HARD negatives (a competent answer merely lacking the persona, not broken/short), normalize superficial tells, prefer ON-POLICY pairs (sample from the SFT'd model, teacher labels most/least in-character) [S-pal][S-sampo][S-tulu]. ~few-thousand PROMPT-diverse pairs; prompt diversity > raw count [S-pal].

## How it applies to Rem
- Pre-committed **ablation matrix + run order + thermal cost table + distillation/DPO specs** are written in `PERSONA_BAKING_RND.md` sections 6-9 (rick `~/ai-character/training/persona_lora/` + Desktop browse copy). One variable at a time, data-first (highest leverage), hparams last (lowest), each gated by a two-tier eval (cheap inference-free proxy SCREEN -> expensive judged brain_eval -> owner blind ear).
- Concrete control config for the gated run: Qwen2.5-14B-Instruct, QLoRA 4-bit, **rank 16 / alpha 32 / dropout 0, ALL linear modules**, lr 2e-4 cosine 5% warmup, 2 epochs early-stop (abort if train-loss<0.2), eff batch 16, max_len 1024, NEFTune alpha 5 (SFT stage only), packing OFF, assistant-only loss, +8% generic instruction data, minimal "You are Rem." student slot, seed 3407.
- Staged scripts updated to these specs (still refuse to auto-run): `persona_lora/staged/gen_selfdistill.py` (Magpie+persona-conditioned user turns, ROUGE/embedding novelty gate, MinHash+SemDeDup, accumulate real data), `build_dpo_pairs.py` (length-matched, CHES-filterable, on-policy option), `train_persona_v2.py` (control config above; SFT->DPO/ORPO; rsLoRA-if-rank-up; DoRA A/B second).
- Thermal firewall: a candidate must pass the zero-GPU proxy SCREEN before earning the expensive judged eval; run judges/embeddings on l3e7's 3090; never two heavy stages at once; require Tctl<85C, abort 88C. rick crashed at ~93C during this R&D - cooling is the gate.

## Sources
- [S4] Do Post-Training Algorithms Actually Differ? (controlled multi-scale study) — https://arxiv.org/html/2603.19335
- [S1] SimPO overview — https://www.emergentmind.com/topics/simple-preference-optimization-simpo
- [S2] SimPO paper (arXiv 2405.14734) — https://arxiv.org/abs/2405.14734
- [S6-simpo] SimPO official repo (per-model beta/gamma/lr; JSON caveat) — https://github.com/princeton-nlp/SimPO
- [S-disp] Unintentional Unalignment / likelihood displacement + CHES (arXiv 2410.08847) — https://arxiv.org/abs/2410.08847
- [S6] Thinking Machines — LoRA Without Regret (LoRA==full FT, all-layers) — https://thinkingmachines.ai/blog/lora/
- [S5b] LoRA Learns Less and Forgets Less (arXiv 2405.09673) — https://arxiv.org/abs/2405.09673
- [S10] Sebastian Raschka — Practical Tips for Finetuning LLMs with LoRA — https://magazine.sebastianraschka.com/p/practical-tips-for-finetuning-llms
- [S7] rsLoRA (arXiv 2312.03732) — https://arxiv.org/pdf/2312.03732
- [S8] HF — Rank-Stabilized LoRA — https://huggingface.co/blog/damjan-k/rslora
- [S-dora] DoRA (arXiv 2402.09353) + NVIDIA blog — https://arxiv.org/abs/2402.09353 · https://developer.nvidia.com/blog/introducing-dora-a-high-performing-alternative-to-lora-for-fine-tuning/
- [S-pack] Packing with FlashAttention + position-ids (arXiv 2407.09105; HF DataCollatorWithFlattening) — https://arxiv.org/abs/2407.09105
- [S-of] QLoRA epochs/early-stopping study (arXiv 2510.03683) — https://arxiv.org/pdf/2510.03683 ; Unsloth LoRA Hyperparameters Guide — https://unsloth.ai/docs/get-started/fine-tuning-llms-guide/lora-hyperparameters-guide
- [S-cd] Askell et al. 2021 (context distillation origin) — https://arxiv.org/abs/2112.00861
- [S-cd2] Snell et al., Learning by Distilling Context — https://arxiv.org/abs/2209.15189
- [S-gkd] TRL GKD Trainer (on-policy KD) — https://huggingface.co/docs/trl/main/en/gkd_trainer
- [S-sdft] SDFT (ACL 2024, self-distillation fine-tuning) — https://arxiv.org/abs/2402.13669
- [S-ph] Persona-Hub / Scaling Synthetic Data with 1B Personas — https://arxiv.org/abs/2406.20094
- [S-magpie] Magpie (ICLR 2025) — https://arxiv.org/abs/2406.08464
- [S-si] Self-Instruct (ROUGE-L<0.7 novelty gate) — https://arxiv.org/abs/2212.10560
- [S5] LIMA: Less Is More for Alignment — https://arxiv.org/abs/2305.11206
- [S-scar] SCAR: style-consistency ranking — https://arxiv.org/abs/2406.10882
- [S-dedup] SlimPajama dedup — https://www.cerebras.ai/blog/slimpajama-a-627b-token-cleaned-and-deduplicated-version-of-redpajama ; FineWeb — https://arxiv.org/abs/2406.17557
- [S-semdedup] SemDeDup (arXiv 2303.09540) — https://arxiv.org/abs/2303.09540
- [S-deita] Deita / What Makes Good Data for Alignment (arXiv 2312.15685) — https://arxiv.org/abs/2312.15685
- [S-alpagasus] AlpaGasus (arXiv 2307.08701) — https://arxiv.org/abs/2307.08701
- [S-collapse] Curse of Recursion / model collapse (Nature 2024) — https://arxiv.org/abs/2305.17493
- [S-accum] Is Model Collapse Inevitable? (accumulate vs replace) — https://arxiv.org/abs/2404.01413
- [S25] Fact Memorization vs Style Imitation with QLoRA (arXiv 2406.08582) — https://arxiv.org/abs/2406.08582
- [S26] Gekhman et al. — FT on new knowledge encourages hallucination (arXiv 2405.05904) — https://arxiv.org/abs/2405.05904
- [S-pyg] Pygmalion-2 — https://blog.pygmalion.chat/posts/introducing_pygmalion_2/
- [S-st] SillyTavern World Info / lorebooks — https://docs.sillytavern.app/usage/core-concepts/worldinfo/
- [S-cai] character.ai personas (identity drift / preference collapse) — https://book.character.ai/character-guide/user-personas
- [S32] Anthropic — Persona Vectors (inoculation, data screening) — https://www.anthropic.com/research/persona-vectors
- [S33] Persona Vectors paper (arXiv 2507.21509) — https://arxiv.org/abs/2507.21509
- [S-pal] PAL: Persona-Aware Alignment Framework — https://arxiv.org/html/2511.10215v1
- [S-sampo] SamPO (length-debiased DPO, EMNLP 2024) — https://arxiv.org/abs/2406.10957
- [S-tulu] Tulu 3 (SFT->on-policy DPO) — https://arxiv.org/abs/2411.15124

## Status notes
`evaluate` — research is solid and well-cited; the central reframing (data >> paradigm >> loss) is from one strong controlled study (treat the exact pp figures as that study's, not settled consensus). A few 2026 arXiv IDs were title/abstract-confirmed but numbers not deeply re-verified (flagged provisional). The ablation matrix, run order, and distillation/DPO specs are DESIGN-only; every training/judged/teacher-generation step is GATED on a cool + free rick (overheat-to-93C crash blocker). Persona-vector inoculation/screening needs a transformers/vLLM side-run (entry 10), not the ollama path.

## Related
[[12-persona-baking-rnd-fair-retest]] [[15-self-distill-v2-v3-judged-eval]] [[rem/persona_knowledge_db/entries/01-system-prompt-vs-lora-for-persona]] [[rem/persona_knowledge_db/entries/09-rem-persona-lora-result]] [[07-finetune-vs-retrieval-for-knowledge]] [[10-rem-persona-lora-eval]] [[rem/persona_knowledge_db/sources/01-system-prompt-vs-lora-for-persona]] [[rem/persona_knowledge_db/entries/06-rp-models-datasets-safety]]
