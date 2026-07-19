---
title: Embedding models for memory retrieval — nomic-embed-text vs bge-m3, Qwen3-Embedding,
  gte/e5, mxbai
project: rem
kb: memory_architecture
tags:
- bge-m3
- embeddings
- mteb
- nomic-embed
- qwen3-embedding
- retrieval
---

# Embedding models for memory retrieval — nomic-embed-text vs bge-m3, Qwen3-Embedding, gte/e5, mxbai

- **Category/Tags:** retrieval | embeddings, nomic-embed, bge-m3, qwen3-embedding, mteb
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
The embedding model decides what "similar" means for recall. Rem uses `nomic-embed-text` (768-dim) on l3e7. This entry benchmarks it against the current open alternatives so we know what an upgrade would actually buy.

## Key facts / findings
- **nomic-embed-text (Rem's)**: 768-dim, **8,192-token context** (longest among the older open models), fully open weights/data, strong quality-for-size, trivially served by Ollama [S1][S2]. The long context matters for embedding multi-line scene summaries without truncation.
- **bge-m3**: the standard for **multilingual + hybrid** — produces dense, sparse (lexical), AND ColBERT-style multi-vector outputs from one model, 8192 ctx; best pick if you want one model to drive hybrid search [S2][S3].
- **Qwen3-Embedding** (arXiv 2506.05176): sizes 0.6B/4B/8B; the 8B topped the MTEB multilingual leaderboard (~70.58, #1 as of Jun 2025); user-selectable output dims (32-1024) via MRL; even the 0.6B beats most sub-1GB models and supports 32K context [S3][S4]. Strongest quality ceiling today.
- **gte-large-en-v1.5 / bge-large-en-v1.5**: ~63-65 MTEB, 1024-dim, solid English-only baselines [S1].
- **e5 (intfloat)**: requires "query:"/"passage:" prefixes; competitive but older.
- **mxbai-embed-large**: 1024-dim but only **512-token context** — short context is its main weakness for memory [S2].
- Dimensions ladder: 384 (MiniLM) → 768 (nomic) → 1024 (mxbai/bge-large) → 1536/3072 (OpenAI). Higher dims = more storage + slower search for marginal recall gains at small scale.

## How it applies to Rem
- LIVE: **nomic-embed-text, 768-dim, on l3e7's 3090** (http://192.168.50.85:11434), feeding both mem0/Qdrant and the distillation pipeline; the whole `rem_z_memory` store is 768-dim [internal: mem0/MEMORY_TAXONOMY.md][internal: mem0/COMPETITIVE_AUDIT.md].
- nomic is a sound choice: long context (good for scene summaries), open, Ollama-native, light VRAM. At Rem's scale (~874 points) embedding quality is not a bottleneck — recall errors so far are presence/attribution issues, not similarity failures.
- If an upgrade is ever wanted: **Qwen3-Embedding-0.6B** (32K ctx, higher MTEB, can match 768-dim via MRL) is the cleanest swap, OR **bge-m3** if we move to hybrid dense+sparse (see entry 06). COST: re-embedding the entire store is required — embedding model changes are not hot-swappable, so the dim/model is effectively locked until a full re-index.
- No change recommended now; flag Qwen3-Embedding/bge-m3 as the candidates if/when we re-index.

## Sources
- [S1] Best Ollama Embedding Models 2026 (MTEB, VRAM, dims) — https://www.morphllm.com/ollama-embedding-models
- [S2] The Best Open-Source Embedding Models in 2026 — https://www.bentoml.com/blog/a-guide-to-open-source-embedding-models
- [S3] Qwen-3 vs BGE-M3 for multilingual retrieval — https://medium.com/@mrAryanKumar/comparative-analysis-of-qwen-3-and-bge-m3-embedding-models-for-multilingual-information-retrieval-72c0e6895413
- [S4] Qwen3 Embedding paper — https://arxiv.org/abs/2506.05176

## Status notes
Adopted (nomic). Confidence HIGH. Re-index cost is the gating factor on any swap, so only change with a measured recall problem.

## Related
[[05-embedding-models]] [[rem/memory_architecture_knowledge_db/QUERY]] [[rem/emotion_knowledge_db/QUERY]] [[06-retrieval-design-hybrid-rerank]] [[12-letta-memgpt-memory-blocks]] [[rem/home_ai_knowledge_db/QUERY]] [[rem/proactivity_knowledge_db/QUERY]] [[rem/persona_knowledge_db/QUERY]]
