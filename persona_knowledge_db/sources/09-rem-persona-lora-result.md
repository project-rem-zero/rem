---
title: 'Sources: Rem''s Own Persona-LoRA Result (internal)'
project: rem
kb: persona
---

# Sources: Rem's Own Persona-LoRA Result (internal)

- [S1] rick `~/ai-character/training/persona_lora/PERSONA_LORA_REPORT.md` (8-candidate QLoRA, c8 best, data composition)
- [S2] rick `~/work/brain_testing_knowledge_db/entries/10-rem-persona-lora-eval.md` (A/B result + eval critique)
- [S3] rick `~/ai-character/staged/mem0/FINETUNE_VS_RETRIEVAL_RESEARCH.md` (FT-vs-retrieval decision)
- [S4] rick `~/ai-character/training/brain_eval/BRAIN_EVAL_METHODOLOGY.md` (§3.6 significance; built "do-better" harness)

## Notes
545 turn-pairs; best c8 = Qwen2.5-14B r32 lr1e-4 3ep (eval_loss 2.057). Order-swapped A/B: baseline 15 / c8 5 / 4 ties → win-rate 0.75, Wilson [0.53,0.89], p≈0.041 (real but marginal). Fine-tune lost because prompt already captured voice and CORE dub lines leaked lore ("Lord Roswell"). Decision: keep prompt-persona + retrieval; LoRA staged as `rem-brain-persona-v1`, not deployed. Live brain = qwen3:14b + persona prompt.

## Related
[[rem/persona_knowledge_db/entries/09-rem-persona-lora-result]] [[10-rem-persona-lora-eval]] [[rem/persona_knowledge_db/sources/01-system-prompt-vs-lora-for-persona]] [[rem/persona_knowledge_db/INDEX]] [[MEMORY_AUDIT_REORG]] [[rem/persona_knowledge_db/sources/05-character-benchmarks-and-evals]] [[rem/persona_knowledge_db/sources/07-identity-grounding-lore-bible]] [[rem/persona_knowledge_db/sources/06-rp-models-datasets-safety]]
