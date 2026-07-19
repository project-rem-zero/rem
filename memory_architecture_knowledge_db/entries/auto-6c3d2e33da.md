---
title: 'MRMMIA: Membership Inference Attacks on Memory in Chat Agents'
project: rem
kb: memory_architecture
tags:
- arxiv
- auto-harvest
- memory
- research-harvest
---

# MRMMIA: Membership Inference Attacks on Memory in Chat Agents

- **Category/Tags:** research-harvest | memory, auto-harvest, arxiv
- **Status:** evaluate
- **Date:** 2026-07-07

## Summary
Auto-harvested candidate lever for the memory module (night-loop research branching). Source flagged `evaluate` until an internal experiment reproduces any claim.

## Key facts / findings
- Membership inference attacks (MIAs) test whether a target data record belongs to a system's private data, and have become a standard tool to measure privacy leakage in machine learning systems. Prior work has primarily focused on training corpora or retrieval databases. However, MIAs against agent memory have received less attention, even though such memory can contain sensitive user-agent interac
- Derived idea: Test MIA resistance by adding random noise to memory embeddings before storage
- Hypothesis: Adding low-magnitude noise to memory embeddings during storage will reduce MIA success rates by 30% compared to unmodified embeddings, as noise obscures statistical patterns without degrading memory utility for the agent.

## How it applies to Rem
- Candidate direction: Adversarial noise injection layer in memory storage pipeline

## Sources
- [S1] MRMMIA: Membership Inference Attacks on Memory in Chat Agents — http://arxiv.org/abs/2605.27825v1 (retrieved 2026-07-07)

## Status notes
Auto-harvested; numeric claims are quotes, not facts, until measured internally.

## Related
[[auto-1e897a3d7c]] [[auto-d3d43164ed]] [[auto-5fa9163fe2]] [[auto-7f3c6f260d]] [[auto-897b4557b2]] [[auto-780ce6bfba]] [[auto-db9a061130]] [[rem/proactivity_knowledge_db/sources/07-memory-driven-proactivity]]
