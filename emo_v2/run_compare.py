import json,os,urllib.request,sys
sys.path.insert(0,"/home/redzeplin/work/emo_v2")
from prosody_lib import measure
OUT="/home/redzeplin/work/emo_v2/out"; os.makedirs(OUT,exist_ok=True)
EB="/home/redzeplin/ai-character/data/voice_refs/emotion_bank"
# JP v1 refs with their prompt_text/lang
jp_pt={"happy":"準備をしなくては え? あ、はい レムの誕生日でもあります その",
 "soft":"姉様姉様ロズワール様話してください お客様そんなこと不愉快です 失礼しました申し訳ありません",
 "roast":"あの時よくも許さない魔女ケールイ",
 "neutral":"感心しました姉様はさすがです それよりそれは許せません え?ですが そうだよね"}
refs={}
for e,pt in jp_pt.items():
    refs[f"JP_{e}"]=dict(ref=f"{EB}/{e}.wav",prompt_text=pt,prompt_lang="ja")
man=json.load(open("cand_manifest.json"))
for e,d in man.items():
    refs[f"EN_{e}"]=dict(ref=d["ref"],prompt_text=d["prompt_text"],prompt_lang="en")
LINES={
 "roast":"Oh, look who finally showed up. I was starting to think you forgot how doors work.",
 "sincere":"I mean it, z. No matter how dark it gets, I will always be right here beside you.",
 "excited":"Guess what? I finally got it working, and it runs perfectly now!",
 "neutral":"The package arrived this morning, so I left it on the kitchen table for you.",
}
WC={k:len(v.split()) for k,v in LINES.items()}
def synth(text,ref,pt,pl,dst):
    body=json.dumps(dict(text=text,text_lang="en",ref_audio_path=ref,prompt_text=pt,
        prompt_lang=pl,text_split_method="cut5",media_type="wav",streaming_mode=False)).encode()
    req=urllib.request.Request("http://127.0.0.1:9880/tts",data=body,headers={"Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=120) as r: open(dst,"wb").write(r.read())
        return True
    except Exception as ex:
        print("ERR",os.path.basename(dst),ex); return False
res=[]
for rname,rd in refs.items():
    for lname,text in LINES.items():
        dst=f"{OUT}/{rname}__{lname}.wav"
        ok=synth(text,rd["ref"],rd["prompt_text"],rd["prompt_lang"],dst)
        if not ok: continue
        m=measure(dst)
        # truncation proxy: expected dur ~ words/3.0 sec (180wpm); flag if much shorter
        exp=WC[lname]/3.0
        trunc = m["dur"] < exp*0.6
        m.update(ref=rname,line=lname,words=WC[lname],exp_dur=round(exp,1),trunc=trunc)
        res.append(m)
        print(f'{rname:16} {lname:8} dur{m["dur"]:>5}(exp{exp:4.1f}) med{m["f0_med"]:>4} rng{m["f0_range_st"]:>5} cv{m["f0_cv"]:.2f} {"TRUNC" if trunc else ""}')
json.dump(res,open("/home/redzeplin/work/emo_v2/compare_out.json","w"),indent=1)
print("\nsaved compare_out.json  (",len(res),"synths )")
