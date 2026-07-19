---
title: Sources — Rem's Live Conversation Stack (ground truth)
project: rem
kb: conversation
---

# Sources — Rem's Live Conversation Stack (ground truth)

- [S1] internal: live `~/ai-character/avatar/Open-LLM-VTuber/conf.yaml` on rick — read-only via `ssh ricksanchez 'bash -ls' <<'EOF' ... EOF`, 2026-06-27.
  - asr_config: faster_whisper, large-v3-turbo, language en, device cpu, compute_type int8.
  - vad_config: silero_vad; prob_threshold 0.4, db_threshold 60, required_hits 3, required_misses 24, smoothing_window 5.
  - interrupt_method: user. gpt_sovits_tts streaming_mode: 'true'.
- [S2] internal: MEMORY/companion-arch-research.md — capstone (Chatterbox :9890, mem0 wiring, fallback :9880, fragility/VRAM).
- [S3] internal: MEMORY/mekahime-tech-stack.md — measured latencies + warm/streaming fixes.
- [S4] internal: MEMORY/tools-radar.md — barge-in LIVE, Silero enablement.

## Related
[[rem/conversation_knowledge_db/entries/10-rem-live-conversation-stack]] [[rem/conversation_knowledge_db/INDEX]] [[rem/persona_knowledge_db/sources/07-identity-grounding-lore-bible]] [[10-internal-rem-stack]] [[10-rem-live-memory-architecture]] [[rem/conversation_knowledge_db/sources/05-full-duplex-stacks-pipecat-livekit]] [[rem/conversation_knowledge_db/sources/06-end-to-end-s2s-models-rejected]] [[rem/persona_knowledge_db/sources/09-rem-persona-lora-result]]
