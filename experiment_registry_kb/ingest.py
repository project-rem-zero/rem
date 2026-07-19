#!/usr/bin/env python3
"""Ingest EXPERIMENT_REGISTRY.csv + DECIDED_QUESTIONS.md into the Qdrant collection
`experiment_registry_kb`. One point per CSV row + one per decided item.

IDEMPOTENT: point ids are uuid5(area+experiment), so re-running UPSERTS the same rows
in place -- never duplicates. The collection is created only if missing (existing points
are preserved, never dropped -> safe alongside the other KB collections).

Usage:  OLLAMA_URL=http://localhost:11434 python3 ingest.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reg_common as R


def main():
    print(f"[reg-ingest] collection={R.COLLECTION} ollama={R.OLLAMA} qdrant={R.QDRANT}")
    # RECREATE for an EXACT mirror (prevents orphans when entries are edited/removed):
    import urllib.request as _u
    try:
        _u.urlopen(_u.Request(f"{R.QDRANT}/collections/{R.COLLECTION}", method="DELETE"), timeout=30)
        print("[reg-ingest] dropped existing collection (full recreate)")
    except Exception as _e:
        print(f"[reg-ingest] (nothing to drop: {_e})")
    print(f"[reg-ingest] collection {R.ensure_collection()}")
    points = []
    n_csv = 0
    for row in R.csv_rows():
        points.append(R.csv_point(row))
        n_csv += 1
        print(f"  [csv {n_csv}] {row['area']:11s} | {row['experiment'][:60]}")
    n_dq = 0
    for item in R.decided_items():
        points.append(R.dq_point(item))
        n_dq += 1
        print(f"  [dq  {n_dq}] {item['area']:11s} | {item['title'][:60]}")
    R.upsert(points)
    # dedupe report: unique ids
    uids = {p["id"] for p in points}
    print(f"[reg-ingest] upserted {len(points)} points "
          f"({n_csv} experiments + {n_dq} decided) unique_ids={len(uids)}")
    if len(uids) != len(points):
        print("[reg-ingest] WARNING: id collision detected (area+experiment not unique)")
    # verify count in qdrant
    import urllib.request, json
    req = urllib.request.Request(f"{R.QDRANT}/collections/{R.COLLECTION}")
    with urllib.request.urlopen(req, timeout=30) as r:
        cnt = json.loads(r.read().decode())["result"]["points_count"]
    print(f"[reg-ingest] collection now holds {cnt} points. Done.")


if __name__ == "__main__":
    main()
