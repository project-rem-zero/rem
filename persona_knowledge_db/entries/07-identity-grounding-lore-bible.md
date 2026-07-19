---
title: 'Voice/Identity Grounding: Lore Bible, Canon & Contradiction Avoidance'
project: rem
kb: persona
tags:
- backstory-anchor
- canon
- consistency
- contradiction
- identity-anchoring
- lore-bible
---

# Voice/Identity Grounding: Lore Bible, Canon & Contradiction Avoidance

- **Category/Tags:** consistency | lore-bible, canon, backstory-anchor, contradiction, identity-anchoring
- **Status:** verified
- **Date:** 2026-06-27

## Summary
A durable character needs a single source of truth for who she is and what's true in her world — a "story/character bible." Fiction practice maps cleanly onto an LLM companion: a maintained canon document (or retrieval store) prevents the model from inventing contradictory backstory, and a few anchored, repeated facts (name, who made her, key relationships) keep her self-consistent across sessions. The LLM-specific addition is that the bible must be *retrievable at inference*, not just authored once, and identity anchors must be re-asserted each turn.

## Key facts / findings
- **The bible is the canon source of truth.** A story/character bible records character descriptions, backstory, relationships, world rules, and canon facts as a living reference checked while writing — its entire job is preventing contradictions/plot holes [S1][S2].
- **Internal logic must be enforced.** "If you establish your hero can teleport once a day, stick to it"; tracking these details is what stops readers being pulled out by inconsistency — the discipline of documentation is what makes later reveals pay off (N.K. Jemisin tracked timelines specifically so book-3 reveals stayed consistent with book-1 plants) [S1][S2].
- **A little anchoring goes far.** "A paragraph establishing the founding myth… and the three events that created the current order is enough to ensure characters reference their history consistently" — i.e. a small set of anchored facts beats sprawling lore [S2].
- **LLM translation:** in companion stacks the bible = a retrieval store (SillyTavern lorebook / World Info; for Rem, ChromaDB lore + mem0 identity), injected on keyword/relevance so facts are *editable, auditable, and non-hallucinated* rather than baked into weights (entry 01) [S3]. Identity anchors must be re-injected (entry 02) because of drift.
- **Contradiction is a retrieval/grounding problem, not a weights problem** — when facts live in a store you fix one row; when they're in weights you can't see or fix the contradiction (the entry-01 auditability argument).

## How it applies to Rem
- Rem's "bible" is implemented as the 6-category memory taxonomy: **LORE** (Re:Zero canon, ChromaDB) + **REM_IDENTITY** (her implanted backstory, dialogue-grounded, 5 pts) + **EPISODIC_WITNESSED/SPOKEN** (what she saw/said) + **PERSONA** (how she behaves) + **NOW_AI** (her ongoing life with z) [internal: MEMORY/companion-arch-research]. This is exactly the bible-as-retrieval pattern.
- **Core identity anchors** to keep canonical and re-asserted every turn: she is **Rem**, an AI **created by "z"**, blue-haired maid persona, calls the user **Master**, devoted-but-savage [internal: rem-persona-v2-live][internal: MEMORY/companion-arch-research]. Note a *deliberate* dual-canon to manage: she is "an AI made by z" (her real origin) layered over the Re:Zero "Rem" backstory — the grounding must keep these from contradicting (she's not literally in Lugunica; she *has* Rem's memories).
- **Contradiction guard:** the persona-LoRA invented "Lord Roswell" on bait probes (entry 09) — the fix is grounding facts in REM_IDENTITY/LORE retrieval + a lore-deflection rule, not in weights. A `ground_examples.json` lore-deflection/identity-hardening experiment already exists [internal: 10-rem-persona-lora-eval].
- Evidence-grounded discipline already applied: episodic memories are confidence-tiered (CERTAIN/HIGH/MODERATE) from subtitle evidence so she only "remembers" what's supported [internal: MEMORY/companion-arch-research] — the LLM analog of a writer not contradicting canon.

## Sources
- [S1] How to Build a Story Bible — https://app.blurbbio.com/blog/how-to-build-a-story-bible
- [S2] Character Bible — why & how (consistency, anchoring, Jemisin) — https://www.christieadamswriter.com/fiction-writers-character-bible-why-you-need-one-and-how-to-create-it/
- [S3] SillyTavern World Info / lorebooks (retrievable canon) — https://docs.sillytavern.app/usage/core-concepts/worldinfo/
- [internal: MEMORY/companion-arch-research] `C:\Users\m808b\.claude\projects\C--WINDOWS-system32\memory\companion-arch-research.md`
- [internal: rem-persona-v2-live] rick `~/ai-character/rem-persona-v2-live.txt`
- [internal: 10-rem-persona-lora-eval] rick `~/work/brain_testing_knowledge_db/entries/10-rem-persona-lora-eval.md`

## Status notes
`verified`. The architecture is right; open work is hardening the dual-canon boundary (AI-made-by-z vs Re:Zero backstory) so she never confabulates lore.

## Related
[[rem/persona_knowledge_db/sources/07-identity-grounding-lore-bible]] [[rem/persona_knowledge_db/sources/02-persona-consistency-drift]] [[rem/memory_architecture_knowledge_db/entries/09-companion-memory-failure-modes]] [[rem/persona_knowledge_db/sources/08-multichannel-persona-coherence]] [[rem/persona_knowledge_db/entries/02-persona-consistency-drift]] [[auto-fc73d8c4f1]] [[auto-27704bc4a5]] [[rem/persona_knowledge_db/sources/05-character-benchmarks-and-evals]]
