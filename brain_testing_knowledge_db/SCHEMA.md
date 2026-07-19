---
title: SCHEMA — Brain-Testing Knowledge DB
project: rem
kb: brain_testing
tags:
- one-category
- tag1
- tag2
- tag3
---

# SCHEMA — Brain-Testing Knowledge DB

This DB is **append-friendly**. One topic = one markdown file in `entries/`. Every entry follows the
template below so the DB stays consistent and machine-ingestable (see `MANIFEST.json`). "Brain
testing" = evaluating Rem's LLM/persona: how to judge it, with what method, and how to know a result
is real.

## Entry template

Copy into a new `entries/<slug>.md` and fill every field. Keep the `## ` headings exact — `ingest.py`
and `MANIFEST.json` rely on them.

```markdown
# <Title>

- **Category/Tags:** <one category> | tag1, tag2, tag3
- **Status:** verified | evaluate | adopted | rejected
- **Date:** YYYY-MM-DD

## Summary
One short paragraph: what this is and why it matters for evaluating Rem.

## Key facts / findings
- Bullet points. Cite inline (e.g. "[S2]").
- Prefer the method/number that is actually actionable for a single-user companion eval.

## How it applies to Rem
- Concrete: how this changes how we test Rem's brain/persona; what to do / avoid.

## Sources
- [S1] Title — URL

## Status notes
Optional: open questions, confidence.
```

## Field meanings

| Field | Meaning |
|---|---|
| **Title** | Human title (→ INDEX line + MANIFEST `title`). |
| **Category/Tags** | First token before `|` = single category (judge, bias, protocol, benchmark, agreement, statistics, decoding, rubric, internal). After `|` = free tags. |
| **Status** | `verified` (sourced/confirmed) · `evaluate` (candidate method) · `adopted` (used in our eval harness) · `rejected` (ruled out). |
| **Date** | Created or last materially updated. |
| **Sources** | Real URLs only; important ones also get a note in `sources/`. |

## How to ADD a new entry (procedure)

1. `ssh ricksanchez` → `cd ~/work/brain_testing_knowledge_db`.
2. Create `entries/<slug>.md` from the template.
3. Note important citations in `sources/<slug>.md`.
4. Add a one-line row to `INDEX.md`: `- [Title](entries/<slug>.md) — hook  [tags]`.
5. Add an object to `MANIFEST.json` (`file`, `title`, `category`, `tags`, `status`, `date`).
6. Re-ingest: `~/ai-character/staged/mem0/venv/bin/python ingest.py` (idempotent; see `QUERY.md`).
7. Refresh the OneDrive browse copy (see `QUERY.md` "Mirror to OneDrive").

**Rules:** append, don't rewrite; date everything; every external claim cites a real URL; one topic
per file.

## Related
[[rem/proactivity_knowledge_db/SCHEMA]] [[rem/persona_knowledge_db/SCHEMA]] [[rem/vision_knowledge_db/SCHEMA]] [[rem/memory_architecture_knowledge_db/SCHEMA]] [[rem/home_ai_knowledge_db/SCHEMA]] [[rem/emotion_knowledge_db/SCHEMA]] [[rem/conversation_knowledge_db/SCHEMA]] [[rem/methodology_knowledge_db/SCHEMA]]
