---
title: 'Sources: Persona Consistency & Drift'
project: rem
kb: persona
---

# Sources: Persona Consistency & Drift

- [S1] Examining Identity Drift in Conversations of LLM Agents — https://arxiv.org/abs/2412.00804
- [S2] Persistent Personas? Role-Playing, Instruction Following & Safety in Extended Interactions — https://arxiv.org/pdf/2512.12775
- [S3] Understanding Persona Drift in LLMs (survey/overview) — https://www.emergentmind.com/topics/persona-drift
- [S4] Character.AI — User Personas guide (conversation drift) — https://book.character.ai/character-guide/user-personas
- [S5] Anthropic — Persona Vectors (research post) — https://www.anthropic.com/research/persona-vectors
- [S6] Persona Vectors: Monitoring and Controlling Character Traits — https://arxiv.org/abs/2507.21509
- [internal] memory `companion-arch-research.md`, `mekahime-tech-stack.md`

## Notes
Drift is partly architectural (truncation + recency + no persona-supervision in next-token loss); mitigations = periodic re-injection, persona-conditioned memory, late prompt placement. Persona vectors give a mechanistic monitor (qwen2.5-7B is one of the tested models). Goal/task turns drift faster than chat.

## Related
[[rem/persona_knowledge_db/entries/02-persona-consistency-drift]] [[10-persona-vector-drift-monitoring]] [[rem/persona_knowledge_db/sources/08-multichannel-persona-coherence]] [[rem/proactivity_knowledge_db/sources/07-memory-driven-proactivity]] [[rem/persona_knowledge_db/sources/01-system-prompt-vs-lora-for-persona]] [[rem/persona_knowledge_db/sources/05-character-benchmarks-and-evals]] [[rem/persona_knowledge_db/sources/07-identity-grounding-lore-bible]] [[rem/persona_knowledge_db/sources/06-rp-models-datasets-safety]]
