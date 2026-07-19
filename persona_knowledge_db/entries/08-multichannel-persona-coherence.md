---
title: 'Multi-Channel Persona Coherence: Text, Voice & Avatar'
project: rem
kb: persona
tags:
- avatar
- coherence
- emotion-tags
- multimodal
- persona-design
- tts-prosody
---

# Multi-Channel Persona Coherence: Text, Voice & Avatar

- **Category/Tags:** persona-design | multimodal, tts-prosody, avatar, emotion-tags, coherence
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
A companion's persona is delivered over three channels — text, voice (TTS), and avatar (face/body motion) — and the character only feels real when all three agree. The dominant failure is a mismatch: a savage roast spoken in a flat neutral voice, or warm words with a blank face. Research and the internal MekaHime study converge on one counter-intuitive priority: **emotion lives mostly in the voice and body-motion register, with the face as a secondary channel** — so prosody and register-driven motion deserve more effort than facial expression.

## Key facts / findings
- **Coherence = aligning behaviors, emotion, expression, and vocal style with context** across modalities; persona fine-tuning improves this multimodal alignment, and the hard, under-explored part is converting a persona *description* into a *vocal style* [S1].
- **Persona→voice is an open problem.** "Voicing Personas" rewrites persona descriptions into TTS style prompts ("how it is spoken") to control voice without reference audio — but mapping character to consistent prosody "remains insufficiently explored" [S1]. Practically this means a persona that's vivid in text won't automatically sound right.
- **Emotion is primarily a voice/motion signal, not a face signal (internal, measured).** MekaHime/Amika's affect is in the VOICE over a deliberately limited 2D rig; corroborated by motion study (body motion = emotional register, voice = mouth) [internal: 07-mekahime-amika-emotion-model][internal: MEMORY/mekahime-tech-stack].
- **Disentangle emotion from timbre** to keep ONE voice identity while dialing emotion — IndexTTS2-style emotion-controllable TTS does this more cleanly than reference-swapping (which can drift timbre) [internal: MEMORY/companion-arch-research].
- **The tag bridge is the coherence mechanism:** the brain emits emotion tags → drives both TTS exaggeration and avatar expression/gesture. The failure mode is tag-vocabulary mismatch (brain emits a tag the avatar map doesn't know → no expression fires) [internal: MEMORY/companion-arch-research].

## How it applies to Rem
- Rem's three channels: text (qwen3:14b persona), voice (Chatterbox TTS, emotion→exaggeration mapping), avatar (Live2D + 3D VRM, expression+gesture on emotion tag) — the full loop is wired and verified end-to-end [internal: MEMORY/companion-arch-research].
- **Top coherence gap = prosody.** Rem's measured TTS pitch/ST range is ~half Amika's, so the WHIPLASH (entry 04) lands in text but flattens in voice — the channels disagree on intensity [internal: MEMORY/mekahime-tech-stack]. Closing this (emotion-reference bank now; IndexTTS2 as the higher-ceiling option) is the single highest-value multimodal fix.
- **Known tag-map mismatch:** the brain emits `[smirking]`/`[determined]` which aren't in the Live2D emo_map, so those don't animate — tighten the persona prompt's emotion-tag set to exact emo_map keys so text-emotion, voice-emotion, and face-emotion stay in lockstep [internal: MEMORY/companion-arch-research].
- **Narration convention matters here (links entry 03):** decide whether `*action*` text is rendered as motion vs spoken by TTS — otherwise stage directions get read aloud, breaking voice coherence.
- `evaluate` because the prosody upgrade (reference-bank vs IndexTTS2) and the tag-map tightening are open implementation choices, coordinated with the live stack (do with the user).

## Sources
- [S1] Voicing Personas: persona→TTS style prompts — https://arxiv.org/abs/2505.17093
- [internal: 07-mekahime-amika-emotion-model] rick `~/work/emotion_knowledge_db/entries/07-mekahime-amika-emotion-model.md`
- [internal: MEMORY/mekahime-tech-stack] `C:\Users\m808b\.claude\projects\C--WINDOWS-system32\memory\mekahime-tech-stack.md`
- [internal: MEMORY/companion-arch-research] `C:\Users\m808b\.claude\projects\C--WINDOWS-system32\memory\companion-arch-research.md`

## Status notes
`evaluate`. The pipeline is coherent and live; the two open items are voice prosody dynamism (the biggest gap) and emotion-tag/avatar-map alignment.

## Related
[[rem/persona_knowledge_db/sources/08-multichannel-persona-coherence]] [[auto-27704bc4a5]] [[07-mekahime-amika-emotion-model]] [[rem/persona_knowledge_db/sources/02-persona-consistency-drift]] [[rem/persona_knowledge_db/entries/02-persona-consistency-drift]] [[auto-2e28bcd226]] [[01-perceiving-user-emotion]] [[05-persona-roleplay-benchmarks]]
