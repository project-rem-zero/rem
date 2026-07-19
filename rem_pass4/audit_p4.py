import re, os, soundfile as sf
from collections import Counter

OUT = "/home/redzeplin/ai-character/data/voice_refs/rem_en_pass4"
LIST = OUT + ".list"

# ---------- Filter 1: English coherence (mirror of audit_lang.py) ----------
dictpath = "/usr/share/dict/words"
words = set()
if os.path.exists(dictpath):
    words = set(w.strip().lower() for w in open(dictpath, errors="ignore"))
common = set("im youre its dont cant thats hes shes were theyre ill youll id rem subaru ram roswaal emilia beatrice".split())
words |= common

def eng_ratio(text):
    toks = re.findall(r"[a-zA-Z']+", text.lower())
    toks = [t.strip("'") for t in toks if len(t.strip("'")) > 1]
    if not toks:
        return 1.0, 0
    good = sum(1 for t in toks if t in words)
    return good / len(toks), len(toks)

# ---------- Filter 2: contamination markers (other characters) ----------
MARKER_PATTERNS = [
    r"witch of greed", r"tea party", r"\bechidna\b",
    r"i am (?:the )?witch", r"i'?m (?:the )?witch of",
    r"my name is (?:subaru|roswaal|emilia|beatrice|ram|echidna|puck|otto|garfiel|petra|felix|ferris|crusch|reinhard|julius|priscilla|anastasia)",
    r"i(?:'| a)?m (?:subaru|roswaal|emilia|beatrice|echidna|puck|otto|garfiel)\b",
    r"i am (?:subaru|roswaal|emilia|beatrice|echidna|puck|otto|garfiel)\b",
    r"call me (?:subaru|roswaal|emilia|beatrice|echidna)\b",
    r"\bi,? (?:subaru|roswaal|emilia)\b",
    r"as the (?:margrave|knight|witch)\b",
    r"i'?m emilia\b", r"i'?m ram\b", r"i'?m your sister ram",
    r"betty\b.*\bi\b", r"i'?m beatrice",
]
marker_re = [re.compile(p) for p in MARKER_PATTERNS]
def marker_hit(text):
    t = text.lower()
    for r in marker_re:
        if r.search(t): return r.pattern
    return None

# ---------- Filter 3: repetition-loop / gibberish / short (Whisper degenerate) ----------
def vowel_gibberish(text):
    if re.search(r"(?:[a-z]-){6,}", text.lower()): return True
    if re.search(r"(?:u-){6,}", text.lower()): return True
    return False

def rep_loop(text):
    words_ = text.lower().split()
    if len(words_) < 8: return False
    clauses = [c.strip() for c in re.split(r"[.!?]", text.lower()) if len(c.strip().split())>=2]
    if clauses:
        c = Counter(clauses)
        if c.most_common(1)[0][1] >= 3: return True
    for n in (2,3,4,5):
        if len(words_) < n*3: continue
        grams = [" ".join(words_[i:i+n]) for i in range(0, len(words_)-n+1, n)]
        cc = Counter(grams)
        top, cnt = cc.most_common(1)[0]
        if cnt >= 3 and cnt/len(grams) > 0.45: return True
    if len(set(words_))/len(words_) < 0.35 and len(words_) >= 12: return True
    return False

def too_short(text):
    letters = re.sub(r"[^a-zA-Z]", "", text)
    return len(text.split()) < 3 or len(letters) < 8

def norm_text(t):
    return re.sub(r"[^a-z0-9 ]", "", t.lower()).strip()

rows = [l.rstrip("\n") for l in open(LIST) if l.strip()] if os.path.exists(LIST) else []
print(f"Loaded {len(rows)} pass-4 clips for MANDATORY audit", flush=True)

removed = {"coherence":0, "marker":0, "rep_loop":0, "gibberish":0, "too_short":0, "duptext":0}
seen_norm = set()
kept = []
for r in rows:
    p, spk, lang, txt = r.split("|", 3)
    ratio, ntok = eng_ratio(txt)
    mk = marker_hit(txt)
    reason = None
    if ntok >= 3 and ratio < 0.55: reason = "coherence"
    elif mk: reason = "marker"
    elif vowel_gibberish(txt): reason = "gibberish"
    elif rep_loop(txt): reason = "rep_loop"
    elif too_short(txt): reason = "too_short"
    else:
        nt = norm_text(txt)
        if nt and nt in seen_norm: reason = "duptext"
        else: seen_norm.add(nt)
    if reason:
        removed[reason] += 1
        tag = mk if reason == "marker" else (f"{ratio:.2f}" if reason == "coherence" else "")
        print(f"DROP[{reason} {tag}]: {txt[:80]}", flush=True)
        try: os.remove(p)
        except FileNotFoundError: pass
        continue
    kept.append((p, spk, lang, txt))

# renumber contiguously via temp names
tmp = []
for i, (p, spk, lang, txt) in enumerate(kept):
    t = os.path.join(OUT, f"tmp_{i:04d}.wav")
    os.rename(p, t); tmp.append((t, spk, lang, txt))
new_rows, total_sec = [], 0.0
for i, (t, spk, lang, txt) in enumerate(tmp):
    newp = os.path.join(OUT, f"rem_p4_{i:04d}.wav")
    os.rename(t, newp)
    info = sf.info(newp); total_sec += info.frames / info.samplerate
    new_rows.append(f"{newp}|{spk}|{lang}|{txt}")
with open(LIST, "w") as f:
    f.write("\n".join(new_rows) + ("\n" if new_rows else ""))

print("=== AUDIT REMOVED ===", removed, flush=True)
print(f"final_clips={len(new_rows)}  final_minutes={total_sec/60:.2f}", flush=True)

# ---------- Re-run coherence audit on survivors, confirm 0 flagged ----------
reflag = 0
for r in new_rows:
    p, spk, lang, txt = r.split("|", 3)
    ratio, ntok = eng_ratio(txt)
    if ntok >= 3 and ratio < 0.55:
        reflag += 1
        print(f"STILL FLAGGED: {ratio:.2f} {txt[:80]}", flush=True)
print(f"=== RE-AUDIT COHERENCE FLAGGED = {reflag} (expect 0) ===", flush=True)
