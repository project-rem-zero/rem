---
title: mem0 — deep dive (Rem's live evolving-memory layer)
project: rem
kb: memory_architecture
tags:
- consolidation
- evolving-memory
- extraction
- locomo
- mem0
- qdrant
---

# mem0 — deep dive (Rem's live evolving-memory layer)

- **Category/Tags:** evolving-memory | mem0, qdrant, extraction, consolidation, locomo
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
mem0 is the framework Rem actually uses for evolving/episodic memory. It is a thin, pragmatic layer over an LLM (for fact extraction/update decisions) plus a vector store (Qdrant for Rem). It does not touch model weights — memory is fully external, editable, and auditable. This is the single most important entry for Rem because everything in `rem_z_memory` flows through mem0's add/search API.

## Key facts / findings
- Two-stage pipeline: **extraction** (an LLM pulls salient facts from the new turn + relevant context) then **update** (the LLM issues ADD / UPDATE / DELETE / NOOP against existing memories to keep the store consistent) [S1][S2].
- Variant **Mem0^g (graph)** adds entity nodes + relationship edges on top of the vector store for structured, multi-hop recall [S2].
- Reported LOCOMO results (vendor): the 2026 token-efficient algorithm hits **92.5 overall** at a mean **~6,956 tokens/retrieval** vs 25,000+ for full-context, i.e. ~3-4x lower token cost; largest gains were temporal (+29.6) and multi-hop (+23.1) over the prior algorithm [S1]. TREAT AS VENDOR-REPORTED — our own deep-research run refuted cross-framework benchmark % claims [internal: MEMORY/companion-arch-research.md].
- On LongMemEval (GPT-4o), independent comparisons put mem0 ~49.0% vs Zep ~63.8% — i.e. mem0 trails graph-temporal systems on multi-session temporal coherence [S3]. Again: directional, not gospel.
- Local recipe (official Ollama cookbook): Ollama LLM + `nomic-embed-text` + Qdrant on localhost; ~80ms p50 retrieval; scopes for user/agent/session; `infer=False` writes facts verbatim without LLM rewriting [S4][internal: MEMORY/companion-arch-research.md].
- License: Apache-2.0, self-hostable; also offered as a hosted platform.

## How it applies to Rem
- LIVE: mem0 sidecar `~/ai-character/staged/mem0/mem0_server.py` (:9899, /recall /remember), systemd `rem-mem0.service`; **LLM+embedder = qwen2.5:7b-instruct + nomic-embed-text on l3e7's 3090** (http://192.168.50.85:11434); **Qdrant `rem_z_memory`** on rick (localhost:6333, 768-dim, 874 points, green); recall ~40ms [internal: mem0/COMPETITIVE_AUDIT.md].
- Wired into OLV `basic_memory_agent.py::chat_with_memory`: recall folds into `self._system` before the LLM call; remember fires-and-forget at the END of each branch. GOTCHA (already fixed): `use_mcpp:true` routes through a tool-loop branch where `self.chat` is shadowed, so a remember() placed in the else-branch silently never ran — it must sit at the end of *every* branch [internal: MEMORY/companion-arch-research.md].
- Verbatim lines use `infer=False` (595 of Rem's own lines stored exactly, not LLM-rewritten) — correct use of the API for canonical quotes.
- Open improvement: mem0's flat-vector default trails temporal-graph systems on contradiction/recency; consider Mem0^g or a Graphiti sidecar later (see entry 03/08), but only if temporal errors actually show up in use.

## Sources
- [S1] Mem0 Research: Token-Efficient Memory Algorithm — https://mem0.ai/research
- [S2] State of AI Agent Memory 2026 — https://mem0.ai/blog/state-of-ai-agent-memory-2026
- [S3] Mem0 vs Zep vs Letta compared (LongMemEval figures) — https://www.agenticwire.news/article/mem0-zep-letta-agent-memory
- [S4] Best AI Agent Memory Frameworks 2026 (local Ollama+Qdrant recipe) — https://atlan.com/know/best-ai-agent-memory-frameworks-2026/

## Status notes
Adopted and load-bearing. Confidence HIGH on architecture/wiring (verified live), MEDIUM on benchmark magnitudes (vendor-reported, internally flagged).

## Related
[[10-rem-live-memory-architecture]] [[01-mem0-research]] [[03-evolving-memory-frameworks]] [[13-recency-weighted-retrieval-recipe]] [[rem/memory_architecture_knowledge_db/INDEX]] [[rem/memory_architecture_knowledge_db/QUERY]] [[rem/motion_research_db/SCHEMA]] [[12-letta-memgpt-memory-blocks]]
