---
title: The "Video Call with an AI" UX Pattern (MekaHime-style Character Call)
project: rem
kb: facetime_companion
tags:
- barge-in
- latency
- presence
- realtime
- turn-taking
---

# The "Video Call with an AI" UX Pattern (MekaHime-style Character Call)

- **Category/Tags:** realtime | turn-taking, barge-in, presence, latency
- **Status:** verified
- **Date:** 2026-06-27

## Summary
A "character call" feels like FaceTime rather than a chatbot when the whole loop — mic in, model, TTS, avatar motion — stays synchronized and sub-second, the user can interrupt at will, and both parties are visibly "present": you see an animated, idling avatar and the AI can see you. The hard part is timing and state management, not generating text.

## Key facts / findings
- The builder of a FaceTime-style AI companion (Beni, Live2D + memory) states the hardest part "wasn't generating text, it was making the whole loop feel synchronized: mic input, model response, TTS audio, and Live2D animation," and spent more time on "state management, latency and buffering than on prompts" [S1].
- Streaming matters: responses must be "streaming response, not 'wait 10 seconds then speak'," with WebRTC audio, streaming STT, low-latency LLM, ElevenLabs TTS, and client-side Live2D parameter control + phoneme/amplitude lip-sync [S1].
- Avatar presence comes from "expressions + motion driven by the conversation" — animation hooks tied to speech and system state, so the character looks alive even between turns [S1].
- The natural human turn-taking gap averages ~200 ms across languages; users unconsciously perceive delay beyond ~300 ms, notice lag above 500 ms, and assume the system is broken (start repeating) past ~1 s [S2].
- Character.AI's TalkingMachines frames the target experience as "FaceTime-style," with mouth/head/eyes "in sync with every word, pause, and intonation" and "streaming with natural listening and speaking phases" plus multispeaker turn-taking detection [S3].
- Barge-in is table stakes: Open-LLM-VTuber lists "Voice interruption without headphones (AI won't hear its own voice)" as a core feature [S4].

## How it applies to Rem
- Rem is already on OLV, which ships native barge-in [S4] — keep and tune it; interruptibility is the single biggest "call vs chatbot" signal.
- Budget the full loop (VAD endpoint -> LLM first token -> streaming TTS -> VRM lip-sync) toward the ~300 ms perceptual ceiling [S2]; stream qwen3:14b tokens into streaming TTS rather than waiting for full sentences.
- Drive the 3D VRM avatar's idle/expression motion from conversation + emotion state (we already have emotion in-browser) so Rem looks present between turns [S1][S3].
- Two-way presence: feed the phone camera into qwen2.5vl:7b on l3e7 so Rem "sees" the user while the user sees the VRM — completing the call metaphor.

## Sources
- [S1] Show HN: FaceTime-style AI Companion (Live2D, long-term memory) — https://news.ycombinator.com/item?id=46759627
- [S2] Voice AI is Not About Speech. It is About Latency and Turn-Taking — https://ittariv.ai/voice-ai-is-not-about-speech-it-is-about-latency-and-turn-taking/
- [S3] Character.AI's Real-Time Video Breakthrough (TalkingMachines) — https://blog.character.ai/character-ais-real-time-video-breakthrough/
- [S4] Open-LLM-VTuber README — https://github.com/Open-LLM-VTuber/Open-LLM-VTuber

## Status notes
Latency thresholds are well-corroborated; the 200 ms turn-gap is a cross-linguistic finding. Confidence high. Open question: measured end-to-end latency of Rem's loop on Tailscale (not yet benchmarked).

## Related
[[rem/facetime_companion_knowledge_db/sources/01-ai-video-call-ux-pattern]] [[rem/conversation_knowledge_db/entries/13-audio-video-call-modality]] [[rem/conversation_knowledge_db/sources/13-audio-video-call-modality]] [[rem/facetime_companion_knowledge_db/entries/03-livekit-agents-ai-video-call]] [[rem/facetime_companion_knowledge_db/entries/08-barge-in-interruption-ai-call]] [[rem/conversation_knowledge_db/entries/09-companion-projects-conversation-bar]] [[rem/home_ai_knowledge_db/entries/08-neuro-sama-always-on-presence]] [[auto-85565b1472]]
