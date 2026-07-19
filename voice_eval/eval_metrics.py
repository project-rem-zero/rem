#!/usr/bin/env python3
"""
Reusable per-pass voice-evaluation metrics.
Runs the 3 standing assessments and emits results.json + scorecard.md.

All heavy work (resemblyzer GE2E embed, faster-whisper, parselmouth) runs on CPU
to spare the 4090 that serves live Rem.

Inputs are passed as flags; designed to be called by eval_pass.sh after wavs exist.
"""
import argparse, glob, json, os, re, sys, statistics
from pathlib import Path
import numpy as np

# ---------- prosody (parselmouth) ----------
import parselmouth
from parselmouth.praat import call

def prosody(wav):
    snd = parselmouth.Sound(wav)
    pitch = snd.to_pitch(time_step=0.01, pitch_floor=75, pitch_ceiling=600)
    f0 = pitch.selected_array['frequency']
    f0 = f0[f0 > 0]
    out = {"dur": round(snd.get_total_duration(), 2),
           "voiced_frac": round(float(len(f0)) / max(1, len(pitch.selected_array['frequency'])), 2)}
    if len(f0) < 5:
        out.update({"f0_med": None, "range_st": None, "cv": None, "int_dyn_db": None})
        return out
    p5, p95 = np.percentile(f0, 5), np.percentile(f0, 95)
    out["f0_med"] = round(float(np.median(f0)), 1)
    out["range_st"] = round(float(12 * np.log2(p95 / p5)), 1)
    out["cv"] = round(float(np.std(f0) / np.mean(f0)), 3)
    # intensity dynamics
    try:
        inten = snd.to_intensity(minimum_pitch=75)
        iv = inten.values[0]
        iv = iv[np.isfinite(iv)]
        iv = iv[iv > 0]
        out["int_dyn_db"] = round(float(np.percentile(iv, 95) - np.percentile(iv, 5)), 1)
    except Exception:
        out["int_dyn_db"] = None
    return out

# ---------- speaker embedding (resemblyzer GE2E) ----------
def get_encoder():
    from resemblyzer import VoiceEncoder
    return VoiceEncoder("cpu")

def embed(enc, wav):
    from resemblyzer import preprocess_wav
    w = preprocess_wav(Path(wav))
    return enc.embed_utterance(w)  # L2-normalized

def cos(a, b):
    return float(np.dot(a, b))  # both unit norm

# ---------- transcription (faster-whisper) ----------
_WHISPER = None
def transcribe(wav):
    global _WHISPER
    if _WHISPER is None:
        from faster_whisper import WhisperModel
        _WHISPER = WhisperModel("base", device="cpu", compute_type="int8")
    segs, _ = _WHISPER.transcribe(wav, language="en", beam_size=5)
    return " ".join(s.text for s in segs).strip()

def norm_words(t):
    t = re.sub(r"[^a-z0-9' ]", " ", t.lower())
    return [w for w in t.split() if w]

def wer(ref, hyp):
    r, h = norm_words(ref), norm_words(hyp)
    n, m = len(r), len(h)
    if n == 0:
        return 0.0 if m == 0 else 1.0
    d = list(range(m + 1))
    for i in range(1, n + 1):
        prev = d[0]; d[0] = i
        for j in range(1, m + 1):
            cur = d[j]
            d[j] = min(d[j] + 1, d[j - 1] + 1, prev + (r[i - 1] != h[j - 1]))
            prev = cur
    return round(d[m] / n, 3)

# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pass-name", required=True)
    ap.add_argument("--pass-label", default="")      # e.g. "v2ProPlus"
    ap.add_argument("--cur-label", default="rem_enp3 v2 (live)")
    ap.add_argument("--out-dir", required=True)       # contains pass/ and current/ wav dirs
    ap.add_argument("--lines", required=True)
    ap.add_argument("--real-dirs", required=True)     # comma-separated dirs of REAL english-dub rem clips
    ap.add_argument("--mekahime-wavs", default="")    # dir of real Amika wavs (different-speaker baseline)
    ap.add_argument("--mekahime-json", default="")
    ap.add_argument("--n-real", type=int, default=50)
    args = ap.parse_args()

    lines = json.load(open(args.lines))
    outdir = Path(args.out_dir)
    pass_dir = outdir / "pass"
    cur_dir = outdir / "current"

    emotions = list(lines["emotion_lines"].keys())
    fid_keys = list(lines["fidelity_lines"].keys())

    enc = get_encoder()
    res = {"pass_name": args.pass_name, "pass_label": args.pass_label, "cur_label": args.cur_label}

    # ===== ASSESSMENT 1: fidelity to real english-dub Rem =====
    real_wavs = []
    for d in args.real_dirs.split(","):
        real_wavs += sorted(glob.glob(os.path.join(d.strip(), "*.wav")))
    real_wavs = sorted(set(real_wavs))
    # deterministic spread sample
    if len(real_wavs) > args.n_real:
        step = len(real_wavs) / args.n_real
        cent_sample = [real_wavs[int(i * step)] for i in range(args.n_real)]
    else:
        cent_sample = real_wavs
    cent_set = set(cent_sample)
    cent_embs = [embed(enc, w) for w in cent_sample]
    centroid = np.mean(cent_embs, axis=0)
    centroid = centroid / np.linalg.norm(centroid)

    # same-speaker baseline: held-out real clips vs centroid
    heldout = [w for w in real_wavs if w not in cent_set]
    if len(heldout) > 25:
        step = len(heldout) / 25
        heldout = [heldout[int(i * step)] for i in range(25)]
    same_spk = [cos(embed(enc, w), centroid) for w in heldout]

    # different-speaker baseline: mekahime (real Amika)
    diff_spk = []
    if args.mekahime_wavs and os.path.isdir(args.mekahime_wavs):
        mk = sorted(glob.glob(os.path.join(args.mekahime_wavs, "*.wav")))[:15]
        diff_spk = [cos(embed(enc, w), centroid) for w in mk]

    def voice_fid(vdir):
        # fidelity-line synths (neutral ref -> isolates trained model timbre)
        fid = {k: cos(embed(enc, str(vdir / f"fid_{k}.wav")), centroid) for k in fid_keys
               if (vdir / f"fid_{k}.wav").exists()}
        # all-synth (fid + emotion) average -> robust voice id
        allw = list(fid.values())
        for e in emotions:
            p = vdir / f"emo_{e}.wav"
            if p.exists():
                allw.append(cos(embed(enc, str(p)), centroid))
        return {"per_fid_line": {k: round(v, 4) for k, v in fid.items()},
                "fid_mean": round(float(np.mean(list(fid.values()))), 4) if fid else None,
                "all_synth_mean": round(float(np.mean(allw)), 4) if allw else None}

    res["assessment1_fidelity"] = {
        "n_real_centroid": len(cent_sample),
        "same_speaker_baseline": {"mean": round(float(np.mean(same_spk)), 4),
                                   "min": round(float(np.min(same_spk)), 4),
                                   "max": round(float(np.max(same_spk)), 4),
                                   "n": len(same_spk)},
        "diff_speaker_baseline_mekahime": ({"mean": round(float(np.mean(diff_spk)), 4),
                                            "n": len(diff_spk)} if diff_spk else None),
        "current": voice_fid(cur_dir),
        "pass": voice_fid(pass_dir),
    }

    # ===== ASSESSMENT 2: emotion implementation + naturalness =====
    def voice_emotions(vdir):
        out = {}
        for e in emotions:
            p = vdir / f"emo_{e}.wav"
            if not p.exists():
                out[e] = {"error": "missing wav"}; continue
            pr = prosody(str(p))
            hyp = transcribe(str(p))
            pr["transcript"] = hyp
            pr["wer"] = wer(lines["emotion_lines"][e], hyp)
            out[e] = pr
        return out

    cur_emo = voice_emotions(cur_dir)
    pass_emo = voice_emotions(pass_dir)

    # distinctness across emotions for pass (f0_med spread + range spread)
    def distinct(emo):
        meds = [emo[e]["f0_med"] for e in emotions if emo[e].get("f0_med")]
        rngs = [emo[e]["range_st"] for e in emotions if emo[e].get("range_st")]
        return {"f0_med_spread_hz": round(max(meds) - min(meds), 1) if meds else None,
                "range_st_spread": round(max(rngs) - min(rngs), 1) if rngs else None}

    # sweet-spot check: ~12-17 ST @ 205-290 Hz
    def sweet(emo):
        flags = {}
        for e in emotions:
            d = emo[e]
            if not d.get("f0_med"):
                flags[e] = "NO_PITCH/garble"; continue
            issues = []
            if d["f0_med"] > 300: issues.append("squeaky(>300Hz)")
            if d["f0_med"] < 195: issues.append("low(<195Hz)")
            if d["range_st"] is not None and d["range_st"] < 10: issues.append("flat(<10ST)")
            if d["range_st"] is not None and d["range_st"] > 22: issues.append("over-swung(>22ST)")
            if d["wer"] is not None and d["wer"] > 0.30: issues.append(f"garble(WER={d['wer']})")
            if d["dur"] < 1.5: issues.append("truncated")
            flags[e] = "OK" if not issues else ",".join(issues)
        return flags

    res["assessment2_emotion"] = {
        "current": cur_emo, "pass": pass_emo,
        "pass_distinctness": distinct(pass_emo),
        "current_distinctness": distinct(cur_emo),
        "pass_sweetspot_flags": sweet(pass_emo),
        "current_sweetspot_flags": sweet(cur_emo),
    }

    # ===== ASSESSMENT 3: MekaHime naturalness benchmark =====
    mk = None
    if args.mekahime_json and os.path.exists(args.mekahime_json):
        data = json.load(open(args.mekahime_json))
        # filter clips that actually have speech
        rows = [r for r in data if r.get("words", 0) > 5 and r.get("f0_med")]
        meds = [r["f0_med"] for r in rows]
        rngs = [r["f0_range_st"] for r in rows]
        cvs = [r["f0_cv"] for r in rows]
        mk = {"n": len(rows),
              "f0_med_median": round(statistics.median(meds), 1),
              "range_st_median": round(statistics.median(rngs), 1),
              "cv_median": round(statistics.median(cvs), 3),
              "note": "raw json incl. male-interviewer contamination; README states Amika's clean expressive range ~15-18 ST, median ~251 Hz, cv ~0.5"}
        # use README clean anchors for gap
        anchor = {"range_st": 16.5, "f0_med": 251.0, "cv": 0.5}
        gap = {}
        for e in emotions:
            d = pass_emo[e]
            if not d.get("f0_med"):
                gap[e] = {"error": "garble"}; continue
            gap[e] = {"range_st_gap": round(d["range_st"] - anchor["range_st"], 1),
                      "f0_med_gap_hz": round(d["f0_med"] - anchor["f0_med"], 1),
                      "cv_gap": round((d["cv"] or 0) - anchor["cv"], 3)}
        res["assessment3_mekahime"] = {"mekahime_raw": mk, "clean_anchor": anchor, "pass_gap_per_emotion": gap}

    json.dump(res, open(outdir / "results.json", "w"), indent=2)
    write_scorecard(res, outdir, emotions, fid_keys)
    print("WROTE", outdir / "results.json", "and", outdir / "scorecard.md")

