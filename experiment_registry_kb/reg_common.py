#!/usr/bin/env python3
"""Shared helpers for the experiment_registry_kb integration system.

SSOT: rick ~/work/ is the single writable MASTER. This module reads the two master
ledgers (EXPERIMENT_REGISTRY.csv + DECIDED_QUESTIONS.md) and turns each row / decided
item into a Qdrant point with an IDEMPOTENT content-hash id (uuid5 of area+experiment)
so re-ingest UPSERTS instead of duplicating.

Embeds with nomic-embed-text. Default OLLAMA_URL is rick-local (localhost:11434) so it
never depends on l3e7 being up and does not disturb live REM (light embed only).
"""
import csv, json, os, re, uuid, urllib.request, urllib.error

WORK = os.environ.get("REM_WORK", os.path.expanduser("~/work"))
OLLAMA = os.environ.get("OLLAMA_URL", "http://localhost:11434")
QDRANT = os.environ.get("QDRANT_URL", "http://localhost:6333")
COLLECTION = "experiment_registry_kb"
EMBED_MODEL = "nomic-embed-text"
DIM = 768
NS = uuid.UUID("6f1e2d3c-0000-4000-8000-000000000001")  # fixed namespace for stable ids

CSV_PATH = os.path.join(WORK, "EXPERIMENT_REGISTRY.csv")
DQ_PATH = os.path.join(WORK, "DECIDED_QUESTIONS.md")
RR_PATH = os.path.join(WORK, "RESEARCH_REGISTRY.md")


def _post(url, payload, timeout=120):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data,
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def _put(url, payload, timeout=120):
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data,
                                 headers={"Content-Type": "application/json"}, method="PUT")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def embed(text):
    out = _post(f"{OLLAMA}/api/embed",
                {"model": EMBED_MODEL, "input": text, "options": {"num_ctx": 8192}})
    return out["embeddings"][0]


def point_id(area, experiment):
    return str(uuid.uuid5(NS, f"{(area or '').strip().lower()}||{(experiment or '').strip().lower()}"))


def collection_exists():
    try:
        req = urllib.request.Request(f"{QDRANT}/collections/{COLLECTION}", method="GET")
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode()).get("status") == "ok"
    except urllib.error.HTTPError:
        return False


def ensure_collection():
    if not collection_exists():
        _put(f"{QDRANT}/collections/{COLLECTION}",
             {"vectors": {"size": DIM, "distance": "Cosine"}})
        return "created"
    return "exists"


def embed_text_for_csv(row):
    return (f"area: {row['area']}\nexperiment: {row['experiment']}\n"
            f"hypothesis: {row['hypothesis']}\nresult: {row['result']}\n"
            f"verdict: {row['verdict']}\nsource: {row['where_detailed']}")


def csv_rows():
    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row = {k: (v or "").strip() for k, v in row.items()}
            if not row.get("experiment"):
                continue
            yield row


def csv_point(row):
    return {
        "id": point_id(row["area"], row["experiment"]),
        "vector": embed(embed_text_for_csv(row)),
        "payload": {
            "date": row.get("date", ""),
            "area": row.get("area", ""),
            "experiment": row.get("experiment", ""),
            "hypothesis": row.get("hypothesis", ""),
            "result": row.get("result", ""),
            "verdict": row.get("verdict", ""),
            "source": row.get("where_detailed", ""),
            "is_decided_question": False,
            "record_type": "experiment",
            "text": embed_text_for_csv(row),
        },
    }


# ---- DECIDED_QUESTIONS.md parsing ----------------------------------------
_AREA_MAP = {
    "BRAIN": "brain", "VOICE": "voice", "BACKDROP / AVATAR": "backdrop",
    "BACKDROP": "backdrop", "AVATAR": "backdrop",
    "VISION / MEMORY (settled rejections worth not re-testing)": "vision",
    "VISION / MEMORY": "vision", "VISION": "vision", "MEMORY": "memory",
}


def _norm_area(section):
    section = section.strip()
    return _AREA_MAP.get(section.upper(), _AREA_MAP.get(section, section.split()[0].lower()))


def decided_items():
    if not os.path.exists(DQ_PATH):
        return
    text = open(DQ_PATH, encoding="utf-8").read()
    # split into sections by "### AREA"
    parts = re.split(r"^###\s+(.+)$", text, flags=re.MULTILINE)
    # parts[0] = preamble, then alternating (header, body)
    for i in range(1, len(parts), 2):
        section = parts[i].strip()
        body = parts[i + 1]
        area = _norm_area(section)
        # items begin with "N. " at line start
        items = re.split(r"^\s*(\d+)\.\s+", body, flags=re.MULTILINE)
        for j in range(1, len(items), 2):
            num = items[j]
            content = items[j + 1].strip()
            content = content.split("\n---")[0].strip()
            if not content:
                continue
            m = re.match(r"\*\*(.+?)\*\*", content, flags=re.DOTALL)
            title = (m.group(1) if m else content.split("\n")[0])[:200].strip()
            yield {
                "area": area, "section": section, "num": num,
                "title": title, "text": content,
            }


def dq_point(item):
    exp = f"DECIDED #{item['num']} ({item['section']}): {item['title']}"
    body = f"area: {item['area']}\nDECIDED QUESTION: {item['title']}\n{item['text']}"
    return {
        "id": point_id(item["area"], exp),
        "vector": embed(body),
        "payload": {
            "date": "",
            "area": item["area"],
            "experiment": exp,
            "hypothesis": "",
            "result": item["text"][:1000],
            "verdict": "DECIDED",
            "source": f"DECIDED_QUESTIONS.md :: {item['section']} #{item['num']}",
            "is_decided_question": True,
            "record_type": "decided_question",
            "text": body,
        },
    }


def upsert(points):
    _put(f"{QDRANT}/collections/{COLLECTION}/points?wait=true", {"points": points})


def search(query, k=6, area=None):
    vec = embed(query)
    body = {"vector": vec, "limit": k, "with_payload": True}
    if area:
        body["filter"] = {"should": [
            {"key": "area", "match": {"value": area}},
        ]}
    res = _post(f"{QDRANT}/collections/{COLLECTION}/points/search", body)
    return res.get("result", [])
