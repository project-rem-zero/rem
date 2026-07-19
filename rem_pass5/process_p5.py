import os, glob, sys, json, re, numpy as np
import soundfile as sf
import librosa
from pydub import AudioSegment, silence
from resemblyzer import VoiceEncoder, preprocess_wav
from faster_whisper import WhisperModel
from sklearn.cluster import AgglomerativeClustering
from collections import Counter

WORK = "/home/redzeplin/work/rem_pass5"
VOC_SEP = WORK + "/vocals/sep"
OUT_DIR = "/home/redzeplin/ai-character/data/voice_refs/rem_en_pass5"
OUT_LIST = "/home/redzeplin/ai-character/data/voice_refs/rem_en_pass5.list"
REF = "/home/redzeplin/work/rem_pass1/rem_ref_embed.npy"
SIM_THRESH = 0.80           # strict second-check gate vs ref
MIN_S, MAX_S = 2.0, 12.0
TARGET_SR = 32000
CLUSTER_DIST = 0.65         # cosine distance threshold for agglomerative clustering
MIN_SEG_FOR_CLUSTER = 6     # below this, skip clustering and use per-seg gate only

os.makedirs(OUT_DIR, exist_ok=True)
ref_emb = np.load(REF)
ref_emb = ref_emb / (np.linalg.norm(ref_emb) + 1e-9)
enc = VoiceEncoder("cpu")
print("Loading whisper (cpu, int8)...", flush=True)
wmodel = WhisperModel("base.en", device="cpu", compute_type="int8")

vocal_files = sorted(glob.glob(VOC_SEP + "/*/*/vocals.wav"))
print(f"Vocal stems found={len(vocal_files)}", flush=True)
for vf in vocal_files:
    print("  stem:", vf, flush=True)

stats = dict(segs_total=0, rej_short=0, rej_notrem_cluster=0, rej_sim=0, rej_transcript=0, kept=0,
             rej_sim_scores=[], clusters_per_ep={}, rem_cluster_score={})
clips = []  # (sim, text, wav32, epname)

def is_garbage(t):
    t = t.strip()
    if len(t) < 2: return True
    letters = re.sub(r"[^a-zA-Z]", "", t)
    if len(letters) < 2: return True
    words = t.split()
    if words:
        if len(set(words)) <= 2 and len(words) >= 6: return True
        c = Counter(words)
        if len(words) >= 8 and c.most_common(1)[0][1] / len(words) > 0.6: return True
    return False

WHISPER_KW = dict(
    language="en", beam_size=5, vad_filter=True,
    condition_on_previous_text=False,
    compression_ratio_threshold=2.4,
    log_prob_threshold=-1.0,
    no_speech_threshold=0.6,
    temperature=0.0,
)

def seg_to_arrays(seg):
    sr_seg = seg.frame_rate
    samples = np.array(seg.get_array_of_samples()).astype(np.float32)
    if seg.sample_width == 2: samples /= 32768.0
    elif seg.sample_width == 4: samples /= 2147483648.0
    return samples, sr_seg

