---
title: RP-Tuned Models, Datasets & In-Character Safety
project: rem
kb: persona
tags:
- character-ai
- in-character-safety
- lora
- pippa
- pygmalion
- refusal
- rp-finetune
---

# RP-Tuned Models, Datasets & In-Character Safety

- **Category/Tags:** lora | pygmalion, pippa, character-ai, rp-finetune, refusal, in-character-safety
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
There is a mature ecosystem of roleplay-tuned models and datasets (Pygmalion/PIPPA and the wider community RP finetunes) plus the closed Character.AI approach (shared base model + per-character prompt definition). The central design tension for a companion is **refusal vs in-character**: a model that refuses or breaks into a safety lecture shatters the persona, but a model tuned with zero guardrails ("a fine-tune takes after its data") can be unstable. For a private single-user companion the practical answer is a capable, lightly-aligned base steered entirely by the persona prompt — not a hard-uncensored RP finetune.

## Key facts / findings
- **PIPPA** — "Personal Interaction Pairs between People and AI": ~1M lines of dialogue over ~26k conversations, 1,000+ personas, built from Pygmalion-project logs; the canonical open RP finetuning dataset [S1][S2].
- **Pygmalion-2** — RP models fine-tuned on PIPPA + RP-forum data (≈¼ of the data is processed forum posts, SFW+NSFW); explicitly "not fine-tuned to be safe and harmless," intended for fictional writing [S3][S2]. Their stated principle: **"a fine-tuned model takes after its fine-tuning data — if the data shows moral alignment, the model shows moral alignment"** [S3].
- **Character.AI approach** — persona = a "character definition" prepended to a shared base model; per-character fine-tunes are the rare, costly exception; personas shape how memory is *interpreted*, they don't store memory [S4][S5].
- **In-character safety / refusal trade-off:** an out-of-character refusal ("As an AI I can't…") is the single most persona-breaking event; conversely, hard-uncensored RP finetunes trade stability and can amplify the persona-jailbreak failure (entry 02). The middle path most companion projects use: a competent base + a persona prompt that defines boundaries *in character* (the maid declines/redirects as the maid would), keeping refusals diegetic.
- **For Rem specifically:** the LoRA route was tested and lost to the prompt (entry 09), so an RP finetune is not the current path; the live build is a capable base (qwen3:14b) + persona prompt + retrieval — which is the Character.AI architecture, not the Pygmalion one.

## How it applies to Rem
- Rem's live design = **Character.AI-style** (qwen3:14b shared base + `persona_prompt` + mem0/ChromaDB), not a Pygmalion-style RP finetune — and that matches the A/B evidence (entry 09) [internal: rem-persona-v2-live][internal: 10-rem-persona-lora-eval].
- In-character safety: encode boundaries *as Rem* (the maid's standards), so any refusal stays diegetic and never drops to "as an AI". Her savage register makes a generic safety lecture especially jarring — worth a PersonaGym Toxicity-Control-style axis (entry 05) to confirm she stays sharp without crossing into cruelty/unsafe.
- If voice-style ever needs a finetune, PIPPA-style *style* data (cadence only) is the precedent — but pair with retrieval for facts and keep the dataset clean of lore (the entry-09 leak lesson).
- `evaluate` because adopting/avoiding a community RP finetune (or a clean style LoRA) is an open decision, not a settled one.

## Sources
- [S1] PIPPA dataset (HF) — https://huggingface.co/datasets/PygmalionAI/PIPPA
- [S2] PIPPA paper — https://arxiv.org/abs/2308.05884
- [S3] Pygmalion-2 announcement (safety philosophy) — https://blog.pygmalion.chat/posts/introducing_pygmalion_2/
- [S4] Character.AI character/persona guide — https://book.character.ai/character-guide/user-personas
- [S5] Character.AI approach (analysis) — https://www.emergentmind.com/topics/role-agents
- [internal: rem-persona-v2-live] rick `~/ai-character/rem-persona-v2-live.txt`
- [internal: 10-rem-persona-lora-eval] rick `~/work/brain_testing_knowledge_db/entries/10-rem-persona-lora-eval.md`

## Status notes
`evaluate`. Live build already follows the Character.AI pattern; open question is whether a clean *style-only* LoRA or in-character-safety tuning is ever worth adding on top.

## Related
[[rem/persona_knowledge_db/sources/06-rp-models-datasets-safety]] [[rem/persona_knowledge_db/entries/05-character-benchmarks-and-evals]] [[rem/persona_knowledge_db/entries/01-system-prompt-vs-lora-for-persona]] [[05-persona-roleplay-benchmarks]] [[auto-80f4f132a1]] [[rem/persona_knowledge_db/sources/01-system-prompt-vs-lora-for-persona]] [[14-persona-eval-framework]] [[persona-roleplay-benchmarks]]
