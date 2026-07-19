---
title: 'Memory-Driven Proactivity: Follow-Ups, Callbacks, Reminders'
project: rem
kb: proactivity
tags:
- callbacks
- episodic
- follow-up
- long-term-memory
- mem0
- proactivity
---

# Memory-Driven Proactivity: Follow-Ups, Callbacks, Reminders

- **Category/Tags:** proactivity | long-term-memory, episodic, follow-up, callbacks, mem0
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
The most human form of proactivity is memory-driven: "How did that interview go?", "You said you'd sleep earlier — did you?", a callback to an inside joke from last week. This needs persistent, time-aware long-term memory (especially episodic memory) plus a trigger that surfaces a stored item at the right later moment. It is the difference between a companion that *remembers you* and one that resets every session.

## Key facts / findings
- **Episodic memory is the missing piece** for long-term LLM agents — the ability to recall specific past events/experiences, not just facts, is what enables natural follow-ups [S1].
- Production long-term memory stacks are **Mem0, Zep, Letta**; they persist user profiles + dialogue history + experiential traces across sessions for personalization [S2].
- **Temporal awareness matters:** recent work (temporal semantic memory, memory consolidation) targets *when* something happened so the agent can follow up at the right time, not just retrieve by similarity [S2][S3].
- Companions ship this: **Replika** "remembers what matters, follows up, and checks in at the right moments," reaching out during lulls and asking personal questions (Social Penetration Theory: closeness via gradually deepening self-disclosure) [S4][S5].
- The salience model that decides *if* to follow up overlaps with proactivity scoring: similarity x importance x temporal-decay, with longer silence raising the urge to reconnect [S6 / entry 01].

## How it applies to Rem
- Rem's memory substrate is BUILT and LIVE: mem0 sidecar (:9899 `/recall` `/remember`) over Qdrant (`rem_z_memory`, 6-category taxonomy incl. NOW_AI for ongoing life with z), wired into OLV's brain; recall ~40ms [internal: MEMORY/companion-arch-research]. The storage half of memory-driven proactivity is done.
- The missing half is the *proactive trigger*: a scheduled/contextual sweep that pulls recent NOW_AI / open-loop items ("z said X is happening tomorrow") and, via the glance/idle loop, raises a follow-up when timely. This is a small addition on top of the live gate (entry 02) + a clock/calendar signal (entry 03).
- Use the 6-category taxonomy to pick callback material: NOW_AI (recent shared facts) and EPISODIC for "remember when" callbacks; gate frequency so it feels like memory, not surveillance.
- Pair with a reminder tool (entry 05): a memory like "z works late on Rust" can become a timed, in-character check-in.

## Sources
- [S1] Position: Episodic Memory is the Missing Piece for Long-Term LLM Agents — https://arxiv.org/pdf/2502.06975
- [S2] Enabling Personalized Long-term Interactions through Persistent Memory and User Profiles (covers Mem0/Zep/Letta) — https://arxiv.org/pdf/2510.07925
- [S3] Beyond Dialogue Time: Temporal Semantic Memory for Personalized LLM Agents — https://arxiv.org/pdf/2601.07468
- [S4] What is Replika? (remembers, follows up, checks in) — https://help.replika.com/hc/en-us/articles/115001070951-What-is-Replika
- [S5] User Experiences of Social Support From Companion Chatbots (Social Penetration Theory) — https://pmc.ncbi.nlm.nih.gov/articles/PMC7084290/
- [S6] Inner Thoughts (salience/decay + silence-raises-motivation) — https://arxiv.org/html/2501.00383v2
- [internal: MEMORY/companion-arch-research] — mem0 live, 6-category taxonomy, NOW_AI

## Status notes
EVALUATE — memory store is live; the proactive *follow-up trigger* is not yet built. Highest-ROI proactivity feature because it leverages infrastructure Rem already has.

## Related
[[rem/proactivity_knowledge_db/sources/07-memory-driven-proactivity]] [[auto-957850cacb]] [[auto-d3d43164ed]] [[08-consolidation-forgetting-reflection]] [[rem/memory_architecture_knowledge_db/entries/09-companion-memory-failure-modes]] [[auto-97ed003cc5]] [[auto-5bb49c8cd1]] [[auto-780ce6bfba]]
