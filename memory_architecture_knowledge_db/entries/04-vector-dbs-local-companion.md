---
title: Vector DBs for a local companion — Qdrant, Chroma, Milvus, LanceDB, pgvector,
  FAISS
project: rem
kb: memory_architecture
tags:
- chroma
- hnsw
- lancedb
- pgvector
- qdrant
- vector-db
---

# Vector DBs for a local companion — Qdrant, Chroma, Milvus, LanceDB, pgvector, FAISS

- **Category/Tags:** vector-db | qdrant, chroma, lancedb, pgvector, hnsw
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
The store under the memory layer. Rem uses Qdrant (mem0's backing store) for evolving/episodic memory and ChromaDB for static lore. This entry records why those are reasonable picks for a single-user, fully-local companion and what the alternatives buy you.

## Key facts / findings
- Two families: **purpose-built** vector engines (Qdrant, Milvus, Weaviate, Pinecone) with vector-native storage + HNSW graph indexes, vs **extensions** (pgvector, Redis, Elastic) that bolt vector indexes onto existing stores [S1].
- **Qdrant**: balanced default; its standout is **rich payload filtering executed *inside* the search** (not post-filter), plus on-disk storage and HNSW — exactly what category-aware recall needs [S1][S2].
- **Chroma / LanceDB**: the natural fits for local/offline/embedded apps. LanceDB is embedded (in-process, Lance columnar format, zero-copy, no separate server) — lightest footprint [S1][S2].
- **Milvus**: the choice for very large, high-throughput, distributed deployments — overkill for one user [S1][S2].
- **pgvector**: "good enough" when you already run Postgres and scale is moderate; v0.9 (early 2026) added HNSW/IVFFlat improvements, sparse-vector support, speed boosts [S1]. Lets you keep vectors next to relational app data.
- **FAISS**: a library, not a database — fast ANN index but you build persistence/filtering/CRUD yourself; good for static, in-memory research indexes, weak for an evolving store needing UPDATE/DELETE.
- HNSW is the dominant index across all of them; the real differentiators for a companion are filtering quality, on-disk vs in-memory, and CRUD/update support.

## How it applies to Rem
- LIVE: **Qdrant `rem_z_memory`** on rick (localhost:6333, 768-dim, 874 points, status green), backing mem0; **ChromaDB** for the static lore RAG (1417 chunks) [internal: mem0/COMPETITIVE_AUDIT.md].
- Qdrant is the right call specifically because Rem's recall is category-aware: every point carries `category`/`source`/`type` payloads and recall can pass a Qdrant filter to bias/limit categories [internal: mem0/MEMORY_TAXONOMY.md]. In-search filtering is Qdrant's core strength — picking Chroma/FAISS would have made this clumsier.
- Single-user scale (sub-1k points) means performance is a non-issue on any of these; the choice is correctly driven by filtering + mem0 support, not throughput. No reason to change.
- Backups already practiced: Qdrant snapshots in `~/ai-character/staged/mem0/backups/`.

## Sources
- [S1] Best Vector Databases in 2026 (families, HNSW, per-DB fit) — https://www.firecrawl.dev/blog/best-vector-databases
- [S2] Top Open-Source Vector Databases 2025 (Milvus/Qdrant/Faiss/LanceDB) — https://medium.com/@fendylike/top-5-open-source-vector-search-engines-a-comprehensive-comparison-guide-for-2025-e10110b47aa3

## Status notes
Adopted, confidence HIGH. Qdrant + Chroma split is well-matched to Rem's needs; revisit only if a graph store (entry 03) is adopted.

## Related
[[04-vector-db-comparisons]] [[rem/facetime_companion_knowledge_db/QUERY]] [[rem/emotion_knowledge_db/QUERY]] [[rem/persona_knowledge_db/QUERY]] [[rem/home_ai_knowledge_db/QUERY]] [[rem/memory_architecture_knowledge_db/QUERY]] [[rem/vision_knowledge_db/QUERY]] [[rem/brain_testing_knowledge_db/QUERY]]
