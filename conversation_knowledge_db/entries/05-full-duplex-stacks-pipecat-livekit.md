---
title: Full-Duplex / Real-Time Conversation Stacks
project: rem
kb: conversation
tags:
- full-duplex
- livekit
- openai-realtime
- orchestration
- pipecat
- ten-framework
---

# Full-Duplex / Real-Time Conversation Stacks

- **Category/Tags:** full-duplex | pipecat, livekit, openai-realtime, ten-framework, orchestration
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
"Full-duplex" spans two different things: (1) orchestration FRAMEWORKS that wire a cascaded STT→LLM→TTS
pipeline with VAD, interruption, and streaming built in (Pipecat, LiveKit Agents, TEN Framework), and
(2) end-to-end speech-to-speech MODELS that listen and speak simultaneously (OpenAI Realtime, Moshi —
covered in entry 06). The frameworks are the relevant reference for Rem because Rem IS a cascaded
pipeline (OLV); they show the "correct" way to assemble the conversation plumbing she already has.

## Key facts / findings
- **Pipecat (Daily.co, open-source).** A pipeline orchestrator built on "Frames" — audio/text/control
  data flows through swappable processors (STT → LLM → TTS), each component replaceable in one line
  [S1]. It is transport-agnostic (sits on top of Daily/WebRTC/etc.), owns VAD + interruption + streaming
  in-framework, and can wrap OpenAI Realtime over a persistent WebSocket to cut LLM+TTS latency [S1].
  Pick it when you want to own every layer in Python and manage your own infra [S1]. This is the closest
  architectural mirror to what OLV does for Rem.
- **LiveKit Agents.** Splits responsibility differently: LiveKit owns the real-time TRANSPORT (WebRTC
  rooms, audio/video/screen-share, scaling), and you run an agent worker for the VAD/STT/LLM/TTS logic
  [S1][S2]. Strong when you need robust multi-client transport, telephony, or web scaling; heavier than
  needed for a single local companion. Ships its own Silero VAD + turn-detector plugins [S2].
- **TEN Framework.** A third real-time agent framework (from the same group as TEN VAD); positions on
  low-latency local conversational agents with its own VAD/turn pipeline [S3].
- **OpenAI Realtime API (S2S model + protocol).** Single persistent WebSocket streams audio in and audio
  out from one model — no separate STT/LLM/TTS hops, so it removes inter-stage latency, with native VAD
  + interruption server-side [S1]. Cloud-only, closed — disqualifying for Rem's local-only constraint,
  but the design (one stream, server-side turn detection, instant interruption) is the bar.
- **What each gives Rem-relevant:** all three frameworks bundle the exact features Rem hand-wired into
  OLV — VAD, barge-in, streaming TTS, pipelining — plus pluggable swap-in of STT/LLM/TTS. None is local-
  LLM-hostile (all support local ollama/whisper/local TTS endpoints).

## How it applies to Rem
- **Do NOT rip-and-replace OLV.** Rem already has the cascaded pipeline these frameworks provide, plus
  Live2D/VRM avatar, mem0, emotion wiring, and persona — none of which Pipecat/LiveKit give for free.
  Migrating would discard the avatar+memory+emotion integration that is Rem's actual value.
- **Mine them for patterns, selectively.** (a) Pipecat's clause-level streaming-TTS and interruption
  handling are a reference for tightening OLV's pipeline (entries 04, 07). (b) Pipecat's smart-turn
  integration (entry 03) is the cleanest example of post-VAD semantic endpointing — port the IDEA, not
  the framework. (c) LiveKit Agents is worth EVALUATE only if Rem ever needs robust remote/phone access
  (the user's "from anywhere" goal) — its WebRTC transport solves NAT/mobile that OLV's local web UI does
  not.
- Verdict: keep OLV as the spine; treat Pipecat as the architectural reference implementation for the
  conversation plumbing.

## Sources
- [S1] Ry Walker — "Agentic Voice APIs Compared" (Pipecat Frames/pipeline, LiveKit transport split, OpenAI Realtime single-WebSocket S2S, full-duplex research-grade) — https://rywalker.com/research/agentic-voice-apis
- [S2] LiveKit Docs — Agents / Silero VAD plugin (transport + agent worker split, VAD/turn plugins) — https://docs.livekit.io/agents/logic/turns/vad/
- [S3] Gustavo Garcia — "RealTime AI Agents frameworks comparison: LiveKit, Pipecat and TEN" — https://medium.com/@ggarciabernardo/realtime-ai-agents-frameworks-bb466ccb2a09

## Status notes
evaluate = reference architectures to learn from; LiveKit specifically is a real candidate IF remote/
phone access becomes a requirement. No migration recommended.

## Related
[[rem/conversation_knowledge_db/sources/05-full-duplex-stacks-pipecat-livekit]] [[auto-4536b432be]] [[rem/facetime_companion_knowledge_db/entries/04-pipecat-realtime-agent-pipeline]] [[auto-045f77f861]] [[auto-fcefe0647a]] [[auto-0dd06cb7fe]] [[auto-e27c1fe5ef]] [[rem/conversation_knowledge_db/entries/10-rem-live-conversation-stack]]
