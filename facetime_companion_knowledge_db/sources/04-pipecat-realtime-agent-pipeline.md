---
title: Sources — Pipecat
project: rem
kb: facetime_companion
---

# Sources — Pipecat
- [S4] pipecat-ai/pipecat GitHub — https://github.com/pipecat-ai/pipecat — frame-pipeline STT->LLM->TTS; transports Daily/LiveKit/WebSocket; multimodal vision; Smart Turn.
- [S5] STT Latency Tuning | Pipecat docs — https://docs.pipecat.ai/pipecat/fundamentals/stt-latency-tuning — P99 per-service latencies; TTFS via STTMetadataFrame auto-tunes turn-stop.
- [S6] One-second voice-to-voice latency, Modal + Pipecat — https://modal.com/blog/low-latency-voice-bot — ~1s median V2V with open models when co-located; proximity dominates.
- [S7] Smart Turn v3.1 | Daily — https://www.daily.co/blog/improved-accuracy-in-smart-turn-v3-1/ — 8MB int8, ~12ms CPU / ~70ms cloud, 23 languages.
- [S8] pipecat-ai/smart-turn-v2 | HF — https://huggingface.co/pipecat-ai/smart-turn-v2 — open semantic VAD detecting end-of-turn from raw waveform.

## Related
[[rem/conversation_knowledge_db/sources/03-turn-taking-endpointing-smart-turn]] [[rem/facetime_companion_knowledge_db/entries/04-pipecat-realtime-agent-pipeline]] [[12-pipecat-livekit-turn-barge-in-impl]] [[rem/conversation_knowledge_db/sources/05-full-duplex-stacks-pipecat-livekit]] [[rem/facetime_companion_knowledge_db/sources/07-realtime-stt-llm-tts-pipeline]] [[rem/conversation_knowledge_db/sources/02-vad-models-silero-ten-webrtc]] [[rem/conversation_knowledge_db/sources/13-audio-video-call-modality]] [[rem/conversation_knowledge_db/sources/04-latency-budget-voice-to-voice]]
