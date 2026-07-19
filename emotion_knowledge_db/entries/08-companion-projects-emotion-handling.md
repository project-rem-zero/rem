---
title: How Comparable Companion Projects Handle Emotion
project: rem
kb: emotion
tags:
- airi
- amica
- character-ai
- comparison
- neuro-sama
- open-llm-vtuber
- project
- replika
---

# How Comparable Companion Projects Handle Emotion

- **Category/Tags:** project | open-llm-vtuber, amica, airi, neuro-sama, replika, character-ai, comparison
- **Status:** verified
- **Date:** 2026-06-27

## Summary
A survey of how other AI companions implement emotion, to position Rem and find ideas worth adopting.
The clear pattern across the open-source projects (Open-LLM-VTuber, Amica, AIRI) is the exact one Rem
uses: the LLM emits inline emotion tags → a streaming parser strips them from TTS → maps them to
avatar expressions. AIRI is the one to study next because it also routes separate *motion* tags to a
body controller. Closed projects (Neuro-sama, Replika, Character.AI) publish little concrete.

## Key facts / findings
- **Open-LLM-VTuber (Rem's own framework).** LLM emits inline tags (`[joy] [neutral] [anger] [sad]
  [surprise]`); allowed tags injected into the system prompt; tags regex-stripped from the TTS stream;
  `emotionMap` in `model_dict.json` maps each tag → Live2D expression index, pushed to the frontend
  over WebSocket [S1]. No separate emotion-detection model.
- **Amica / Project Amica.** Parses bracket emotion tags from the streamed LLM output; **14 tags**
  (neutral, happy, angry, sad, relaxed, surprised, shy, jealous, bored, serious, suspicious, victory,
  sleep, love); realized via VRM blendshapes with smooth transitions. Emotion-driven *prosody* not
  documented (tag→blendshape only) [S2].
- **Project AIRI** — the most relevant to study. Routes LLM-emitted **emotion AND motion tags** through
  a streaming parser: emotion → expression controller (face), **motion → gesture controller (body)**.
  Commit "basic 3d emotion": lookup → VRM `setExpression()` with auto-reset after ~1s; supports VRM +
  Live2D [S3][S4]. This separate motion-tag → body-gesture routing is the closest existing
  implementation of Rem's "motion = emotion register" finding (entry 06).
- **Neuro-sama (proprietary, reported).** Emotion via TTS tone + non-verbal vocalizations + Live2D
  facial expressions; V3 (Dec 2024) added more expressive faces. Independent emotion-selection module
  is community speculation, not documented [S5].
- **Replika (proprietary, patented).** Detects *user* emotion via NLP/sentiment of text (+ voice tone
  where applicable); no facial recognition; personalizes over time. Luka holds USPTO emotion-detection
  patents [S6].
- **Character.AI (proprietary, emergent).** No documented tag→expression subsystem; emotion is
  emergent from the LLM + character definition/example dialogues (text role-play, asterisk emotes) [S7].

## How it applies to Rem
- Rem already implements the open-source consensus pattern (tags → strip from TTS → map to Live2D),
  and goes further than Amica by firing artist-authored *body gestures* per emotion (entry 05).
- **Adopt-next idea from AIRI:** formalize Rem's emotion→gesture routing into source (it currently
  lives in a fragile built frontend artifact, entry 05 caveat) and consider distinct *motion* tags
  separate from emotion tags for richer body acting.
- **Adopt-next idea from Replika:** perceive the *user's* emotion (entry 01) — Replika's whole hook is
  reading the user; Rem currently doesn't, which is a clear differentiating upgrade.

## Sources
- [S1] Open-LLM-VTuber — https://github.com/Open-LLM-VTuber/Open-LLM-VTuber
- [S2] Amica emotion-system docs — https://github.com/semperai/amica/blob/master/docs/overview/emotion-system.md
- [S3] Project AIRI — https://github.com/moeru-ai/airi
- [S4] AIRI commit: basic 3d emotion from LLM completions — https://github.com/moeru-ai/airi/commit/b69abd2b5ab70aa1d72b5e7224f146c8426394eb
- [S5] Neuro-sama — Wikipedia — https://en.wikipedia.org/wiki/Neuro-sama
- [S6] USPTO — Method for detecting and recognizing an emotional state of a user (Luka) — https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11967339
- [S7] Anthropic — Emotion concepts and their function in a large language model — https://www.anthropic.com/research/emotion-concepts-function

## Status notes
Open-source trio converges on Rem's pattern → Rem is on the mainline. The two concrete imports: AIRI's
motion-tag routing (entry 05) and Replika's user-emotion perception (entry 01).

## Related
[[auto-cb23fc9c37]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]] [[07-mekahime-amika-emotion-model]] [[09-rem-live-emotion-stack]] [[04-emotion-controllable-local-tts]] [[08-comparable-projects-vision]] [[05-emotion-driven-avatar-motion]] [[01-perceiving-user-emotion]]
