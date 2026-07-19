---
title: Fine-tune vs retrieval for knowledge/persona — why facts stay in memory
project: rem
kb: memory_architecture
tags:
- catastrophic-forgetting
- finetune
- hallucination
- lora
- persona
- rag-vs-finetune
---

# Fine-tune vs retrieval for knowledge/persona — why facts stay in memory

- **Category/Tags:** finetune | rag-vs-finetune, lora, persona, catastrophic-forgetting, hallucination
- **Status:** rejected
- **Date:** 2026-06-27

## Summary
The decision of whether to bake Rem's knowledge into model weights or keep it in retrieval. Verdict, backed by two peer-reviewed papers and unanimous vendor guidance: **fine-tune for VOICE/STYLE/PERSONA, retrieve for FACTS — even static facts.** Status is "rejected" specifically for the approach of fine-tuning Rem's facts/lore into the brain; a small persona LoRA for *cadence* is the surviving carve-out. This entry folds in Rem's own internal decision report.

## Key facts / findings
- **Fine-tuning is a bad way to inject facts**: Gekhman et al. 2024 (Google, EMNLP) — LLMs "struggle to acquire new factual knowledge through fine-tuning," new-knowledge examples are learned slower and "linearly increase the model's tendency to hallucinate"; models acquire facts in pretraining, FT teaches them to *use* it [S1]. Ovadia et al. 2024 (Microsoft, "Fine-Tuning or Retrieval?") — "RAG consistently outperforms it, both for existing knowledge and entirely new knowledge" [S2]. Long-tail facts (niche lore) favor RAG "by a large margin" [internal: mem0/FINETUNE_VS_RETRIEVAL_RESEARCH.md].
- **Fine-tuning IS right for style/persona**: OpenAI/HuggingFace guidance = FT for tone/format/behavior, not knowledge; Character-LLM and RoleLLM show role-conditioned SFT reproduces speaking style; caveat — "LoRA fine-tuning is limited to learning response initiation and extracts most of the response from the pre-trained knowledge itself" (learns voice, not reliable recall) [internal: mem0/FINETUNE_VS_RETRIEVAL_RESEARCH.md].
- **Why retrieval wins even for STATIC facts** (freshness is only 1 of 4 reasons): (1) update = edit one DB row vs retrain; (2) auditability — fix one wrong fact, weights are opaque; (3) traceability — retrieval can cite the source line; (4) lower hallucination. Static-ness only removes reason (1)'s freshness angle [internal: mem0/FINETUNE_VS_RETRIEVAL_RESEARCH.md].
- **Catastrophic forgetting**: continued fine-tuning on narrow data degrades general capability — another reason to keep evolving facts out of weights.
- **Hybrid is consensus** (Microsoft/OpenAI/Databricks/AWS/IBM): RAG for grounded/changing knowledge + FT for behavior; the two are additive (RAFT even fine-tunes the model *to use* retrieval) [internal: mem0/FINETUNE_VS_RETRIEVAL_RESEARCH.md].

## How it applies to Rem
- REJECTED: baking Re:Zero lore, her canonical lines, or shared history into qwen weights. All of it stays in retrieval (ChromaDB lore + mem0/Qdrant) — auditable, instantly editable, lower-hallucination [internal: mem0/FINETUNE_VS_RETRIEVAL_RESEARCH.md].
- SURVIVING CARVE-OUT (evaluate/adopt): a **persona QLoRA** on qwen2.5/qwen3 trained on her 595 verbatim lines purely for *cadence/sass/warmth* — ~half a day on the 4090 via Unsloth, export to GGUF + Modelfile for Ollama. Net rule: **weights = HOW she talks; retrieval = WHAT she knows.**
- Reality check from the live audit: persona is currently **prompt-only** (qwen3:14b + `rem-persona-v2-live.txt`); the existing fine-tuned `rem-brain`/`rem-voice` models are NOT live — so the persona LoRA is genuinely not-yet-done despite earlier notes implying otherwise [internal: mem0/COMPETITIVE_AUDIT.md].
- Her canonical lines are stored verbatim (`infer=False`) so she can quote accurately — a style LoRA alone would not reliably recall exact words.

## Sources
- [S1] Gekhman et al. 2024, fine-tuning new knowledge → hallucination — https://arxiv.org/abs/2405.05904
- [S2] Ovadia et al. 2024, "Fine-Tuning or Retrieval?" — https://arxiv.org/abs/2312.05934
- [S3] Soudani 2024, RAG vs FT on long-tail knowledge — https://arxiv.org/abs/2403.01432
- [internal: FINETUNE_VS_RETRIEVAL_RESEARCH.md] ~/ai-character/staged/mem0/FINETUNE_VS_RETRIEVAL_RESEARCH.md (Rem's own cited decision report, 2026-06-27)

## Status notes
Rejected = fine-tuning facts into Rem. Confidence HIGH (two peer-reviewed papers + unanimous vendor docs + internal report). Persona LoRA is the only sanctioned weight change and remains TODO.

## Related
[[07-finetune-vs-retrieval-papers]] [[rem/persona_knowledge_db/entries/01-system-prompt-vs-lora-for-persona]] [[rem/memory_architecture_knowledge_db/entries/09-companion-memory-failure-modes]] [[auto-2472b36ed9]] [[rem/persona_knowledge_db/sources/01-system-prompt-vs-lora-for-persona]] [[auto-7882403a17]] [[auto-8c1685b092]] [[rem/persona_knowledge_db/INDEX]]
