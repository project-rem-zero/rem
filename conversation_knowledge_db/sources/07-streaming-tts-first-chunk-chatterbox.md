---
title: Sources — Streaming TTS for Low First-Chunk Latency
project: rem
kb: conversation
---

# Sources — Streaming TTS for Low First-Chunk Latency

- [S1] davidbrowne17/chatterbox-streaming — GitHub (+ Chatterbox docs / resemble.ai) — https://github.com/davidbrowne17/chatterbox-streaming
  - First-chunk ~0.472 s @4090; RTF ~0.499; `latency_to_first_chunk` metric + `chunk_size` param; MIT.
- [S2] Softcery — 14 STT/TTS Providers Compared for Voice Agents — https://softcery.com/lab/how-to-choose-stt-tts-for-ai-voice-agents-in-2025-a-comprehensive-guide
  - TTS first-byte ranges (Cartesia ~40 ms, ElevenLabs Flash ~75 ms, Deepgram Aura-2 ~200 ms).
- [internal] MEMORY/mekahime-tech-stack.md — GPT-SoVITS 1108 ms full (streaming off) → projected ~350 ms first chunk on flip; stream LLM→TTS on first sentence.
- [internal] MEMORY/companion-arch-research.md — capstone: Chatterbox via rem-chatterbox.service :9890, tts_model chatterbox_tts, GPT-SoVITS fallback :9880, VRAM/OOM watch-item.
- [internal] live conf.yaml — `streaming_mode: 'true'` (read-only 2026-06-27).

## Related
[[rem/conversation_knowledge_db/entries/07-streaming-tts-first-chunk-chatterbox]] [[rem/conversation_knowledge_db/sources/04-latency-budget-voice-to-voice]] [[rem/facetime_companion_knowledge_db/sources/07-realtime-stt-llm-tts-pipeline]] [[rem/facetime_companion_knowledge_db/entries/07-realtime-stt-llm-tts-pipeline]] [[rem/conversation_knowledge_db/entries/04-latency-budget-voice-to-voice]] [[auto-4b11d44066]] [[rem/facetime_companion_knowledge_db/sources/06-streaming-video-understanding-live-vlm]] [[auto-8ac2ba25a7]]
