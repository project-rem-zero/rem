---
title: Fine-tune vs retrieval — primary papers + internal report
project: rem
kb: memory_architecture
---

# Fine-tune vs retrieval — primary papers + internal report

- https://arxiv.org/abs/2405.05904  Gekhman et al. 2024 (EMNLP) — FT on new knowledge → slower learning + linear hallucination increase.
- https://arxiv.org/abs/2312.05934  Ovadia et al. 2024 (EMNLP) "Fine-Tuning or Retrieval?" — RAG consistently > unsupervised FT.
- https://arxiv.org/abs/2403.01432  Soudani 2024 — RAG > FT on long-tail knowledge.
- [internal] ~/ai-character/staged/mem0/FINETUNE_VS_RETRIEVAL_RESEARCH.md — Rem's own cited decision report (weights=style, retrieval=facts; persona LoRA carve-out; vendor consensus Microsoft/OpenAI/Databricks/AWS/IBM; Character-LLM/RoleLLM/Pygmalion precedent). Used in entry 07.

## Related
[[07-finetune-vs-retrieval-for-knowledge]] [[06-hybrid-retrieval-reranking]] [[auto-2472b36ed9]] [[06-retrieval-design-hybrid-rerank]] [[rem/persona_knowledge_db/entries/01-system-prompt-vs-lora-for-persona]] [[auto-abf8d91d5a]] [[auto-d14738ca47]] [[rem/persona_knowledge_db/sources/01-system-prompt-vs-lora-for-persona]]
