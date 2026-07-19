#!/usr/bin/env python3
"""Semantic search over experiment_registry_kb: answers "has this been tried?".

Usage:  OLLAMA_URL=http://localhost:11434 python3 query.py "has ORPO been tried" [k] [area]
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reg_common as R


def main():
    if len(sys.argv) < 2:
        print('usage: query.py "question" [top_k] [area]'); sys.exit(1)
    q = sys.argv[1]
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    area = sys.argv[3] if len(sys.argv) > 3 else None
    for hit in R.search(q, k, area):
        p = hit["payload"]
        tag = "DECIDED-Q" if p.get("is_decided_question") else "exp"
        print(f"\n=== {hit['score']:.3f} [{tag}] {p['area']} | {p['experiment']}")
        print(f"    verdict: {p['verdict']}   date: {p.get('date','')}   src: {p.get('source','')}")
        if p.get("result"):
            print(f"    result: {p['result'][:240]}")


if __name__ == "__main__":
    main()
