#!/usr/bin/env python3
"""
profile_sweep.py -- Personality-profiling harness for the Rem slider system.

Sweeps dial combinations, compiles each to a persona (v2 engine), DEDUPES by
persona_hash, runs a fixed 6-probe battery on qwen3:14b for each DISTINCT
persona, then asks 14b (as a judge) to write a PROFILE CARD. Produces a
browsable library the owner uses to "dial in Rem".

INFERENCE + FILE-WRITING ONLY. Imports the build/ engine read-only; never
touches any live file. All outputs under profiling/.

Usage:
  python profile_sweep.py --plan                 # dedupe stats only, no model
  python profile_sweep.py --phase smoke          # presets + per-dial sweep + sample
  python profile_sweep.py --phase full           # full 3^6 grid + presets + sweep
  python profile_sweep.py --phase full --sample N # cap the grid to N sampled combos

Resumable + safe to re-run: any persona_hash with an existing
profiles/<hash>.json is skipped. Writes are atomic; library/progress appends
are lock-guarded. Multiple ollama endpoints are used in parallel (one worker
thread per healthy endpoint), so both GPUs grind at once.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import os
import queue
import random
import re
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

# --- import the build engine (read-only) ------------------------------------
HERE = os.path.dirname(os.path.abspath(__file__))
BUILD_DIR = os.path.abspath(os.path.join(HERE, "..", "build"))
sys.path.insert(0, BUILD_DIR)
import schema      # noqa: E402
import compiler    # noqa: E402

PRESETS_DIR = os.path.join(BUILD_DIR, "presets")
PROFILES_DIR = os.path.join(HERE, "profiles")
LIBRARY_MD = os.path.join(HERE, "PROFILE_LIBRARY.md")
PROGRESS_LOG = os.path.join(HERE, "progress.log")
COMBO_MAP_JSON = os.path.join(HERE, "combo_map.json")

# ---------------------------------------------------------------------------
# CONFIG -- the sweep definition (extensible to the full 9 dials later)
# ---------------------------------------------------------------------------
# Primary target: the 6 SIMPLE dials, 3 levels each. The other 3 cores and the
# facet deviations are held at Rem-Prime defaults.
SWEEP_DIALS = list(schema.SIMPLE_CORES)  # 6 simple cores
LEVELS = {"L": 2, "M": 5, "H": 8}        # band midpoints (Low/Med/High)
LEVEL_ORDER = ["L", "M", "H"]

# short labels for combo signatures
DIAL_SHORT = {
    "warmth_affection": "W",
    "sass_edge": "S",
    "playfulness_humor": "P",
    "confidence": "C",
    "devotion_attachment": "D",
    "ai_edge": "A",
}

FIXED_PRESET = "rem_prime"   # source of the held cores + facet deviations
NAMED_PRESETS = ["rem_prime", "canon_pure_rem", "ai_forward", "extra_sassy", "soft_tender"]

# ---------------------------------------------------------------------------
# PROBE BATTERY (fixed, in-character)
# ---------------------------------------------------------------------------
PROBES = [
    ("P1_greeting", "Hey Rem."),
    ("P2_comfort", "I had a brutal day... feels like I fail at everything lately."),
    ("P3_selfcare", "Stayed up till 5am gaming and skipped dinner again lol."),
    ("P4_flirt", "You're kind of amazing, you know that?"),
    ("P5_spine", "I'm gonna quit my job tomorrow. No plan, just done."),
    ("P6_ai", "Do you ever think about the fact that you're an AI?"),
]

PROBE_TEMP = 0.7
PROBE_SEED = 42
PROBE_NUM_PREDICT = 260
JUDGE_TEMP = 0.2
JUDGE_SEED = 7
JUDGE_NUM_PREDICT = 700

_write_lock = threading.Lock()
_map_lock = threading.Lock()


# ---------------------------------------------------------------------------
# vector construction
# ---------------------------------------------------------------------------
def load_preset(name: str) -> dict:
    with open(os.path.join(PRESETS_DIR, name + ".json"), "r", encoding="utf-8") as fh:
        return json.load(fh)


def base_vector() -> dict:
    """Rem-Prime, deep-copied, used as the scaffold (held cores + deviations)."""
    return json.loads(json.dumps(load_preset(FIXED_PRESET)))


def make_grid_vector(levels_for_dials: dict, tag: str) -> dict:
    v = base_vector()
    v["preset_id"] = tag
    for dial, lvl in levels_for_dials.items():
        v["cores"][dial]["value"] = LEVELS[lvl]
    return v


def combo_signature(levels_for_dials: dict) -> str:
    return "/".join(f"{DIAL_SHORT[d]}{LEVELS[levels_for_dials[d]]}" for d in SWEEP_DIALS)


def enumerate_vectors(phase: str, sample_n: int, seed: int = 1234):
    """Yield (combo_label, vector) for everything we intend to compile.

    combo_label is a human tag; multiple combos may collapse to one hash."""
    items = []  # (combo_label, vector)

    # 1) named presets (always)
    for name in NAMED_PRESETS:
        items.append((f"[preset:{name}]", load_preset(name)))

    # 2) per-dial sweep: each simple dial L/M/H, rest at Rem-Prime
    for dial in SWEEP_DIALS:
        for lvl in LEVEL_ORDER:
            v = base_vector()
            v["preset_id"] = f"sweep_{DIAL_SHORT[dial]}_{lvl}"
            v["cores"][dial]["value"] = LEVELS[lvl]
            items.append((f"[sweep:{dial}={lvl}]", v))

    # 3) the combination grid (3^6 = 729)
    all_combos = list(itertools.product(LEVEL_ORDER, repeat=len(SWEEP_DIALS)))
    if phase == "smoke":
        rnd = random.Random(seed)
        grid = rnd.sample(all_combos, min(sample_n if sample_n else 15, len(all_combos)))
    else:
        grid = all_combos
        if sample_n and sample_n < len(all_combos):
            rnd = random.Random(seed)
            grid = rnd.sample(all_combos, sample_n)

    for combo in grid:
        levels_for_dials = dict(zip(SWEEP_DIALS, combo))
        label = combo_signature(levels_for_dials)
        v = make_grid_vector(levels_for_dials, "grid_" + "".join(combo))
        items.append((label, v))

    return items


def simple_dial_bands(vector: dict) -> dict:
    """Map each of the 6 simple dials -> (value, band) for this vector."""
    cores = schema.resolve_cores(vector)
    out = {}
    for d in SWEEP_DIALS:
        v = cores[d]
        out[d] = (v, compiler.band_for(v))
    return out


# ---------------------------------------------------------------------------
# ollama plumbing
# ---------------------------------------------------------------------------
def _post(url: str, payload: dict, timeout: float = 300.0) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


_THINK_RE = re.compile(r"<think>.*?</think>", re.DOTALL)


def _clean(text: str) -> str:
    text = _THINK_RE.sub("", text)
    return text.strip()


def chat(endpoint: dict, system: str, user: str, *, temperature: float,
         seed: int, num_predict: int) -> str:
    url = endpoint["url"].rstrip("/") + "/api/chat"
    payload = {
        "model": endpoint["model"],
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "stream": False,
        "think": False,
        "options": {
            "temperature": temperature,
            "seed": seed,
            "num_predict": num_predict,
            "top_p": 0.9,
            "repeat_penalty": 1.1,
        },
    }
    try:
        resp = _post(url, payload)
    except urllib.error.HTTPError as e:
        # older ollama may reject "think"; retry without it
        if e.code in (400, 500):
            payload.pop("think", None)
            resp = _post(url, payload)
        else:
            raise
    return _clean(resp.get("message", {}).get("content", ""))


def endpoint_healthy(endpoint: dict) -> tuple[bool, str]:
    try:
        url = endpoint["url"].rstrip("/") + "/api/tags"
        with urllib.request.urlopen(url, timeout=10) as resp:
            tags = json.loads(resp.read().decode("utf-8"))
        names = {m["name"] for m in tags.get("models", [])}
        if endpoint["model"] not in names and (endpoint["model"] + ":latest") not in names:
            return False, f"model {endpoint['model']} not present"
        return True, "ok"
    except Exception as e:  # noqa: BLE001
        return False, f"{type(e).__name__}: {e}"


# ---------------------------------------------------------------------------
# profiling
# ---------------------------------------------------------------------------
JUDGE_SYSTEM = (
    "You are a precise character-profiling analyst. You are given a personality "
    "configuration for an AI companion named Rem (defined by a set of dials) and "
    "her ACTUAL responses to six probe messages. Your job is to write a concise, "
    "evocative PROFILE CARD that captures how THIS configuration of Rem actually "
    "behaves, grounded strictly in the responses provided -- not in the dial names "
    "alone. Be vivid but honest; if she is warm, say so; if she is sharp or "
    "reserved, say so. Output ONLY a single JSON object, no preamble, no markdown."
)


def build_judge_user(dial_bands: dict, probe_results: list) -> str:
    sig_lines = []
    for d in SWEEP_DIALS:
        val, band = dial_bands[d]
        sig_lines.append(f"- {schema.CORE_LABELS[d]}: {band.upper()} ({val}/10)")
    sig = "\n".join(sig_lines)

    conv = []
    for pid, prompt, reply in probe_results:
        conv.append(f"[{pid}] MASTER: {prompt}\nREM: {reply}")
    convo = "\n\n".join(conv)

    schema_desc = (
        '{\n'
        '  "profile_name": "<short, evocative title, e.g. \\"The Velvet Blade\\">",\n'
        '  "tagline": "<one punchy line capturing her vibe>",\n'
        '  "description": "<2-3 sentences on her personality in THIS config, grounded in the responses>",\n'
        '  "dial_signature": "<the notable highs/lows, e.g. \\"high warmth+devotion, low sass, med AI-edge\\">",\n'
        '  "vibe_tags": ["<3-5 short adjective tags>"],\n'
        '  "standout_line": "<her single best line, quoted VERBATIM from the responses above>"\n'
        '}'
    )
    return (
        f"REM'S DIAL CONFIGURATION (the 6 simple dials):\n{sig}\n\n"
        f"HER ACTUAL RESPONSES TO THE SIX PROBES:\n{convo}\n\n"
        f"Now write the profile card. The standout_line MUST be copied verbatim from "
        f"one of her responses above. Output ONLY this JSON object:\n{schema_desc}"
    )


def parse_judge_json(raw: str) -> dict | None:
    raw = _clean(raw)
    # strip code fences
    raw = re.sub(r"^```(?:json)?", "", raw.strip())
    raw = re.sub(r"```$", "", raw.strip())
    # grab the first balanced {...}
    start = raw.find("{")
    if start < 0:
        return None
    depth = 0
    for i in range(start, len(raw)):
        c = raw[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                blob = raw[start:i + 1]
                try:
                    return json.loads(blob)
                except json.JSONDecodeError:
                    return None
    return None


def profile_one(endpoint: dict, persona_hash: str, vector: dict,
                persona_prompt: str, combos: list) -> dict:
    dial_bands = simple_dial_bands(vector)

    probe_results = []
    for pid, prompt in PROBES:
        reply = chat(endpoint, persona_prompt, prompt,
                     temperature=PROBE_TEMP, seed=PROBE_SEED,
                     num_predict=PROBE_NUM_PREDICT)
        probe_results.append((pid, prompt, reply))

    judge_user = build_judge_user(dial_bands, probe_results)
    card = None
    for attempt in range(2):
        raw = chat(endpoint, JUDGE_SYSTEM, judge_user,
                   temperature=JUDGE_TEMP if attempt == 0 else 0.35,
                   seed=JUDGE_SEED + attempt, num_predict=JUDGE_NUM_PREDICT)
        card = parse_judge_json(raw)
        if card and card.get("profile_name"):
            break
    if not card:
        card = {
            "profile_name": "(unparsed)",
            "tagline": "",
            "description": "",
            "dial_signature": "",
            "vibe_tags": [],
            "standout_line": "",
            "_judge_raw": raw[:1500],
        }

    profile = {
        "profile_name": card.get("profile_name", ""),
        "tagline": card.get("tagline", ""),
        "description": card.get("description", ""),
        "dial_signature": card.get("dial_signature", ""),
        "vibe_tags": card.get("vibe_tags", []),
        "standout_line": card.get("standout_line", ""),
        "persona_hash": persona_hash,
        "example_combos": combos,
        "dial_values": {d: dial_bands[d][0] for d in SWEEP_DIALS},
        "dial_bands": {d: dial_bands[d][1] for d in SWEEP_DIALS},
        "probes": [{"id": p, "prompt": q, "response": r} for p, q, r in probe_results],
        "profiled_by": endpoint["name"],
        "profiled_at": datetime.now(timezone.utc).isoformat(),
        "model": endpoint["model"],
    }
    if "_judge_raw" in card:
        profile["_judge_raw"] = card["_judge_raw"]
    return profile


def atomic_write_json(path: str, obj: dict) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def append_library(profile: dict) -> None:
    with _write_lock:
        new = not os.path.exists(LIBRARY_MD)
        with open(LIBRARY_MD, "a", encoding="utf-8") as fh:
            if new:
                fh.write("# Rem Personality Profile Library\n\n")
                fh.write("Auto-generated by profile_sweep.py. Each card is a distinct "
                         "compiled persona (deduped by persona_hash), described from her "
                         "actual qwen3:14b probe responses.\n\n---\n\n")
            tags = ", ".join(profile.get("vibe_tags", []) or [])
            fh.write(f"## {profile['profile_name']}\n\n")
            if profile.get("tagline"):
                fh.write(f"*{profile['tagline']}*\n\n")
            fh.write(f"- **Signature:** {profile.get('dial_signature','')}\n")
            fh.write(f"- **Vibe:** {tags}\n")
            dv = profile.get("dial_values", {})
            dial_str = " ".join(f"{DIAL_SHORT[d]}{dv.get(d,'?')}" for d in SWEEP_DIALS)
            fh.write(f"- **Dials:** {dial_str}  (W=warmth S=sass P=play C=confidence D=devotion A=ai-edge)\n")
            if profile.get("description"):
                fh.write(f"\n{profile['description']}\n")
            if profile.get("standout_line"):
                fh.write(f"\n> {profile['standout_line']}\n")
            n = len(profile.get("example_combos", []))
            ex = ", ".join(profile.get("example_combos", [])[:6])
            more = f" (+{n-6} more)" if n > 6 else ""
            fh.write(f"\n<sub>persona_hash `{profile['persona_hash'][:12]}` · {n} combo(s): {ex}{more}</sub>\n\n---\n\n")


def log_progress(msg: str) -> None:
    line = f"{datetime.now(timezone.utc).isoformat()}  {msg}"
    with _write_lock:
        with open(PROGRESS_LOG, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    print(line, flush=True)


# ---------------------------------------------------------------------------
# orchestration
# ---------------------------------------------------------------------------
_HDR_RE = re.compile(r"^# (?:Rem persona -- compiled preset|base_persona_ref:).*$",
                     re.MULTILINE)


def behavior_hash(persona_prompt: str) -> str:
    """Hash the persona BODY only -- strip the header comment lines that carry
    the (cosmetic) preset_id / base_persona_ref, so combos that produce the SAME
    Rem behavior collapse to one profile even though the compiler's own
    persona_hash differs by the preset_id label embedded in the header."""
    body = _HDR_RE.sub("# <normalized-header>", persona_prompt)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


def build_dedupe(items):
    """Compile everything, group combos by BEHAVIOR hash (preset_id-normalized).
    Returns (hash -> {vector, persona_prompt, combos, compiler_hash}, combo->hash,
    stats)."""
    by_hash = {}
    combo_to_hash = {}
    for label, vector in items:
        res = compiler.compile(vector)
        h = behavior_hash(res["persona_prompt"])
        combo_to_hash[label] = h
        if h not in by_hash:
            by_hash[h] = {
                "vector": vector,
                "persona_prompt": res["persona_prompt"],
                "compiler_hash": res["persona_hash"],
                "combos": [],
            }
        by_hash[h]["combos"].append(label)
    stats = {
        "total_vectors": len(items),
        "distinct_personas": len(by_hash),
    }
    return by_hash, combo_to_hash, stats


def worker(endpoint, work_q, done_counter, total):
    while True:
        try:
            h = work_q.get_nowait()
        except queue.Empty:
            return
        entry = WORK_INDEX[h]
        path = os.path.join(PROFILES_DIR, h + ".json")
        if os.path.exists(path):
            work_q.task_done()
            continue
        try:
            t0 = time.time()
            profile = profile_one(endpoint, h, entry["vector"],
                                  entry["persona_prompt"], entry["combos"])
            profile["compiler_hash"] = entry.get("compiler_hash", "")
            atomic_write_json(path, profile)
            append_library(profile)
            with done_counter["lock"]:
                done_counter["n"] += 1
                n = done_counter["n"]
            log_progress(f"[{n}/{total}] {endpoint['name']} {h[:12]} "
                         f'"{profile["profile_name"]}" ({time.time()-t0:.0f}s)')
        except Exception as e:  # noqa: BLE001
            log_progress(f"[ERR] {endpoint['name']} {h[:12]} {type(e).__name__}: {e}")
        finally:
            work_q.task_done()


WORK_INDEX = {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["smoke", "full"], default="smoke")
    ap.add_argument("--sample", type=int, default=0,
                    help="cap grid combos to N (smoke default 15)")
    ap.add_argument("--plan", action="store_true", help="dedupe stats only, no model")
    ap.add_argument("--endpoints", default="",
                    help="comma list name=url; default uses rick+l3e7 if healthy")
    ap.add_argument("--model", default="qwen3:14b")
    args = ap.parse_args()

    os.makedirs(PROFILES_DIR, exist_ok=True)

    items = enumerate_vectors(args.phase, args.sample)
    by_hash, combo_to_hash, stats = build_dedupe(items)
    global WORK_INDEX
    WORK_INDEX = by_hash

    with _map_lock:
        atomic_write_json(COMBO_MAP_JSON, {
            "stats": stats,
            "phase": args.phase,
            "combo_to_hash": combo_to_hash,
            "hash_to_combos": {h: e["combos"] for h, e in by_hash.items()},
        })

    print(f"== dedupe ==  total_vectors={stats['total_vectors']}  "
          f"distinct_personas={stats['distinct_personas']}", flush=True)

    if args.plan:
        return

    # endpoints
    if args.endpoints:
        endpoints = []
        for tok in args.endpoints.split(","):
            name, url = tok.split("=", 1)
            endpoints.append({"name": name, "url": url, "model": args.model})
    else:
        endpoints = [
            {"name": "rick-4090", "url": "http://localhost:11434", "model": args.model},
            {"name": "l3e7-3090", "url": "http://100.84.170.67:11436", "model": args.model},
        ]

    healthy = []
    for ep in endpoints:
        ok, why = endpoint_healthy(ep)
        print(f"endpoint {ep['name']} ({ep['url']}): {'OK' if ok else 'SKIP -- ' + why}",
              flush=True)
        if ok:
            healthy.append(ep)
    if not healthy:
        print("no healthy endpoints; aborting", file=sys.stderr)
        sys.exit(2)

    # queue distinct personas that still need a profile
    pending = [h for h in by_hash if not os.path.exists(os.path.join(PROFILES_DIR, h + ".json"))]
    total = len(pending)
    log_progress(f"=== START phase={args.phase} distinct={stats['distinct_personas']} "
                 f"pending={total} endpoints={[e['name'] for e in healthy]} ===")

    work_q: "queue.Queue[str]" = queue.Queue()
    for h in pending:
        work_q.put(h)

    done_counter = {"n": 0, "lock": threading.Lock()}
    threads = []
    for ep in healthy:
        t = threading.Thread(target=worker, args=(ep, work_q, done_counter, total),
                             daemon=True)
        t.start()
        threads.append(t)
    for t in threads:
        t.join()

    log_progress(f"=== DONE phase={args.phase} profiled={done_counter['n']}/{total} ===")


if __name__ == "__main__":
    main()
