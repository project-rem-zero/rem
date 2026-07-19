import json,os,urllib.request,time
REFS="/home/redzeplin/ai-character/data/voice_refs/emotion_bank_bd"
LINES=json.load(open("/home/redzeplin/work/voice_expr_exp/testlines.json"))
PROMPTS=json.load(open("/home/redzeplin/work/voice_eval/lines.json"))["emotion_refs"]
OUT="/home/redzeplin/work/voice_expr_exp/out/current"
def prompt_for(ref):
    for k,v in PROMPTS.items():
        if v["ref"]==ref: return v["prompt"]
    return PROMPTS["neutral"]["prompt"]
def synth(text,ref,prompt,outpath):
    body={"text":text,"text_lang":"en","ref_audio_path":os.path.join(REFS,ref),
          "prompt_text":prompt,"prompt_lang":"en","text_split_method":"cut5","batch_size":1,
          "media_type":"wav","streaming_mode":False,"seed":42,"parallel_infer":True}
    data=json.dumps(body).encode()
    for a in range(3):
        try:
            req=urllib.request.Request("http://127.0.0.1:9880/tts",data=data,headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=300) as r: raw=r.read()
            if raw[:4]!=b"RIFF": print("nonwav",raw[:80]); time.sleep(3); continue
            open(outpath,"wb").write(raw); return True
        except Exception as e: print("err",e); time.sleep(5)
    return False
for k,v in LINES.items():
    ok=synth(v["text"],v["ref"],prompt_for(v["ref"]),os.path.join(OUT,f"{k}.wav"))
    print(f"  current {k} ({v['ref']}): {'OK' if ok else 'FAIL'}")
