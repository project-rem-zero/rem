---
title: 'Blended RAG: Improving RAG (Retriever-Augmented Generation) Accuracy with
  Semantic Search and Hybrid Query-Based Retriev'
project: rem
kb: memory_architecture
tags:
- arxiv
- auto-harvest
- memory
- research-harvest
---

# Blended RAG: Improving RAG (Retriever-Augmented Generation) Accuracy with Semantic Search and Hybrid Query-Based Retriev

- **Category/Tags:** research-harvest | memory, auto-harvest, arxiv
- **Status:** evaluate
- **Date:** 2026-07-12

## Summary
Auto-harvested candidate lever for the memory module (night-loop research branching). Source flagged `evaluate` until an internal experiment reproduces any claim.

## Key facts / findings
- Retrieval-Augmented Generation (RAG) is a prevalent approach to infuse a private knowledge base of documents with Large Language Models (LLM) to build Generative Q\&A (Question-Answering) systems. However, RAG accuracy becomes increasingly challenging as the corpus of documents scales up, with Retrievers playing an outsized role in the overall RAG accuracy by extracting the most relevant document 
- Derived idea: Test Blended RAG using hybrid dense-sparse retriever on user query logs
- Hypothesis: Using both dense vector and sparse encoder indexes in RAG will reduce retrieval errors by 15% compared to single-index methods when handling complex, multi-semantic queries from user logs.

## How it applies to Rem
- Candidate direction: Hybrid dense-sparse retriever combining semantic search techniques

## Sources
- [S1] Blended RAG: Improving RAG (Retriever-Augmented Generation) Accuracy with Semantic Search and Hybrid Query-Based Retriev — http://arxiv.org/abs/2404.07220v2 (retrieved 2026-07-12)

## Status notes
Auto-harvested; numeric claims are quotes, not facts, until measured internally.

## Related
[[auto-abf8d91d5a]] [[auto-d14738ca47]] [[auto-68b92a4e10]] [[auto-2472b36ed9]] [[auto-7882403a17]] [[auto-8c1685b092]] [[06-hybrid-retrieval-reranking]] [[06-retrieval-design-hybrid-rerank]]
