#!/usr/bin/env python3
"""Ingest the canon-lore cards into a Qdrant vector collection (nomic-embed).

Reuses the persona_knowledge_db pattern. Idempotent: recreates the collection and
re-embeds every card each run. Embeds title+keys+fact (retrieval signal) and stores
the speakable `fact` in the payload for injection.

Env: OLLAMA_URL (default http://localhost:11434  <- rick, per task),
     QDRANT_URL (default http://localhost:6333).
Run:  ~/ai-character/staged/mem0/venv/bin/python lore_ingest.py
"""
import json, os, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
OLLAMA = os.environ.get("OLLAMA_URL", "http://localhost:11434")
QDRANT = os.environ.get("QDRANT_URL", "http://localhost:6333")
EMBED_MODEL = "nomic-embed-text"
DIM = 768

def _req(url, payload=None, method="POST"):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        if method == "DELETE":
            return None
        raise

def embed(text):
    out = _req(f"{OLLAMA}/api/embed",
               {"model": EMBED_MODEL, "input": text, "options": {"num_ctx": 2048}})
    return out["embeddings"][0]

def main():
    man = json.load(open(os.path.join(HERE, "MANIFEST.json")))
    coll = man["vector_collection"]
    entries = man["entries"]
    print(f"[ingest] collection={coll} entries={len(entries)} ollama={OLLAMA}")

    _req(f"{QDRANT}/collections/{coll}", method="DELETE")
    _req(f"{QDRANT}/collections/{coll}",
         {"vectors": {"size": DIM, "distance": "Cosine"}}, method="PUT")
    print(f"[ingest] collection {coll} (re)created dim={DIM}")

    points = []
    for i, e in enumerate(entries):
        text = open(os.path.join(HERE, e["file"]), encoding="utf-8").read()
        # embed the retrieval signal: title + keys + fact
        sig = f"{e['title']}. keys: {e['keys']}. {e['fact']}"
        vec = embed(sig)
        points.append({"id": i, "vector": vec, "payload": {
            "slug": e["slug"], "title": e["title"], "canon": e["canon"],
            "probes": e["probes"], "keys": e["keys"], "fact": e["fact"],
            "file": e["file"], "text": text}})
        print(f"  [{i+1}/{len(entries)}] embedded {e['slug']}")
        time.sleep(0.03)

    _req(f"{QDRANT}/collections/{coll}/points?wait=true", {"points": points}, method="PUT")
    print(f"[ingest] upserted {len(points)} points into {coll}. Done.")

if __name__ == "__main__":
    main()