def write_scorecard(res, outdir, emotions, fid_keys):
    a1 = res["assessment1_fidelity"]; a2 = res["assessment2_emotion"]
    a3 = res.get("assessment3_mekahime")
    L = []
    L.append(f"# Voice Eval Scorecard — pass `{res['pass_name']}` ({res['pass_label']})")
    L.append("")
    L.append(f"Comparison: **NEW {res['pass_name']} ({res['pass_label']})**  vs  **CURRENT {res['cur_label']}**")
    L.append("")
    L.append("Generated by `~/work/voice_eval/eval_pass.sh` (reusable; same treatment every pass). "
             "All embed/whisper/prosody on CPU. Live :9880 untouched; new pass synthesized on a temp api then torn down.")
    L.append("")
    # ---- A1 ----
    L.append("## Assessment 1 — Fidelity to real English-dub Rem (ground truth)")
    L.append(f"GE2E (resemblyzer) cosine to a centroid of {a1['n_real_centroid']} real English-dub Rem clips.")
    sb = a1["same_speaker_baseline"]
    L.append(f"- **Same-speaker baseline** (held-out real Rem clips → centroid): mean **{sb['mean']}** "
             f"(range {sb['min']}–{sb['max']}, n={sb['n']}) — this is the ceiling a perfect clone approaches.")
    if a1["diff_speaker_baseline_mekahime"]:
        db = a1["diff_speaker_baseline_mekahime"]
        L.append(f"- **Different-speaker baseline** (real Amika/MekaHime → centroid): mean **{db['mean']}** (n={db['n']}) — the floor.")
    cf = a1["current"]; pf = a1["pass"]
    L.append("")
    L.append("| voice | fidelity-line mean (neutral-ref) | all-synth mean |")
    L.append("|---|---|---|")
    L.append(f"| CURRENT ({res['cur_label']}) | **{cf['fid_mean']}** | {cf['all_synth_mean']} |")
    L.append(f"| NEW {res['pass_name']} ({res['pass_label']}) | **{pf['fid_mean']}** | {pf['all_synth_mean']} |")
    L.append("")
    if cf['fid_mean'] is not None and pf['fid_mean'] is not None:
        winner = res['pass_name'] if pf['fid_mean'] > cf['fid_mean'] else "CURRENT"
        delta = round(abs(pf['fid_mean'] - cf['fid_mean']), 4)
        L.append(f"**KEY QUESTION — which sounds more like real English-dub Rem?** → **{winner}** "
                 f"(Δ cosine = {delta} on the clean neutral-ref fidelity lines).")
    L.append("")
    # ---- A2 ----
    L.append("## Assessment 2 — Emotion implementation + naturalness")
    L.append("Per emotion via its own v2 emotion-bank ref. Prosody: parselmouth. Intelligibility: faster-whisper read-back + WER.")
    L.append("Sweet spot target = ~12–17 ST range @ 205–290 Hz median (natural Rem register; not squeaky/flat/truncated).")
    for label, key in [("CURRENT", "current"), (f"NEW {res['pass_name']}", "pass")]:
        emo = a2[key]; flags = a2[f"{key}_sweetspot_flags"]; dist = a2[f"{key}_distinctness"]
        L.append("")
        L.append(f"### {label}")
        L.append("| emotion | f0_med Hz | range ST | cv | int_dyn dB | dur s | WER | verdict |")
        L.append("|---|---|---|---|---|---|---|---|")
        for e in emotions:
            d = emo[e]
            if d.get("error"):
                L.append(f"| {e} | — | — | — | — | — | — | {d['error']} |"); continue
            L.append(f"| {e} | {d['f0_med']} | {d['range_st']} | {d['cv']} | {d.get('int_dyn_db')} | {d['dur']} | {d['wer']} | {flags[e]} |")
        L.append(f"\nDistinctness: f0_med spread **{dist['f0_med_spread_hz']} Hz**, range spread **{dist['range_st_spread']} ST** across the 4 emotions.")
        # transcripts
        L.append("\nWhisper read-back (intelligibility):")
        for e in emotions:
            d = emo[e]
            if not d.get("error"):
                L.append(f"- _{e}_: \"{d.get('transcript','')}\"")
    L.append("")
    # ---- A3 ----
    if a3:
        L.append("## Assessment 3 — MekaHime/Amika naturalness benchmark")
        mk = a3["mekahime_raw"]; anc = a3["clean_anchor"]
        L.append(f"Amika raw json (n={mk['n']}): f0_med median {mk['f0_med_median']} Hz, range {mk['range_st_median']} ST, cv {mk['cv_median']}.")
        L.append(f"_{mk['note']}_")
        L.append(f"Clean anchor used for the gap: range **{anc['range_st']} ST**, f0_med **{anc['f0_med']} Hz**, cv **{anc['cv']}**.")
        L.append("")
        L.append("| emotion (pass5) | range gap ST | f0_med gap Hz | cv gap |")
        L.append("|---|---|---|---|")
        for e in emotions:
            g = a3["pass_gap_per_emotion"][e]
            if g.get("error"):
                L.append(f"| {e} | — | — | {g['error']} |"); continue
            L.append(f"| {e} | {g['range_st_gap']:+} | {g['f0_med_gap_hz']:+} | {g['cv_gap']:+} |")
        L.append("\n(Gap near 0 = in Amika's naturalness ballpark. Large negative range = too flat; large +f0 = too high/squeaky.)")
    L.append("")
    L.append("## Limitations (honest)")
    L.append("- GE2E cosine measures **speaker timbre identity**, not accent, articulation or 'charm'. A higher number = closer voiceprint to the real-Rem centroid, but two passes within ~0.02 are perceptually close.")
    L.append("- The centroid is built from the real-dub training clips themselves, so the ceiling (same-speaker baseline) reflects intra-corpus variability, not a held-out gold recording.")
    L.append("- Prosody f0 range (p5–p95 ST) is sensitive to pitch-tracker octave errors and silence-edge jumps on short clips; treat ±1–2 ST as noise.")
    L.append("- WER from `whisper base` includes the model's own ASR errors; only WER spikes (>0.30) reliably indicate garble/truncation, not small differences.")
    L.append("- Amika benchmark uses README's cleaned anchor (15–18 ST) because the raw json is contaminated by a male interviewer voice; the raw medians are shown for transparency only.")
    open(outdir / "scorecard.md", "w").write("\n".join(L))

if __name__ == "__main__":
    main()
