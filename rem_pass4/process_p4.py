import os, glob, sys, json, re, numpy as np
import soundfile as sf
import librosa
from pydub import AudioSegment, silence
from resemblyzer import VoiceEncoder, preprocess_wav
from faster_whisper import WhisperModel
from collections import Counter

WORK = "/home/redzeplin/work/rem_pass4"
VOC_SEP = WORK + "/vocals/sep"
OUT_DIR = "/home/redzeplin/ai-character/data/voice_refs/rem_en_pass4"
OUT_LIST = "/home/redzeplin/ai-character/data/voice_refs/rem_en_pass4.list"
REF = WORK + "/rem_ref_embed.npy"
SIM_THRESH = 0.82           # STRICT (up from pass-3's 0.80): full episodes are multi-speaker
MIN_S, MAX_S = 2.0, 12.0
TARGET_SR = 32000

os.makedirs(OUT_DIR, exist_ok=True)
ref_emb = np.load(REF)
enc = VoiceEncoder("cpu")
print("Loading whisper (cpu, int8)...", flush=True)
wmodel = WhisperModel("base.en", device="cpu", compute_type="int8")

# Dedup by YouTube video id: folder name is src_<q>_<videoid>. Keep first per id.
all_stems = sorted(glob.glob(VOC_SEP + "/*/*/vocals.wav"))
seen_ids, vocal_files, dup_skipped = set(), [], 0
for vf in all_stems:
    folder = os.path.basename(os.path.dirname(vf))  # src_q_videoid
    parts = folder.split("_", 2)
    vid = parts[2] if len(parts) == 3 else folder
    if vid in seen_ids:
        dup_skipped += 1; continue
    seen_ids.add(vid); vocal_files.append(vf)
print(f"Vocal stems total={len(all_stems)} unique_videos={len(vocal_files)} dup_skipped={dup_skipped}", flush=True)
print("VIDEO_IDS_USED=" + ",".join(sorted(seen_ids)), flush=True)

stats = dict(segs_total=0, rej_short=0, rej_sim=0, rej_transcript=0, rej_duptext=0, kept=0, rej_sim_scores=[])
clips = []  # (sim, text, wav32, videoid)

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

def norm_text(t):
    return re.sub(r"[^a-z0-9 ]", "", t.lower()).strip()

WHISPER_KW = dict(
    language="en", beam_size=5, vad_filter=True,
    condition_on_previous_text=False,
    compression_ratio_threshold=2.4,
    log_prob_threshold=-1.0,
    no_speech_threshold=0.6,
    temperature=0.0,
)

seen_norm_texts = set()  # near-duplicate transcript dedup (full episodes repeat lines across rips)

for n, vf in enumerate(vocal_files, 1):
    folder = os.path.basename(os.path.dirname(vf))
    parts = folder.split("_", 2)
    vid = parts[2] if len(parts) == 3 else folder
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

    for seg in pending:
        dur = len(seg)/1000.0
        stats["segs_total"] += 1
        if dur < MIN_S: stats["rej_short"] += 1; continue
        if dur > MAX_S: seg = seg[:int(MAX_S*1000)]; dur = MAX_S
        sr_seg = seg.frame_rate
        samples = np.array(seg.get_array_of_samples()).astype(np.float32)
        if seg.sample_width == 2: samples /= 32768.0
        elif seg.sample_width == 4: samples /= 2147483648.0
        wav16 = librosa.resample(samples, orig_sr=sr_seg, target_sr=16000) if sr_seg!=16000 else samples
        try:
            pw = preprocess_wav(wav16, source_sr=16000)
            if len(pw) < 16000*0.6: stats["rej_short"] += 1; continue
            emb = enc.embed_utterance(pw)
        except Exception:
            stats["rej_short"] += 1; continue
        sim = float(emb @ ref_emb / (np.linalg.norm(emb)*np.linalg.norm(ref_emb)))
        if sim < SIM_THRESH:
            stats["rej_sim"] += 1; stats["rej_sim_scores"].append(sim); continue
        try:
            segments, info = wmodel.transcribe(wav16, **WHISPER_KW)
            text = " ".join(s.text for s in segments).strip()
        except Exception:
            stats["rej_transcript"] += 1; continue
        if info.language != "en" or is_garbage(text):
            stats["rej_transcript"] += 1; continue
        nt = norm_text(text)
        if nt and nt in seen_norm_texts:
            stats["rej_duptext"] += 1; continue
        seen_norm_texts.add(nt)
        wav32 = librosa.resample(samples, orig_sr=sr_seg, target_sr=TARGET_SR) if sr_seg!=TARGET_SR else samples
        clips.append((sim, text, wav32, vid))
        stats["kept"] += 1
    print(f"[{n}/{len(vocal_files)}] {folder} kept_so_far={stats['kept']}", flush=True)

lines = []
for i, (sim, text, wav32, vid) in enumerate(clips):
    fn = f"rem_p4_{i:04d}.wav"
    path = os.path.join(OUT_DIR, fn)
    sf.write(path, wav32, TARGET_SR, subtype="PCM_16")
    lines.append(f"{path}|Rem|en|{text}")
with open(OUT_LIST, "w") as f:
    f.write("\n".join(lines) + ("\n" if lines else ""))

total_sec = sum(len(w)/TARGET_SR for _,_,w,_ in clips)
rej_scores = stats["rej_sim_scores"]
summary = dict(
    unique_videos=len(vocal_files), dup_videos_skipped=dup_skipped,
    segs_total=stats["segs_total"], kept=stats["kept"],
    rej_short=stats["rej_short"], rej_sim=stats["rej_sim"],
    rej_transcript=stats["rej_transcript"], rej_duptext=stats["rej_duptext"],
    total_minutes=round(total_sec/60,2), sim_thresh=SIM_THRESH,
    rej_sim_score_mean=round(float(np.mean(rej_scores)),3) if rej_scores else None,
    rej_sim_score_max=round(float(np.max(rej_scores)),3) if rej_scores else None,
    kept_sim_min=round(min(c[0] for c in clips),3) if clips else None,
    kept_sim_mean=round(float(np.mean([c[0] for c in clips])),3) if clips else None,
    kept_sim_max=round(max(c[0] for c in clips),3) if clips else None,
    video_ids_used=sorted(seen_ids),
)
with open(WORK+"/summary.json","w") as f: json.dump(summary, f, indent=2)
print("=== SUMMARY ===", flush=True)
print(json.dumps(summary, indent=2), flush=True)
print("=== SAMPLE TRANSCRIPTS ===", flush=True)
for sim,text,_,_ in sorted(clips, key=lambda x:-x[0])[:12]:
    print(f"  ({sim:.3f}) {text[:120]}", flush=True)
print("=== DONE PROCESS ===", flush=True)
