---
title: 'Show HN: Offline AI Photo Search (local VLM and semantic search)'
project: rem
kb: vision
tags:
- auto-harvest
- hn
- research-harvest
- vision
---

# Show HN: Offline AI Photo Search (local VLM and semantic search)

- **Category/Tags:** research-harvest | vision, auto-harvest, hn
- **Status:** evaluate
- **Date:** 2026-07-07

## Summary
Auto-harvested candidate lever for the vision module (night-loop research branching). Source flagged `evaluate` until an internal experiment reproduces any claim.

## Key facts / findings
- I built a small offline photo search tool that uses a local vision-language model (NexaAI Qwen3-VL-4B) to describe images and sentence-transformers to generate embeddings for semantic search.<p>Everything runs 100% on-device (no cloud, no API keys).<p>GitHub repo: <a href="https:&#x2F;&#x2F;github.com&#x2F;pankaj4152&#x2F;smart-photo-finder" rel="nofollow">https:&#x2F;&#x2F;github.com&#x2F;pankaj4
- Derived idea: Test local VLM embeddings vs. cloud API for photo search latency
- Hypothesis: Using NexaAI Qwen3-VL-4B for on-device image description will reduce search latency by 40% compared to cloud-based VLM APIs while maintaining 90%+ accuracy on semantic similarity tasks.

## How it applies to Rem
- Candidate direction: Local VLM (NexaAI Qwen3-VL-4B) instead of cloud API for embedding generation

## Sources
- [S1] Show HN: Offline AI Photo Search (local VLM and semantic search) — https://github.com/Pankaj4152/smart-photo-finder (retrieved 2026-07-07)

## Status notes
Auto-harvested; numeric claims are quotes, not facts, until measured internally.

## Related
[[auto-2903969ce7]] [[rem/vision_knowledge_db/entries/auto-a2596f6953]] [[rem/persona_knowledge_db/entries/auto-a2596f6953]] [[rem/memory_architecture_knowledge_db/entries/auto-f81764d68e]] [[auto-f331574096]] [[rem/persona_knowledge_db/entries/auto-f81764d68e]] [[auto-cf8f9f3de7]] [[auto-4681251b91]]
