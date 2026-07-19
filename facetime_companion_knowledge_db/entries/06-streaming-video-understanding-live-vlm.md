---
title: Streaming video understanding for a live VLM during a call
project: rem
kb: facetime_companion
tags:
- frame-sampling
- latency
- qwen25-vl
- tokens
- vlm-stream
---

# Streaming video understanding for a live VLM during a call

- **Category/Tags:** vlm-stream | frame-sampling, qwen2.5-vl, tokens, latency
- **Status:** verified
- **Date:** 2026-06-27

## Summary
In a live call you do not feed a VLM raw video — you sample still frames on a cadence and pay per-image token cost. The whole game is choosing a frame rate (and resolution) low enough to stay cheap and fast, but high enough to catch the events you care about. ~1 frame/sec is the industry default and is the right starting point for a talking-head companion call.

## Key facts / findings
- **1 fps is the default** sampling rate across most video-VLM systems; consecutive frames are ~identical ("temporal redundancy"), so 23-59 of every 24-60 frames are discarded with little loss [S1]. 1 fps catches multi-second events (entering a room, holding up an object) but misses sub-second motion (fast gestures) [S1].
- **Per-image token cost is the cost driver.** Gemini bills ~258 tokens/frame at default resolution, ~66 tokens/frame at low resolution — switching to low res cuts visual cost ~4x [S1]. A 10-min clip at 1 fps ~= 174k input tokens [S1].
- **Qwen2.5-VL token math:** visual tokens ~= H*W / (14*14*4) after 2x2 patch merging — an 896x896 image ~= 1024 tokens [S2]. Token count per image is configurable via min_pixels/max_pixels (e.g. 256*28*28 -> 1280*28*28), with an overall range of 4-16384 tokens/image [S3]. So **downscaling resolution is the cheapest latency lever** — fewer pixels = fewer tokens linearly.
- Qwen2.5-VL natively supports **dynamic-FPS video sampling** [S3], but on edge/single-GPU hardware real-time embedding is only feasible at ~0.3-1.8 fps [S1].
- **Keyframe / motion-triggered sampling and query-aware frame selection** beat uniform 1 fps by ~8-10 accuracy points on long-video benchmarks [S1].
- **Two-stage (image->text->LLM) vs native multimodal:** a separate VLM that captions a frame into text the main LLM consumes is simpler to host and decouples the vision GPU from the chat GPU, at the cost of an extra hop; native multimodal is lower-latency but couples everything into one model [S1].

## How it applies to Rem
- Rem uses the **two-stage path**: qwen2.5vl:7b on l3e7's 3090 turns a frame into a short text description that the qwen3:14b "brain" on rick's 4090 consumes — this is exactly the decoupling that keeps thermal-sensitive vision work off the 4090.
- Sample at **~1 fps**, downscale to a modest max_pixels (e.g. ~512-768 px long edge) to keep each frame near ~256-500 tokens, and **motion-trigger** extra frames only when the camera scene changes — most of a video call is a near-static face. This reuses Rem's existing pHash/Jaccard scene-change pre-gate from the glance loop.

## Sources
- [S1] Video VLMs 2026 — Frame Sampling vs Token Streaming — https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/video-vlms-frame-sampling-token-streaming-2026
- [S2] Qwen2-VL: Perception at Any Resolution (token formula) — https://huggingface.co/Qwen/Qwen2-VL-7B-Instruct/discussions/47
- [S3] Qwen2.5-VL-7B-Instruct model card — https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct

## Status notes
Token-per-image numbers verified against the Qwen model card and the forasoft engineering write-up; Gemini per-frame figures are vendor-documented and cited via S1.

## Related
[[rem/facetime_companion_knowledge_db/sources/06-streaming-video-understanding-live-vlm]] [[rem/vision_knowledge_db/entries/12-live-call-frame-cadence-vlm]] [[rem/vision_knowledge_db/sources/12-live-call-frame-cadence-vlm]] [[auto-0740c94e86]] [[rem/facetime_companion_knowledge_db/entries/07-realtime-stt-llm-tts-pipeline]] [[auto-2b91f47616]] [[auto-ae246bbf78]] [[auto-b25b3fc477]]
