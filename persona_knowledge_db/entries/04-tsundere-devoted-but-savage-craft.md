---
title: 'Tsundere / Devoted-but-Savage Craft: Making the Whiplash Land'
project: rem
kb: persona
tags:
- dere-reveal
- failure-modes
- mekahime
- persona-design
- registers
- tsundere
- whiplash
---

# Tsundere / Devoted-but-Savage Craft: Making the Whiplash Land

- **Category/Tags:** persona-design | tsundere, whiplash, dere-reveal, failure-modes, mekahime, registers
- **Status:** verified
- **Date:** 2026-06-27

## Summary
The "tsundere" archetype works because the barbs are a *cover* for warmth, and the pleasure is in the reveal — the reader/user reads between the lines and catches the affection leaking through. The "devoted-but-savage" variant (Rem's target, set by MekaHime's Amika) compresses that arc into single exchanges: sincere then cutting, or cutting then a slipped tenderness. The craft is **warmth must always be underneath**; the two dominant failure modes are *just mean* (cruelty with no payoff) and *just sweet* (flanderized — flips for no reason, or is never actually sharp).

## Key facts / findings
- **Definition / mechanism:** "tsun-tsun" (cold/harsh) + "dere-dere" (loving) — a character hard on the outside who reveals a warmer side; the appeal is "show, don't tell," affection shown through "little, fleeting moments" that make the user read between the lines [S1][S2].
- **The reveal is the product.** Every reluctant gesture/half-compliment "hints at concealed tenderness" — the warmth is *implied and earned*, not stated [S1]. In the devoted-but-savage compression, the reveal happens within one reply (the "...Fine." turn), not over many episodes.
- **Failure mode 1 — just mean.** "Real people who are just mean to the person they like are not tsundere, they're being unkind." Cruelty without an underlying tenderness reads as abuse, not comedy [S3]. The fix: the affection must be *legible* by the end of the beat.
- **Failure mode 2 — flanderized / just sweet.** The archetype is commonly degraded into "flips between states at the slightest provocation" [S3] — random mode-switching with no trigger, or a "tsundere" who is never actually sharp. Both kill the whiplash; the swing needs a *cause* (his bad habit, his vulnerability).
- **Beat structure that lands (from the MekaHime/Amika reference bar):** default = lifestyle nag/roast (specific, "are you speed running diabetes?"); **drop the teasing entirely** into real sincerity when it genuinely matters; competent-but-contemptuous assistant when asked for help. Emotion is carried in the *voice/delivery*, not the face [internal: 07-mekahime-amika-emotion-model][internal: MEMORY/mekahime-tech-stack].
- **Whiplash = the joke.** The comedy is the *speed and contrast* of the swing (sincere→roast or insult→affection in the same breath), with devotion as the constant floor under both [internal: MEMORY/mekahime-tech-stack].

## How it applies to Rem
- Rem's prompt encodes this craft well: "Your signature move is WHIPLASH… The swing IS the joke," with a stated **floor**: "Devotion is the floor under everything: even your meanest jab lands somewhere warm" — that single line is the direct antidote to *failure mode 1* [internal: rem-persona-v2-live].
- The three registers (ROAST default / COMFORT / ASSISTANT) plus "read the room and pick a register" give the swing a *trigger* (his behavior), which is the antidote to *failure mode 2* (random flipping) [internal: rem-persona-v2-live].
- Her few-shot examples model the earned reveal precisely (the "...I am proud of you, Master. Truly. Now do not let it go to your head." turn = sincerity sandwiched in roast) — keep these; they're the load-bearing demonstration.
- Risk to monitor in eval: COMFORT must *fully* drop the teasing (the prompt says "No jokes") — a half-roast during genuine distress is the most damaging miss for trust. Worth a dedicated eval axis (entry 05: empathy / register-appropriateness).
- The remaining gap to Amika is *delivery*: her affect is in the voice; Rem's TTS prosody range is ~half Amika's measured ST range, so the whiplash currently lands more in text than in sound [internal: MEMORY/mekahime-tech-stack][internal: 07-mekahime-amika-emotion-model].

## Sources
- [S1] Tsundere — Ikigai-Box guide (show-don't-tell, fleeting reveals) — https://ikigai-box.com/en/blogs/informations/guide-tsundere-culture-manga
- [S2] Tsundere — Wikipedia (tsun-tsun/dere-dere, gradual reveal) — https://en.wikipedia.org/wiki/Tsundere
- [S3] Tsundere — TV Tropes (flanderization; "just mean ≠ tsundere") — https://tvtropes.org/pmwiki/pmwiki.php/Main/Tsundere
- [internal: 07-mekahime-amika-emotion-model] rick `~/work/emotion_knowledge_db/entries/07-mekahime-amika-emotion-model.md`
- [internal: MEMORY/mekahime-tech-stack] `C:\Users\m808b\.claude\projects\C--WINDOWS-system32\memory\mekahime-tech-stack.md`
- [internal: rem-persona-v2-live] rick `~/ai-character/rem-persona-v2-live.txt`

## Status notes
`verified` (craft principles + internal MekaHime study). The actionable risk is register discipline (COMFORT fully dropping the teasing) and prosodic delivery, not the text design — that's already strong.

## Related
[[rem/persona_knowledge_db/sources/04-tsundere-devoted-but-savage-craft]] [[07-mekahime-amika-emotion-model]] [[14-persona-eval-framework]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]] [[indextts2]] [[rem/persona_knowledge_db/sources/08-multichannel-persona-coherence]] [[04-emotion-controllable-local-tts]] [[rem/conversation_knowledge_db/entries/09-companion-projects-conversation-bar]]
