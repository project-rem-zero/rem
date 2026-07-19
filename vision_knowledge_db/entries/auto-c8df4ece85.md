---
title: Do VLMs Need Vision Transformers? Evaluating State Space Models as Vision Encoders
project: rem
kb: vision
tags:
- arxiv
- auto-harvest
- research-harvest
- vision
---

# Do VLMs Need Vision Transformers? Evaluating State Space Models as Vision Encoders

- **Category/Tags:** research-harvest | vision, auto-harvest, arxiv
- **Status:** evaluate
- **Date:** 2026-07-07

## Summary
Auto-harvested candidate lever for the vision module (night-loop research branching). Source flagged `evaluate` until an internal experiment reproduces any claim.

## Key facts / findings
- Large vision--language models (VLMs) often use a frozen vision backbone, whose image features are mapped into a large language model through a lightweight connector. While transformer-based encoders are the standard visual backbone, we ask whether state space model (SSM) vision backbones can be a strong alternative. We systematically evaluate SSM vision backbones for VLMs in a controlled setting. 
- Derived idea: Replace ViT backbone with SSM in VLM vision encoder
- Hypothesis: SSM backbone will outperform ViT in VQA and grounding tasks with matched ImageNet-1K initialization, confirming SSM's potential as a lightweight, efficient alternative

## How it applies to Rem
- Candidate direction: State space model (SSM) vision encoder replacing transformer-based ViT

## Sources
- [S1] Do VLMs Need Vision Transformers? Evaluating State Space Models as Vision Encoders — http://arxiv.org/abs/2603.19209v1 (retrieved 2026-07-07)

## Status notes
Auto-harvested; numeric claims are quotes, not facts, until measured internally.

## Related
[[auto-3ef446215a]] [[auto-f331574096]] [[auto-c2bd983f37]] [[rem/persona_knowledge_db/entries/auto-a2596f6953]] [[rem/vision_knowledge_db/entries/auto-a2596f6953]] [[auto-81273dceb3]] [[01-local-vlms-qwen25vl-family]] [[auto-581878544f]]
