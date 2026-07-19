---
title: Evolving-memory frameworks — Letta, Zep/Graphiti, Cognee, MemoryOS vs mem0
project: rem
kb: memory_architecture
tags:
- cognee
- evolving-memory
- graphiti
- knowledge-graph
- letta
- zep
---

# Evolving-memory frameworks — Letta, Zep/Graphiti, Cognee, MemoryOS vs mem0

- **Category/Tags:** evolving-memory | letta, zep, graphiti, cognee, knowledge-graph
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
The field beyond mem0 splits into three architectural camps: OS-style tiered memory (Letta/MemGPT), temporal knowledge graphs (Zep/Graphiti, Cognee), and flat-vector extraction (mem0). Each trades infra complexity for stronger temporal/contradiction handling. This entry is the comparison map so we can decide whether Rem ever outgrows plain mem0.

## Key facts / findings
- **Letta (MemGPT)**: OS-inspired three tiers — core memory (always in-context, "RAM"), recall memory (recent history, searchable, "cache"), archival memory (unbounded external store queried on demand, "disk"). The agent manages its own memory via tool calls; no fine-tuning [S1][S2]. OLV integrates Letta natively.
- **Zep / Graphiti**: temporal knowledge graph with **bitemporal edges** — every fact carries event-time (when true) AND ingestion-time (when observed), with validity windows ("true from X until Y"). This handles contradiction/updates without deleting history; reported ~200ms retrieval and ~63.8% on LongMemEval vs mem0's ~49.0% (vendor/comparison figures) [S1][S3].
- **Cognee**: GraphRAG memory platform with a 3-op API (.add / .cognify / .search); `.cognify` runs a 6-stage pipeline (classify → chunk → LLM entity+relation extraction → summarize → embed → commit edges). Poly-store: Neo4j/FalkorDB/NetworkX for the graph + SQLite/Postgres for metadata. `memify` self-improves the graph (prune stale nodes, reweight edges, add derived facts). Reports human-level 0.93 on HotPotQA multi-hop and 63-71% gains over its own baseline [S4][S5]. Apache-2.0.
- **MemoryOS / consolidation-tier systems**: framed as an "OS for memory" — short/mid/long tiers with sleep-time consolidation (see entry 08); academic, less production-proven.
- Universal caveat: all of these advertise leaderboard wins; our verified deep-research run killed the cross-framework % claims (0-3) — pick on architecture fit [internal: MEMORY/companion-arch-research.md].

## How it applies to Rem
- Rem runs mem0 (flat vectors + category payloads), the simplest camp. It LEADS typical companion builds on curation/auditing but lacks temporal-graph machinery [internal: mem0/COMPETITIVE_AUDIT.md].
- Where a temporal graph would help Rem: contradiction over time (z's changing preferences), "what did we do last week vs last month," and the 31 flagged witnessed-memory presence errors. Graphiti/Cognee edges encode that natively; mem0 approximates it with UPDATE/DELETE.
- Recommendation: EVALUATE a Graphiti or Cognee *sidecar* for NOW_AI only (z + shared history), keep lore in ChromaDB and episodic in mem0. Do NOT migrate wholesale — added infra (Neo4j) and the tight 4090 VRAM headroom (3.7 GB free) make a full graph store premature. Letta is interesting because OLV supports it, but its tool-call memory management overlaps what `basic_memory_agent` already does.

## Sources
- [S1] Best AI Agent Memory Frameworks 2026 (Letta tiers, Zep graph) — https://atlan.com/know/best-ai-agent-memory-frameworks-2026/
- [S2] MemGPT/Letta paper — https://arxiv.org/pdf/2310.08560
- [S3] Mem0 vs Zep vs Letta (LongMemEval, bitemporal) — https://www.agenticwire.news/article/mem0-zep-letta-agent-memory
- [S4] How Cognee Builds AI Memory (cognify pipeline, poly-store) — https://www.cognee.ai/blog/fundamentals/how-cognee-builds-ai-memory
- [S5] Cognee knowledge-graph memory benchmarks — https://www.cognee.ai/blog/deep-dives/knowledge-graph-memory-benchmarks

## Status notes
Evaluate, not adopt. Open question: does Rem's actual usage produce enough temporal contradiction to justify a graph store? Needs a logged failure before committing infra.

## Related
[[02-agent-memory-frameworks-2026]] [[12-letta-memgpt-memory-blocks]] [[11-mem0-temporal-graph-sidecar]] [[02-mem0-deep-dive]] [[auto-7f3c6f260d]] [[01-rag-vs-evolving-memory]] [[rem/proactivity_knowledge_db/entries/07-memory-driven-proactivity]] [[auto-d3d43164ed]]
