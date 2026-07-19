---
title: Low-latency Cloud-based Volumetric Video Streaming Using Head Motion Prediction
project: rem
kb: vision
tags:
- arxiv
- auto-harvest
- research-harvest
- vision
---

# Low-latency Cloud-based Volumetric Video Streaming Using Head Motion Prediction

- **Category/Tags:** research-harvest | vision, auto-harvest, arxiv
- **Status:** evaluate
- **Date:** 2026-07-13

## Summary
Auto-harvested candidate lever for the vision module (night-loop research branching). Source flagged `evaluate` until an internal experiment reproduces any claim.

## Key facts / findings
- Volumetric video is an emerging key technology for immersive representation of 3D spaces and objects. Rendering volumetric video requires lots of computational power which is challenging especially for mobile devices. To mitigate this, we developed a streaming system that renders a 2D view from the volumetric video at a cloud server and streams a 2D video stream to the client. However, such networ
- Derived idea: Head motion prediction to reduce M2P latency in volumetric video streaming
- Hypothesis: By predicting user head motion at the client side, we can pre-render future views at the cloud server, thereby reducing motion-to-photon latency compared to reactive rendering based on real-time input.

## How it applies to Rem
- Candidate direction: Client-side head motion prediction using a neural network model trained on real user head movement data

## Sources
- [S1] Low-latency Cloud-based Volumetric Video Streaming Using Head Motion Prediction — http://arxiv.org/abs/2001.06466v2 (retrieved 2026-07-13)

## Status notes
Auto-harvested; numeric claims are quotes, not facts, until measured internally.

## Related
[[auto-0ae4094304]] [[auto-2b91f47616]] [[auto-b25b3fc477]] [[auto-0740c94e86]] [[auto-49351e4976]] [[auto-ccbca92136]] [[rem/facetime_companion_knowledge_db/entries/06-streaming-video-understanding-live-vlm]] [[rem/latency_knowledge_db/entries/auto-8d5f65e197]]
