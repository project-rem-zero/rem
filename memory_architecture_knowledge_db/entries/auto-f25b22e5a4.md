---
title: 'CompactionRL: Reinforcement Learning with Context Compaction for Long-Horizon
  Agents'
project: rem
kb: memory_architecture
tags:
- arxiv
- auto-harvest
- memory
- research-harvest
---

# CompactionRL: Reinforcement Learning with Context Compaction for Long-Horizon Agents

- **Category/Tags:** research-harvest | memory, auto-harvest, arxiv
- **Status:** evaluate
- **Date:** 2026-07-07

## Summary
Auto-harvested candidate lever for the memory module (night-loop research branching). Source flagged `evaluate` until an internal experiment reproduces any claim.

## Key facts / findings
- Long-horizon agentic LLMs are increasingly limited by finite context windows, as extended interaction trajectories can exceed the maximum context length before a task is completed. Context compaction offers a natural solution by summarizing previous interaction states and continuing the rollout under a compressed context, but incorporating compaction into reinforcement learning remains underexplor
- Derived idea: Test CompactionRL on 1000-step task with 20% context compaction rate
- Hypothesis: Agentic LLMs using CompactionRL will maintain >85% task success rate at 1000 steps vs. 50% for non-compacted baseline due to reduced context bloat

## How it applies to Rem
- Candidate direction: Joint optimization of task execution and summary generation via RL loss

## Sources
- [S1] CompactionRL: Reinforcement Learning with Context Compaction for Long-Horizon Agents — http://arxiv.org/abs/2607.05378v1 (retrieved 2026-07-07)

## Status notes
Auto-harvested; numeric claims are quotes, not facts, until measured internally.

## Related
[[auto-70e3d3f79c]] [[rem/memory_architecture_knowledge_db/entries/auto-e527b830a1]] [[auto-957850cacb]] [[auto-4a666f1c47]] [[auto-d3d43164ed]] [[auto-d72ae7a688]] [[auto-97ed003cc5]] [[auto-eb74349009]]
