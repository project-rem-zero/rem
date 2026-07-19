---
title: 'Audio+Video Call Modality: Coordinating Live Vision With the Voice Turn Loop'
project: rem
kb: conversation
tags:
- audio-video
- barge-in
- facetime
- full-duplex
- latency
- presence
- turn-taking
---

# Audio+Video Call Modality: Coordinating Live Vision With the Voice Turn Loop

- **Category/Tags:** full-duplex | facetime, audio-video, turn-taking, barge-in, presence, latency
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Rem's conversation stack is voice-first (STT/VAD/barge-in/TTS). A phone "FaceTime" call adds a second live channel — front-camera video — that has to be coordinated WITH the voice turn loop, not bolted on. The skill is keeping the whole loop (mic -> brain -> TTS -> avatar) synchronized and sub-second while a parallel, slower vision channel feeds context. This is the conversation-side companion to the facetime_companion DB.

## Key facts / findings
- The builder of a FaceTime-style AI companion reports the hardest part "wasn't generating text, it was making the whole loop feel synchronized: mic input, model response, TTS audio, and animation" — state/latency/buffering, not prompts, create the "call feel" [S1].
- Human turn-taking gaps average ~200 ms; delay is perceived past ~300 ms, noticed past ~500 ms, and assumed broken past ~1 s [S2] — so vision must NOT sit in the turn's critical path.
- The two channels run at different cadences: the **voice loop** is sub-second and barge-in-driven; the **vision loop** samples ~1 fps and is gated by scene change. Vision is injected as context BETWEEN turns or at turn start, never blocking first-audio.
- Barge-in stays the dominant "call vs chatbot" signal: full-duplex mic + low-latency VAD + AEC, stop TTS the instant the user speaks [S3]. OLV provides this natively [S4].
- Loudspeaker output can defeat browser AEC on a phone (the avatar's voice leaks into the mic), causing false interruptions — earbuds are the robust path [S3].

## How it applies to Rem
- Keep Rem's voice loop exactly as tuned (Silero VAD, OLV barge-in, Chatterbox streaming TTS ~472 ms first chunk — entries 01/07/10); add the camera as a **parallel, non-blocking** channel: front-camera frames -> qwen2.5vl:7b on l3e7 -> a short description merged into context at turn start, just like the mem0/mood/OVERWATCH blocks.
- Never let a VLM describe gate first-audio — protect the ~300-800 ms voice budget; vision is "ambient on the call," not a turn dependency.
- Reuse existing AEC/ducking work (entry 11) for the loudspeaker case; recommend earbuds for a clean call. Companion module: facetime_companion_kb (entries 01, 06, 08).

## Sources
- [S1] Show HN: FaceTime-style AI Companion (Live2D + memory) — https://news.ycombinator.com/item?id=46759627
- [S2] Voice AI is About Latency and Turn-Taking — https://ittariv.ai/voice-ai-is-not-about-speech-it-is-about-latency-and-turn-taking/
- [S3] MDN — echoCancellation (AEC) — https://developer.mozilla.org/en-US/docs/Web/API/MediaTrackSettings/echoCancellation
- [S4] Open-LLM-VTuber README (native barge-in) — https://github.com/Open-LLM-VTuber/Open-LLM-VTuber

## Status notes
Evaluate: the parallel-channel design is sound; the open item is measuring Rem's real call latency over Tailscale and confirming the vision channel never bleeds into the turn budget.

## Related
[[rem/conversation_knowledge_db/sources/13-audio-video-call-modality]] [[rem/facetime_companion_knowledge_db/entries/01-ai-video-call-ux-pattern]] [[rem/vision_knowledge_db/entries/12-live-call-frame-cadence-vlm]] [[rem/facetime_companion_knowledge_db/sources/01-ai-video-call-ux-pattern]] [[01-semantic-turn-detection]] [[rem/conversation_knowledge_db/entries/08-backchannel-fillers-overlap]] [[03-proactive-glance-loop]] [[rem/conversation_knowledge_db/entries/05-full-duplex-stacks-pipecat-livekit]]
