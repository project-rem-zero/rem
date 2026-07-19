---
title: 'Sources: RP-Tuned Models, Datasets & In-Character Safety'
project: rem
kb: persona
---

# Sources: RP-Tuned Models, Datasets & In-Character Safety

- [S1] PIPPA dataset (Hugging Face) — https://huggingface.co/datasets/PygmalionAI/PIPPA
- [S2] PIPPA: A Partially Synthetic Conversational Dataset (paper) — https://arxiv.org/abs/2308.05884
- [S3] Pygmalion-2 announcement (training data + safety philosophy) — https://blog.pygmalion.chat/posts/introducing_pygmalion_2/
- [S4] Character.AI — character/persona guide — https://book.character.ai/character-guide/user-personas
- [S5] Character.AI / role-agents approach (analysis) — https://www.emergentmind.com/topics/role-agents
- [internal] rick `~/ai-character/rem-persona-v2-live.txt`
- [internal] rick `~/work/brain_testing_knowledge_db/entries/10-rem-persona-lora-eval.md`

## Notes
PIPPA = ~1M lines / ~26k convos / 1000+ personas. Pygmalion = RP finetune, explicitly not safety-tuned ("model takes after its data"). Character.AI = shared base + per-character definition prompt (Rem's live pattern). Refusal vs in-character: keep refusals diegetic (the maid declines as the maid), avoid both OOC safety lectures and hard-uncensored instability.

## Related
[[rem/persona_knowledge_db/entries/06-rp-models-datasets-safety]] [[rem/persona_knowledge_db/sources/05-character-benchmarks-and-evals]] [[rem/persona_knowledge_db/sources/03-roleplay-prompting-character-cards]] [[rem/persona_knowledge_db/sources/01-system-prompt-vs-lora-for-persona]] [[rem/persona_knowledge_db/sources/02-persona-consistency-drift]] [[rem/persona_knowledge_db/sources/07-identity-grounding-lore-bible]] [[rem/persona_knowledge_db/sources/09-rem-persona-lora-result]] [[rem/persona_knowledge_db/entries/05-character-benchmarks-and-evals]]
