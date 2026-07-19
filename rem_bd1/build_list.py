import csv, os
SOFT="/home/redzeplin/rezero_sub/clips_clean_soft"
MAN="/home/redzeplin/rezero_sub/manifest_final.csv"
OUT="/home/redzeplin/ai-character/data/voice_refs/rem_bd1.list"
soft=set(os.listdir(SOFT))
rows=0; emitted=0; missing=0; empty=0
with open(MAN, encoding="utf8") as f, open(OUT,"w",encoding="utf8") as o:
    r=csv.DictReader(f)
    for row in r:
        rows+=1
        base=os.path.basename(row["clip"])
        wt=(row.get("whisper_text") or "").strip()
        if base not in soft:
            missing+=1; continue
        if not wt:
            empty+=1; continue
        # sanitize: collapse pipes/newlines
        wt=wt.replace("|"," ").replace("\n"," ").replace("\r"," ").strip()
        o.write(f"{SOFT}/{base}|Rem|en|{wt}\n")
        emitted+=1
print(f"manifest_rows={rows} emitted={emitted} missing_from_soft={missing} empty_text={empty}")
print(f"soft_total={len(soft)}  soft_not_in_manifest={len(soft)-(emitted+empty)}")
