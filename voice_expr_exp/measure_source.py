import glob, os, numpy as np, parselmouth, json, random
REAL="/home/redzeplin/rezero_sub/clips_clean_soft"
def prosody(wav):
    snd=parselmouth.Sound(wav)
    p=snd.to_pitch(time_step=0.01,pitch_floor=75,pitch_ceiling=600)
    f0=p.selected_array['frequency']; f0=f0[f0>0]
    if len(f0)<10: return None
    p5,p95=np.percentile(f0,5),np.percentile(f0,95)
    return {"dur":snd.get_total_duration(),"range_st":12*np.log2(p95/p5),
            "cv":float(np.std(f0)/np.mean(f0)),"f0_med":float(np.median(f0))}
allw=sorted(glob.glob(os.path.join(REAL,"*.wav")))
# deterministic spread sample of 80
N=80; step=len(allw)/N
samp=[allw[int(i*step)] for i in range(N)]
rows=[r for w in samp if (r:=prosody(w))]
st=np.array([r["range_st"] for r in rows]); cv=np.array([r["cv"] for r in rows])
dur=np.array([r["dur"] for r in rows]); f0m=np.array([r["f0_med"] for r in rows])
print(f"total clips in dir: {len(allw)}")
print(f"sampled (valid): {len(rows)}")
print(f"mean dur: {dur.mean():.2f}s   median dur: {np.median(dur):.2f}s")
print(f"f0 median (Hz): mean {f0m.mean():.0f}")
print("--- per-clip f0 range (semitones, p5-p95) ---")
print(f"  mean  range_st: {st.mean():.2f}")
print(f"  median range_st: {np.median(st):.2f}")
print(f"  p25/p75 range_st: {np.percentile(st,25):.2f} / {np.percentile(st,75):.2f}")
print(f"  max   range_st: {st.max():.2f}")
print(f"  frac clips >=12 ST: {(st>=12).mean()*100:.0f}%")
print(f"  mean cv: {cv.mean():.3f}")
# also pooled f0 across all sampled frames (corpus-wide range)
allf0=[]
for w in samp:
    snd=parselmouth.Sound(w); p=snd.to_pitch(time_step=0.01,pitch_floor=75,pitch_ceiling=600)
    f=p.selected_array['frequency']; allf0+=list(f[f>0])
allf0=np.array(allf0)
print(f"--- POOLED corpus f0 range (all sampled frames) ---")
print(f"  pooled p5-p95 range_st: {12*np.log2(np.percentile(allf0,95)/np.percentile(allf0,5)):.2f}")
print(f"  pooled p1-p99 range_st: {12*np.log2(np.percentile(allf0,99)/np.percentile(allf0,1)):.2f}")
json.dump({"mean_range_st":float(st.mean()),"median_range_st":float(np.median(st)),
           "frac_ge12":float((st>=12).mean()),"mean_cv":float(cv.mean()),
           "pooled_p5p95_st":float(12*np.log2(np.percentile(allf0,95)/np.percentile(allf0,5)))},
          open("/home/redzeplin/work/voice_expr_exp/source_pitch.json","w"),indent=2)
