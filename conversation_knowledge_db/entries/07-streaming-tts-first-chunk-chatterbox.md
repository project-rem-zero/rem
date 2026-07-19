---
title: Streaming TTS for Low First-Chunk Latency
project: rem
kb: conversation
tags:
- chatterbox
- chunking
- latency
- streaming-tts
- time-to-first-audio
---

# Streaming TTS for Low First-Chunk Latency

- **Category/Tags:** latency | streaming-tts, chatterbox, time-to-first-audio, chunking
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
In a conversation, what matters is time-to-first-AUDIO, not total synthesis time. Streaming TTS emits
the first audio chunk while still generating the rest, and a sentence/clause chunker fires synthesis on
the first boundary instead of waiting for the whole LLM reply. Together these turn a ~1 s "wait then
speak" into a ~300-470 ms "start speaking almost immediately." Rem already runs Chatterbox in streaming
mode — this is adopted/live.

## Key facts / findings
- **Chunk the LLM output, don't wait for it.** Stream LLM tokens; on the first sentence/clause boundary,
  start TTS synthesis on that fragment so audio begins before the full reply exists [internal: MEMORY/
  mekahime-tech-stack]. Each subsequent clause is synthesized as it arrives. This is the single biggest
  perceived-latency win in a cascade.
- **Chatterbox (Resemble AI, MIT, self-hostable) streaming numbers [S1]:** first-chunk latency ~0.472 s
  on a 4090; real-time factor ~0.499 (generates ~2× faster than playback) on a 4090; exposes a
  `latency_to_first_chunk` metric and a `chunk_size` parameter (smaller chunks → lower first-audio
  latency, more overhead). The streaming fork (davidbrowne17/chatterbox-streaming) is the implementation
  that adds these [S1].
- **GPT-SoVITS comparison (Rem's old/ fallback TTS) [internal: MEMORY/mekahime-tech-stack]:** full
  synth 1108 ms for a 66-char line (RTF 0.23) with `streaming_mode` OFF → Rem waited the whole ~1.1 s
  before any audio. Flipping `streaming_mode: 'true'` was projected to cut first-audio to ~350 ms (the
  biggest single win identified). Rem's live conf.yaml now has `streaming_mode: 'true'` [internal: live
  conf.yaml].
- **General principle:** first-audio latency ≈ time-to-first-clause-from-LLM + TTS-first-chunk. Both
  halves must stream; a streaming TTS fed by a non-streaming LLM still waits for the whole reply. The
  lowest-latency production TTS engines report 40-200 ms first-byte (Cartesia/ElevenLabs/Deepgram,
  cloud) — Chatterbox's ~472 ms local is the realistic self-hosted floor for a cloned voice on a 4090
  [S2].

## How it applies to Rem
- **LIVE / adopted.** Rem's capstone replaced GPT-SoVITS with Chatterbox served warm via
  `rem-chatterbox.service` :9890 (model resident on 4090), registered as OLV's `tts_model: chatterbox_tts`
  [internal: MEMORY/companion-arch-research, capstone]. conf.yaml `streaming_mode: 'true'`. GPT-SoVITS
  remains as a flat fallback (`rem-gptsovits` :9880; revert = `tts_model: gpt_sovits_tts`).
- **Tuning lever still open:** Chatterbox's `chunk_size` — confirm OLV invokes the streaming endpoint
  with a small chunk_size so first-audio is ~472 ms not the full-synthesis time, and verify OLV fires
  TTS on the first CLAUSE (comma/boundary), not only on full sentences. Clause-level chunking is the next
  marginal latency win (entry 04).
- **VRAM watch-item (from capstone):** Chatterbox warm on the 4090 leaves ~3.7 GB free; an orphan manual
  Chatterbox process once caused OOM — only one resident instance, watch for evictions that would force a
  cold reload (and reintroduce latency).
- Components: `rem-chatterbox.service` :9890, OLV `tts/chatterbox_tts.py`, `conf.yaml` `gpt_sovits_tts`/
  `chatterbox` blocks (`streaming_mode: 'true'`), `conversations/tts_manager.py` (emotion→exaggeration).

## Sources
- [S1] davidbrowne17/chatterbox-streaming — GitHub + Chatterbox docs (first-chunk ~0.472 s @4090, RTF ~0.499, latency_to_first_chunk + chunk_size) — https://github.com/davidbrowne17/chatterbox-streaming
- [S2] Softcery — "14 STT/TTS Providers Compared for Voice Agents" (TTS first-byte ranges, streaming first-audio) — https://softcery.com/lab/how-to-choose-stt-tts-for-ai-voice-agents-in-2025-a-comprehensive-guide

## Status notes
adopted = Chatterbox streaming is live in Rem's stack. Remaining work is tuning (chunk_size, clause-
level firing) and protecting the resident model from VRAM eviction — not a new adoption.

## Related
[[rem/conversation_knowledge_db/sources/07-streaming-tts-first-chunk-chatterbox]] [[rem/facetime_companion_knowledge_db/entries/07-realtime-stt-llm-tts-pipeline]] [[rem/conversation_knowledge_db/entries/04-latency-budget-voice-to-voice]] [[auto-0a6483b46b]] [[rem/latency_knowledge_db/entries/auto-827ae39d2d]] [[rem/conversation_knowledge_db/sources/04-latency-budget-voice-to-voice]] [[rem/facetime_companion_knowledge_db/sources/07-realtime-stt-llm-tts-pipeline]] [[rem/voice_training_db/entries/auto-827ae39d2d]]
