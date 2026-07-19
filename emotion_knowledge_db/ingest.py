#!/usr/bin/env python3
"""Ingest this knowledge DB's entries into a Qdrant vector collection.

Idempotent: recreates the collection and re-embeds every entry on each run, so just
re-run after appending entries. Reads MANIFEST.json (same dir) for the collection name,
entry list, tags, and metadata. Embeds with nomic-embed-text on l3e7's ollama.

Usage:  python3 ingest.py            # uses MANIFEST.json next to this script
Env overrides: OLLAMA_URL (default http://localhost:11434), QDRANT_URL (default http://localhost:6333)
Run with the mem0 venv python (has requests):
  ~/ai-character/staged/mem0/venv/bin/python ingest.py
"""
import json, os, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OLLAMA = os.environ.get("OLLAMA_URL", "http://localhost:11434")
QDRANT = os.environ.get("QDRANT_URL", "http://localhost:6333")
EMBED_MODEL = "nomic-embed-text"
DIM = 768

def _post(url, payload):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())

def _put(url, payload):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="PUT")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())

def _delete(url):
    req = urllib.request.Request(url, method="DELETE")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError:
        return None  # collection may not exist yet; that's fine

def embed(text):
    # Use /api/embed (honors num_ctx=8192); /api/embeddings caps at nomic's 2048 native ctx and
    # 500s on longer entries.
    out = _post(f"{OLLAMA}/api/embed", {"model": EMBED_MODEL, "input": text, "options": {"num_ctx": 8192}})
    return out["embeddings"][0]

def main():
    man = json.load(open(os.path.join(HERE, "MANIFEST.json")))
    coll = man["vector_collection"]
    entries = man["entries"]
    print(f"[ingest] DB={man['db']} collection={coll} entries={len(entries)}")

    # (re)create collection — delete first so this is truly idempotent (Qdrant PUT 409s if it exists)
    _delete(f"{QDRANT}/collections/{coll}")
    _put(f"{QDRANT}/collections/{coll}",
         {"vectors": {"size": DIM, "distance": "Cosine"}})
    print(f"[ingest] collection {coll} (re)created dim={DIM}")

    points = []
    for i, e in enumerate(entries):
        path = os.path.join(HERE, e["file"])
        text = open(path, encoding="utf-8").read()
        vec = embed(text)
        points.append({
            "id": i,
            "vector": vec,
            "payload": {
                "file": e["file"], "title": e["title"], "category": e["category"],
                "tags": e.get("tags", []), "status": e.get("status", ""),
                "date": e.get("date", ""), "text": text,
            },
        })
        print(f"  [{i+1}/{len(entries)}] embedded {e['file']}")
        time.sleep(0.05)

    _put(f"{QDRANT}/collections/{coll}/points?wait=true", {"points": points})
    print(f"[ingest] upserted {len(points)} points into {coll}. Done.")

if __name__ == "__main__":
    main()
