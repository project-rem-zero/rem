---
title: Sources — Barge-in / Interruption Handling (and Echo Cancellation)
project: rem
kb: conversation
---

# Sources — Barge-in / Interruption Handling (and Echo Cancellation)

- [S1] Open-LLM-VTuber — GitHub README + release notes — https://github.com/Open-LLM-VTuber/Open-LLM-VTuber
  - "voice interruption" in tagline; "No more tokens will be generated after interruption"; client `vad-web` + server `SileroVAD`.
- [S2] VOCAL Technologies — Acoustic Echo Cancellation (AEC) Barge-In — https://vocal.com/echo-cancellation/aec-barge-in/
  - On speaker devices NER often < -10 dB; AEC required to barge-in over a loudspeaker.
- [S3] Coval — Voice AI Echo Cancellation: Causes, Fixes, Best Practices — https://www.coval.ai/blog/voice-ai-echo-cancellation
  - WebRTC AEC needs mic + playback-reference streams; ducking alternative = mute STT during TTS + 200-500 ms re-arm.
- [internal] MEMORY/companion-arch-research.md — 200-300 ms min-duration gate before cancelling TTS; VAD-only endpointing "fast but naive".
- [internal] MEMORY/tools-radar.md — "Barge-in / interruption LIVE 2026-06-26"; Silero enabled in OLV; torchaudio 2.10.0 pin gotcha; revert `vad_model: null`.
- [internal] live conf.yaml — `vad_model: silero_vad`, `interrupt_method: user` (read-only 2026-06-27).

## Related
[[rem/conversation_knowledge_db/entries/01-barge-in-interruption-aec]] [[rem/facetime_companion_knowledge_db/entries/08-barge-in-interruption-ai-call]] [[rem/facetime_companion_knowledge_db/sources/08-barge-in-interruption-ai-call]] [[11-aec-barge-in-without-headphones]] [[rem/conversation_knowledge_db/sources/02-vad-models-silero-ten-webrtc]] [[rem/conversation_knowledge_db/sources/13-audio-video-call-modality]] [[rem/conversation_knowledge_db/entries/02-vad-models-silero-ten-webrtc]] [[rem/facetime_companion_knowledge_db/sources/01-ai-video-call-ux-pattern]]
