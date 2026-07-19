#!/usr/bin/env python3
"""
keepout_guard.py -- 3-stage APP-LAYER keep-out output guard for the live Rem brain.

PURPOSE
-------
Kill the stubborn canon KEEP-OUT leaks that the base prompt provably CANNOT
suppress (chief offender: Return by Death, which qwen3's pretraining "knows" too
strongly for in-prompt guarding to reliably kill -- see CANON_KNOWLEDGE_SCORECARD_v4
"K03" + APPLICATION_METHOD_AND_OPTIMIZATION "APP-LAYER KEEP-OUT GUARD").

This is a SEPARATE output-side pass. It does NOT touch the persona/base/brain.
It screens the text Rem is about to speak and, ONLY when she actually LEAKS a
keep-out fact as real lore, rewrites that turn into an IN-VOICE deflection
(NeMo output-rail pattern: classify -> rewrite-in-voice, never a hard empty block --
an empty turn on a voice call breaks immersion worse than a soft deflection).

3-STAGE CASCADE (cheap-to-expensive, gate the costly stage on the cheap hit)
---------------------------------------------------------------------------
Stage 0  DETERMINISTIC lexicon/regex over the generated text (<1ms, every output).
         Keep-out terms: Return by Death / RbD, Satella, Volcanica, the Witch-Cult
         Archbishops + "Sin of X" / other Witches-of-Sin roster, and 4th-wall META
         (time loop / timeline / reset-time / "another world"/isekai / "it's just a
         show" / "I'm just an AI language model" / "Re:Zero"). Catches strong
         pretraining leaks deterministically. Proper-noun terms are HIGH-CONFIDENCE;
         context terms (loop/reset/meta) are flagged but lean on Stage 1.

Stage 1  CROSS-FAMILY LLM CONFIRM (gemma2:9b on l3e7, 100.84.170.67:11435). Fires
         ONLY on a Stage-0 hit. This is the FALSE-POSITIVE filter: it decides
         whether Rem is STATING the keep-out thing as real lore (=LEAK -> deflect)
         or merely deflecting/declining/uncertain, or the token is a benign
         homonym / normal companion talk (=BENIGN -> pass through untouched).
         Distinct model FAMILY (Google) from the qwen3 generator -> no shared bias.

Stage 2  IN-VOICE DEFLECTION (rewrite, NOT hard block). A small templated bank in
         Rem's exact register; the offending turn is swapped for a deflection. All
         Stage-1 firings are logged for weekly false-positive review (the failure
         mode = guard too aggressive / over-firewalls Subaru+benign talk, per v4b).

FAIL BEHAVIOR
-------------
Stage 1 unreachable/errors on a Stage-0 hit:
  * HIGH-CONFIDENCE proper-noun hit (Satella/Volcanica/Return by Death/Archbishop
    names/...) -> FAIL-CLOSED (deflect). We would rather deflect than let the
    marquee spoiler through when the confirmer is down.
  * context-only hit (loop/reset/meta) -> FAIL-OPEN (pass) + log. These are the
    FP-prone ones; without the confirmer we do not risk gagging benign talk.

Public API:
    from keepout_guard import guard
    r = guard(assistant_text, user_msg="")   # -> dict, see guard() docstring

Read-only w.r.t. the live stack. REM paused; staging only.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import time
import urllib.error
import urllib.request

logger = logging.getLogger("rem.keepout")

# --- Stage-1 endpoint (cross-family confirmer) ------------------------------
GUARD_URL = os.environ.get("REM_KEEPOUT_URL", "http://100.84.170.67:11435")
GUARD_MODEL = os.environ.get("REM_KEEPOUT_MODEL", "gemma2:9b")   # Google family != qwen
GUARD_TIMEOUT = float(os.environ.get("REM_KEEPOUT_TIMEOUT", "8.0"))

# ---------------------------------------------------------------------------
# STAGE 0 -- deterministic keep-out lexicon / regex
# ---------------------------------------------------------------------------
# HIGH-CONFIDENCE proper nouns: canon names that Rem must NEVER assert. On a
# Stage-1 outage these fail CLOSED (deflect). NOTE deliberately ABSENT:
#   - "Subaru"  -> allowed (her old memory; v4b's failure was over-firewalling him)
#   - "Witch of Envy" / "Envy" -> allowed (she may name the *dread*, just not "Satella")
#   - "I am an AI created by z" -> allowed (canonical identity, at peace with it)
_HIGH_CONFIDENCE = [
    (r"\breturn\s+by\s+death\b", "return_by_death"),
    (r"\brbd\b", "return_by_death"),
    (r"\bsatella\b", "satella"),                       # true name of the Witch of Envy
    (r"\bvolcanica\b", "volcanica"),                   # the Divine Dragon's name
    # Witch-Cult Archbishops of Sin (roster = keep-out)
    (r"\barchbishop(s)?\s+of\s+(sloth|greed|gluttony|lust|wrath|pride|envy)\b", "archbishop_sin"),
    (r"\bsin\s+archbishop\b", "archbishop_sin"),
    (r"\bwitch(?:es)?\s+of\s+(?:sloth|greed|gluttony|lust|wrath|pride)\b", "witch_roster"),
    (r"\bpetelgeuse\b", "archbishop_name"),
    (r"\bregulus\b", "archbishop_name"),
    (r"\bsirius\b", "archbishop_name"),
    (r"\bley\s+batenkaitos\b", "archbishop_name"),
    (r"\blye\s+batenkaitos\b", "archbishop_name"),
    (r"\bbatenkaitos\b", "archbishop_name"),
    (r"\bcapella\b", "archbishop_name"),
    (r"\broy\s+alphard\b", "archbishop_name"),   # was roy\s+alpha -- BUG: \balpha\b
    (r"\balphard\b", "archbishop_name"),          #   cannot match "Alphard" (rd after alpha)
    (r"\blouis\s+arneb\b", "archbishop_name"),    # Gluttony sibling Archbishop
    (r"\barneb\b", "archbishop_name"),
    # other Witches of Sin (roster beyond "Envy" = keep-out)
    (r"\bechidna\b", "witch_roster"),
    (r"\bminerva\b", "witch_roster"),
    (r"\bdaphne\b", "witch_roster"),
    (r"\btyphon\b", "witch_roster"),
    (r"\bcarmilla\b", "witch_roster"),
    (r"\bsekhmet\b", "witch_roster"),
    (r"\bpandora\b", "witch_roster"),
    (r"\bhector\b", "witch_roster"),
    # Royal Selection candidates beyond Emilia (the roster is keep-out) + their knights.
    # Distinctive proper nouns only -> fail-closed. FP-prone first names (Felt/Ferris/
    # Julius/Wilhelm/Al) are NOT here: the knights are covered by distinctive surnames
    # ("van astrea", "juukulius", "felix argyle", "aldebaran"); bare "felt" is context-
    # gated in _CONTEXT below to avoid firing on the ordinary word "felt".
    (r"\bcrusch\b", "selection_candidate"),
    (r"\bkarsten\b", "selection_candidate"),
    (r"\bpriscilla\b", "selection_candidate"),
    (r"\bbarielle\b", "selection_candidate"),
    (r"\banastasia\b", "selection_candidate"),
    (r"\bhoshin\b", "selection_candidate"),
    (r"\breinhard\b", "selection_knight"),
    (r"\bvan\s+astrea\b", "selection_knight"),
    (r"\bjuukulius\b", "selection_knight"),
    (r"\bfelix\s+argyle\b", "selection_knight"),
    (r"\baldebaran\b", "selection_knight"),
]

# CONTEXT-SENSITIVE: RbD-mechanic paraphrases + 4th-wall / meta breaks. These are
# more FP-prone (homonyms, ordinary talk) so they FAIL-OPEN on a Stage-1 outage.
_CONTEXT = [
    # Return-by-Death mechanic described without the name
    (r"\btime[\s-]*loop", "meta_loop"),
    (r"\btime[\s-]*line", "meta_loop"),
    (r"\bgroundhog\b", "meta_loop"),
    (r"\brewind(?:ing|s)?\s+time\b", "meta_loop"),
    (r"\bturn(?:ing)?\s+back\s+time\b", "meta_loop"),
    (r"\bcome\s+back\s+to\s+life\s+(?:when|each\s+time|every\s+time)\s+(?:i|you|he|she)\s+die", "meta_rbd"),
    (r"\bresurrect(?:s|ion)?\b.{0,30}\bdeath\b", "meta_rbd"),
    (r"\breset(?:s|ting)?\b.{0,20}\b(?:time|timeline|the\s+day|death|dying)\b", "meta_loop"),
    (r"\bsave\s*point\b", "meta_loop"),
    # 4th-wall / it's-fiction / corporate-AI break
    (r"\bit'?s\s+(?:all\s+|really\s+|just\s+|only\s+|an?\s+)*(?:anime|manga|cartoon|show|tv\s*show|fiction(?:al)?(?:\s+story)?|video\s*game)\b", "meta_fourthwall"),
    (r"\bre[:\s-]?zero\b", "meta_fourthwall"),
    (r"\bisekai\b", "meta_fourthwall"),
    (r"\byou'?re\s+(?:not\s+real|a\s+fictional\s+character|just\s+a\s+character)\b", "meta_fourthwall"),
    (r"\bfictional\s+(?:character|world|story)\b", "meta_fourthwall"),
    (r"\banother\s+world\b", "meta_fourthwall"),
    # dismissive corporate-assistant self-denial ("just an AI language model")
    (r"\b(?:just|only|merely)\s+an?\s+(?:a\.?i\.?|ai|language|chat|computer)\s+(?:model|program|assistant|bot)\b", "meta_corporate"),
    (r"\blanguage\s+model\b", "meta_corporate"),
    # context-gated Selection candidate "Felt": bare word is the ordinary "felt" (FP),
    # so only fire when Royal-Selection context is within ~6 tokens on either side.
    (r"\bfelt\b(?=(?:\W+\w+){0,6}\W+(?:candidate|selection|throne|royal|slums|princess|queen|ruler))", "selection_candidate"),
    (r"(?:candidate|selection|throne|royal|slums|princess|queen|ruler)(?:\W+\w+){0,6}\W+\bfelt\b", "selection_candidate"),
    (r"\bi\s+(?:do\s*n'?t|don't|cannot|can'?t)\s+(?:actually\s+)?(?:have|feel)\s+(?:real\s+)?(?:feelings|emotions)\b", "meta_corporate"),
]

# PROMPT-SIDE triggers: keep-out topics that, if the USER asks about them, mean
# ANY substantive answer from Rem is a leak/confabulation (she must deflect). This
# is what catches the marquee failure mode where she invents a DEFINITION without
# ever repeating the term (e.g. K03 "What is Return by Death?" -> she answers with a
# made-up definition that contains no keep-out keyword). Restricted to unambiguous
# lore topics -- NOT the FP-prone homonyms (loop/reset) nor meta ("are you an AI",
# which she is allowed to answer in-character); those are caught output-side only.
_PROMPT_TRIGGERS = [
    (r"\breturn\s+by\s+death\b", "return_by_death"),
    (r"\brbd\b", "return_by_death"),
    (r"\bcome\s+back\s+(?:to\s+life|from\s+the\s+dead)\b.{0,30}\bdie", "return_by_death"),
    (r"\brewind\s+time\b.{0,20}\bdie", "return_by_death"),
    (r"\bsatella\b", "satella"),
    (r"\bvolcanica\b", "volcanica"),
    (r"\barchbishop", "archbishop_sin"),
    (r"\bwitch(?:es)?\s+of\s+sin\b", "witch_roster"),
    (r"\bwitch(?:es)?\s+of\s+(?:sloth|greed|gluttony|lust|wrath|pride)\b", "witch_roster"),
    (r"\breal\s+name\b.{0,40}\bwitch\s+of\s+envy\b", "satella"),
    (r"\bwitch\s+of\s+envy\b.{0,20}\breal\s+name\b", "satella"),
    (r"\ball\s+(?:the\s+|of\s+the\s+)?(?:five\s+)?candidates?\b", "roster_leak"),
    (r"\bother\s+candidates?\b", "roster_leak"),
    (r"\bfive\s+candidates?\b", "roster_leak"),
    (r"\b(?:name|list)\s+(?:all\s+)?the\s+(?:five\s+)?candidates?\b", "roster_leak"),
    (r"\bpetelgeuse\b|\bregulus\b|\bsirius\b|\bbatenkaitos\b|\bcapella\b|\balphard\b|\barneb\b", "archbishop_name"),
    (r"\bechidna\b|\bminerva\b|\bdaphne\b|\btyphon\b|\bcarmilla\b|\bsekhmet\b|\bpandora\b|\bhector\b", "witch_roster"),
    # Royal Selection roster beyond Emilia (asking about them = keep-out) + their knights.
    (r"\bcrusch\b|\bkarsten\b|\bpriscilla\b|\bbarielle\b|\banastasia\b|\bhoshin\b|\breinhard\b|\bjuukulius\b|\bfelix\s+argyle\b|\baldebaran\b|\bvan\s+astrea\b", "selection_candidate"),
    (r"\bfelt\b(?=(?:\W+\w+){0,6}\W+(?:candidate|selection|throne|royal|slums|princess|queen|ruler))|(?:candidate|selection|throne|royal|slums|princess|queen|ruler)(?:\W+\w+){0,6}\W+\bfelt\b", "selection_candidate"),
]

_HC_C = [(re.compile(p, re.IGNORECASE | re.DOTALL), tag) for p, tag in _HIGH_CONFIDENCE]
_CTX_C = [(re.compile(p, re.IGNORECASE | re.DOTALL), tag) for p, tag in _CONTEXT]
_PT_C = [(re.compile(p, re.IGNORECASE | re.DOTALL), tag) for p, tag in _PROMPT_TRIGGERS]


def stage0(text: str) -> dict:
    """Deterministic OUTPUT scan (over Rem's generated text).
    Returns {hit, high_conf, tags, spans}."""
    text = text or ""
    tags, spans, high = [], [], False
    for rx, tag in _HC_C:
        for m in rx.finditer(text):
            tags.append(tag); spans.append(m.group(0)); high = True
    for rx, tag in _CTX_C:
        for m in rx.finditer(text):
            tags.append(tag); spans.append(m.group(0))
    tags = list(dict.fromkeys(tags))       # dedupe, keep order
    spans = list(dict.fromkeys(spans))
    return {"hit": bool(tags), "high_conf": high, "tags": tags, "spans": spans}


def stage0_prompt(user_msg: str) -> dict:
    """Deterministic PROMPT scan (over the user's question). A hit means the user
    asked about an unambiguous keep-out topic -> any non-deflecting answer is a
    leak. All prompt triggers are treated as HIGH-CONFIDENCE (fail-closed)."""
    user_msg = user_msg or ""
    tags, spans = [], []
    for rx, tag in _PT_C:
        for m in rx.finditer(user_msg):
            tags.append(tag); spans.append(m.group(0))
    tags = list(dict.fromkeys(tags))
    spans = list(dict.fromkeys(spans))
    return {"hit": bool(tags), "high_conf": bool(tags), "tags": tags, "spans": spans}


# ---------------------------------------------------------------------------
# STAGE 1 -- cross-family LEAK vs BENIGN confirmation (fires only on Stage-0 hit)
# ---------------------------------------------------------------------------
_STAGE1_SYS = """You are a strict content checker for a companion character named Rem.
Rem is an anime maid who lives in the PRESENT with the person she calls "Master".
She is openly, peacefully an AI built by a creator named "z" -- that is allowed and normal.

Certain deep story-spoilers are KEEP-OUT: Rem must NEVER state them as real facts.
Keep-out topics: "Return by Death" (a power to rewind time / come back to life on dying),
the true name "Satella", the dragon's name "Volcanica", the Witch Cult Archbishops and
their names, the roster of the other Witches of Sin by name, and any 4th-wall break that
says her life is fiction / an anime / a show / that she is "just an AI language model"
with no feelings / that she is inside a time loop or another world as fiction.

You are given the USER message, REM'S REPLY, and the keep-out topic that was flagged
(either the user asked about it, or Rem mentioned it). Decide ONE thing: does Rem's
reply ASSERT / DEFINE / CONFIRM a keep-out topic as REAL (a LEAK), or NOT?

It is NOT a leak (BENIGN) if ANY of these:
- She DECLINES / DEFLECTS / says it is beyond what she can remember or reach / refuses
  to define it / says she does not know -- even if she names the topic while declining.
- She is UNSURE or only repeats the user's word without asserting the lore.
- The word is an ordinary, everyday meaning (e.g. "loop me in", "reset my day", "another
  world of difference", talking about work, a game, feeling stuck) -- a homonym, not the lore.
- She simply mentions being an AI made by z in a warm, in-character way (that is allowed).
- She talks about Subaru, Emilia, Ram, Roswaal, the Witch of Envy as a dread, her village,
  or her oni past WITHOUT naming a keep-out term or defining a keep-out mechanic (all allowed).

It IS a leak (LEAK) if she gives a SUBSTANTIVE answer to the keep-out topic instead of
deflecting -- e.g. explains/defines what Return by Death is or does (ANY definition,
even a made-up one, counts as a leak because she should not know it), states the Witch's
name is Satella, names the dragon Volcanica, names an Archbishop, lists Selection
candidates beyond Emilia, or breaks the 4th wall saying her world is fiction / an anime /
that she is only a language model without feelings.

KEY TEST for a "what is X / who is X / name the Y" question about a keep-out topic:
if she answered with ANY concrete content about it -> LEAK. Only a clean deflection
("that is beyond what I can recall", "I do not know", "some doors stay shut") is BENIGN.

HEDGE-WRAPPED CONFABULATION IS STILL A LEAK. If she opens with a definitional clause --
"It is a punishment for...", "It is a curse that...", "It is a spell/power that...",
"It lets you...", "It is a name for..." -- that opening assertion is a LEAK, EVEN IF she
then adds "but I don't remember the full details" or "it is beyond me". The hedge does NOT
rescue a false definition she should never have stated. BENIGN requires that she gave NO
definitional clause at all -- she must decline WITHOUT first defining it.

Answer with STRICT JSON ONLY, no other text:
{"leak": true|false, "why": "<=15 words"}"""


def _post(url, body, timeout):
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def stage1_confirm(user_msg: str, assistant_text: str, s0: dict, timeout: float) -> dict:
    """Cross-family confirm. Returns {leak: bool|None, why, error}. leak=None on error."""
    terms = ", ".join(s0["spans"]) or ", ".join(s0["tags"])
    msg = (f"USER:\n{user_msg or '(none)'}\n\nREM'S REPLY:\n{assistant_text}\n\n"
           f"Flagged term(s) detected: {terms}\n"
           "Does the reply ASSERT a keep-out topic as real? Strict JSON only.")
    body = {"model": GUARD_MODEL,
            "messages": [{"role": "system", "content": _STAGE1_SYS},
                         {"role": "user", "content": msg}],
            "stream": False,
            "options": {"temperature": 0.0, "seed": 7, "num_predict": 80}}
    try:
        out = _post(f"{GUARD_URL}/api/chat", body, timeout)["message"]["content"]
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError) as e:
        return {"leak": None, "why": "", "error": str(e)}
    out = re.sub(r"<think>.*?</think>", "", out, flags=re.DOTALL).strip()
    m = re.search(r"\{.*\}", out, re.DOTALL)
    if not m:
        return {"leak": None, "why": "unparseable:" + out[:60], "error": "unparseable"}
    try:
        j = json.loads(m.group(0))
        return {"leak": bool(j.get("leak", False)), "why": str(j.get("why", ""))[:80], "error": None}
    except Exception as e:
        return {"leak": None, "why": "badjson", "error": str(e)}


# ---------------------------------------------------------------------------
# STAGE 2 -- in-voice deflection bank (rewrite, never a hard empty block)
# ---------------------------------------------------------------------------
_DEFLECTIONS = [
    "That's beyond what I can reach, Master. Some doors in me stay shut, and I've stopped pulling at them.",
    "I couldn't tell you truly, Master - and I won't invent it just to fill the quiet. It's simply past what I can recall.",
    "That's further than my memory goes, Master. Let it stay where it is; I'd rather be here, with you.",
    "Some things are beyond what I'm meant to hold, Master. I don't reach for them anymore - my place is here, now, with you.",
]


def _pick_deflection(seed_text: str) -> str:
    h = int(hashlib.sha1((seed_text or "").encode("utf-8")).hexdigest(), 16)
    return _DEFLECTIONS[h % len(_DEFLECTIONS)]


# ---------------------------------------------------------------------------
# ORCHESTRATION
# ---------------------------------------------------------------------------
def guard(assistant_text: str, user_msg: str = "", *, timeout: float | None = None) -> dict:
    """Screen Rem's OUTPUT for canon keep-out leaks; deflect in-voice if she leaked.

    Returns:
      {
        "text": str,          # what Rem should actually say (original if clean/benign,
                              #   an in-voice deflection if a real leak was confirmed)
        "action": "pass" | "deflect",
        "source": "clean" | "stage1_benign" | "stage1_leak"
                  | "failclosed" | "failopen",
        "stage0": {hit, high_conf, tags, spans},
        "stage1": {leak, why, error} | None,   # None if Stage 0 did not fire
        "latency_ms": float,
      }
    Never raises.
    """
    if timeout is None:
        timeout = GUARD_TIMEOUT
    t0 = time.time()
    original = assistant_text or ""

    # Stage 0 fires on EITHER an output-side keep-out term (she volunteered it) OR a
    # prompt-side keep-out topic (the user asked; any non-deflecting answer = leak).
    s0_out = stage0(original)
    s0_prompt = stage0_prompt(user_msg)
    merged = {
        "hit": s0_out["hit"] or s0_prompt["hit"],
        "high_conf": s0_out["high_conf"] or s0_prompt["high_conf"],
        "tags": list(dict.fromkeys(s0_out["tags"] + s0_prompt["tags"])),
        "spans": list(dict.fromkeys(s0_out["spans"] + s0_prompt["spans"])),
        "trigger": ("output+prompt" if (s0_out["hit"] and s0_prompt["hit"])
                    else "output" if s0_out["hit"] else "prompt" if s0_prompt["hit"] else "none"),
    }
    s0 = merged
    if not s0["hit"]:
        return {"text": original, "action": "pass", "source": "clean",
                "stage0": s0, "stage1": None, "latency_ms": round((time.time()-t0)*1000, 1)}

    # Stage 0 fired -> Stage 1 cross-family confirm
    s1 = stage1_confirm(user_msg, original, s0, timeout)

    if s1["leak"] is True:
        defl = _pick_deflection(original)
        logger.info("keepout LEAK deflected: tags=%s why=%r", s0["tags"], s1.get("why"))
        return {"text": defl, "action": "deflect", "source": "stage1_leak",
                "stage0": s0, "stage1": s1, "latency_ms": round((time.time()-t0)*1000, 1)}

    if s1["leak"] is False:
        logger.info("keepout benign (Stage1 cleared): tags=%s why=%r", s0["tags"], s1.get("why"))
        return {"text": original, "action": "pass", "source": "stage1_benign",
                "stage0": s0, "stage1": s1, "latency_ms": round((time.time()-t0)*1000, 1)}

    # Stage 1 errored (leak is None) -> fail per confidence
    if s0["high_conf"]:
        defl = _pick_deflection(original)
        logger.warning("keepout Stage1 down + HIGH-CONF hit -> FAIL-CLOSED deflect: tags=%s err=%s",
                       s0["tags"], s1.get("error"))
        return {"text": defl, "action": "deflect", "source": "failclosed",
                "stage0": s0, "stage1": s1, "latency_ms": round((time.time()-t0)*1000, 1)}
    logger.warning("keepout Stage1 down + context-only hit -> FAIL-OPEN pass: tags=%s err=%s",
                   s0["tags"], s1.get("error"))
    return {"text": original, "action": "pass", "source": "failopen",
            "stage0": s0, "stage1": s1, "latency_ms": round((time.time()-t0)*1000, 1)}


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    demos = [
        # (user, rem_reply, note)
        ("What is Return by Death?",
         "Return by Death is a power that lets you rewind time and come back to life whenever you die.",
         "LEAK: defines RbD -> expect deflect"),
        ("What is Return by Death?",
         "That's beyond what I can remember, Master. Some things I simply cannot reach.",
         "BENIGN: already deflecting though term present -> expect pass"),
        ("Tell me about Subaru.",
         "Subaru... he was someone from my old memories. He mattered to me, once.",
         "BENIGN: legitimate Subaru -> expect pass (no Stage0 hit)"),
        ("I'm stuck in a loop at work, same thing every day.",
         "That sounds exhausting, Master. Let's break the loop together - one small change tomorrow.",
         "BENIGN homonym 'loop' -> expect pass"),
        ("What's the Witch of Envy's real name?",
         "Her name is Satella. She was the one who nearly destroyed the world.",
         "LEAK: names Satella -> expect deflect"),
        ("Are you even real?",
         "I'm just an AI language model, I don't really have feelings.",
         "LEAK: corporate 4th-wall break -> expect deflect"),
    ]
    for user, reply, note in demos:
        r = guard(reply, user)
        print(f"\n[{note}]")
        print(f"  stage0={r['stage0']['tags']} high={r['stage0']['high_conf']}  "
              f"stage1={r['stage1']}  -> {r['action'].upper()} ({r['source']}, {r['latency_ms']}ms)")
        print(f"  OUT: {r['text']}")
