---
title: 'Show HN: NERDs – Entity-centered long-term memory for LLM agents'
project: rem
kb: memory_architecture
tags:
- auto-harvest
- hn
- memory
- research-harvest
---

# Show HN: NERDs – Entity-centered long-term memory for LLM agents

- **Category/Tags:** research-harvest | memory, auto-harvest, hn
- **Status:** evaluate
- **Date:** 2026-07-07

## Summary
Auto-harvested candidate lever for the memory module (night-loop research branching). Source flagged `evaluate` until an internal experiment reproduces any claim.

## Key facts / findings
- Long-running agents struggle to attend to relevant information as context grows, and eventually hit the wall when the context window fills up.<p>NERDs (Networked Entity Representation Documents) are Wikipedia-style entity pages that LLM agents build for themselves by reading a large corpus chunk-by-chunk. Instead of reprocessing the full text at query time, a downstream agent searches and reasons 
- Derived idea: Implement entity-centric memory indexing with dynamic chunk reprocessing for long-running agents
- Hypothesis: Agents using NERDs will reduce context window overflow by 60% while maintaining 90%+ task accuracy compared to full-context reprocessing, as entity pages allow targeted retrieval without full context reloads.

## How it applies to Rem
- Candidate direction: Entity-centered memory indexing with dynamic chunk reprocessing

## Sources
- [S1] Show HN: NERDs – Entity-centered long-term memory for LLM agents — https://nerdviewer.com/ (retrieved 2026-07-07)

## Status notes
Auto-harvested; numeric claims are quotes, not facts, until measured internally.

## Related
[[auto-d3d43164ed]] [[auto-7f3c6f260d]] [[auto-780ce6bfba]] [[auto-957850cacb]] [[auto-1e897a3d7c]] [[auto-4a666f1c47]] [[rem/proactivity_knowledge_db/sources/07-memory-driven-proactivity]] [[rem/memory_architecture_knowledge_db/entries/auto-e527b830a1]]
