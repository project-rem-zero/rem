---
title: 'Sources: System-Prompt Persona vs LoRA Fine-Tuning'
project: rem
kb: persona
---

# Sources: System-Prompt Persona vs LoRA Fine-Tuning

- [S1] Gekhman et al. 2024 — "Does Fine-Tuning LLMs on New Knowledge Encourage Hallucinations?" — https://arxiv.org/abs/2405.05904
- [S2] Ovadia et al. 2024 — "Fine-Tuning or Retrieval?" — https://arxiv.org/abs/2312.05934
- [S3] Soudani et al. 2024 — long-tail knowledge, RAG vs FT — https://arxiv.org/abs/2403.01432
- [S4] OpenAI — fine-tuning guide (style/tone not knowledge) — https://platform.openai.com/docs/guides/fine-tuning
- [S5] Hugging Face — LLM course, supervised fine-tuning — https://huggingface.co/learn/llm-course/chapter11/3
- [S6] Character-LLM (EMNLP 2023) — https://arxiv.org/abs/2310.10158
- [S7] RoleLLM / RoleBench — https://arxiv.org/abs/2310.00746
- [S8] "LoRA learns response initiation" — https://arxiv.org/abs/2402.05119
- [S9] PRISM — expert personas help alignment, hurt accuracy — https://arxiv.org/html/2603.18507
- [S10] Microsoft Azure AI Foundry — RAG vs fine-tuning — https://learn.microsoft.com/en-us/azure/foundry/concepts/retrieval-augmented-generation
- [S11] Databricks — RAG vs fine-tuning — https://www.databricks.com/blog/rag-vs-fine-tuning
- [S12] Unsloth — Qwen3 fine-tuning (VRAM, GGUF/Ollama export) — https://unsloth.ai/blog/qwen3
- [internal] rick `~/ai-character/staged/mem0/FINETUNE_VS_RETRIEVAL_RESEARCH.md`
- [internal] rick `~/work/brain_testing_knowledge_db/entries/10-rem-persona-lora-eval.md`
- [internal] rick `~/ai-character/avatar/Open-LLM-VTuber/conf.yaml` + `~/ai-character/rem-persona-v2-live.txt`

## Notes
Two peer-reviewed papers (Gekhman, Ovadia) + first-party vendor docs (OpenAI/MS/Databricks) all agree: FT for style, RAG for facts, stack both. Internal FINETUNE_VS_RETRIEVAL reaches identical verdict; internal A/B (entry 09) confirms prompt ≥ LoRA for Rem.

## Related
[[rem/persona_knowledge_db/entries/01-system-prompt-vs-lora-for-persona]] [[rem/persona_knowledge_db/sources/02-persona-consistency-drift]] [[rem/persona_knowledge_db/sources/09-rem-persona-lora-result]] [[rem/persona_knowledge_db/sources/06-rp-models-datasets-safety]] [[07-finetune-vs-retrieval-for-knowledge]] [[rem/persona_knowledge_db/sources/05-character-benchmarks-and-evals]] [[rem/persona_knowledge_db/sources/08-multichannel-persona-coherence]] [[rem/persona_knowledge_db/INDEX]]
