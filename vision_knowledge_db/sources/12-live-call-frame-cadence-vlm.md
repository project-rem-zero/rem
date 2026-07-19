---
title: Sources — Live-Call Frame-Cadence VLM
project: rem
kb: vision
---

# Sources — Live-Call Frame-Cadence VLM
- [S1] Video VLMs 2026 — Frame Sampling vs Token Streaming — https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/video-vlms-frame-sampling-token-streaming-2026 — 1fps default, temporal redundancy, edge 0.3-1.8fps, query-aware/motion sampling +8-10pp.
- [S2] Qwen2-VL HF discussion #47 — https://huggingface.co/Qwen/Qwen2-VL-7B-Instruct/discussions/47 — token formula H*W/(14*14*4); 896x896 ~= 1024 tokens.
- [S3] Qwen2.5-VL-7B-Instruct model card — https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct — min/max_pixels, 4-16384 token range, dynamic-FPS sampling.

## Related
[[rem/facetime_companion_knowledge_db/sources/06-streaming-video-understanding-live-vlm]] [[rem/facetime_companion_knowledge_db/entries/06-streaming-video-understanding-live-vlm]] [[rem/vision_knowledge_db/entries/12-live-call-frame-cadence-vlm]] [[rem/facetime_companion_knowledge_db/sources/01-ai-video-call-ux-pattern]] [[rem/conversation_knowledge_db/sources/13-audio-video-call-modality]] [[rem/facetime_companion_knowledge_db/sources/07-realtime-stt-llm-tts-pipeline]] [[rem/conversation_knowledge_db/sources/10-rem-live-conversation-stack]] [[rem/conversation_knowledge_db/sources/07-streaming-tts-first-chunk-chatterbox]]
