---
title: Querying & maintaining the Emotion Knowledge DB (vector search)
project: rem
kb: emotion
---

# Querying & maintaining the Emotion Knowledge DB (vector search)

This DB is mirrored into a **Qdrant** vector collection so it's semantically searchable, using the
same embedding stack Rem's memory uses (`nomic-embed-text` on l3e7's 3090, Qdrant on rick).

- **Collection:** `emotion_kb` (Qdrant on rick, `localhost:6333`)
- **Embedding:** `nomic-embed-text` via ollama on l3e7 (`http://192.168.50.85:11434`), 768-dim, cosine
- **Python:** use the existing mem0 venv (has `requests`/stdlib only is fine):
  `~/ai-character/staged/mem0/venv/bin/python`

## Query (semantic search)
```bash
ssh ricksanchez 'bash -ls' <<'EOF'
cd ~/work/emotion_knowledge_db
~/ai-character/staged/mem0/venv/bin/python query.py "how should Rem carry a mood between messages?" 5
EOF
```
Returns the top-K entries by cosine similarity with score, title, category, file, and a snippet.

## Re-ingest (after you append/edit entries)
`ingest.py` is **idempotent** — it recreates the collection and re-embeds every entry listed in
`MANIFEST.json`. So the workflow after adding an entry is: update `MANIFEST.json` + `INDEX.md`, then:
```bash
ssh ricksanchez 'bash -ls' <<'EOF'
cd ~/work/emotion_knowledge_db
~/ai-character/staged/mem0/venv/bin/python ingest.py
EOF
```

## Raw Qdrant check
```bash
curl -s http://localhost:6333/collections/emotion_kb | python3 -m json.tool
```

## Mirror to OneDrive (run from the LAPTOP, not rick)
```bash
scp -r ricksanchez:~/work/emotion_knowledge_db/INDEX.md \
       ricksanchez:~/work/emotion_knowledge_db/SCHEMA.md \
       ricksanchez:~/work/emotion_knowledge_db/entries \
   "/c/Users/m808b/OneDrive/Desktop/Rem_Review/docs/emotion_knowledge_db/"
```

## Notes
- The collection is keyed by entry index (id = position in MANIFEST). Re-ingest is a full refresh, so
  deletions/reorderings are handled automatically — no stale points.
- If you want category-filtered search, add a Qdrant `filter` on `payload.category` in `query.py`.
- mem0's own collections (`rem_z_memory`, `mem0migrations`) are untouched — this is a separate collection.

## Related
[[rem/proactivity_knowledge_db/QUERY]] [[rem/memory_architecture_knowledge_db/QUERY]] [[rem/home_ai_knowledge_db/QUERY]] [[rem/methodology_knowledge_db/QUERY]] [[rem/persona_knowledge_db/QUERY]] [[rem/conversation_knowledge_db/QUERY]] [[rem/brain_testing_knowledge_db/QUERY]] [[rem/vision_knowledge_db/QUERY]]
