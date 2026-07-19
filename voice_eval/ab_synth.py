import argparse, json, os, urllib.request, time
LINES = {
 "ab_fixed": "Good morning, z. I practiced my voice again, do I sound more like me now? Be honest, I can take it.",
 "ab_roast": "Oh, look who finally showed up. I was starting to think you'd forgotten how doors work, Barusu.",
 "ab_soft":  "It's alright. You don't have to apologize. I'll always be right here beside you, no matter what.",
}
def synth(port, text, ref, prompt, outpath):
    body={"text":text,"text_lang":"en","ref_audio_path":ref,"prompt_text":prompt,
          "prompt_lang":"en","text_split_method":"cut5","batch_size":1,"media_type":"wav",
          "streaming_mode":False,"seed":42,"parallel_infer":True}
    data=json.dumps(body).encode()
    for a in range(3):
        try:
            req=urllib.request.Request(f"http://127.0.0.1:{port}/tts",data=data,headers={"Content-Type":"application/json"})
            with urllib.request.urlopen(req,timeout=300) as r: raw=r.read()
            if raw[:4]!=b"RIFF": time.sleep(3); continue
            open(outpath,"wb").write(raw); return True
        except Exception as e:
            print("err",e); time.sleep(5)
    return False
if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--port",required=True); ap.add_argument("--outdir",required=True)
    ap.add_argument("--ref",required=True); ap.add_argument("--prompt",required=True)
    a=ap.parse_args(); os.makedirs(a.outdir,exist_ok=True)
    for k,t in LINES.items():
        ok=synth(a.port,t,a.ref,a.prompt,os.path.join(a.outdir,k+".wav"))
        print(f"  {k}: {'OK' if ok else 'FAIL'}")
