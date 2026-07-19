---
title: Sources — Real-time STT->LLM->TTS pipeline
project: rem
kb: facetime_companion
---

# Sources — Real-time STT->LLM->TTS pipeline
- [S1] Best Speech-to-Speech Model 2026, Inworld — https://inworld.ai/resources/best-speech-to-speech-model — OpenAI Realtime ~320/232ms, Moshi ~200ms, Gemini ~400ms, pipelines 500-800ms, 250ms instantaneous/800ms acceptable, TTS P90 TTFA <200ms.
- [S2] Latent Space, OpenAI Realtime "Missing Manual" — https://www.latent.space/p/realtime-api — 800ms V2V target, ~500ms to first audio byte, native vs cascaded.
- [S3] Northflank open-source STT benchmarks 2026 — https://northflank.com/blog/best-open-source-speech-to-text-stt-model-in-2026-benchmarks — faster-whisper 50-300ms local vs 300-800ms cloud, 12x realtime, streaming wrappers 500-800ms, large-v3-turbo 48% faster.
- [S4] GigaGPU Kokoro vs XTTS-v2 — https://gigagpu.com/kokoro-vs-xtts-v2-low-latency-tts/ — Kokoro first chunk 45ms vs XTTS 320ms; full pipeline 680ms vs 1100ms.

## Related
[[rem/facetime_companion_knowledge_db/entries/07-realtime-stt-llm-tts-pipeline]] [[rem/conversation_knowledge_db/sources/07-streaming-tts-first-chunk-chatterbox]] [[rem/conversation_knowledge_db/sources/04-latency-budget-voice-to-voice]] [[rem/conversation_knowledge_db/entries/04-latency-budget-voice-to-voice]] [[rem/facetime_companion_knowledge_db/sources/04-pipecat-realtime-agent-pipeline]] [[rem/conversation_knowledge_db/entries/07-streaming-tts-first-chunk-chatterbox]] [[auto-105a4e3437]] [[auto-55ba819d7a]]
