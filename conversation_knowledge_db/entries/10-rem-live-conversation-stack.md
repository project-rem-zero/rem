---
title: Rem's Live Conversation Stack (Current State)
project: rem
kb: conversation
tags:
- barge-in
- conf-yaml
- ground-truth
- internal
- live-state
- streaming
- vad
---

# Rem's Live Conversation Stack (Current State)

- **Category/Tags:** internal | live-state, conf-yaml, vad, barge-in, streaming, ground-truth
- **Status:** adopted (live)
- **Date:** 2026-06-27

## Summary
Ground-truth of Rem's real-time spoken-dialogue mechanics as actually configured, verified read-only
from the live OLV `conf.yaml` on rick (`~/ai-character/avatar/Open-LLM-VTuber/conf.yaml`) plus internal
memory. This is the baseline every other entry in this DB extends — so future turn-taking/latency work
starts from what is set, not from stale assumptions.

## Key facts / findings
- **STT (asr_config) — LIVE [internal: live conf.yaml]:** `asr_model: faster_whisper`,
  `model_path: large-v3-turbo`, `language: en`, `device: cpu`, `compute_type: int8`. NOTE: STT is on CPU
  int8, not GPU — fine for turbo but a latency lever if it is ever a bottleneck (measured ~150-300 ms,
  entry 04).
- **VAD (vad_config) — LIVE [internal: live conf.yaml]:** `vad_model: silero_vad`; tuning
  `prob_threshold: 0.4`, `db_threshold: 60`, `required_hits: 3`, `required_misses: 24`,
  `smoothing_window: 5`, 16 kHz. `required_misses: 24` is Rem's de-facto end-of-turn silence window
  (entry 02). Browser side uses `vad-web` (Silero ONNX). This was switched on from `null` (entry 01).
- **Barge-in — LIVE:** agent `interrupt_method: user` set; OLV halts token generation + TTS on interrupt
  (entries 01). User can talk over Rem and she stops [internal: MEMORY/tools-radar].
- **TTS — LIVE:** Chatterbox via `rem-chatterbox.service` :9890 (warm on 4090), OLV `tts_model:
  chatterbox_tts`; the `gpt_sovits_tts` block has `streaming_mode: 'true'` and GPT-SoVITS :9880 is the
  flat fallback [internal: live conf.yaml + MEMORY/companion-arch-research]. First-chunk ~472 ms
  (entry 07).
- **Brain — LIVE:** ollama qwen3:14b, persona `rem-persona-v2-live.txt`, `/no_think` guard, kept warm
  (`keep_alive: -1`), streaming on. Agent = `basic_memory_agent.py::chat_with_memory` with mem0 recall
  folded into the system prompt + fire-and-forget remember at end of each branch [internal: MEMORY/
  companion-arch-research]. (conf.yaml also contains stale `qwen2.5:latest` provider blocks that are NOT
  the active path — do not be misled.)
- **Measured end-to-end:** warm pipeline now architecturally sub-800 ms first-audio (was ~1.9-2 s before
  streaming + warm-model fixes); dominant residual risk = cold model eviction from VRAM, not compute
  (entry 04) [internal: MEMORY/mekahime-tech-stack].

## How it applies to Rem
- **This is the integration map for this DB's proposals:**
  - Entry 02 (VAD tuning / TEN VAD) → `vad_config` block; tune `required_misses` or swap `vad_model`.
  - Entry 03 (smart-turn endpointing) → no hook today; add a post-VAD classifier stage in the audio path.
  - Entry 07 (streaming-TTS tuning) → Chatterbox `chunk_size` + clause-level firing in OLV.
  - Entry 08 (fillers) → persona prompt + `basic_memory_agent.py` reply assembly.
  - Entry 01 (AEC) → verify browser `echoCancellation`; add ducking only if self-barge-in appears.
- **Fragility carried from capstone:** the avatar emotion→gesture firing depends on the BUILT
  `main-remfix1.js` frontend patch (lost on frontend rebuild); VRAM is tight (~3.7 GB free) so guard
  resident Chatterbox/brain against eviction (an orphan Chatterbox once OOM'd) [internal: MEMORY/
  companion-arch-research].
- Read-only inspection command pattern: `ssh ricksanchez 'bash -ls' <<'EOF' ... EOF` (quoted heredoc).

## Sources
- [S1] internal: live `~/ai-character/avatar/Open-LLM-VTuber/conf.yaml` (asr/vad/tts/interrupt blocks, read-only 2026-06-27)
- [S2] internal: MEMORY/companion-arch-research (capstone live state, mem0 wiring, Chatterbox service)
- [S3] internal: MEMORY/mekahime-tech-stack (measured latency, warm-model + streaming fixes)
- [S4] internal: MEMORY/tools-radar (barge-in LIVE entry, Silero enablement gotcha)

## Status notes
adopted (live) = this is verified current configuration, not a proposal. Re-verify conf.yaml before any
live change — line numbers drift (vad block ~321, tts ~240, asr ~131 as of this read).

## Related
[[rem/conversation_knowledge_db/sources/10-rem-live-conversation-stack]] [[01-semantic-turn-detection]] [[rem/conversation_knowledge_db/INDEX]] [[09-rem-live-emotion-stack]] [[10-rem-live-memory-architecture]] [[rem/conversation_knowledge_db/entries/02-vad-models-silero-ten-webrtc]] [[rem/conversation_knowledge_db/entries/05-full-duplex-stacks-pipecat-livekit]] [[rem/conversation_knowledge_db/entries/01-barge-in-interruption-aec]]
