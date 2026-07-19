---
title: 'Live-Call Video Understanding: Frame-Cadence Sampling for a Two-Way VLM'
project: rem
kb: vision
tags:
- facetime
- frame-sampling
- latency
- live-video
- qwen25-vl
- tokens
- vision
---

# Live-Call Video Understanding: Frame-Cadence Sampling for a Two-Way VLM

- **Category/Tags:** vision | live-video, frame-sampling, qwen2.5-vl, tokens, latency, facetime
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Rem's existing vision is screen/periodic-glance oriented. A phone "FaceTime" call adds a different modality: a continuous front-camera video of z's face that Rem should understand *while* talking. You never feed raw video to a VLM — you sample still frames on a cadence and pay per-image token cost — so the design question is the frame rate and resolution that catch what matters without flooding the 3090 or blowing latency. This is the vision side of the facetime_companion DB.

## Key facts / findings
- **1 fps is the industry-default sampling rate** for video-VLMs; consecutive frames are near-identical ("temporal redundancy"), so most frames are discarded with little loss. 1 fps catches multi-second events (z holds up an object, leaves the room) but misses sub-second gestures [S1].
- **Per-image tokens are the cost/latency driver.** Qwen2.5-VL visual tokens ~= H*W / (14*14*4) after 2x2 patch merge — an 896x896 frame ~= 1024 tokens; configurable via min_pixels/max_pixels over a 4-16384 token range [S2][S3]. **Downscaling is the cheapest latency lever** — tokens fall roughly linearly with pixels.
- On edge/single-GPU hardware, real-time VLM embedding is only feasible at ~0.3-1.8 fps [S1]; keyframe/motion-triggered and query-aware frame selection beat uniform 1 fps by ~8-10 accuracy points on long-video benchmarks [S1].
- A live talking-head call is mostly a near-static face, so uniform high-fps sampling is wasted GPU — motion gating captures ~all the information for a fraction of the calls.

## How it applies to Rem
- Rem already runs the **two-stage path** (qwen2.5vl:7b on l3e7's 3090 -> short text -> qwen3:14b brain on rick) — exactly the decoupling needed so live-call vision never lands on the thermally-fragile 4090.
- For the phone call: sample the front camera at **~1 fps**, set max_pixels to a modest long edge (~512-768 px) so each frame is ~256-500 tokens, and **reuse the existing pHash/Jaccard scene-change pre-gate (entries 04/10)** to skip the VLM describe on unchanged frames — the camera is static most of the call.
- This makes Rem "see z" on the call cheaply; the description feeds her turn the same way active screen-share vision does today. Companion module: facetime_companion_kb entry 06.

## Sources
- [S1] Video VLMs 2026 — Frame Sampling vs Token Streaming — https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/video-vlms-frame-sampling-token-streaming-2026
- [S2] Qwen2-VL token formula (HF discussion) — https://huggingface.co/Qwen/Qwen2-VL-7B-Instruct/discussions/47
- [S3] Qwen2.5-VL-7B-Instruct model card — https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct

## Status notes
Evaluate: the cadence + scene-gate reuse is a clean fit, but real concurrent load (VLM + STT + TTS on the 3090 during a live call) should be measured before enabling.

## Related
[[rem/facetime_companion_knowledge_db/entries/06-streaming-video-understanding-live-vlm]] [[rem/vision_knowledge_db/sources/12-live-call-frame-cadence-vlm]] [[rem/conversation_knowledge_db/entries/13-audio-video-call-modality]] [[rem/facetime_companion_knowledge_db/sources/06-streaming-video-understanding-live-vlm]] [[auto-0740c94e86]] [[rem/facetime_companion_knowledge_db/sources/01-ai-video-call-ux-pattern]] [[01-local-vlms-qwen25vl-family]] [[01-semantic-turn-detection]]
