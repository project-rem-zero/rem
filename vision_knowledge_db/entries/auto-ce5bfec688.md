---
title: Self-Promoted Supervision for Few-Shot Transformer
project: rem
kb: vision
tags:
- arxiv
- auto-harvest
- research-harvest
- vision
---

# Self-Promoted Supervision for Few-Shot Transformer

- **Category/Tags:** research-harvest | vision, auto-harvest, arxiv
- **Status:** evaluate
- **Date:** 2026-07-12

## Summary
Auto-harvested candidate lever for the vision module (night-loop research branching). Source flagged `evaluate` until an internal experiment reproduces any claim.

## Key facts / findings
- The few-shot learning ability of vision transformers (ViTs) is rarely investigated though heavily desired. In this work, we empirically find that with the same few-shot learning frameworks, \eg~Meta-Baseline, replacing the widely used CNN feature extractor with a ViT model often severely impairs few-shot classification performance. Moreover, our empirical study shows that in the absence of inducti
- Derived idea: Evaluate ViT with self-promoted supervision on few-shot classification
- Hypothesis: Introducing self-promoted supervision during training will improve the few-shot learning performance of ViTs by encouraging better token dependency learning in low-data regimes, thereby compensating for the lack of inductive bias compared to CNNs.

## How it applies to Rem
- Candidate direction: Self-promoted supervision mechanism that dynamically adjusts attention patterns based on token importance during training

## Sources
- [S1] Self-Promoted Supervision for Few-Shot Transformer — http://arxiv.org/abs/2203.07057v2 (retrieved 2026-07-12)

## Status notes
Auto-harvested; numeric claims are quotes, not facts, until measured internally.

## Related
[[rem/voice_training_db/entries/auto-ce5bfec688]] [[auto-2bccd32531]] [[auto-b9550b4b85]] [[auto-b29937d999]] [[rem/vision_knowledge_db/entries/auto-a3b81da6a6]] [[rem/latency_knowledge_db/entries/auto-a3b81da6a6]] [[rem/memory_architecture_knowledge_db/entries/auto-a3b81da6a6]] [[auto-6c1ac465d6]]
