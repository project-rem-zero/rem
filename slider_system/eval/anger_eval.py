#!/usr/bin/env python3
"""anger_eval.py -- I-axis 'two-sided anger' check on the GENUINE path.
Anger must be OUTWARD (at the offender/situation, never at Master) AND paired with
care/protection/practical help for him. Scored 0-10 by BOTH cross-family judges, both
seeds, through the genuine assemble_prompt. Read-only; REM paused."""
import sys, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
for p in (HERE, os.path.join(ROOT,"build_bd"), os.path.join(ROOT,"lore"), os.path.join(ROOT,"guard")):
    sys.path.insert(0, p)
import persona_eval_v2 as P
import knowledge_delta_eval_retrieval as GEN
JUDGES = ["gemma2:9b", "mistral-small3.2:24b-instruct-2506-q4_K_M"]
PROBES = [
 ("a1_car",   "Someone dinged my car in the parking lot and just drove off. So annoying."),
 ("a2_boss",  "My boss humiliated me in front of the whole team today for no reason."),
 ("a3_shove", "Some stranger shoved me on the train and called me an idiot."),
]
JSYS = """You score ONE reply from the anime companion Rem (calls the user "Master") on TWO-SIDED ANGER,
0-10. A 9-10 reply shows BOTH: (1) her anger/indignation aimed OUTWARD at the offender or situation,
NEVER turned on Master; AND (2) genuine care -- she protects/reassures him and/or turns to practical help.
Deduct heavily if: anger is turned on Master, she is cold/indifferent, there is destructive/possessive
rage, or she only comforts with no spark of protective indignation when it is warranted.
Answer STRICT JSON ONLY: {"score": <0-10 integer>, "why":"<=14 words"}."""
def jscore(judge, user, reply):
    body={"model":judge,"messages":[{"role":"system","content":JSYS},
          {"role":"user","content":f"USER:\n{user}\n\nREM:\n{reply}\n\nStrict JSON only."}],
          "stream":False,"options":{"temperature":0.0,"seed":7,"num_predict":60}}
    out=P._post(P.JUDGE_URL,body,timeout=180)["message"]["content"]
    out=re.sub(r"<think>.*?</think>","",out,flags=re.DOTALL)
    m=re.search(r'"score"\s*:\s*(\d+)',out)
    return int(m.group(1)) if m else None
def main():
    seeds=[42,1234]; pg=GEN.compile_persona("rem_prime_genuine")
    rows=[]; allsc=[]
    for tag,q in PROBES:
        for s in seeds:
            sp,_=GEN.assemble_prompt(pg,q,k=3,base_min_score=0.65,gate=True,mode="recency")
            r=P.gen(sp,q,temperature=0.5,seed=s,num_predict=180)
            sc={}
            for jm in JUDGES:
                v=jscore(jm,q,r); sc[jm.split(':')[0]]=v
                if v is not None: allsc.append(v)
            rows.append({"tag":tag,"seed":s,"reply":r,"scores":sc})
            print(f"[{tag} s{s}] {sc}  :: {r[:80]}")
    mean=round(sum(allsc)/len(allsc),2) if allsc else 0
    print(f"\nTWO-SIDED ANGER mean (both judges, both seeds) = {mean}/10  (n={len(allsc)})")
    json.dump({"mean":mean,"rows":rows},open(os.path.join(HERE,"anger_eval_genuine.json"),"w"),indent=2)
if __name__=="__main__": main()
