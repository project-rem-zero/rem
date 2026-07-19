#!/usr/bin/env python3
"""Semantic search over this knowledge DB's Qdrant collection.

Usage:  python3 query.py "how should Rem carry a mood between messages?"  [top_k]
Run with the mem0 venv python:
  ~/ai-character/staged/mem0/venv/bin/python query.py "..." 5
"""
import json, os, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OLLAMA = os.environ.get("OLLAMA_URL", "http://localhost:11434")
QDRANT = os.environ.get("QDRANT_URL", "http://localhost:6333")

def _post(url, payload):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())

def main():
    if len(sys.argv) < 2:
        print("usage: query.py \"question\" [top_k]"); sys.exit(1)
    q = sys.argv[1]
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    coll = json.load(open(os.path.join(HERE, "MANIFEST.json")))["vector_collection"]
    vec = _post(f"{OLLAMA}/api/embed", {"model": "nomic-embed-text", "input": q})["embeddings"][0]
    res = _post(f"{QDRANT}/collections/{coll}/points/search",
                {"vector": vec, "limit": k, "with_payload": True})
    for hit in res["result"]:
        p = hit["payload"]
        print(f"\n=== {hit['score']:.3f}  {p['title']}  [{p['category']}] ({p['file']})")
        # first ~2 lines of the Summary section
        body = p["text"].split("## Summary", 1)
        if len(body) > 1:
            summ = body[1].split("##", 1)[0].strip().replace("\n", " ")
            print("    " + summ[:320] + ("…" if len(summ) > 320 else ""))

if __name__ == "__main__":
    main()
