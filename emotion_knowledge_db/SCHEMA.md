---
title: SCHEMA — Emotion Knowledge DB
project: rem
kb: emotion
tags:
- one-category
- tag1
- tag2
- tag3
---

# SCHEMA — Emotion Knowledge DB

This DB is **append-friendly**. One topic = one markdown file in `entries/`. Every entry follows
the template below so the DB stays consistent and machine-ingestable (see `MANIFEST.json`).

## Entry template

Copy this into a new `entries/<slug>.md` and fill every field. Keep the `## ` headings exact —
the vector-ingest script (`ingest.py`) and `MANIFEST.json` rely on them.

```markdown
# <Title>

- **Category/Tags:** <one category> | tag1, tag2, tag3
- **Status:** verified | evaluate | adopted | rejected
- **Date:** YYYY-MM-DD

## Summary
One short paragraph: what this is and why it matters for Rem.

## Key facts / findings
- Bullet points. Cite inline where a number/claim comes from a source (e.g. "[S3]").
- Prefer measured numbers over impressions.

## How it applies to Rem
- Concrete: what we do / should do / rejected, and why. Reference live components by path.

## Sources
- [S1] Title — URL
- [S2] Title — URL

## Status notes
Optional: open questions, what to revisit, confidence.
```

## Field meanings

| Field | Meaning |
|---|---|
| **Title** | Human title (becomes the INDEX line + MANIFEST `title`). |
| **Category/Tags** | First token before `|` = single category (perception, affect-model, tts, avatar, project, internal). After `|` = free tags. |
| **Status** | `verified` (externally sourced/confirmed) · `evaluate` (candidate, not decided) · `adopted` (live in Rem) · `rejected` (tried/considered, ruled out). |
| **Date** | Date created or last materially updated. |
| **Sources** | Real URLs only. Important citations also get a note file in `sources/`. |

## How to ADD a new entry (procedure)

1. `ssh ricksanchez` → `cd ~/work/emotion_knowledge_db`.
2. Create `entries/<slug>.md` from the template above. Use a short kebab-case slug.
3. For any important citation, add a short note in `sources/<slug>.md` (title, URL, key takeaways).
4. Add a one-line row to `INDEX.md`:  `- [Title](entries/<slug>.md) — hook  [tag1, tag2]`.
5. Add an object to `MANIFEST.json` (`file`, `title`, `category`, `tags`, `status`, `date`).
6. Re-ingest into the vector collection so it's queryable:
   `./venv-or-mem0-python ingest.py`  (see `QUERY.md` — it is idempotent, re-embeds all entries).
7. Refresh the OneDrive browse copy (scp `INDEX.md`, `SCHEMA.md`, `entries/` to the Desktop path —
   see `QUERY.md` "Mirror to OneDrive").

**Rules:** append, don't rewrite history; date everything; every external claim cites a real URL;
keep one topic per file so vector chunks stay coherent.

## Related
[[rem/persona_knowledge_db/SCHEMA]] [[rem/memory_architecture_knowledge_db/SCHEMA]] [[rem/proactivity_knowledge_db/SCHEMA]] [[rem/vision_knowledge_db/SCHEMA]] [[rem/conversation_knowledge_db/SCHEMA]] [[rem/home_ai_knowledge_db/SCHEMA]] [[rem/methodology_knowledge_db/SCHEMA]] [[rem/facetime_companion_knowledge_db/SCHEMA]]
