---
title: Voice-to-Voice Latency Budget (Sub-800 ms Goal)
project: rem
kb: conversation
tags:
- budget
- latency
- pipelining
- streaming
- time-to-first-audio
- ttft
---

# Voice-to-Voice Latency Budget (Sub-800 ms Goal)

- **Category/Tags:** latency | budget, ttft, time-to-first-audio, streaming, pipelining
- **Status:** verified
- **Date:** 2026-06-27

## Summary
The headline metric for a voice companion is voice-to-voice latency: from the moment the user stops
talking to the first audio byte of the reply. The widely-cited target is < 800 ms total; the trick to
hitting it is not a faster anything-in-isolation but STREAMING and PIPELINING — start STT before the
user finishes, start the LLM on the partial transcript, and start TTS on the first sentence before the
LLM finishes. Rem already has the components; the wins are keeping models warm and chunking the
pipeline.

## Key facts / findings
- **The canonical 800 ms allocation [S1]:** VAD + audio capture ~50 ms, STT transcription ~150 ms, LLM
  time-to-first-token (TTFT) ~400 ms, TTS first chunk ~150 ms, network ~50 ms. The LLM TTFT is the
  largest single slice; TTS first-chunk and STT are the next levers.
- **Streaming saves 300-600 ms total [S1]:** streaming STT starts processing before the user finishes
  (-100-200 ms); streaming TTS plays audio before full synthesis (-200-400 ms); streaming LLM tokens
  lets TTS start on the first sentence while generation continues. These compound.
- **Component targets seen in 2025-2026 production [S1][S2]:** STT < 300 ms ideal, < 150 ms achievable
  (ElevenLabs Scribe v2 Realtime ~150 ms first-partial; Deepgram Nova-3 < 300 ms). LLM TTFT 400-800 ms
  for frontier models, 100-200 ms for small/fast models. TTS first-byte: Cartesia Turbo ~40 ms,
  ElevenLabs Flash ~75 ms, Deepgram Aura-2 ~200 ms. "Voice agents need predictable sub-500 ms response
  or the conversation feels broken" [S3].
- **Whisper is not natively streaming.** faster-whisper (CTranslate2) is fast but batch-oriented;
  community wrappers (whisper_streaming/ufal, WhisperLive) feed ~1 s chunks with a self-adaptive latency
  policy to fake streaming, reporting ~3.3 s latency on unsegmented long-form but near-real-time on
  short chunks on a CUDA GPU [S2]. Shorter chunk = lower latency, lower accuracy.
- **Rem's MEASURED budget [internal: MEMORY/mekahime-tech-stack, "latency FULLY MEASURED"]:** STT
  faster-whisper-turbo ~150-300 ms; LLM warm ~580 ms full / ~300 ms to first sentence; TTS (old GPT-
  SoVITS, streaming OFF at the time) 1108 ms full for a 66-char line (RTF 0.23) — so she waited the
  whole ~1.1 s before any audio, giving ~1.9-2 s end-to-end, worse on cold model load. The two killers
  identified were (1) cold model swapping (~2.75 s, since 10 models share 24 GB GPUs) and (2) no
  streaming. Both have since been addressed (warm keep_alive + streaming flipped on — see entry 10).

## How it applies to Rem
- **Rem is now architecturally inside the 800 ms regime for warm first-audio**, given the fixes already
  shipped: brain kept warm (`keep_alive: -1`), TTS `streaming_mode: 'true'` live in conf.yaml, and
  Chatterbox streaming first chunk ~472 ms on the 4090 (entry 07). The remaining budget shape is roughly
  STT ~150-300 ms + LLM-to-first-sentence ~300 ms + TTS-first-chunk ~350-470 ms, PIPELINED (overlapped),
  not summed.
- **The dominant residual risk is cold-load, not compute** — never let the brain/TTS/vision models get
  evicted from VRAM (the 2.75 s killer). Coordinate GPU placement (brain on 4090, TTS+vision on 3090)
  so nothing cold-swaps mid-conversation.
- **Next lever = true LLM-token→TTS-clause streaming** (fire TTS on the first clause boundary, not the
  first full sentence) to shave the LLM-to-first-audio gap further. Verify how aggressively OLV already
  sentence-splits before adding clause-level chunking.
- Components: faster-whisper (`asr_config`, large-v3-turbo), qwen3:14b (ollama, warm), Chatterbox
  streaming (`rem-chatterbox.service` :9890, conf `streaming_mode: 'true'`).

## Sources
- [S1] Sayna.ai — "Sub-Second Voice Agent Latency: A Practical Architecture Guide" (800 ms allocation; streaming saves 300-600 ms) — https://sayna.ai/blog/sub-second-voice-agent-latency-practical-architecture-guide
- [S2] ufal/whisper_streaming — GitHub (faster-whisper backend, self-adaptive latency, ~3.3 s long-form / near-RT short chunks) — https://github.com/ufal/whisper_streaming
- [S3] Channel.tel — "Voice AI pipeline: STT, LLM, TTS and the 300 ms budget" — https://www.channel.tel/blog/voice-ai-pipeline-stt-tts-latency-budget

## Status notes
verified = Rem's component latencies are internally measured; the external budget figures are industry
guidance (cloud providers), useful as targets but Rem's local numbers govern.

## Related
[[rem/conversation_knowledge_db/sources/04-latency-budget-voice-to-voice]] [[rem/facetime_companion_knowledge_db/entries/07-realtime-stt-llm-tts-pipeline]] [[rem/conversation_knowledge_db/entries/07-streaming-tts-first-chunk-chatterbox]] [[rem/conversation_knowledge_db/sources/07-streaming-tts-first-chunk-chatterbox]] [[auto-024c904fa9]] [[rem/facetime_companion_knowledge_db/sources/07-realtime-stt-llm-tts-pipeline]] [[auto-105a4e3437]] [[auto-20a26cc933]]
