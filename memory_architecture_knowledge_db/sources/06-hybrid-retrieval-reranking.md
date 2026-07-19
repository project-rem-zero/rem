---
title: Hybrid retrieval & reranking in production RAG
project: rem
kb: memory_architecture
---

# Hybrid retrieval & reranking in production RAG

- https://appscale.blog/en/blog/hybrid-search-and-reranking-production-rag-bm25-dense-cross-encoder-2026
- https://optyxstack.com/rag-reliability/hybrid-search-reranking-playbook

Source for: dense+BM25 hybrid + RRF fusion, cross-encoder reranking (Recall@5 0.816 vs 0.695 hybrid-only), lost-in-the-middle + MMR, query rewriting/HyDE limits, contextual retrieval, chunking. Used in entry 06.

## Related
[[06-retrieval-design-hybrid-rerank]] [[auto-e4c8a15c42]] [[auto-abf8d91d5a]] [[07-finetune-vs-retrieval-papers]] [[auto-d14738ca47]] [[auto-2472b36ed9]] [[auto-68b92a4e10]] [[13-recency-weighted-retrieval-recipe]]
