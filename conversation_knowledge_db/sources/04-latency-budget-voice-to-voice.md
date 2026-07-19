---
title: Sources — Voice-to-Voice Latency Budget
project: rem
kb: conversation
---

# Sources — Voice-to-Voice Latency Budget

- [S1] Sayna.ai — Sub-Second Voice Agent Latency: A Practical Architecture Guide — https://sayna.ai/blog/sub-second-voice-agent-latency-practical-architecture-guide
  - 800 ms allocation: VAD 50 / STT 150 / LLM TTFT 400 / TTS 150 / net 50; streaming saves 300-600 ms.
- [S2] ufal/whisper_streaming — GitHub — https://github.com/ufal/whisper_streaming
  - faster-whisper backend, self-adaptive latency, ~3.3 s long-form / near-RT on short chunks; Whisper not natively streaming.
- [S3] Channel.tel — Voice AI pipeline: STT, LLM, TTS and the 300 ms budget — https://www.channel.tel/blog/voice-ai-pipeline-stt-tts-latency-budget
- [internal] MEMORY/mekahime-tech-stack.md — Rem measured: STT 150-300 ms, LLM warm ~580 ms full/~300 ms first sentence, GPT-SoVITS 1108 ms (streaming off), cold-load 2.75 s killer.

## Related
[[rem/conversation_knowledge_db/entries/04-latency-budget-voice-to-voice]] [[rem/conversation_knowledge_db/sources/07-streaming-tts-first-chunk-chatterbox]] [[rem/facetime_companion_knowledge_db/sources/07-realtime-stt-llm-tts-pipeline]] [[rem/facetime_companion_knowledge_db/entries/07-realtime-stt-llm-tts-pipeline]] [[auto-024c904fa9]] [[rem/facetime_companion_knowledge_db/sources/10-latency-budget-single-rtx-3090]] [[rem/conversation_knowledge_db/entries/07-streaming-tts-first-chunk-chatterbox]] [[rem/conversation_knowledge_db/sources/13-audio-video-call-modality]]
