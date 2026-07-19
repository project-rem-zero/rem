---
title: Letta / MemGPT Memory-Block Design
project: rem
kb: memory_architecture
tags:
- archival
- core-memory
- letta
- memgpt
- memory-blocks
- self-editing
---

# Letta / MemGPT Memory-Block Design

- **Category/Tags:** letta | letta, memgpt, memory-blocks, core-memory, archival, self-editing
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Letta (formerly MemGPT) treats the LLM context window like an OS manages RAM: a fixed-size **in-context (main)** tier plus an effectively unbounded **external (out-of-context)** tier, with the agent itself moving data between them via tool calls ("virtual context management"). The in-context tier holds **memory blocks** (core memory) — labeled, character-limited strings pinned into the system prompt — that the agent self-edits with functions like `core_memory_append` and `core_memory_replace`. Out-of-context data lives in **recall storage** (full message history, searched with `conversation_search`) and **archival storage** (embedding-searchable knowledge, written/read via `archival_memory_insert` / `archival_memory_search`). This is the cleanest published reference design for structured, agent-editable identity/profile memory — the complement to Rem's flat mem0 vectors.

## Key facts / findings
- **Three-tier hierarchy mirroring an OS:** main context (in-context, like RAM) vs external context (out-of-context storage, like disk); "virtual context management" modeled on OS hierarchical memory [S2][S5].
- **Main context subdivides** into system instructions, core memory (working context), and the conversation/FIFO queue; external context splits into **recall storage** (full event/message history) and **archival storage** (infinite, embedding-searchable) [S5].
- **Core memory = memory blocks:** pinned into the system prompt, structured/labeled, agent-editable, shareable between agents; each block persisted with its own `block_id` [S1][S3].
- **Block object fields:** `id` (`block-<uuid>`), `label` (e.g. `persona`, `human`), `value` (string content), `limit` (integer char limit), `description` (tells the agent how to use the block), `read_only` (bool; if true the agent cannot edit it) [S6][S1].
- **Blocks compile into the prompt as XML-like tags** (e.g. `<persona>…</persona>` inside `<memory_blocks>`), replacing an `IN_CONTEXT_MEMORY_KEYWORD` placeholder each step; the agent also sees `chars_current`/`chars_limit` metadata [S6][S1].
- **Default blocks `persona` and `human`:** `persona` = agent self-concept/behavioral guidelines; `human` = facts about the user. Letta auto-generates default descriptions for these labels [S1][S3].
- **Self-editing memory tools (exact names):** `core_memory_append`, `core_memory_replace` (edit in-context core); `archival_memory_insert`, `archival_memory_search` (write/semantic-search archival); `conversation_search` (search recall); plus `send_message` for user-facing replies [S5][S4].
- **Archival vs recall:** archival is **agent-curated** long-term knowledge (immutable to edits, effectively unlimited, semantic search — "artificial memories" matches "implanted memories"); recall/`conversation_search` retrieves past messages without deliberate curation. Neither is pinned — both must be queried on demand [S4][S5].
- **Context-overflow handling = FIFO eviction + recursive summarization:** the conversation history is a FIFO queue; on overflow, evicted messages are condensed into a recursive summary at the front of the queue, while the full uncompressed history stays in recall storage and is retrievable [S5][S3].
- **"Memory pressure" warning:** when core memory nears its char limit, the system warns the agent and prompts it to summarize/relocate lower-priority content to archival. Original MemGPT enforced a **2,000-char** core-memory limit at which this triggered; current Letta examples commonly use `limit: 5000` per block (default not nailed to an authoritative constant — treat 5,000 as common/likely) [S7][S5][S1].
- **Heartbeats / interrupt-driven control flow:** a boolean `request_heartbeat` arg requests an immediate follow-up step after a tool call, letting the agent chain tool calls before suspending; timed heartbeats let it "think" between turns [S5][S2].
- **Shared / multi-agent blocks:** the same block can attach to multiple agents (via `block_ids` at creation), enabling shared knowledge bases or background agents updating a primary agent's memory [S1][S3].

## How it applies to Rem
- Rem's live memory is a **two-store split** (ChromaDB lore=RAG + mem0 evolving life-facts over Qdrant, 6-category taxonomy — see memory entries 02/10). Letta is the reference for what Rem's evolving store could become if flat vectors prove insufficient (entry 03 already maps Letta tiers vs mem0).
- **Borrow, don't adopt wholesale:** the highest-value steal is the **memory-block discipline** — a small set of labeled, char-capped, agent-editable blocks (`persona`, `human`/"z", maybe `relationship`/"mood") pinned every turn. This is a structured upgrade over free-form mem0 facts for the *identity/profile* slice, and directly reinforces persona-grounding (persona entry 07 lore bible; persona entry 02 re-injection vs drift).
- **`read_only` blocks** map cleanly onto Rem's immutable canon ("AI made by z", core Rem identity) — pin them read-only so the agent can never self-edit lore away (guards the dual-canon, persona open-q #4).
- **FIFO + recursive summary + recall** is exactly the consolidation pattern memory entry 08 wants for Rem's growing NOW_AI; Letta is a working reference implementation to copy the summarize-on-overflow trigger from.
- **Cost note:** Letta self-editing requires tool-calling on every turn (extra LLM latency); for a single-user companion, mem0's background extract→update is cheaper. Treat memory-blocks as a *design pattern to layer onto mem0*, not a framework swap.

## Sources
- [S1] Memory blocks (core memory) — Letta Docs — https://docs.letta.com/guides/agents/memory-blocks/
- [S2] MemGPT: Towards LLMs as Operating Systems (abstract) — https://arxiv.org/abs/2310.08560
- [S3] Memory Blocks: The Key to Agentic Context Management — Letta Blog — https://www.letta.com/blog/memory-blocks/
- [S4] Archival memory — Letta Docs — https://docs.letta.com/guides/core-concepts/memory/archival-memory
- [S5] MemGPT: Towards LLMs as Operating Systems (paper notes, L. Monigatti) — https://www.leoniemonigatti.com/papers/memgpt.html
- [S6] Agent Memory System (letta-ai/letta) — DeepWiki — https://deepwiki.com/letta-ai/letta/2.3-agent-memory-system
- [S7] Persona Exceeding memory · Issue #7 (MemGPT) — https://github.com/cpacker/MemGPT/issues/7

## Status notes
Evaluate. Tool names double-sourced (not invented). The exact current Letta default block `limit` (5,000) is likely but not authoritatively pinned. Open: decide whether to wrap a small "memory-block" layer (labeled, capped, read-only canon) on top of mem0 for the identity slice without taking on per-turn tool-call latency.

## Related
[[03-evolving-memory-frameworks]] [[02-agent-memory-frameworks-2026]] [[rem/proactivity_knowledge_db/sources/07-memory-driven-proactivity]] [[auto-7f3c6f260d]] [[02-mem0-deep-dive]] [[rem/memory_architecture_knowledge_db/INDEX]] [[rem/proactivity_knowledge_db/entries/07-memory-driven-proactivity]] [[10-rem-live-memory-architecture]]
