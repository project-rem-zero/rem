---
title: Sources — VAD Models (Silero / WebRTC / TEN)
project: rem
kb: conversation
---

# Sources — VAD Models (Silero / WebRTC / TEN)

- [S1] snakers4/silero-vad — GitHub — https://github.com/snakers4/silero-vad
  - Single CPU core, ~30 ms chunks @16 kHz, per-chunk speech probability, ~0.5 threshold.
- [S2] TEN-framework/ten-vad — GitHub + Hugging Face README — https://github.com/TEN-framework/ten-vad
  - 10/16 ms hops (160/256 samples @16 kHz), RTF 0.015 on Ryzen, 306 KB; faster speech→non-speech transition than Silero; Silero's several-hundred-ms lag + missed short silences.
- [S3] LiveKit Docs — Silero VAD plugin — https://docs.livekit.io/agents/logic/turns/vad/
  - VAD role in turn detection.
- [internal] live conf.yaml `vad_config` — silero_vad, prob_threshold 0.4, db_threshold 60, required_hits 3, required_misses 24, smoothing_window 5 (read-only 2026-06-27).
- [internal] MEMORY/companion-arch-research.md — fixed 800 ms silence timeout adds ~1 s latency; VAD-only can't tell "umm" from end-of-turn.

## Related
[[rem/conversation_knowledge_db/entries/02-vad-models-silero-ten-webrtc]] [[rem/conversation_knowledge_db/sources/03-turn-taking-endpointing-smart-turn]] [[rem/conversation_knowledge_db/sources/01-barge-in-interruption-aec]] [[01-semantic-turn-detection]] [[rem/conversation_knowledge_db/sources/10-rem-live-conversation-stack]] [[rem/facetime_companion_knowledge_db/sources/04-pipecat-realtime-agent-pipeline]] [[rem/conversation_knowledge_db/sources/05-full-duplex-stacks-pipecat-livekit]] [[rem/facetime_companion_knowledge_db/sources/01-ai-video-call-ux-pattern]]
