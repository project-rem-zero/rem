---
title: Retrieval design — chunking, hybrid search, reranking, recency/importance,
  lost-in-the-middle
project: rem
kb: memory_architecture
tags:
- bm25
- hybrid-search
- lost-in-the-middle
- recency
- reranking
- retrieval
---

# Retrieval design — chunking, hybrid search, reranking, recency/importance, lost-in-the-middle

- **Category/Tags:** retrieval | hybrid-search, reranking, bm25, lost-in-the-middle, recency
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Recall quality is mostly a pipeline-design problem, not a model problem. This entry collects the levers — chunking, hybrid dense+sparse, reranking, recency/importance weighting, query rewriting, and the lost-in-the-middle effect — and maps which ones are worth adding to Rem's recall path.

## Key facts / findings
- **Hybrid dense+lexical** beats either alone: dense embeddings give semantic breadth, BM25/sparse rescues exact-term and rare-token queries that vectors miss; results are fused (e.g. Reciprocal Rank Fusion) [S1][S2].
- **Reranking** is the biggest precision lever: a two-stage pipeline (hybrid retrieve → cross-encoder rerank) reached **Recall@5 0.816 vs 0.695 for hybrid RRF alone** — a cross-encoder scores each query-doc pair jointly instead of via separate embeddings [S1]. bge-reranker / Cohere rerank are the common choices.
- **Lost in the middle**: LLMs attend best to the start and end of a long context and degrade on info buried in the middle — so retrieving 20 chunks and dumping them in order hurts; put the most relevant items at the edges, and keep the injected set small [S1].
- **Query rewriting / HyDE**: a small LLM rewrites a vague conversational query into a retrieval-friendly form; helps for natural-language questions over technical docs, but query-expansion gives limited benefit on precise/numeric queries [S1].
- **Recency + importance weighting**: the Generative Agents pattern scores each memory by relevance × recency (exponential decay) × importance, not similarity alone — essential for companions where "what we did recently" should outrank an old semantically-similar memory [S3] (see entry 08).
- **Chunking**: smaller chunks = sharper match but lost context; "contextual retrieval" (prepend a short doc-level context to each chunk before embedding) gives consistent gains [S1].

## How it applies to Rem
- Rem's recall today is **single-stage dense vector search over Qdrant + regex-gated ChromaDB lore**, blended by similarity, with optional category payload filtering — no BM25, no reranker, no explicit recency weighting [internal: mem0/MEMORY_TAXONOMY.md].
- Highest-value cheap add: a **recency/importance term** for NOW_AI/EPISODIC recall so recent shared history surfaces over an old similar line — directly relevant to a companion and avoids stale-fact feel.
- Worth evaluating: a **bge-reranker** second stage on the top-k from Qdrant (big precision win per the numbers), and **hybrid** via bge-m3 sparse output (entry 05) for exact-name recall (character names, z's specifics). Keep the *injected* memory set small (lost-in-the-middle) — quality of the top 3-5 matters more than recall@20.
- Query rewriting is low-priority for Rem (turns are conversational and the brain already has context); revisit only if recall misses on oblique questions.

## Sources
- [S1] Hybrid Search & Reranking in Production RAG 2026 (RRF, cross-encoder, lost-in-middle, HyDE) — https://appscale.blog/en/blog/hybrid-search-and-reranking-production-rag-bm25-dense-cross-encoder-2026
- [S2] Hybrid Search + Reranking Playbook (when vectors fail, BM25 recall) — https://optyxstack.com/rag-reliability/hybrid-search-reranking-playbook
- [S3] Generative Agents (relevance×recency×importance retrieval) — https://arxiv.org/abs/2304.03442

## Status notes
Evaluate. Recency weighting is the recommended first add (cheap, companion-critical); reranker second. Confidence HIGH on the techniques, MEDIUM on whether Rem's small store needs them yet.

## Related
[[06-hybrid-retrieval-reranking]] [[auto-abf8d91d5a]] [[auto-e4c8a15c42]] [[13-recency-weighted-retrieval-recipe]] [[07-finetune-vs-retrieval-papers]] [[auto-d14738ca47]] [[07-finetune-vs-retrieval-for-knowledge]] [[05-embedding-models-memory-retrieval]]
