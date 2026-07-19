---
title: What Companion Projects Do — The Conversation Bar
project: rem
kb: conversation
tags:
- interruption
- latency-feel
- mekahime
- neuro-sama
- olv
- project
---

# What Companion Projects Do — The Conversation Bar

- **Category/Tags:** project | mekahime, neuro-sama, olv, latency-feel, interruption
- **Status:** verified
- **Date:** 2026-06-27

## Summary
Where the bar sits for "feels like a real conversation" among comparable AI-companion/VTuber projects:
MekaHime/Amika (the latency-and-personality benchmark), Neuro-sama (the live-streamed fast-talk
benchmark), and OLV-class open stacks (Rem's category). The pattern: the projects that feel best keep
EVERYTHING warm and stream end-to-end; their headline flex is sub-second response, and interruption is
table stakes.

## Key facts / findings
- **MekaHime / Amika — the latency benchmark.** Custom in-house STT + TTS enabling a headline ~sub-800 ms
  response; local LLMs only; a custom "dynamic prompting" brain; vision ("eyes" that react to screen/
  camera); 3× RTX 5090, closed-source [internal: MEMORY/mekahime-tech-stack]. Their whole marketing flex
  IS the 800 ms — achieved by keeping all models warm on dedicated GPUs and streaming, not by exotic
  models. Personality = "devoted-but-savage" whiplash; emotion lives in the VOICE, on a deliberately
  limited 2D rig.
- **Neuro-sama — the live fast-talk benchmark.** Runs a small fast LLM (~2 B params, q2_k quant as of
  early 2025) for low latency; TTS = Microsoft Azure "Ashley" pitched +25%; subtitles on screen [S1].
  Vedal iterates "reduced latency" as a recurring upgrade theme, and the speaking model can interrupt the
  separate singing model — i.e. interruption/turn-switching between subsystems is engineered, not
  emergent [S1][S2]. Lesson: a SMALL fast brain + relentless latency tuning beats a big slow one for
  conversational feel.
- **OLV (Rem's base) — the open-stack bar.** Ships hands-free voice, voice interruption (barge-in),
  client+server VAD, and streaming TTS out of the box [S3] (entries 01, 02). It is the same category as
  the custom stacks but open — meaning Rem starts with the plumbing MekaHime built from scratch.
- **Convergent recipe across all three:** (1) keep brain + TTS (+ vision) resident/warm — cold model
  loads are the latency killer; (2) stream LLM→TTS so first-audio is fast; (3) barge-in is mandatory;
  (4) personality/emotion carried mostly in the VOICE; (5) local or low-latency models, small enough to
  stay fast.

## How it applies to Rem
- **Rem is at or above the open-stack bar and architecturally inside MekaHime's latency regime** —
  faster-whisper-turbo STT, qwen3:14b warm brain, Chatterbox streaming TTS, OLV barge-in + Silero VAD,
  vision, mem0 memory, emotion-driven avatar [internal: MEMORY/companion-arch-research capstone,
  mekahime-tech-stack]. The gap to MekaHime was never the models; it was (a) cold model swapping and
  (b) streaming — both addressed.
- **The Neuro-sama lesson applies:** Rem's brain (qwen3:14b) is heavier than Neuro's ~2 B. If
  conversational SNAP is ever judged lacking, a smaller/faster warm brain (or speculative decoding) is a
  lever — trading some wit for latency. Keep as an option, not a default.
- **Remaining conversational-feel gaps vs the bar (turn-taking specifically):** semantic endpointing
  (entry 03) and backchannels/fillers (entry 08) are where Rem still trails a polished companion — both
  are additive on her cascade.
- The TECH truth on rival projects lives on their own posts (MekaHime's X), not in marketing clips —
  verify claims there, not from demo reels [internal: MEMORY/mekahime-tech-stack].

## Sources
- [S1] Neuro-sama — Wikipedia (2 B LLM q2_k, Azure "Ashley" TTS +25%, latency focus) — https://en.wikipedia.org/wiki/Neuro-sama
- [S2] Neuro-sama — Virtual YouTuber Wiki (Vedal latency iterations; speak-model interrupts sing-model) — https://virtualyoutuber.fandom.com/wiki/Neuro-sama
- [S3] Open-LLM-VTuber — GitHub README (voice interruption, VAD, streaming TTS in open stack) — https://github.com/Open-LLM-VTuber/Open-LLM-VTuber
- [S4] internal: MEMORY/mekahime-tech-stack (Amika stack: custom STT/TTS, sub-800 ms, 3×5090, local LLMs) and MEMORY/companion-arch-research (Rem capstone live state)

## Status notes
verified = OLV/Neuro-sama facts are cited public sources; MekaHime specifics are from their own posts as
recorded in internal memory. Rem's standing relative to the bar is internally measured.

## Related
[[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]] [[rem/conversation_knowledge_db/sources/09-companion-projects-conversation-bar]] [[rem/proactivity_knowledge_db/sources/08-companion-projects-proactivity-bar]] [[08-comparable-projects-vision]] [[08-companion-projects-emotion-handling]] [[08-comparable-projects]] [[rem/home_ai_knowledge_db/entries/08-neuro-sama-always-on-presence]] [[07-mekahime-amika-emotion-model]]
