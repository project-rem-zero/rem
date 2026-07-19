---
title: Latency budget + feasibility on a single RTX 3090 (24GB)
project: rem
kb: facetime_companion
tags:
- budget
- feasibility
- latency
- rtx3090
- vram
---

# Latency budget + feasibility on a single RTX 3090 (24GB)

- **Category/Tags:** latency | rtx3090, vram, budget, feasibility
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Can one RTX 3090 (24GB) host STT + an LLM + TTS + a VLM for a single live call? On VRAM, yes — with a 7B-class quantized LLM there's comfortable headroom; with a 14B LLM it's tight but fits. The real ceiling isn't memory, it's compute contention: four models taking turns on one GPU's SMs serializes inference and inflates first-audio latency under load.

## Key facts / findings
VRAM budget (quantized, single-call) on a 24GB 3090:
- **STT — Whisper large-v3:** ~2.5GB int8, ~3GB FP16 [S1].
- **TTS — Kokoro-82M:** sub-1GB (82M params); first audio chunk ~45ms [S2].
- **VLM — qwen2.5vl:7b:** ~6-8GB quantized; FP16 fits a 24GB card alone but is heavy — needs flash-attention-2 and min/max_pixels tuning to stay efficient [S3].
- **LLM — qwen 7B Q4_K_M:** ~5.5GB (4.7GB weights) [S4]; **qwen 14B Q4_K_M:** ~8.3GB (~9GB weights) [S5].
- **KV cache + framework overhead:** ~2-4GB depending on context length.

**Rough totals:** Whisper 2.5 + Kokoro 1 + VL 7 + 7B-LLM 5.5 ~= **16GB -> fits with ~8GB headroom**. Swap in a 14B LLM (8.3GB) ~= **18.8GB + KV -> ~21-23GB, feasible but no slack** for long context or a second concurrent request. **Bottleneck = compute scheduling, not VRAM** — concurrent STT+VLM+LLM+TTS contend for the same SMs, so streaming-first design (start TTS on first token) matters more than raw fit.

## How it applies to Rem
- **Rem does NOT run on one GPU — she splits across two**, and deliberately so: rick's 4090 overheated twice, so it runs **only qwen3:14b** (the brain), while l3e7's 3090 carries **all concurrent live-call work** — streaming STT, streaming TTS, and the two-stage qwen2.5vl:7b vision. That offloads the thermally-fragile card and keeps the 3090's job to STT+TTS+VL (~10-12GB), leaving plenty of room.
- **Single-3090 verdict (the asked question):** a 7B-class chat LLM + qwen2.5vl:7b + Whisper + Kokoro **all fit comfortably in 24GB** for one user; a 14B chat LLM also fits but is the tight case — drop to a 7B LLM, or do exactly what Rem does and push the 14B onto a second GPU.
- **No server-side video encode:** the 3D VRM avatar renders **client-side in the phone browser via three-vrm**, so the 3090 never spends VRAM/latency on rendering or H.264 encode — only inbound frames for the VLM. That alone frees the budget that a server-rendered avatar would have consumed.

## Sources
- [S1] faster-whisper / Whisper large-v3 GPU guide (Spheron) — https://www.spheron.network/blog/whisper-v4-asr-gpu-cloud-production-guide/
- [S2] Kokoro vs XTTS-v2 low-latency TTS (GigaGPU) — https://gigagpu.com/kokoro-vs-xtts-v2-low-latency-tts/
- [S3] Qwen2.5-VL-7B VRAM discussion — https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct/discussions/18
- [S4] Qwen2.5 7B size/VRAM/Ollama — https://localaimaster.com/models/qwen-2-5-7b
- [S5] Ollama VRAM table 2026 (Qwen3 14B) — https://localaimaster.com/blog/ollama-model-ram-vram-table

## Status notes
Status = evaluate: VRAM fit is verified from model cards/community reports, but concurrent four-model latency on one 3090 should be load-tested before relying on single-GPU operation. Rem's two-GPU split sidesteps both the thermal risk and the contention ceiling.

## Related
[[rem/facetime_companion_knowledge_db/sources/10-latency-budget-single-rtx-3090]] [[rem/conversation_knowledge_db/entries/04-latency-budget-voice-to-voice]] [[rem/facetime_companion_knowledge_db/entries/07-realtime-stt-llm-tts-pipeline]] [[01-semantic-turn-detection]] [[rem/conversation_knowledge_db/sources/04-latency-budget-voice-to-voice]] [[rem/facetime_companion_knowledge_db/entries/06-streaming-video-understanding-live-vlm]] [[rem/conversation_knowledge_db/entries/02-vad-models-silero-ten-webrtc]] [[experiment_matrix]]
