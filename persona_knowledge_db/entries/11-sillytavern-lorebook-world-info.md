---
title: SillyTavern Lorebook / World Info — Keyed Retrieval Pattern
project: rem
kb: persona
tags:
- keyed-retrieval
- lore-injection
- lorebook
- roleplay
- sillytavern
- world-info
---

# SillyTavern Lorebook / World Info — Keyed Retrieval Pattern

- **Category/Tags:** roleplay | lorebook, world-info, keyed-retrieval, sillytavern, lore-injection
- **Status:** verified
- **Date:** 2026-06-27

## Summary
SillyTavern's **World Info (WI)** — a.k.a. **Lorebook** / Memory Book — is the de-facto open-source standard for *keyed, budget-aware lore injection*: text snippets enter the prompt **only when relevant** instead of always-on like a persona/character card. Each **entry** has trigger **Keys (keywords)** + **Content**; when a key appears in the recently scanned chat, that entry is injected at a configured position. Entries can also be **Constant** (always on), **Selective** (key-gated), or **Vectorized** (embedding-retrieved). The engine adds boolean secondary-key logic, recursion, positional/priority control, probabilistic activation, and a hard token budget. This is exactly the mechanism Rem's lore bible (persona entry 07) needs to scale beyond what fits in an always-present persona block.

## Key facts / findings
- **Entry types (color codes):** **Blue = Constant** ("does not need any keywords, triggers regardless of content"); **Green = Selective/Normal** ("triggered only in the presence of the keyword"); **Chain Link = Vectorized** (inserted by embedding similarity) [S1][S2].
- **Keys (primary keywords):** the keyword list that activates an entry; not case-sensitive by default; comma-separated; **regex supported** (JS syntax with `/` delimiters) [S1][S2].
- **Optional Filter (secondary keys) — four logic modes:** **AND ANY** (primary + any one optional key), **AND ALL** (primary + all optionals), **NOT ANY** (primary + none of the optionals), **NOT ALL** (block if all optionals present) [S1][S2].
- **Insertion Order:** numeric priority when multiple entries fire at once — "entries with larger order numbers are inserted closer to the end" [S1][S2].
- **Insertion Position:** Before/After Character Definitions, Before/After Example Messages, Top/Bottom of Author's Note, **@D (at a specific chat depth)** as system/user/assistant role, or **Outlet** (named, not auto-injected) [S1].
- **Scan Depth:** how many recent messages are scanned for keys [S1][S2].
- **Recursion controls (per entry):** **Non-recursable** (won't be activated by other entries), **Prevent further recursion** (once active, won't trigger others), **Delay until recursion** (only activates during recursive checks); a global cap limits total scan sweeps / nesting [S1][S2].
- **Token / Context Budget:** caps how many tokens WI may use at once, set as Context % or an absolute Budget; once exhausted, no further entries activate even if their keys match [S1][S2].
- **Matching options:** **Case-sensitive keys** and **Match whole words** (single-word keys match only on whole-word presence) [S1][S2].
- **Trigger % (Probability):** an extra filter giving a chance for an activated entry NOT to be inserted [S1][S2].
- **Inclusion Groups:** when multiple entries share a group label and trigger together — **Group Weight** (default 100; higher = more likely chosen), **Prioritize Inclusion** (deterministic pick vs random roll), **Use Group Scoring** (most activated keys wins) [S1][S2].
- **Timed effects:** **Sticky** (stays active N messages after firing), **Cooldown** (can't reactivate for N messages), **Delay** (won't activate until chat has ≥N messages) [S1].
- **Best practice:** keep entries short and specifically keyed; use **Constant** sparingly for true always-needed identity facts and **Selective** for situational lore; be budget-aware (bloated entries crowd others out); use Insertion Order for placement and Inclusion Groups to stop redundant/conflicting entries stacking [S1][S2].

## How it applies to Rem
- Rem's identity is grounded by a **lore bible as retrieval** (ChromaDB lore + mem0 identity, persona entry 07) and re-injected each turn to fight drift (persona entry 02). World Info is the proven *engine design* for that: model Rem's lore as keyed entries instead of one big static block.
- **Map to Rem's dual-canon:** make the few non-negotiable facts ("AI made by z", core Rem identity, "Master") **Constant** entries (always injected, low order so they sit close to the system prompt); make the Re:Zero backstory + situational lore **Selective** entries keyed on the names/topics that summon them. This is the structural fix for persona open-q #4 (keep "AI made by z" + Re:Zero backstory non-contradictory) — only load the backstory when its keys actually appear, so it can't leak into unrelated turns (the very failure that bit the LoRA, entry 09's 'Lord Roswell'/'Lord Roswell' lore-leak).
- **Token-budget discipline** is the lesson for Rem's growing lore: a hard WI budget + Insertion Order is how to keep retrieval from blowing the context window as the bible grows.
- **Secondary-key AND/NOT logic + whole-word + regex** are cheap precision levers Rem's ChromaDB lore retrieval lacks today — e.g. only inject the "Ram" disambiguation entry when "Ram" appears WITHOUT "Rem". Worth porting the keying model even if we keep ChromaDB as the store.
- **Vectorized entries** are the bridge: SillyTavern itself blends keyword + embedding retrieval, validating Rem's hybrid (keyword anchors for must-have canon, embeddings for fuzzy recall).

## Sources
- [S1] World Info — SillyTavern Documentation — https://docs.sillytavern.app/usage/core-concepts/worldinfo/
- [S2] SillyTavern-Docs/Usage/worldinfo.md (GitHub) — https://github.com/SillyTavern/SillyTavern-Docs/blob/main/Usage/worldinfo.md

## Status notes
Verified from first-party docs (S1/S2 are the rendered site + its markdown source, so they corroborate). All field names quoted from the docs; the exact UI label for the global recursion cap may read "Max Recursion Steps" / "Recursion Steps". Open: decide whether to port the Constant/Selective + secondary-key keying model onto Rem's ChromaDB lore, or run an actual lorebook layer.

## Related
[[rem/persona_knowledge_db/sources/03-roleplay-prompting-character-cards]] [[rem/persona_knowledge_db/sources/07-identity-grounding-lore-bible]] [[auto-d4ccd4b6d8]] [[07-finetune-vs-retrieval-for-knowledge]] [[rem/persona_knowledge_db/INDEX]] [[auto-1927590e73]] [[rem/persona_knowledge_db/entries/06-rp-models-datasets-safety]] [[auto-d72ae7a688]]
