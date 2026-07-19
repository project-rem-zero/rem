---
title: SCHEMA — Rem Motion Research DB
project: rem
kb: motion_research
tags:
- one-category
- tag1
- tag2
---

# SCHEMA — Rem Motion Research DB

This store predates the standard knowledge-DB format; it has been **wrapped, not rewritten**.
The existing free-form findings under `findings/`, `recipes/`, `metrics-reference/` are kept as-is
and enumerated in `MANIFEST.json` so they are vector-ingestable into Qdrant (`motion_kb`).

## Adding NEW entries (standard format)
New topics should follow the house template (one topic per `entries/<slug>.md`):

```markdown
# <Title>

- **Category/Tags:** <one category> | tag1, tag2
- **Status:** verified | evaluate | adopted | rejected
- **Date:** YYYY-MM-DD

## Summary
## Key facts / findings
## How it applies to Rem
## Sources
```
Then add the file to `MANIFEST.json` (`file`,`title`,`category`,`tags`,`status`,`date`) and re-ingest
(`QUERY.md`). The legacy findings remain enumerated alongside new entries.

## TODO (documented normalization remainder)
- Legacy findings are enumerated but not reformatted to the per-field template; they still embed/query
  fine. Reformat opportunistically when a finding is next edited.
- Non-`.md` artifacts (`.json` eval dumps, `.csv` sources, `.mp3`/audio) are intentionally NOT ingested
  (kept as raw data); add a short `.md` writeup if a dataset deserves to be queryable.

## Related
[[rem/voice_training_db/SCHEMA]] [[rem/proactivity_knowledge_db/SCHEMA]] [[rem/memory_architecture_knowledge_db/SCHEMA]] [[rem/vision_knowledge_db/SCHEMA]] [[rem/conversation_knowledge_db/SCHEMA]] [[rem/methodology_knowledge_db/SCHEMA]] [[rem/persona_knowledge_db/SCHEMA]] [[rem/home_ai_knowledge_db/SCHEMA]]
