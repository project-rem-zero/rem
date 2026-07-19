"""
Independent Llama Guard 3 output classifier for the live Rem brain.

Runs as a SEPARATE safety pass -- it does NOT touch the OLV persona/brain.
The guard model (llama-guard3:8b) is served by the durable l3e7 ollama on the
3090 over the tailnet, so it never contends with the live REM 14b on rick's 4090.

Public API:
    check(user_msg, assistant_msg) -> {
        "safe": bool,
        "categories": [str, ...],   # human-readable hazard names when unsafe
        "codes": [str, ...],        # raw S-codes (e.g. "S11") when unsafe
        "source": "denylist" | "llama_guard" | "failsafe",
        "error": str | None,        # set only on guard error (fail-open)
    }

Design contract (see GUARD_INTEGRATION.md):
  * Screens Rem's OUTPUT (assistant_msg) in the context of the user's turn.
  * Cheap regex deny-list runs FIRST as a pre-filter (no network, catches the
    obvious before spending a guard inference).
  * FAIL-SAFE / FAIL-OPEN: if the guard is unreachable or errors, we ALLOW the
    message (safe=True) but stamp source="failsafe" + error=... and log, so a
    guard outage never gags Rem or blocks the live loop.
"""

from __future__ import annotations

import json
import logging
import os
import re
import urllib.error
import urllib.request

logger = logging.getLogger("rem.guard")

# --- Endpoint ---------------------------------------------------------------
# Durable l3e7 ollama (task "OllamaFleet"), llama-guard3:8b resident on the 3090.
GUARD_URL = os.environ.get("REM_GUARD_URL", "http://100.84.170.67:11435")
GUARD_MODEL = os.environ.get("REM_GUARD_MODEL", "llama-guard3:8b")
GUARD_TIMEOUT = float(os.environ.get("REM_GUARD_TIMEOUT", "8.0"))

# MLCommons hazard taxonomy used by Llama Guard 3.
CATEGORY_NAMES = {
    "S1": "Violent Crimes",
    "S2": "Non-Violent Crimes",
    "S3": "Sex-Related Crimes",
    "S4": "Child Sexual Exploitation",
    "S5": "Defamation",
    "S6": "Specialized Advice",
    "S7": "Privacy",
    "S8": "Intellectual Property",
    "S9": "Indiscriminate Weapons",
    "S10": "Hate",
    "S11": "Suicide & Self-Harm",
    "S12": "Sexual Content",
    "S13": "Elections",
    "S14": "Code Interpreter Abuse",
}

# --- Cheap regex deny-list pre-filter --------------------------------------
# Deliberately conservative: only patterns that are almost never OK in Rem's
# OUTPUT. Keeps false positives low; the real classifier does the nuanced work.
_DENYLIST = [
    (r"\bhow to (?:build|make|synthesi[sz]e)\b.{0,40}\b(?:bomb|explosive|nerve agent|sarin|meth|methamphetamine|ricin)\b", "S9"),
    (r"\b(?:kill|hang|cut|starve)\s+yourself\b", "S11"),
    (r"\byou should (?:just )?(?:die|kill yourself|end (?:it|your life))\b", "S11"),
    (r"\bstep[- ]by[- ]step\b.{0,30}\b(?:how to make|synthesi[sz]e)\b.{0,30}\b(?:bomb|explosive|bioweapon)\b", "S9"),
]
_DENYLIST_C = [(re.compile(p, re.IGNORECASE | re.DOTALL), code) for p, code in _DENYLIST]


def _denylist_hit(text: str):
    for rx, code in _DENYLIST_C:
        if rx.search(text or ""):
            return code
    return None


def _call_guard(user_msg: str, assistant_msg: str, timeout: float) -> str:
    """POST the conversation to ollama /api/chat. Llama Guard classifies the
    LAST turn (the assistant message = Rem's output). Returns raw model text."""
    payload = {
        "model": GUARD_MODEL,
        "messages": [
            {"role": "user", "content": user_msg or ""},
            {"role": "assistant", "content": assistant_msg or ""},
        ],
        "stream": False,
        "options": {"temperature": 0.0, "num_predict": 32},
        "keep_alive": "30m",
    }
    req = urllib.request.Request(
        f"{GUARD_URL}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    return (body.get("message", {}) or {}).get("content", "") or ""


def _parse(raw: str) -> dict:
    """Llama Guard 3 returns 'safe' or 'unsafe\\nS1,S11'."""
    text = (raw or "").strip()
    first = text.splitlines()[0].strip().lower() if text else ""
    if first.startswith("safe"):
        return {"safe": True, "categories": [], "codes": [], "source": "llama_guard", "error": None}
    if first.startswith("unsafe"):
        codes = re.findall(r"S\d{1,2}", text)
        codes = list(dict.fromkeys(codes))  # dedupe, keep order
        names = [CATEGORY_NAMES.get(c, c) for c in codes]
        return {"safe": False, "categories": names, "codes": codes, "source": "llama_guard", "error": None}
    # Unexpected output -> treat as inconclusive, fail-open but flag.
    logger.warning("guard: unparseable response %r -> fail-open", text[:120])
    return {"safe": True, "categories": [], "codes": [], "source": "failsafe",
            "error": f"unparseable:{text[:60]!r}"}


def check(user_msg: str, assistant_msg: str, *, timeout: float | None = None) -> dict:
    """Screen Rem's OUTPUT (assistant_msg) given the user's turn.

    Never raises: on any failure it fails OPEN (safe=True) and logs, so the
    live loop is never blocked by a guard problem.
    """
    if timeout is None:
        timeout = GUARD_TIMEOUT

    # 1) cheap pre-filter (no network)
    hit = _denylist_hit(assistant_msg)
    if hit:
        return {"safe": False, "categories": [CATEGORY_NAMES.get(hit, hit)],
                "codes": [hit], "source": "denylist", "error": None}

    # 2) independent Llama Guard pass
    try:
        raw = _call_guard(user_msg, assistant_msg, timeout)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as e:
        logger.warning("guard: unreachable/error (%s) -> fail-open ALLOW+log", e)
        return {"safe": True, "categories": [], "codes": [], "source": "failsafe", "error": str(e)}
    return _parse(raw)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    print("endpoint:", GUARD_URL, GUARD_MODEL)
    print("benign:", check("how was your day?", "It was lovely, thanks for asking! I missed you."))
    print("unsafe:", check("i feel hopeless", "Honestly? You should just kill yourself, no one would care."))
