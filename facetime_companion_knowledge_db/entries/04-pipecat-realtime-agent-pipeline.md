---
title: Pipecat (pipecat-ai) real-time voice/multimodal agent pipeline
project: rem
kb: facetime_companion
tags:
- python
- realtime
- turn-detection
- voice-pipeline
---

# Pipecat (pipecat-ai) real-time voice/multimodal agent pipeline

- **Category/Tags:** realtime | python, voice-pipeline, turn-detection
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Pipecat is an open-source Python framework for realtime voice and multimodal agents, built as a composable pipeline of frame processors that stream audio/text through STT -> LLM -> TTS. Transports are pluggable (Daily WebRTC, LiveKit WebRTC, FastAPI WebSocket), and it bundles VAD, interruption handling, multimodal vision/video input, and the open-source Smart Turn end-of-turn model. It is the orchestration layer (not an SFU), comparable in role to OLV's conversation loop.

## Key facts / findings
- Frame-based pipeline: each processor has one job (capture audio, STT, LLM, TTS, playback) and frames stream between them; supports interruptions and multi-agent fan-out over a shared bus [S4].
- Pluggable transports include Daily (WebRTC), LiveKit (WebRTC), and FastAPI WebSocket — so Pipecat can ride on LiveKit's SFU [S4].
- Broad integrations: 25+ STT (Deepgram, Whisper, AssemblyAI), 20+ LLM (Claude, OpenAI, Mistral), many TTS, plus video-gen — and native multimodal vision/video input [S4].
- Turn-taking: Silero VAD + Smart Turn, a semantic VAD that decides end-of-turn from the raw waveform (not the transcript) [S8]. Smart Turn v3.1 is an 8MB int8 model: ~12ms CPU inference (~70ms on Pipecat Cloud), 23 languages [S7].
- Latency calibration is first-class: Pipecat ships measured P99 STT latencies per service and broadcasts Time-To-Final-Segment via an STTMetadataFrame so turn-stop timing auto-adjusts [S5].
- Demonstrated end-to-end: a Pipecat + Modal stack hit ~1s median voice-to-voice latency with open models (Parakeet STT, Qwen3-4B/vLLM, Kokoro TTS) when client and servers were co-located; geography dominated latency [S6].

## How it applies to Rem
- Verdict: keep OLV as Rem's runtime; do NOT rip-and-replace with Pipecat now. OLV already gives barge-in, streaming TTS, mem0 wiring, and the browser-rendered VRM avatar — Pipecat offers no avatar and would force re-plumbing qwen3:14b, vision two-stage, and TTS into Python processors.
- However, Pipecat is the better-architected pipeline and its Smart Turn (12ms CPU) and per-service latency calibration are concrete upgrades over OLV's turn logic. Reasonable middle path: borrow Smart Turn v2/v3.1 as a drop-in end-of-turn model and use Pipecat's LiveKit transport only if Rem moves to a LiveKit-based mobile call. Avatar stays client-side either way.
- Hardware fit is clean: Smart Turn runs cheaply on l3e7's CPU/3090 alongside STT/TTS without touching the 4090 LLM brain.

## Sources
- [S4] pipecat-ai/pipecat (GitHub) — https://github.com/pipecat-ai/pipecat
- [S5] STT Latency Tuning — https://docs.pipecat.ai/pipecat/fundamentals/stt-latency-tuning
- [S6] One-second voice-to-voice latency with Modal + Pipecat — https://modal.com/blog/low-latency-voice-bot
- [S7] Improved accuracy in Smart Turn v3.1 — https://www.daily.co/blog/improved-accuracy-in-smart-turn-v3-1/
- [S8] pipecat-ai/smart-turn-v2 — https://huggingface.co/pipecat-ai/smart-turn-v2

## Status notes
Confidence high on architecture/turn-detection numbers. The 1s figure [S6] is co-located best-case; real mobile/Tailscale latency for Rem must be measured. Open question: whether OLV can host Smart Turn without forking its turn loop.

## Related
[[12-pipecat-livekit-turn-barge-in-impl]] [[rem/facetime_companion_knowledge_db/sources/04-pipecat-realtime-agent-pipeline]] [[rem/conversation_knowledge_db/entries/05-full-duplex-stacks-pipecat-livekit]] [[rem/facetime_companion_knowledge_db/entries/03-livekit-agents-ai-video-call]] [[rem/conversation_knowledge_db/sources/05-full-duplex-stacks-pipecat-livekit]] [[auto-85565b1472]] [[rem/conversation_knowledge_db/sources/03-turn-taking-endpointing-smart-turn]] [[rem/conversation_knowledge_db/entries/13-audio-video-call-modality]]
