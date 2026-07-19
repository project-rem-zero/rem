---
title: Sources — Latency budget + feasibility on a single RTX 3090
project: rem
kb: facetime_companion
---

# Sources — Latency budget + feasibility on a single RTX 3090
- [S1] Spheron Whisper ASR GPU guide — https://www.spheron.network/blog/whisper-v4-asr-gpu-cloud-production-guide/ — Whisper large-v3 ~2.5GB int8 / ~3GB FP16.
- [S2] GigaGPU Kokoro vs XTTS — https://gigagpu.com/kokoro-vs-xtts-v2-low-latency-tts/ — Kokoro 82M, sub-1GB, 45ms first chunk.
- [S3] Qwen2.5-VL-7B HF discussion #18 — https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct/discussions/18 — runs on 24GB with flash-attn-2; ~6-8GB quantized.
- [S4] Local AI Master Qwen2.5 7B — https://localaimaster.com/models/qwen-2-5-7b — qwen2.5:7b Q4_K_M ~5.5GB VRAM.
- [S5] Local AI Master Ollama VRAM table — https://localaimaster.com/blog/ollama-model-ram-vram-table — qwen3:14b Q4 ~8.3GB VRAM.

## Related
[[rem/facetime_companion_knowledge_db/entries/10-latency-budget-single-rtx-3090]] [[rem/conversation_knowledge_db/sources/04-latency-budget-voice-to-voice]] [[rem/facetime_companion_knowledge_db/sources/07-realtime-stt-llm-tts-pipeline]] [[rem/conversation_knowledge_db/entries/04-latency-budget-voice-to-voice]] [[rem/facetime_companion_knowledge_db/sources/06-streaming-video-understanding-live-vlm]] [[rem/conversation_knowledge_db/sources/07-streaming-tts-first-chunk-chatterbox]] [[rem/vision_knowledge_db/sources/12-live-call-frame-cadence-vlm]] [[rem/conversation_knowledge_db/sources/10-rem-live-conversation-stack]]
