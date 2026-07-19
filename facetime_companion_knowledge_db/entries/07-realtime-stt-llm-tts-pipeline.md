---
title: Real-time STT->LLM->TTS pipeline over a call
project: rem
kb: facetime_companion
tags:
- latency
- streaming
- stt
- ttft
- tts
---

# Real-time STT->LLM->TTS pipeline over a call

- **Category/Tags:** latency | stt, tts, streaming, ttft
- **Status:** verified
- **Date:** 2026-06-27

## Summary
For a voice call to "feel live", first audio should come back fast — sub-800ms is the accepted ceiling, and ~250ms is perceived as instantaneous. A cascaded STT->LLM->TTS pipeline has a higher latency floor than a native speech-to-speech model, but you close most of the gap by streaming every stage: interim transcripts, first-token-out, and first-audio-byte all happen before the previous stage finishes.

## Key facts / findings
- **Perceptual targets:** humans perceive <250ms as instantaneous; up to ~800ms stays friction-free for conversation [S1]. "800ms voice-to-voice is a good target" [S2].
- **Native speech-to-speech baselines (the bar to beat):** OpenAI Realtime API ~**320ms average, ~232ms minimum** voice-to-voice [S1]; Kyutai Moshi ~**200ms** [S1]; Gemini Live ~**400ms** [S1]. These are native multimodal, not cascaded [S2].
- **Cascaded pipelines (STT->LLM->TTS) run ~500-800ms** end-to-end depending on the LLM [S1] — the three-stage chain stacks each stage's latency.
- **STT:** local faster-whisper cuts STT latency to ~50-300ms vs ~300-800ms cloud [S3]; large-v3 runs ~12x real-time on an RTX 4070 [S3]. Whisper isn't natively streaming, so streaming wrappers (whisper_streaming / WhisperLive) land ~500-800ms with interim/partial transcripts [S3]. Whisper large-v3-turbo (4 decoder layers) is ~48% faster for latency-sensitive use [S3].
- **TTS (time-to-first-audio dominates here):** Kokoro-82M emits its first audio chunk in **~45ms** (RTX 5090) vs XTTS-v2 **~320ms** [S4]. In a full LLM->TTS assistant pipeline, query-to-first-spoken-word was **680ms with Kokoro vs 1100ms with XTTS-v2** [S4]. Inworld reports **P90 TTFA <200ms** at the TTS stage alone [S1].
- **TTFT vs TTFB:** the LLM's time-to-first-token gates when TTS can start; stream the LLM token-by-token into a streaming TTS so audio synthesis begins on the first sentence, not the last. Native systems hit ~500ms to first audio byte for US clients [S2].

## How it applies to Rem
- Rem runs a **cascaded pipeline** (streaming STT + qwen3:14b + streaming TTS), so the realistic floor is the ~500-800ms band, not the ~232ms of a native model — and that's fine for a companion.
- Bias every stage toward **first-byte, not throughput**: VAD-segmented streaming STT for interim transcripts, stream qwen3:14b tokens into a low-TTFA streaming TTS (Kokoro-class first chunk is ~45ms — the cheapest win in the chain), and start speaking on the first clause. Rem's existing Chatterbox streaming TTS already measures ~472ms first chunk.
- Keep STT+TTS on l3e7's 3090 so network hops to rick's 4090 only carry text, minimizing round-trip overhead.

## Sources
- [S1] Best Speech-to-Speech Model 2026 (Inworld) — https://inworld.ai/resources/best-speech-to-speech-model
- [S2] OpenAI Realtime API: The Missing Manual (Latent Space) — https://www.latent.space/p/realtime-api
- [S3] Best open-source STT 2026 benchmarks (Northflank) — https://northflank.com/blog/best-open-source-speech-to-text-stt-model-in-2026-benchmarks
- [S4] Kokoro vs XTTS-v2 low-latency TTS (GigaGPU) — https://gigagpu.com/kokoro-vs-xtts-v2-low-latency-tts/

## Status notes
S1/S2 give independent voice-to-voice and first-audio-byte numbers that agree on the ~250ms-instantaneous / ~800ms-acceptable framing. GigaGPU TTS figures (S4) were captured from search verification (page blocks direct fetch) but quote the source verbatim.

## Related
[[rem/facetime_companion_knowledge_db/sources/07-realtime-stt-llm-tts-pipeline]] [[rem/conversation_knowledge_db/entries/04-latency-budget-voice-to-voice]] [[rem/conversation_knowledge_db/entries/07-streaming-tts-first-chunk-chatterbox]] [[rem/conversation_knowledge_db/sources/07-streaming-tts-first-chunk-chatterbox]] [[rem/conversation_knowledge_db/sources/04-latency-budget-voice-to-voice]] [[auto-8ac2ba25a7]] [[auto-024c904fa9]] [[rem/conversation_knowledge_db/entries/05-full-duplex-stacks-pipecat-livekit]]
