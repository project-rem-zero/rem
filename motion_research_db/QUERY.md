---
title: Querying & maintaining Rem Motion Research DB (vector search)
project: rem
kb: motion_research
---

# Querying & maintaining Rem Motion Research DB (vector search)

- **Collection:** `motion_kb` (Qdrant on rick, `localhost:6333`)
- **Embedding:** `nomic-embed-text` via ollama on l3e7 (`http://192.168.50.85:11434`), 768-dim, cosine
- **Python:** `~/ai-character/staged/mem0/venv/bin/python`

## Query
```bash
ssh ricksanchez 'bash -ls' <<'EOF'
cd ~/work/motion_research_db
~/ai-character/staged/mem0/venv/bin/python query.py "your question here" 5
EOF
```

## Re-ingest (idempotent; recreates the collection from MANIFEST.json)
```bash
ssh ricksanchez 'bash -ls' <<'EOF'
cd ~/work/motion_research_db
~/ai-character/staged/mem0/venv/bin/python ingest.py
EOF
```

## Raw check
```bash
curl -s http://localhost:6333/collections/motion_kb | python3 -m json.tool
```

## Related
[[rem/voice_training_db/QUERY]] [[rem/proactivity_knowledge_db/QUERY]] [[rem/vision_knowledge_db/QUERY]] [[rem/home_ai_knowledge_db/QUERY]] [[rem/methodology_knowledge_db/QUERY]] [[rem/memory_architecture_knowledge_db/QUERY]] [[rem/conversation_knowledge_db/QUERY]] [[rem/persona_knowledge_db/QUERY]]
