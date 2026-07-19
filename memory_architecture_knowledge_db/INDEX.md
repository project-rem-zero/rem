---
title: Rem Memory Architecture Knowledge DB — INDEX
project: rem
kb: memory_architecture
---

# Rem Memory Architecture Knowledge DB — INDEX

Persistent knowledge base on **memory-system DESIGN** for Rem: RAG vs evolving/agentic memory (mem0/Letta/Zep/Graphiti), vector DBs, embedding models, retrieval design, and the fine-tune-vs-retrieval finding. Distinct from her live rem_z_memory store.

- **Host of record:** `ricksanchez` (headless Linux). DB lives at `~/work/memory_architecture_knowledge_db/`.
- **Browse copy (OneDrive):** `C:\Users\m808b\OneDrive\Desktop\Rem_Review\docs\memory_architecture_knowledge_db\`.
- **Queryable:** Qdrant collection `memory_architecture_kb` on rick (:6333), embedded with `nomic-embed-text` on l3e7. See `QUERY.md` to search / re-ingest.
- **Family:** part of Rem's per-component knowledge DBs (`emotion_knowledge_db`, `brain_testing_knowledge_db`, `vision_knowledge_db`, `memory_architecture_knowledge_db`, `persona_knowledge_db`, `conversation_knowledge_db`, `proactivity_knowledge_db`, `methodology_knowledge_db`, plus `voice_training_db` / `motion_research_db`).
- **Last updated:** 2026-06-27 (updated — 13 entries).

---

## Entries

- [RAG vs Evolving/Agentic Memory](entries/01-rag-vs-evolving-memory.md) — the retrieve-static vs self-updating split; Rem does both (lore=RAG, life=evolving)  [rag, agentic-memory, concepts]
- [mem0 deep dive](entries/02-mem0-deep-dive.md) — Rem's live evolving-memory: extract→update over Qdrant, LOCOMO claims, local Ollama recipe  [mem0, qdrant, locomo]
- [Evolving-memory frameworks](entries/03-evolving-memory-frameworks.md) — Letta tiers vs Zep/Graphiti/Cognee temporal graphs vs mem0 flat vectors  [letta, zep, cognee, knowledge-graph]
- [Vector DBs for a local companion](entries/04-vector-dbs-local-companion.md) — why Qdrant (in-search filtering) + ChromaDB fit Rem; Milvus/LanceDB/pgvector/FAISS tradeoffs  [qdrant, lancedb, hnsw]
- [Embedding models for memory](entries/05-embedding-models-memory-retrieval.md) — nomic-embed (768/8192) vs bge-m3, Qwen3-Embedding, mxbai; re-index is the gating cost  [embeddings, nomic, mteb]
- [Retrieval design](entries/06-retrieval-design-hybrid-rerank.md) — hybrid+rerank (Recall@5 0.816), lost-in-the-middle, recency weighting as the top cheap add  [hybrid-search, reranking, recency]
- [Fine-tune vs retrieval](entries/07-finetune-vs-retrieval-for-knowledge.md) — REJECTED baking facts into weights; weights=style, retrieval=facts; persona-LoRA carve-out  [rag-vs-finetune, lora, hallucination]
- [Consolidation, forgetting & reflection](entries/08-consolidation-forgetting-reflection.md) — episodic→semantic, reflection, sleep-time job for Rem's growing NOW_AI  [consolidation, reflection, sleep-time]
- [Companion memory failure modes](entries/09-companion-memory-failure-modes.md) — Replika/Character.AI fake continuity; contradiction/stale facts; Rem structurally ahead  [companions, failure-modes, continuity]
- [Rem's live memory architecture](entries/10-rem-live-memory-architecture.md) — as-built map: two-store split, 6-cat taxonomy, models/wiring, note contradictions  [rem-stack, mem0, as-built]
- [Temporal Knowledge-Graph Sidecar (Zep/Graphiti) vs mem0 Update/Delete](entries/11-mem0-temporal-graph-sidecar.md) — does Rem's flat mem0 need a bi-temporal graph for "I quit X" facts? Not yet; add recency weighting first  [mem0, zep, graphiti, temporal]
- [Letta/MemGPT memory-block design](entries/12-letta-memgpt-memory-blocks.md) — OS-style core/recall/archival tiers; self-editing blocks (label/value/limit/read_only) + exact tool names  [letta, memgpt, core-memory, archival]
- [Recency-weighted retrieval re-rank recipe](entries/13-recency-weighted-retrieval-recipe.md) — concrete time-decay scoring (Gen-Agents 0.995^h + importance + relevance; LangChain (1-0.01)^h; Qdrant exp_decay) — answers the open recency-weighting question  [recency, time-decay, qdrant, re-rank]


---

## How this DB is structured / how to add
See `SCHEMA.md` for the entry template and full add procedure. In short: new topic -> new `entries/<slug>.md` from the template -> note important citations in `sources/` -> add a line above -> add an object to `MANIFEST.json` -> re-ingest (`QUERY.md`) -> refresh the OneDrive copy.

## Open questions / next research
1. (ANSWERED 2026-06-27 → entry 11) Temporal graph sidecar NOT yet justified for a single user; NEXT: implement timestamp-decay recency weighting on Qdrant + measure Rem's actual contradiction/stale-fact rate before considering mem0g.
2. What importance-scoring heuristic works for a single-user companion's nightly consolidation/decay job (no crowd signal)?
3. Would a bge-reranker stage + bge-m3 hybrid measurably improve recall on exact-name queries at ~900-point scale vs dense-only?
4. Quantify the recall delta of swapping nomic-embed → Qwen3-Embedding-0.6B (32K ctx, MRL to 768-dim) vs the full re-embed cost.
5. Right trigger/prompt design for episodic→semantic consolidation so qwen2.5:7b doesn't inject emotional inference.
6. How to evaluate memory quality longitudinally (a private LongMemEval-style harness) given public benchmarks are untrustworthy.

## Related
[[rem/methodology_knowledge_db/INDEX]] [[rem/home_ai_knowledge_db/INDEX]] [[rem/persona_knowledge_db/INDEX]] [[rem/latency_knowledge_db/INDEX]] [[rem/conversation_knowledge_db/INDEX]] [[rem/brain_testing_knowledge_db/INDEX]] [[rem/emotion_knowledge_db/INDEX]] [[rem/vision_knowledge_db/INDEX]]
