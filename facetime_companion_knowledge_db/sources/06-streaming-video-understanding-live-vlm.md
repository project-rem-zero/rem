---
title: Sources — Streaming video understanding for a live VLM
project: rem
kb: facetime_companion
---

# Sources — Streaming video understanding for a live VLM
- [S1] Video VLMs 2026 — Frame Sampling vs Token Streaming — https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/video-vlms-frame-sampling-token-streaming-2026 — 1fps default, Gemini 258/66 tokens/frame, temporal redundancy, query-aware sampling +8-10pp, edge 0.3-1.8fps.
- [S2] Qwen2-VL HF discussion #47 — https://huggingface.co/Qwen/Qwen2-VL-7B-Instruct/discussions/47 — token formula H*W/(14*14*4); 896x896 ~= 1024 tokens.
- [S3] Qwen2.5-VL-7B-Instruct model card — https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct — min/max_pixels config, 4-16384 token range, dynamic-FPS video sampling.

## Related
[[rem/vision_knowledge_db/sources/12-live-call-frame-cadence-vlm]] [[rem/facetime_companion_knowledge_db/entries/06-streaming-video-understanding-live-vlm]] [[rem/vision_knowledge_db/entries/12-live-call-frame-cadence-vlm]] [[auto-0740c94e86]] [[auto-2b91f47616]] [[rem/facetime_companion_knowledge_db/sources/01-ai-video-call-ux-pattern]] [[rem/conversation_knowledge_db/sources/07-streaming-tts-first-chunk-chatterbox]] [[rem/conversation_knowledge_db/sources/04-latency-budget-voice-to-voice]]
