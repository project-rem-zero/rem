---
title: Recency-Weighted Retrieval Re-Rank Recipe (Qdrant + mem0)
project: rem
kb: memory_architecture
tags:
- generative-agents
- langchain
- qdrant
- re-rank
- recency
- retrieval
- time-decay
---

# Recency-Weighted Retrieval Re-Rank Recipe (Qdrant + mem0)

- **Category/Tags:** retrieval | recency, time-decay, qdrant, re-rank, generative-agents, langchain
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
A concrete, implementation-grade recipe for blending **recency** (and optionally **importance**) into Rem's vector-memory retrieval so newer/more-salient memories outrank stale ones — the cheapest high-value memory upgrade flagged in memory entries 06 and 11. Two well-documented patterns dominate: the **Stanford Generative Agents** weighted-sum (recency = exponential decay, importance = LLM 1–10 rating, relevance = cosine, each min-max normalized) and the **LangChain TimeWeightedVectorStoreRetriever** additive form (`semantic_similarity + (1 − decay_rate)^hours_passed`). Qdrant supports this natively via Formula Queries with `exp_decay`/`gauss_decay`/`lin_decay` over a datetime payload, and mem0 ships a managed multiplicative "Memory Decay". The clean production move: over-fetch by cosine, then re-rank with a decay-weighted score.

## Key facts / findings
- **Generative Agents final score** = `α_recency·recency + α_importance·importance + α_relevance·relevance`; "all αs set to 1" in their impl; each of the three components is **min-max normalized to [0,1]** before summing [S1].
- **Gen-Agents recency** = exponential decay over hours since the memory was **last retrieved**, "decay factor is **0.995**" → `recency = 0.995^(hours since last access)` [S1].
- **Gen-Agents importance** = an LLM-rated "poignancy" score on a **1–10** scale (1 = mundane like brushing teeth; 10 = highly poignant like a breakup) [S1].
- **Gen-Agents relevance** = cosine similarity between memory embedding and query embedding [S1].
- **LangChain combined score** (verbatim from source): `score = (1.0 - decay_rate) ** hours_passed`, then `+= metadata[key]` for any extra score keys, then `+= vector_relevance` → effectively `vector_relevance + (1 − decay_rate)^hours_passed` [S2].
- **LangChain defaults:** `decay_rate = 0.01`, `k = 4`, `search_kwargs = {"k": 100}` (over-fetch 100 by vector search, then re-score to k). `hours_passed = (now − last_accessed_at)/3600` — measured from **last access**, so frequently used docs stay "fresh" [S2].
- **decay_rate interpretation:** lower (→0) = remembered longer; higher (→1) = strongly favors recently accessed. Set to exactly **0 or 1** and it degenerates to a plain vector lookup [S2]. The default `(1−0.01)^h` decays to ~0.5 at ~69 hours; pick a half-life by solving `(1−decay_rate)^h = 0.5`.
- **LlamaIndex** ships the same idea: `TimeWeightedPostprocessor` (default `time_decay = 0.99`, same `(1−time_decay)^hours` shape), plus `FixedRecencyPostprocessor` (sort by a metadata date) and `EmbeddingRecencyPostprocessor` (`similarity_cutoff=0.7` to drop older near-dupes) [S4].
- **Qdrant native decay** via Formula Queries: `exp_decay`, `gauss_decay`, `lin_decay`, each taking `x`, `target` (value where relevance=1.0), `scale` (distance where relevance=`midpoint`), `midpoint` (default 0.5). Use a datetime payload via `datetime_key`; compose final score as `{"sum": ["$score", {"exp_decay": {...}}]}`. Example: `scale = 604800` (1 week) + `midpoint = 0.1` → freshness decays to 0.1 after a week. Only `lin_decay` can reach exactly 0 [S5].
- **mem0 Memory Decay:** a managed per-project toggle applying a **multiplicative** scaling on relevance by time since last retrieval — recent up to **1.5×**, idle damped to a floor of **0.3×** (~5× spread); tracks up to the last 20 access timestamps; deletes nothing. No published decay constant/half-life and the band is not user-tunable in that release. mem0's broader ranking already fuses semantic similarity, BM25, entity matching, and temporal recency; its self-host guide uses Qdrant [S3].

## How it applies to Rem
- Rem stores life-facts in **mem0 over Qdrant** (memory entry 10); this gives two ready paths to add recency without a graph sidecar (which entry 11 judged not-yet-justified for a single user):
  1. **Qdrant-native re-rank (recommended first):** keep a `last_accessed` (or `created_at`) datetime in each memory's payload; replace the plain cosine query with a Formula Query `sum($score, exp_decay over last_accessed)`. Tune `scale` to Rem's memory cadence (e.g. `scale ≈ 1–2 weeks`, `midpoint ≈ 0.3`). Zero new infra, runs in the existing Qdrant on rick.
  2. **Generative-Agents style (if importance matters):** at write time, have qwen2.5:7b rate each memory 1–10 (one cheap call), store it; at read time min-max normalize relevance + importance + `0.995^hours` and weighted-sum. This also answers memory open-q #2 (a single-user importance heuristic) — borrow the 1–10 poignancy prompt.
- **Direct answer to the open question:** memory open-q #1 / entry 11 NEXT explicitly asks for "timestamp-decay recency weighting on Qdrant" — this entry is the recipe. Start with path 1 (Qdrant `exp_decay`), measure Rem's stale-fact/contradiction rate before/after, and only escalate to importance scoring or a temporal graph if recency-decay alone doesn't fix it.
- **Watch-out:** decaying on *last access* (LangChain/mem0 default) keeps re-surfaced facts alive but can entrench a wrong-but-frequently-hit memory; for a companion, decaying on *creation/update time* is often safer for "I quit X"-type fact turnover (ties to entry 11's bi-temporal concern).

## Sources
- [S1] Park et al., Generative Agents: Interactive Simulacra of Human Behavior — https://ar5iv.labs.arxiv.org/html/2304.03442 (abstract: https://arxiv.org/abs/2304.03442)
- [S2] LangChain `time_weighted_retriever._get_combined_score` (source) — https://sj-langchain.readthedocs.io/en/latest/_modules/langchain/retrievers/time_weighted_retriever.html
- [S3] Introducing Memory Decay in Mem0 — https://mem0.ai/blog/introducing-memory-decay-in-mem0
- [S4] LlamaIndex recency postprocessors (FixedRecency / TimeWeighted time_decay=0.99) — https://developers.llamaindex.ai/python/framework-api-reference/postprocessor/fixed_recency/
- [S5] Untangling Relevance Score Boosting and Decay Functions — Qdrant blog — https://qdrant.tech/blog/decay-functions/

## Status notes
Evaluate → ready to prototype. Formulas/constants read from source (Gen-Agents 0.995, LangChain 0.01, LlamaIndex 0.99, mem0 0.3×–1.5×). mem0 publishes the bounds but no exact half-life. Open: pick decay-on-access vs decay-on-create for Rem; set Qdrant `scale`/`midpoint` against Rem's real memory age distribution; measure stale-fact rate delta.

## Related
[[06-retrieval-design-hybrid-rerank]] [[02-mem0-deep-dive]] [[01-mem0-research]] [[auto-abf8d91d5a]] [[06-hybrid-retrieval-reranking]] [[rem/memory_architecture_knowledge_db/QUERY]] [[rem/proactivity_knowledge_db/QUERY]] [[07-finetune-vs-retrieval-for-knowledge]]
