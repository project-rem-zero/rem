---
title: Latency — Semantic Turn Detection (end-of-utterance) for REM
project: rem
kb: latency
---

# Latency — Semantic Turn Detection (end-of-utterance) for REM

**Date:** 2026-07-01  **Pillar:** latency  **Status:** researched + design + CPU-benchmark (staged, not wired into live REM)

## Problem
REM's live loop (faster-whisper STT → qwen3:14b → GPT-SoVITS) currently endpoints with **silero_vad** only (OLV `vad_config: silero_vad`, `interrupt_method: user`). Pure VAD = silence-timeout endpointing, which forces a bad tradeoff:
- **Short silence timeout** → REM cuts the user off mid-thought (natural pauses "um…", "so I was thinking…" trigger a premature response).
- **Long silence timeout** → every turn adds that fixed dead-air delay before REM responds = the dominant *perceived* latency, even though model TTFT is already tuned (reasoning_effort:none, streaming TTS ~256ms).

VAD answers "is there sound?"; it cannot answer "is the user *done*?". That semantic question is the remaining latency lever (brain TTFT + TTS TTFB are already near-optimal per prior latency research).

## Options compared (2025-2026, local)
| Option | What | Size / latency | VRAM | Accuracy | Fit for REM |
|---|---|---|---|---|---|
| **smart-turn-v3 (pipecat)** | Whisper-tiny encoder + linear head, audio-based semantic VAD | 8M params, 8MB int8 ONNX, ~12ms CPU | ~0 (CPU/ONNX) | good, improving (v3.2 handles noise/short replies) | **#1 — tiny, CPU, zero GPU contention, drop-in** |
| LiveKit TurnDetector (audio) | open-weights audio EOT model, SOTA acc, semantic+acoustic | larger; ships in livekit-agents | small GPU/CPU | SOTA | good model but tied to LiveKit framework (we run OLV) — extraction friction |
| TEN turn detection | 7B LLM + ASR | 7B | heavy (GBs) | best | ✗ VRAM — competes with the 14B brain on the 4090 |
| turnsense | SmolLM2-135M EOU, text-based | 135M | small | ok | text-based (needs transcript first) = adds STT dependency in the loop |
| Easy Turn / academic | acoustic+linguistic research models | varies | varies | strong | not packaged for drop-in local use |

## Recommendation: **smart-turn-v3 as an endpointer gate alongside silero VAD**
Keep silero VAD as the cheap first stage; when it detects end-of-speech (silence onset), instead of committing to a fixed timeout, run smart-turn-v3 on the last ~4-8s of the user's audio buffer:
- prob ≥ 0.5 → user is **done** → end the turn IMMEDIATELY (no extra dead-air) → faster response.
- prob < 0.5 → user just **paused mid-thought** → extend the listen window (e.g. +600-800ms) and re-check → no cut-off.

Net effect: **removes the fixed silence-timeout penalty on true end-of-turn (latency win) AND stops mid-thought cut-offs (naturalness win)** — the two things pure VAD can't do together. Audio-based (no transcript needed), so it runs in parallel with STT, adding only ~12-30ms — negligible vs the dead-air it removes (typically 500-1000ms).

## Integration plan (OLV) — STAGED, test when REM resumes
1. Add smart-turn-v3 ONNX (8MB) + onnxruntime (CPU) to the OLV backend env. No GPU needed.
2. Wrap it as an endpointer: on silero VAD end-of-speech event, feed the buffered user PCM (16kHz mono) → whisper-tiny logmel → ONNX → prob.
3. Gate the turn-commit on the prob (thresholds above), with a hard max-wait ceiling (e.g. 2.5s) so it can never hang.
4. Config knobs: `st_threshold` (0.5), `st_pause_extend_ms` (700), `st_max_wait_ms` (2500).
5. OLV hook: OLV's turn logic lives around its ASR/VAD agent; add the gate where it currently fires the "user finished" event. (If OLV lacks a clean hook, patch the conversation agent's endpoint callback.)
6. Measure before/after on a test session: dead-air-to-response time + cut-off rate on natural-pause utterances.

## Empirical (our hardware)
CPU inference latency of smart-turn-v3 on rick measured via `/home/redzeplin/bench_smartturn.sh` → see `smartturn_bench.log` (`SMARTTURN_CPU_LATENCY_MS=…`). Target/claim: ~12ms (int8, CPU). **MEASURED: 24.6ms/inference on rick CPU** (50 runs, nproc-capped at 80% + eval running concurrently, so uncontended is lower/~claim). ONNX input=input_features [batch,80,800] log-mel (Whisper-tiny, ~8s window). Confirms ~0 VRAM + negligible latency vs 500-1000ms dead-air removed. env: /home/redzeplin/stenv (onnxruntime CPU); model cached via hf_hub.

## Sources
- pipecat-ai/smart-turn-v3 (HF): https://huggingface.co/pipecat-ai/smart-turn-v3
- Smart Turn v2 announcement (Daily): https://www.daily.co/blog/smart-turn-v2-faster-inference-and-13-new-languages-for-voice-ai/
- Smart Turn v3.2 (Daily): https://www.daily.co/blog/smart-turn-v3-2-handling-noisy-environments-and-short-responses/
- LiveKit turn detection overview: https://livekit.com/blog/turn-detection-voice-agents-vad-endpointing-model-based-detection
- turnsense (SmolLM2 EOU): https://github.com/latishab/turnsense

## Related
[[auto-20a26cc933]] [[rem/latency_knowledge_db/INDEX]] [[rem/conversation_knowledge_db/entries/10-rem-live-conversation-stack]] [[rem/conversation_knowledge_db/entries/02-vad-models-silero-ten-webrtc]] [[rem/conversation_knowledge_db/entries/03-turn-taking-endpointing-smart-turn]] [[auto-e27c1fe5ef]] [[rem/conversation_knowledge_db/entries/13-audio-video-call-modality]] [[auto-180430aa6b]]
