---
title: Rem's live memory architecture — the as-built map (internal)
project: rem
kb: memory_architecture
tags:
- as-built
- internal
- mem0
- qdrant
- rem-stack
- taxonomy
---

# Rem's live memory architecture — the as-built map (internal)

- **Category/Tags:** internal | rem-stack, mem0, qdrant, taxonomy, as-built
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
The authoritative snapshot of how Rem's memory is actually wired today (verified by live inspection of rick/l3e7, not just memory notes). This is the reference the rest of this DB maps onto, and it records the contradictions found between the live stack and earlier memory notes.

## Key facts / findings
- **Two-store split**: static Re:Zero **LORE → ChromaDB** (`avatar/lore.py`, `rezero` collection, 1417 chunks, regex-gated, CPU). Everything evolving/episodic/identity → **mem0 over Qdrant** (`rem_z_memory`, 874 points, status green) [internal: mem0/COMPETITIVE_AUDIT.md].
- **6-category taxonomy** (every mem0 point tagged `category`/`source`/`type`): LORE, REM_IDENTITY (5), EPISODIC_WITNESSED (239, gist + presence-confidence tiers), EPISODIC_SPOKEN (595, verbatim, `infer=False`), PERSONA (21), NOW_AI (13, grows live via `remember()`) [internal: mem0/MEMORY_TAXONOMY.md][internal: MEMORY/companion-arch-research.md].
- **Models**: mem0 LLM = qwen2.5:7b-instruct + embedder nomic-embed-text (768-dim), both on **l3e7's 3090** (http://192.168.50.85:11434); Qdrant on **rick** (localhost:6333). Recall ~40ms [internal: mem0/COMPETITIVE_AUDIT.md].
- **Wiring**: mem0 sidecar :9899 (/recall /remember), systemd `rem-mem0.service`; integrated into OLV `basic_memory_agent.py::chat_with_memory` — recall folds into the system prompt before the LLM, remember fires at the end of each branch. Brain = qwen3:14b (`keep_alive:-1`), persona prompt-only via `rem-persona-v2-live.txt` [internal: mem0/COMPETITIVE_AUDIT.md].
- **Recall behavior**: default = single dense vector search over all of user z's points (categories 2-6 blended by similarity) + regex-gated ChromaDB lore; optional Qdrant payload filter for category-biased recall [internal: mem0/MEMORY_TAXONOMY.md].
- **Validated quality**: ~93-95% spoken coherent, ~87% witnessed presence-correct, lore ~100%; learn→store→recall loop verified live (taught "Rust/works late" → recalled seconds later) [internal: mem0/COMPETITIVE_AUDIT.md].

## How it applies to Rem
- This is the live system; treat it as read-only reference. The DECISIONS_BRIEF and COMPETITIVE_AUDIT live in `~/ai-character/staged/mem0/`.
- Known contradiction to fix in the notes: a `mekahime-tech-stack` note implies her fine-tune is the live brain — it is NOT; live brain is generic qwen3:14b with a prompt persona. The persona-LoRA work (entry 07) is genuinely outstanding [internal: mem0/COMPETITIVE_AUDIT.md].
- Open quality items from the audit: delete/re-attribute the 31 flagged witnessed presence-error points; add a presence-gate at mining time; consider temporal edges later. Memory pillar is rated LOW severity (Rem leads typical builds) [internal: mem0/COMPETITIVE_AUDIT.md].
- Backups: Qdrant snapshots in `~/ai-character/staged/mem0/backups/` (`rem_z_memory_latest.snapshot`). Direct-ops config documented in companion-arch-research.md.

## Sources
- [internal: COMPETITIVE_AUDIT.md] ~/ai-character/staged/mem0/COMPETITIVE_AUDIT.md (live-verified as-built, 2026-06-27)
- [internal: MEMORY_TAXONOMY.md] ~/ai-character/staged/mem0/MEMORY_TAXONOMY.md
- [internal: MEMORY/companion-arch-research.md] local memory note (taxonomy, capstone, wiring gotchas)
- [internal: MEMORY/mekahime-tech-stack.md] local memory note (brain identity contradiction)

## Status notes
Adopted/as-built. Confidence HIGH (live inspection). This entry is distinct from the live store itself — it documents the DESIGN; do not edit live config from this DB.

## Related
[[02-mem0-deep-dive]] [[10-internal-rem-stack]] [[rem/conversation_knowledge_db/entries/10-rem-live-conversation-stack]] [[rem/memory_architecture_knowledge_db/INDEX]] [[09-rem-live-emotion-stack]] [[rem/memory_architecture_knowledge_db/QUERY]] [[rem/conversation_knowledge_db/sources/10-rem-live-conversation-stack]] [[MEMORY_AUDIT_REORG]]