for n, vf in enumerate(vocal_files, 1):
    # episode name from folder: sep/<model>/<epbasename>/vocals.wav -> epbasename
    epname = os.path.basename(os.path.dirname(vf))
    try:
        audio = AudioSegment.from_wav(vf).set_channels(1)
    except Exception as e:
        print("load fail", vf, e, flush=True); continue
    chunks = silence.split_on_silence(
        audio, min_silence_len=350, silence_thresh=audio.dBFS-16, keep_silence=150)
    pending, buf = [], AudioSegment.empty()
    for c in chunks:
        if len(buf) == 0: buf = c
        elif len(buf) + len(c) <= MAX_S*1000: buf += c
        else: pending.append(buf); buf = c
    if len(buf) > 0: pending.append(buf)

    # ---- Pass A: build embeddings for all segments of this episode ----
    seg_data = []  # (seg, samples, sr, emb)
    for seg in pending:
        dur = len(seg)/1000.0
        stats["segs_total"] += 1
        if dur < MIN_S: stats["rej_short"] += 1; continue
        if dur > MAX_S: seg = seg[:int(MAX_S*1000)]; dur = MAX_S
        samples, sr_seg = seg_to_arrays(seg)
        wav16 = librosa.resample(samples, orig_sr=sr_seg, target_sr=16000) if sr_seg!=16000 else samples
        try:
            pw = preprocess_wav(wav16, source_sr=16000)
            if len(pw) < 16000*0.6: stats["rej_short"] += 1; continue
            emb = enc.embed_utterance(pw)
            emb = emb / (np.linalg.norm(emb) + 1e-9)
        except Exception:
            stats["rej_short"] += 1; continue
        seg_data.append((seg, samples, sr_seg, emb, wav16))

    if not seg_data:
        print(f"[{n}/{len(vocal_files)}] {epname}: no usable segs", flush=True); continue

    embs = np.vstack([d[3] for d in seg_data])

    # ---- DIARIZATION via agglomerative clustering ----
    if len(seg_data) >= MIN_SEG_FOR_CLUSTER:
        clustering = AgglomerativeClustering(
            n_clusters=None, distance_threshold=CLUSTER_DIST,
            metric="cosine", linkage="average")
        labels = clustering.fit_predict(embs)
        n_clusters = len(set(labels))
        # centroid per cluster, score vs ref
        best_label, best_score = None, -1.0
        cluster_scores = {}
        for lab in set(labels):
            cen = embs[labels == lab].mean(axis=0)
            cen = cen / (np.linalg.norm(cen) + 1e-9)
            sc = float(cen @ ref_emb)
            cluster_scores[int(lab)] = (round(sc,3), int((labels==lab).sum()))
            if sc > best_score:
                best_score, best_label = sc, lab
        stats["clusters_per_ep"][epname] = {"n_clusters": n_clusters, "cluster_scores": cluster_scores}
        stats["rem_cluster_score"][epname] = {"rem_label": int(best_label), "centroid_score": round(best_score,3),
                                              "rem_seg_count": int((labels==best_label).sum())}
        keep_mask = labels == best_label
        print(f"[{n}/{len(vocal_files)}] {epname}: segs={len(seg_data)} clusters={n_clusters} "
              f"rem_label={best_label} score={best_score:.3f} rem_segs={int(keep_mask.sum())}", flush=True)
    else:
        # too few segments to cluster meaningfully; rely on per-seg gate
        keep_mask = np.ones(len(seg_data), dtype=bool)
        stats["clusters_per_ep"][epname] = {"n_clusters": "skip(<min)", "cluster_scores": {}}
        print(f"[{n}/{len(vocal_files)}] {epname}: segs={len(seg_data)} (clustering skipped, per-seg gate only)", flush=True)

    # ---- Pass B: within Rem cluster, strict gate + transcribe ----
    for i, (seg, samples, sr_seg, emb, wav16) in enumerate(seg_data):
        if not keep_mask[i]:
            stats["rej_notrem_cluster"] += 1
            continue
        sim = float(emb @ ref_emb)
        if sim < SIM_THRESH:
            stats["rej_sim"] += 1; stats["rej_sim_scores"].append(sim); continue
        try:
            segments, info = wmodel.transcribe(wav16, **WHISPER_KW)
            text = " ".join(s.text for s in segments).strip()
        except Exception:
            stats["rej_transcript"] += 1; continue
        if info.language != "en" or is_garbage(text):
            stats["rej_transcript"] += 1; continue
        wav32 = librosa.resample(samples, orig_sr=sr_seg, target_sr=TARGET_SR) if sr_seg!=TARGET_SR else samples
        clips.append((sim, text, wav32, epname))
        stats["kept"] += 1

# ---- write clips ----
lines = []
for i, (sim, text, wav32, epname) in enumerate(clips):
    fn = f"rem_p5_{i:04d}.wav"
    path = os.path.join(OUT_DIR, fn)
    sf.write(path, wav32, TARGET_SR, subtype="PCM_16")
    lines.append(f"{path}|Rem|en|{text}")
with open(OUT_LIST, "w") as f:
    f.write("\n".join(lines) + ("\n" if lines else ""))

total_sec = sum(len(w)/TARGET_SR for _,_,w,_ in clips)
rej_scores = stats["rej_sim_scores"]
summary = dict(
    episodes=len(vocal_files),
    segs_total=stats["segs_total"], kept=stats["kept"],
    rej_short=stats["rej_short"], rej_notrem_cluster=stats["rej_notrem_cluster"],
    rej_sim=stats["rej_sim"], rej_transcript=stats["rej_transcript"],
    total_minutes=round(total_sec/60,2), sim_thresh=SIM_THRESH, cluster_dist=CLUSTER_DIST,
    rej_sim_score_mean=round(float(np.mean(rej_scores)),3) if rej_scores else None,
    rej_sim_score_max=round(float(np.max(rej_scores)),3) if rej_scores else None,
    kept_sim_min=round(min(c[0] for c in clips),3) if clips else None,
    kept_sim_mean=round(float(np.mean([c[0] for c in clips])),3) if clips else None,
    kept_sim_max=round(max(c[0] for c in clips),3) if clips else None,
    clusters_per_ep=stats["clusters_per_ep"],
    rem_cluster_score=stats["rem_cluster_score"],
)
with open(WORK+"/summary.json","w") as f: json.dump(summary, f, indent=2)
print("=== SUMMARY ===", flush=True)
print(json.dumps(summary, indent=2), flush=True)
print("=== SAMPLE TRANSCRIPTS ===", flush=True)
for sim,text,_,ep in sorted(clips, key=lambda x:-x[0])[:12]:
    print(f"  ({sim:.3f}) [{ep[-12:]}] {text[:110]}", flush=True)
print("=== DONE PROCESS ===", flush=True)
