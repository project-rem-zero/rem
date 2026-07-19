#!/usr/bin/env python3
"""Synthesize all eval lines against a running GPT-SoVITS api_v2 (read-only /tts).
Writes emo_<emotion>.wav and fid_<key>.wav into --outdir. Uses urllib (no extra deps)."""
import argparse, json, os, sys, time, urllib.request

def synth(port, text, ref, prompt, outpath, retries=3):
    body = {
        "text": text, "text_lang": "en",
        "ref_audio_path": ref, "prompt_text": prompt, "prompt_lang": "en",
        "text_split_method": "cut5", "batch_size": 1, "media_type": "wav",
        "streaming_mode": False, "seed": 42, "parallel_infer": True,
    }
    data = json.dumps(body).encode()
    last = None
    for a in range(retries):
        try:
            req = urllib.request.Request(f"http://127.0.0.1:{port}/tts", data=data,
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=300) as r:
                raw = r.read()
            if raw[:4] != b"RIFF":
                last = f"non-wav response: {raw[:120]!r}"; time.sleep(3); continue
            open(outpath, "wb").write(raw)
            return True, len(raw)
        except Exception as e:
            last = repr(e); time.sleep(5)
    return False, last

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--lines", required=True)
    ap.add_argument("--refs-dir", required=True)
    args = ap.parse_args()
    L = json.load(open(args.lines))
    os.makedirs(args.outdir, exist_ok=True)
    ok = True
    for e, text in L["emotion_lines"].items():
        rf = L["emotion_refs"][e]
        ref = os.path.join(args.refs_dir, rf["ref"])
        s, info = synth(args.port, text, ref, rf["prompt"], os.path.join(args.outdir, f"emo_{e}.wav"))
        print(f"  emo_{e}: {'OK' if s else 'FAIL'} {info}"); ok &= s
    fref = os.path.join(args.refs_dir, L["fidelity_ref"])
    fprompt = L["emotion_refs"]["neutral"]["prompt"]
    for k, text in L["fidelity_lines"].items():
        s, info = synth(args.port, text, fref, fprompt, os.path.join(args.outdir, f"fid_{k}.wav"))
        print(f"  fid_{k}: {'OK' if s else 'FAIL'} {info}"); ok &= s
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
