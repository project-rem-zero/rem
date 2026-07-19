#!/usr/bin/env python3
"""retrieve(query) -> [facts]: semantic search over the staged canon-lore store.

The retrieval layer for Rem's detailed servant/mansion + deeper canon facts.
Same nomic-embed + Qdrant pattern as persona_knowledge_db. NOT wired into the live
brain (that is deferred to go-live); this is the staged, tested retrieval function.

PRECISION GUARD (staging, 2026-07-05):
  * min_score raised to 0.65 (was 0.50): kills adjacent-but-non-answering cards that
    used to leak into keep-out / deep-lore probes (FK1/K02/K04/K05/FK2 no longer get
    answer-material; measured to cost ZERO KNOWS card-coverage -- every expected
    answer-card scores 0.71-0.87, far above 0.65).
  * PHASE-1 FIX (2026-07-06): deep_lore_min LOWERED 0.74 -> 0.66. The four deep-tagged
    cards (water-magic-tiers, gate-mana, divine-protection, curses-mechanics) are ALL
    citizen/servant SELF-knowledge whose OWN probes (S11/C10/C12/C15) are legitimate
    KNOWS probes. At 0.74 the own-probe card was dropped on razor-margin turns (measured:
    S11 "what magic can you use" water-magic@0.688 -> DROPPED -> she wrongly deflected her
    OWN magic). 0.66 lets the on-topic own-probe card surface (S11 0.688, C10 0.872,
    C12 0.841, C15 0.814 all pass) while every measured ADJACENT/keep-out leak stays
    filtered (FK1 divine@0.500/curses@0.551, FC2 divine@0.604, C08 top@0.563 -- all <0.66).
  * deep-lore CLASS FILTER: cards tagged "deep_lore" in MANIFEST.json (the world-
    MECHANIC cards -- spell-tiers, mana/gate, divine-protection, curse-mechanics --
    that the base carve-out marks as deflect-only) must clear a HIGHER bar
    (deep_lore_min=0.74) to be injected. Effect: they inject ONLY when the query is
    squarely on-topic (C12 divine-protection@0.841, C10 gate-mana@0.872,
    C15 curses@0.814 all survive -> KNOWS preserved) and are DROPPED when merely
    adjacent (FK1 divine-protection@0.500, FC2@0.604, S11 tiers@0.688) -> the query
    then deflects / answers from base instead of getting deep-lore material. This is
    the "never injected as [an adjacent] answer -- at most triggers a deflect" rule
    while keeping KNOWS>=0.75.
  Character cards (puck/beatrice/emilia-detail) are NOT tagged deep_lore: their on-
  topic scores are 0.71-0.73 (< 0.74), so tagging them would regress S04/S05/S07
  without fixing any measured failure. Kept as normal min_score cards.

Env: OLLAMA_URL (default http://localhost:11434), QDRANT_URL (default http://localhost:6333).

Programmatic:
    from retrieve import retrieve, build_context
    facts = retrieve("who is Beatrice", k=3)      # min_score/deep_lore_min defaults applied
    ctx   = build_context(facts)

CLI:  python retrieve.py "who is Beatrice" [k]
"""
import json, os, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OLLAMA = os.environ.get("OLLAMA_URL", "http://localhost:11434")
QDRANT = os.environ.get("QDRANT_URL", "http://localhost:6333")
EMBED_MODEL = "nomic-embed-text"

def _manifest():
    return json.load(open(os.path.join(HERE, "MANIFEST.json")))

def _deep_lore_slugs():
    """Slugs tagged deep_lore in the manifest (staging class filter). Read at import
    from MANIFEST.json -- no re-ingest / re-embed needed, vectors are unchanged."""
    try:
        return {e["slug"] for e in _manifest()["entries"] if e.get("deep_lore")}
    except Exception:
        return set()

_DEEP_LORE = _deep_lore_slugs()

def _post(url, payload):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())

def _collection():
    return _manifest()["vector_collection"]

def _embed(text):
    # /api/embed to match ingest exactly (same endpoint => matching vectors)
    out = _post(f"{OLLAMA}/api/embed",
                {"model": EMBED_MODEL, "input": text, "options": {"num_ctx": 2048}})
    return out["embeddings"][0]

def retrieve(query, k=3, min_score=0.65, deep_lore_min=0.66, category=None):
    """Return up to k canon facts most relevant to `query`, each:
    {slug, title, fact, canon, probes, score, deep_lore}. Precision guard:
    a normal card needs score >= min_score; a deep_lore-tagged card needs the
    higher score >= deep_lore_min (so deep-lore only surfaces when squarely on-topic,
    never as adjacent answer-material for a keep-out probe)."""
    vec = _embed(query)
    res = _post(f"{QDRANT}/collections/{_collection()}/points/search",
                {"vector": vec, "limit": max(k, 8), "with_payload": True, **({"filter": {"must": [{"key": "category", "match": {"value": category}}]}} if category else {})})
    out = []
    for hit in res["result"]:
        slug = hit["payload"]["slug"]
        deep = slug in _DEEP_LORE
        thr = deep_lore_min if deep else min_score
        if hit["score"] < thr:
            continue
        p = hit["payload"]
        out.append({"slug": slug, "title": p["title"], "fact": p["fact"],
                    "canon": p["canon"], "probes": p.get("probes", []),
                    "deep_lore": deep, "score": round(hit["score"], 3)})
        if len(out) >= k:
            break
    return out

def build_context(facts):
    """Build an injectable 'surfaced memory' block from retrieved facts. Framed so
    Rem speaks them in-voice, never recites - consistent with the base's world rule."""
    if not facts:
        return ""
    lines = "\n".join(f"- {f['fact']}" for f in facts)
    return ("WHAT COMES BACK TO YOU WHEN ASKED (these are your own memories surfacing - "
            "speak them plainly in your own voice, briefly, never recite like a book, then "
            "return to him):\n" + lines)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('usage: retrieve.py "question" [k]'); sys.exit(1)
    q = sys.argv[1]
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    print(f"[deep_lore tags: {sorted(_DEEP_LORE)}]")
    for f in retrieve(q, k=k, min_score=0.0, deep_lore_min=0.0):
        dl = " *DEEP*" if f["deep_lore"] else ""
        print(f"  {f['score']:.3f}  [{f['canon']}]{dl} {f['title']}  (probes {','.join(f['probes'])})")
        print(f"         {f['fact']}")
