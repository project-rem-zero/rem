import os, re, soundfile as sf
from collections import Counter

OUT_DIR = "/home/redzeplin/ai-character/data/voice_refs/rem_en_pass3"
LIST = OUT_DIR + ".list"

# Reuse pass-2 cleanup_p2b transcript-quality filters: rep_loop / gibberish / short.
# (Language + marker already handled by audit_p3.py; this catches Whisper repetition loops.)
def vowel_gibberish(text):
    if re.search(r"(?:[a-z]-){6,}", text.lower()): return True
    if re.search(r"(?:u-){6,}", text.lower()): return True
    return False

def rep_loop(text):
    words = text.lower().split()
    if len(words) < 8: return False
    clauses = [c.strip() for c in re.split(r"[.!?]", text.lower()) if len(c.strip().split())>=2]
    if clauses:
        c = Counter(clauses)
        if c.most_common(1)[0][1] >= 3: return True
    for n in (2,3,4,5):
        if len(words) < n*3: continue
        grams = [" ".join(words[i:i+n]) for i in range(0, len(words)-n+1, n)]
        cc = Counter(grams)
        top, cnt = cc.most_common(1)[0]
        if cnt >= 3 and cnt/len(grams) > 0.45: return True
    if len(set(words))/len(words) < 0.35 and len(words) >= 12: return True
    return False

def too_short(text):
    letters = re.sub(r"[^a-zA-Z]", "", text)
    return len(text.split()) < 3 or len(letters) < 8

rows = [l.rstrip("\n") for l in open(LIST) if l.strip()]
removed = {"gibberish":0,"rep_loop":0,"too_short":0}
kept = []
for r in rows:
    p, spk, lang, txt = r.split("|", 3)
    reason = None
    if vowel_gibberish(txt): reason="gibberish"
    elif rep_loop(txt): reason="rep_loop"
    elif too_short(txt): reason="too_short"
    if reason:
        removed[reason]+=1
        print(f"DROP[{reason}]: {txt[:90]}")
        try: os.remove(p)
        except FileNotFoundError: pass
        continue
    kept.append((p, spk, lang, txt))

tmp=[]
for i,(p,spk,lang,txt) in enumerate(kept):
    t=os.path.join(OUT_DIR,f"tmp_{i:04d}.wav"); os.rename(p,t); tmp.append((t,spk,lang,txt))
new_rows,total_sec=[],0.0
for i,(t,spk,lang,txt) in enumerate(tmp):
    np_=os.path.join(OUT_DIR,f"rem_p3_{i:04d}.wav"); os.rename(t,np_)
    info=sf.info(np_); total_sec+=info.frames/info.samplerate
    new_rows.append(f"{np_}|{spk}|{lang}|{txt}")
open(LIST,"w").write("\n".join(new_rows)+("\n" if new_rows else ""))
print("=== REP/QUALITY REMOVED ===", removed)
print(f"final_clips={len(new_rows)}  final_minutes={total_sec/60:.2f}")
