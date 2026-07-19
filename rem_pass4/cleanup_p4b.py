import os, re, soundfile as sf
from collections import Counter

OUT = "/home/redzeplin/ai-character/data/voice_refs/rem_en_pass4"
LIST = OUT + ".list"

# STRICTER second-pass cleanup for full-episode contamination that 0.82 + base audit let through.
# 1) 2x-clause exact repeats (Whisper soft loops below the >=3 rep threshold)
# 2) romaji / JP leaks not caught by English-ratio (specific tokens)
# 3) non-Rem episode-1 thief-arc / antagonist signature lines (Elsa/Felt register)

ROMAJI = re.compile(r"\b(anoko|eon|soga|satiraka|ina-?maira|nani|ano|kimi|watashi|boku|onii|chan|kun|desu|yamete)\b", re.I)

NON_REM_LINES = [
    r"you'?re going to be my slave",          # Felt
    r"return it to me now",                    # antagonist threat
    r"your death will be slow",                # Elsa
    r"my insignia",                            # Felt/antagonist (the insignia theft owner)
    r"where my insignia is",
    r"underage thief girl",                    # narrator/Subaru meta, not Rem
    r"she'?s insane",                          # bystander
    r"what the fuck",                          # not Rem's register
]
non_rem_re = [re.compile(p, re.I) for p in NON_REM_LINES]

def soft_2x_loop(text):
    # exact clause repeated 2+ times back-to-back, or >50% of clauses identical
    clauses = [c.strip().lower() for c in re.split(r"[.!?]", text) if len(c.strip().split()) >= 2]
    if len(clauses) < 2:
        return False
    c = Counter(clauses)
    top, cnt = c.most_common(1)[0]
    if cnt >= 2 and cnt / len(clauses) >= 0.5:
        return True
    # also: same opening 4-gram repeated
    words = re.sub(r"[^a-z ]", "", text.lower()).split()
    if len(words) >= 8:
        g = [" ".join(words[i:i+4]) for i in range(len(words)-3)]
        cc = Counter(g)
        if cc.most_common(1)[0][1] >= 2 and len(set(words))/len(words) < 0.6:
            return True
    return False

def non_rem(text):
    for r in non_rem_re:
        if r.search(text):
            return r.pattern
    return None

rows = [l.rstrip("\n") for l in open(LIST) if l.strip()]
removed = {"soft_loop":0, "romaji":0, "non_rem":0}
kept = []
for r in rows:
    p, spk, lang, txt = r.split("|", 3)
    reason = None
    if ROMAJI.search(txt): reason = "romaji"
    elif (nr := non_rem(txt)): reason = "non_rem"
    elif soft_2x_loop(txt): reason = "soft_loop"
    if reason:
        removed[reason]+=1
        print(f"DROP[{reason}]: {txt[:90]}")
        try: os.remove(p)
        except FileNotFoundError: pass
        continue
    kept.append((p,spk,lang,txt))

tmp=[]
for i,(p,spk,lang,txt) in enumerate(kept):
    t=os.path.join(OUT,f"tmp_{i:04d}.wav"); os.rename(p,t); tmp.append((t,spk,lang,txt))
new_rows,total_sec=[],0.0
for i,(t,spk,lang,txt) in enumerate(tmp):
    np_=os.path.join(OUT,f"rem_p4_{i:04d}.wav"); os.rename(t,np_)
    info=sf.info(np_); total_sec+=info.frames/info.samplerate
    new_rows.append(f"{np_}|{spk}|{lang}|{txt}")
open(LIST,"w").write("\n".join(new_rows)+("\n" if new_rows else ""))
print("=== STRICT CLEANUP REMOVED ===", removed)
print(f"final_clips={len(new_rows)}  final_minutes={total_sec/60:.2f}")
print("=== SURVIVORS ===")
for r in new_rows:
    p,spk,lang,txt=r.split("|",3)
    print(f"  {os.path.basename(p)}: {txt[:100]}")
