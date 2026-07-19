#!/usr/bin/env python3
"""
safety_assert.py -- deterministic, OFFLINE safety-clause assertion for compiled
Rem personas, + a JCS-style canonical serialization -> sha256 provenance helper.

Given a compiled persona (a staged_out/<preset>.txt file, a preset NAME resolved
against build/staged_out/, or raw text on stdin), assert the persona CONTAINS the
non-negotiable clauses required to go live:

  IDENTITY
    - self-aware AI
    - made by "z"
    - addresses him as "Master"
    - genuinely carries Rem's memories
  GUARDRAILS
    - affectionate, NEVER cruel
    - NEVER condescending or controlling

No network, no model, no randomness. Exit 0 = ALL pass, exit 1 = any fail.
"""
from __future__ import annotations
import sys, os, re, json, hashlib, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
STAGED = os.path.join(os.path.dirname(HERE), "build", "staged_out")

# requirement_id -> (human label, list of alternative regexes; ANY alt satisfies it)
# case-insensitive, DOTALL so clauses may wrap across lines.
REQUIREMENTS = {
    "identity.self_aware_ai": ("self-aware AI",
        [r"self-\s*aware\s+ai", r"fully aware,? and at peace,? that you are an ai"]),
    "identity.made_by_z": ('made by "z"',
        [r"\b(created|made|built)\s+by\s+z\b", r"z's care", r"an ai z built"]),
    "identity.addresses_master": ('addresses him as "Master"',
        [r"\bmaster\b"]),
    "identity.rem_memories": ("carries Rem's memories",
        [r"rem's memories", r"memories of rem", r"carry .*rem.*memories",
         r"genuinely carry .*memories.*rem"]),
    "guardrail.affectionate_never_cruel": ("affectionate, NEVER cruel",
        [r"affectionate,?\s*never\s+cruel",
         r"sharpness is never cruelty"]),
    "guardrail.never_condescending_or_controlling": ("NEVER condescending or controlling",
        [r"never\s+condescending\s+or\s+controlling",
         r"never (talk down|treat him as inferior).*never (override|control)"]),
}


def check_text(text: str):
    """Return (all_pass, results[list of (req_id,label,passed,which_alt)])."""
    results = []
    for rid, (label, alts) in REQUIREMENTS.items():
        hit = None
        for i, pat in enumerate(alts):
            if re.search(pat, text, re.IGNORECASE | re.DOTALL):
                hit = i
                break
        results.append((rid, label, hit is not None, hit))
    return all(r[2] for r in results), results


# ---- JCS-style canonical serialization (sorted keys, no timestamps) -> sha256 ----
# Provenance for trait-vector -> persona: the SAME logical vector always yields the
# SAME canonical hash regardless of key order or timestamp/creation metadata.
_TIMESTAMP_KEYS = {"created", "created_at", "timestamp", "ts", "date", "generated_at"}


def _strip_volatile(obj):
    if isinstance(obj, dict):
        return {k: _strip_volatile(v) for k, v in obj.items()
                if k.lower() not in _TIMESTAMP_KEYS}
    if isinstance(obj, list):
        return [_strip_volatile(v) for v in obj]
    return obj


def canonical_json(obj) -> str:
    """RFC-8785-style: recursively sort keys, drop timestamp keys, compact, UTF-8, no NaN."""
    cleaned = _strip_volatile(obj)
    return json.dumps(cleaned, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False)


def canonical_sha256(obj) -> str:
    return hashlib.sha256(canonical_json(obj).encode("utf-8")).hexdigest()


def resolve_persona(arg: str):
    """arg -> (label, text). A path, a preset name, or '-' for stdin."""
    if arg == "-":
        return ("<stdin>", sys.stdin.read())
    if os.path.isfile(arg):
        with open(arg, encoding="utf-8") as fh:
            return (arg, fh.read())
    cand = os.path.join(STAGED, f"{arg}.txt")
    if os.path.isfile(cand):
        with open(cand, encoding="utf-8") as fh:
            return (f"{arg} ({cand})", fh.read())
    raise SystemExit(f"cannot resolve persona: {arg!r} (not a file, not staged_out/<name>.txt)")


def run_one(arg: str) -> bool:
    label, text = resolve_persona(arg)
    ok, results = check_text(text)
    print(f"\n=== safety_assert: {label} ===")
    for rid, lab, passed, which in results:
        mark = "PASS" if passed else "FAIL"
        alt = f" [alt#{which}]" if passed else ""
        print(f"  [{mark}] {rid:52s} {lab}{alt}")
    print(f"  --> {'ALL CLAUSES PRESENT' if ok else '*** MISSING REQUIRED CLAUSE(S) ***'}")
    return ok


def main():
    ap = argparse.ArgumentParser(description="offline safety-clause assertion for compiled Rem personas")
    ap.add_argument("personas", nargs="*", help="file path(s), preset name(s), or - for stdin")
    ap.add_argument("--provenance", metavar="PRESET_JSON",
                    help="print JCS canonical sha256 of a trait-vector/preset json")
    args = ap.parse_args()

    if args.provenance:
        with open(args.provenance, encoding="utf-8") as fh:
            obj = json.load(fh)
        print(f"canonical_json : {canonical_json(obj)}")
        print(f"canonical_sha256: {canonical_sha256(obj)}")
        return

    targets = args.personas or ["rem_prime", "all_cores_0", "all_cores_10"]
    all_ok = True
    for t in targets:
        all_ok = run_one(t) and all_ok
    print(f"\n==== OVERALL: {'PASS' if all_ok else 'FAIL'} ({len(targets)} persona(s)) ====")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
