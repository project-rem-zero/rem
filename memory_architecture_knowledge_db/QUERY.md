---
title: Querying & maintaining the Rem Memory Architecture Knowledge DB (vector search)
project: rem
kb: memory_architecture
---

# Querying & maintaining the Rem Memory Architecture Knowledge DB (vector search)

This DB is mirrored into a **Qdrant** vector collection so it's semantically searchable, using the
same embedding stack Rem's memory uses (`nomic-embed-text` on l3e7's 3090, Qdrant on rick).

- **Collection:** `memory_architecture_kb` (Qdrant on rick, `localhost:6333`)
- **Embedding:** `nomic-embed-text` via ollama on l3e7 (`http://192.168.50.85:11434`), 768-dim, cosine
- **Python:** use the existing mem0 venv: `~/ai-character/staged/mem0/venv/bin/python`

## Query (semantic search)
```bash
ssh ricksanchez 'bash -ls' <<'EOF'
cd ~/work/memory_architecture_knowledge_db
~/ai-character/staged/mem0/venv/bin/python query.py "your question here" 5
EOF
```

## Re-ingest (after you append/edit entries)
`ingest.py` is **idempotent** — it recreates the collection and re-embeds every entry in
`MANIFEST.json`. Workflow: update `MANIFEST.json` + `INDEX.md`, then:
```bash
ssh ricksanchez 'bash -ls' <<'EOF'
cd ~/work/memory_architecture_knowledge_db
~/ai-character/staged/mem0/venv/bin/python ingest.py
EOF
```

## Raw Qdrant check
```bash
curl -s http://localhost:6333/collections/memory_architecture_kb | python3 -m json.tool
```

## Mirror to OneDrive (run from the LAPTOP)
```bash
scp -r ricksanchez:~/work/memory_architecture_knowledge_db/INDEX.md \
       ricksanchez:~/work/memory_architecture_knowledge_db/SCHEMA.md \
       ricksanchez:~/work/memory_architecture_knowledge_db/entries \
   "/c/Users/m808b/OneDrive/Desktop/Rem_Review/docs/memory_architecture_knowledge_db/"
```

## Notes
- Collection keyed by entry index (id = position in MANIFEST). Re-ingest is a full refresh — no stale points.
- mem0's own collections (`rem_z_memory`, `mem0migrations`) are untouched — this is a separate collection.

## Related
[[rem/methodology_knowledge_db/QUERY]] [[rem/home_ai_knowledge_db/QUERY]] [[rem/proactivity_knowledge_db/QUERY]] [[rem/conversation_knowledge_db/QUERY]] [[rem/vision_knowledge_db/QUERY]] [[rem/persona_knowledge_db/QUERY]] [[rem/emotion_knowledge_db/QUERY]] [[rem/facetime_companion_knowledge_db/QUERY]]
