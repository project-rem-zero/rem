---
title: LiveKit and LiveKit Agents for an AI video call
project: rem
kb: facetime_companion
tags:
- avatar
- realtime
- voice-agents
- webrtc
---

# LiveKit and LiveKit Agents for an AI video call

- **Category/Tags:** realtime | webrtc, voice-agents, avatar
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
LiveKit is an open-source WebRTC SFU plus the LiveKit Agents framework (Python/TypeScript) for building realtime, server-side voice/video AI participants that "see, hear, and understand." An agent joins a LiveKit room, subscribes to a user's audio/video tracks, runs an STT-LLM-TTS (or speech-to-speech) loop, and publishes its own audio — and optionally a synced video avatar — back into the room over WebRTC. It targets the same "natural call" feel Rem wants on a phone.

## Key facts / findings
- An agent connects via an entrypoint handler, subscribes to participant audio tracks, and processes media in realtime; you mix-and-match STT/LLM/TTS providers or use a realtime S2S model [S2].
- Built-in conversational plumbing: a transformer-based semantic end-of-turn detector, noise cancellation, and interruption handling reduce false interruptions [S2].
- Native telephony stack lets the same agent place/receive PSTN phone calls; also ships MCP support, job dispatch, RPC/Data APIs, and an LLM-judge test harness [S2].
- Virtual avatars use an "avatar worker" — a second participant of kind agent with lk.publish_on_behalf set to the agent identity. The agent streams its audio to the worker via ByteStream; the worker synthesizes and publishes synchronized audio+video directly into the room, avoiding re-encode/relay delay [S1][S3].
- 14 avatar providers are supported (Tavus, Anam, Beyond Presence, Simli, D-ID, bitHuman, Runway, etc.); attaching one is a few lines (tavus.AvatarSession(...) then avatar.start(session, room)) [S1][S3].
- Interruptions are signaled to the avatar worker over LiveKit RPC so it discards pre-synthesized frames [S3]. Docs track join latency and playback latency but publish no specific millisecond figures [S1][S3].

## How it applies to Rem
- Verdict: do NOT replace OLV's orchestration with LiveKit Agents, but LiveKit is the strongest candidate to become Rem's mobile *transport* if OLV's WebRTC proves shaky on cellular. LiveKit's SFU gives production-grade mobile WebRTC (adaptive bitrate, packet-loss resilience) that a raw OLV websocket won't match for a FaceTime-like call over Tailscale Funnel.
- Big caveat on the avatar: LiveKit's avatar model is server-rendered video published as a track. Rem's avatar is a browser-rendered three-vrm 3D VRM. Adopting LiveKit avatars would mean discarding the local VRM (or building a custom avatar worker that ships VRM bone data over a data track) — significant rebuild cost. Keep VRM client-side; use LiveKit only for media+turn transport if needed.

## Sources
- [S1] Virtual avatar models overview — https://docs.livekit.io/agents/models/avatar/
- [S2] livekit/agents (GitHub) — https://github.com/livekit/agents
- [S3] Bringing AI avatars to voice agents — https://livekit.com/blog/bringing-ai-avatars-to-voice-agents/

## Status notes
Confidence high on architecture; LiveKit publishes no concrete agent-loop latency numbers, so mobile-call latency must be measured against OLV before any switch. Open question: feasibility of a custom VRM-over-datachannel avatar worker.

## Related
[[rem/facetime_companion_knowledge_db/sources/03-livekit-agents-ai-video-call]] [[rem/facetime_companion_knowledge_db/entries/04-pipecat-realtime-agent-pipeline]] [[auto-85565b1472]] [[rem/facetime_companion_knowledge_db/entries/02-webrtc-fundamentals-ai-call]] [[rem/conversation_knowledge_db/sources/05-full-duplex-stacks-pipecat-livekit]] [[rem/facetime_companion_knowledge_db/entries/01-ai-video-call-ux-pattern]] [[auto-c066253c1f]] [[12-pipecat-livekit-turn-barge-in-impl]]
