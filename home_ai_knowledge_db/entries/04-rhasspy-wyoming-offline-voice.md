---
title: Rhasspy + Wyoming offline voice
project: rem
kb: home_ai
tags:
- offline
- rhasspy
- voice-assistant
- wyoming
---

# Rhasspy + Wyoming offline voice

- **Category/Tags:** voice-assistant | rhasspy, wyoming, offline
- **Status:** verified
- **Date:** 2026-06-27

## Summary
Rhasspy is a fully offline, open-source voice-assistant toolkit for many languages, and Wyoming is the small peer-to-peer protocol it spawned to connect voice services. Rhasspy v3 generalized the design into a swappable pipeline. Both now live under the Home Assistant / Open Home Foundation umbrella, and Wyoming is the wire protocol behind HA Assist satellites. Rhasspy v3 is archived; Wyoming is the actively maintained piece.

## Key facts / findings
- Rhasspy v3 is "an open source toolkit for building voice assistants" with a pipeline of eight domains: mic, wake, asr, vad, intent, handle, tts, snd — supporting base/satellite deployment [S1].
- Backends are open-source and pluggable: Whisper/faster-whisper (ASR), Piper/Mimic3 (TTS), openWakeWord and others (wake), with a home_assistant_conversation handler for HA [S1].
- The rhasspy3 repo was archived (read-only) on Oct 6 2025; development effort consolidated around Wyoming and HA Assist [S1].
- Wyoming is "a peer-to-peer TCP protocol for voice assistants (basically JSONL + PCM audio)" — a JSON header line plus optional binary PCM payload [S2].
- Wyoming services cover wake word, ASR, TTS, intent recognition/handling, voice satellites, audio I/O and VAD; it is governed as an open standard by the Open Home Foundation under the OHF-Voice GitHub org [S2].
- Lineage: Rhasspy creator Mike Hansen (synesthesiam) joined Nabu Casa in 2023 to lead HA voice; Rhasspy's protocol became Wyoming, which now glues HA's Assist pipeline stages [S3][S4].
- Relationship: Rhasspy = the original/standalone offline toolkit; Wyoming = the lightweight protocol extracted from it; HA Assist = the consumer that runs STT/TTS/wake-word add-ons and satellites over Wyoming [S2][S4].

## How it applies to Rem
- Status: **evaluate** — Rem's voice is browser-bound in OLV with no offline satellites. Wyoming is the concrete bridge.
- Rem's l3e7 (RTX 3090) could host Wyoming servers (wyoming-faster-whisper for ASR, wyoming-piper or a Wyoming wrapper for Rem's streaming TTS) reachable over Tailscale; HA or wyoming-satellite devices then route audio to Rem.
- Wyoming also lets Rem act as a custom conversation agent or expose her TTS/ASR/vision as services that HA satellites consume, keeping qwen3:14b as the brain.
- Keep ASR/TTS load on l3e7, not ricksanchez (thermal). Satellite voice events can feed the glance loop / OVERWATCH; prefer maintained Wyoming over archived Rhasspy v3.

## Sources
- [S1] rhasspy3 (GitHub) — https://github.com/rhasspy/rhasspy3/
- [S2] Wyoming protocol README — https://github.com/rhasspy/wyoming/blob/master/README.md
- [S3] 2023: Home Assistant's year of Voice — https://www.home-assistant.io/blog/2022/12/20/year-of-voice/
- [S4] Building the AI-powered local smart home — https://www.home-assistant.io/blog/2025/09/11/ai-in-home-assistant/

## Status notes
rhasspy3 repo archived/read-only since Oct 6 2025; treat Wyoming + HA Assist as the live path, Rhasspy as historical/standalone.

## Related
[[rem/home_ai_knowledge_db/sources/04-rhasspy-wyoming-offline-voice]] [[rem/home_ai_knowledge_db/sources/02-home-assistant-assist-llm-voice]] [[rem/home_ai_knowledge_db/entries/05-willow-esp32-voice]] [[rem/home_ai_knowledge_db/entries/02-home-assistant-assist-llm-voice]] [[rem/home_ai_knowledge_db/sources/09-ambient-computing-multi-device]] [[rem/home_ai_knowledge_db/sources/05-willow-esp32-voice]] [[auto-55ba819d7a]] [[rem/conversation_knowledge_db/sources/05-full-duplex-stacks-pipecat-livekit]]
