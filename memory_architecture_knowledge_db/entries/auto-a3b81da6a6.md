---
title: 'OPSD-V: On-Policy Self-Distillation for Post-Training Few-Step Autoregressive
  Video Generators'
project: rem
kb: memory_architecture
tags:
- arxiv
- auto-harvest
- memory
- research-harvest
---

# OPSD-V: On-Policy Self-Distillation for Post-Training Few-Step Autoregressive Video Generators

- **Category/Tags:** research-harvest | memory, auto-harvest, arxiv
- **Status:** evaluate
- **Date:** 2026-07-11

## Summary
Auto-harvested candidate lever for the memory module (night-loop research branching). Source flagged `evaluate` until an internal experiment reproduces any claim.

## Key facts / findings
- We propose OPSD-V, an on-policy self-distillation paradigm for post-training few-step autoregressive (AR) video diffusion models. Existing few-step AR video generators can produce long videos with low latency, but still suffer from error accumulation and weakened motion dynamics during long autoregressive rollout. OPSD-V reduces long-horizon degradation while preserving the original few-step infer
- Derived idea: Integrate OPSD-V's on-policy self-distillation into memory module's video processing
- Hypothesis: Using real long-video data for dense trajectory supervision will reduce error accumulation in memory's long autoregressive video generation, preserving motion dynamics without altering inference path

## How it applies to Rem
- Candidate direction: On-policy self-distillation paradigm with temporal context from real long videos

## Sources
- [S1] OPSD-V: On-Policy Self-Distillation for Post-Training Few-Step Autoregressive Video Generators — http://arxiv.org/abs/2607.08766v1 (retrieved 2026-07-11)

## Status notes
Auto-harvested; numeric claims are quotes, not facts, until measured internally.

## Related
[[rem/vision_knowledge_db/entries/auto-a3b81da6a6]] [[rem/latency_knowledge_db/entries/auto-a3b81da6a6]] [[rem/vision_knowledge_db/entries/auto-8d5f65e197]] [[rem/persona_knowledge_db/entries/auto-8d5f65e197]] [[rem/latency_knowledge_db/entries/auto-8d5f65e197]] [[auto-fa4500c55d]] [[rem/voice_training_db/entries/auto-8d5f65e197]] [[rem/memory_architecture_knowledge_db/entries/auto-8d5f65e197]]
