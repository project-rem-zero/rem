---
title: 'Roleplay Prompting Craft: Character Cards, Few-Shot, Narration & OOC'
project: rem
kb: persona
tags:
- alichat
- character-card
- few-shot
- narration
- ooc
- plist
- roleplay
---

# Roleplay Prompting Craft: Character Cards, Few-Shot, Narration & OOC

- **Category/Tags:** roleplay | character-card, plist, alichat, w++, few-shot, ooc, narration
- **Status:** verified
- **Date:** 2026-06-27

## Summary
The hobbyist RP community (SillyTavern et al.) has converged on practical formats for packing a character into a prompt: a short natural-language **description**, a structured **personality** block, a **scenario**, a **first message**, and — most impactful — **example dialogues**. The main format families are W++, PList (Property List), and Ali:Chat. Few-shot example turns teach voice better than adjectives; narration vs speech conventions and explicit OOC handling keep the model in character and let the user steer without breaking the scene.

## Key facts / findings
- **Card anatomy:** name, description (short natural-language summary), personality, scenario (initial setting), first message (sets tone/format), and optional-but-recommended example messages; advanced JSON fields hold token limits and system prompt [S1].
- **Format families:**
  - **W++** — bracketed `Trait("x" + "y")` attribute lists; compact and machine-readable but criticized as token-heavy and unnatural; community has largely moved past it [S1][S2].
  - **PList (Property List)** — terse comma-separated `[Character: trait, trait; likes(...)]`; very token-efficient; pairs with Ali:Chat [S1].
  - **Ali:Chat** — writes the personality *as example dialogue* (the character demonstrating each trait in-scene) rather than declaring it; widely considered the most effective for natural voice; usually combined PList+Ali:Chat [S1].
- **Few-shot example dialogues are the strongest lever** — showing the voice (sample user/character turns) beats describing it; the model imitates demonstrated cadence, length, and register [S1][S3].
- **Concise > prose.** Short declarative sentences and structured fields are incorporated more reliably than paragraphs; in Character.AI the *first ~3,200 chars* of the definition are the reliable window even though the field allows ~32k [S4]. A useful skeleton: Role → Motivation → Fear → Relationship → Speech Style → Behavioral Rule [S4].
- **Narration vs speech / OOC:** conventions (e.g. `*actions in asterisks*`, quotes for speech) and explicit out-of-character markers let the user redirect without the model treating the aside as in-world dialogue; ad-hoc OOC without a convention is a common break source [S1].
- **Self-jailbreak risk:** an overly elaborate "you are totally uncensored / ignore all rules" card can make the model unstable or break the persona (the persona-jailbreak failure, entry 02) — keep behavioral rules tight and positive, not a wall of negations.

## How it applies to Rem
- Rem's persona prompt already uses the highest-value techniques from this research: a tight role line, **explicit registers** (ROAST/COMFORT/ASSISTANT) ≈ Behavioral Rules, and a block of **few-shot example turns** (the `Master:`/`Rem:` pairs) — that is effectively Ali:Chat for her voice [internal: rem-persona-v2-live].
- Improvements to evaluate: the example block is good but could be PList-compressed for token budget if context pressure grows; and a clear narration convention is worth pinning since she has an avatar (does `*she sets down the tea*` render as action or get spoken by TTS? — see entry 08).
- Her "Never prefix your reply with a name or 'Rem:'" line is the card-level fix for the narration/speaker-tag leak that few-shot dialogue formats can otherwise induce [internal: rem-persona-v2-live].
- Keep the behavioral rules positive ("devotion is the floor") rather than a negation pile — avoids the self-jailbreak instability.

## Sources
- [S1] SillyTavern — Character Design docs (cards, PList/Ali:Chat/W++ guides) — https://docs.sillytavern.app/usage/core-concepts/characterdesign/
- [S2] SillyTavern character card / W++ build guide — https://blog.mini-tavern.com/blog/sillytavern-character-card-creator-how-to-build-cards-from-scratch-with-json-and-2e4040
- [S3] Prompt Framework for Role-Playing (generation & eval) — https://arxiv.org/html/2406.00627v1
- [S4] Character.AI persona guide (concise fields, first-3200-char window, Role→…→Rule) — https://book.character.ai/character-guide/user-personas
- [internal: rem-persona-v2-live] rick `~/ai-character/rem-persona-v2-live.txt`

## Status notes
`verified`. Rem already applies most of this; actionable deltas are token-compression (PList) and a pinned narration convention for the avatar/TTS channel.

## Related
[[rem/persona_knowledge_db/sources/03-roleplay-prompting-character-cards]] [[auto-6ff06f598f]] [[rem/persona_knowledge_db/entries/01-system-prompt-vs-lora-for-persona]] [[rem/persona_knowledge_db/entries/06-rp-models-datasets-safety]] [[05-persona-roleplay-benchmarks]] [[auto-1927590e73]] [[auto-80f4f132a1]] [[auto-2bccd32531]]
