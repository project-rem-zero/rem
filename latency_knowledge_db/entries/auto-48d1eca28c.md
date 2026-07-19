---
title: Real-time 3D Object Detection using Feature Map Flow
project: rem
kb: latency
tags:
- arxiv
- auto-harvest
- latency
- research-harvest
---

# Real-time 3D Object Detection using Feature Map Flow

- **Category/Tags:** research-harvest | latency, auto-harvest, arxiv
- **Status:** evaluate
- **Date:** 2026-07-12

## Summary
Auto-harvested candidate lever for the latency module (night-loop research branching). Source flagged `evaluate` until an internal experiment reproduces any claim.

## Key facts / findings
- In this paper, we present a real-time 3D detection approach considering time-spatial feature map aggregation from different time steps of deep neural model inference (named feature map flow, FMF). Proposed approach improves the quality of 3D detection center-based baseline and provides real-time performance on the nuScenes and Waymo benchmark. Code is available at https://github.com/YoushaaMurhij/
- Derived idea: Implement FMFNet for real-time 3D object detection in our AI companion system
- Hypothesis: Integrating feature map flow (FMF) from sequential time steps will improve the accuracy and latency of 3D object detection in real-time scenarios compared to non-sequential feature aggregation methods.

## How it applies to Rem
- Candidate direction: Feature Map Flow (FMF) - a time-spatial feature aggregation approach that leverages sequential inference steps to enhance 3D detection performance

## Sources
- [S1] Real-time 3D Object Detection using Feature Map Flow — http://arxiv.org/abs/2106.14101v1 (retrieved 2026-07-12)

## Status notes
Auto-harvested; numeric claims are quotes, not facts, until measured internally.

## Related
[[rem/persona_knowledge_db/entries/auto-8d93e39f96]] [[auto-0ae4094304]] [[auto-966b8cecdc]] [[auto-81273dceb3]] [[rem/vision_knowledge_db/entries/auto-8d93e39f96]] [[rem/latency_knowledge_db/entries/auto-dd967578a2]] [[auto-f331574096]] [[rem/latency_knowledge_db/entries/auto-00ec7c4e1b]]
