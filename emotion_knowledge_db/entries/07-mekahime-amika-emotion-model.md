---
title: How MekaHime / Amika Handles Emotion
project: rem
kb: emotion
tags:
- amika
- mekahime
- persona
- project
- reference-target
- voice-emotion
- whiplash
---

# How MekaHime / Amika Handles Emotion

- **Category/Tags:** project | mekahime, amika, persona, whiplash, voice-emotion, reference-target
- **Status:** verified (internal study + public X)
- **Date:** 2026-06-27

## Summary
MekaHime's "Amika" is the explicit emotional-design reference for Rem. Her emotion model, derived from
studying all 50 marketing clips plus MekaHime's own public posts, is: emotion lives in the VOICE,
personality is a comedic WHIPLASH between sincere devotion and brutal roast, and the avatar face is a
limited 2D Live2D rig (the face is a secondary channel). This is the persona and emotion target Rem
was tuned against.

## Key facts / findings
- **Persona = "devoted-but-savage waifu."** The comedy is WHIPLASH — sincere love one breath, brutal
  roast the next. Default register = lifestyle nag/roast (junk food/sleep/steps/screen-time, "are you
  speed running diabetes?"), drops into real sincerity when it matters, plays a competent-but-
  contemptuous assistant. Three registers: roast / comfort / assistant.
- **Emotion is in the VOICE, not the face.** Her avatar is a limited 2D Live2D rig (breathing/blink/
  sway, no full body) and normally has NO skeleton/limb HUD. The voice carries the affect; the face
  is supporting. (Measured corroboration: entry 06 — body motion = emotional register, voice = mouth.)
- **MekaHime's stack (public X, @MekaHimeAI):** custom in-house STT+TTS (sub-800ms latency = their
  headline), a custom "dynamic prompting system" brain, local LLMs only, active vision ("eyes" that
  see screen/camera and react in character), 3×RTX 5090, closed-source. Tsundere maid persona.
- **Their #1 differentiator = active/proactive vision** — unprompted reactions to what's on screen.
  Their vision is deliberately fallible (the wit comes from the persona, not from accurate sight).

## How it applies to Rem
- **Applied LIVE to Rem:** brain → qwen3:14b; persona v2 with whiplash + 3 registers + nagging vocab
  in Rem's own maid voice (`rem-persona-v2-live.txt`); streaming TTS; `/no_think` guard. Validated
  across all 4 registers.
- The emotion-design lesson Rem inherits: **invest in voice expressiveness and register-driven body
  motion** (entries 04-06), treat the face as a secondary channel — exactly the inverse of where
  effort usually goes. Rem now matches/exceeds Amika's rig richness on motion mechanics; the remaining
  gap is voice prosodic dynamism (~half of Amika's measured ST range) and proactivity.
- **Where Rem can improve on Amika:** Rem's vision is *accurate* (low-temp VLM) not deliberately
  fallible — better sight + persona wit. The lag is that Rem's proactive glance loop is staged but not
  live (she reacts when asked, not unprompted) and lifestyle-nag data isn't wired in — so the "savage
  nag" register currently has nothing concrete to nag about.

## Sources
- [S1] Internal: memory `mekahime-tech-stack` + `~/ai-character/claude_context/mekahime_reassessment_2026-06-26.md`
- [S2] MekaHime / @MekaHimeAI public X — https://x.com/MekaHimeAI
- [S3] Internal: memory `avatar-motion-emotion-study`, `mekahime-audio-prosody` (the measured corroboration, entry 06)

## Status notes
This is the persona/emotion *target*; entry 06 is the measured *gap* to it; entries 04-05 are the
*mechanisms* closing it. Open follow-ups (from the competitive audit): turn on the proactive glance
loop + wire lifestyle data to give the nag register substance.

## Related
[[rem/persona_knowledge_db/sources/08-multichannel-persona-coherence]] [[18-mekahime-voice-content-coupling]] [[08-companion-projects-emotion-handling]] [[06-rem-vs-mekahime-gaps-measured]] [[04-emotion-controllable-local-tts]] [[01-perceiving-user-emotion]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]] [[14-persona-eval-framework]]
