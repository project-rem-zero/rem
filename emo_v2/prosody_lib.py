import numpy as np, parselmouth, os
def measure(wav):
    snd=parselmouth.Sound(wav)
    dur=snd.get_total_duration()
    pitch=snd.to_pitch(time_step=0.01)
    f0=pitch.selected_array["frequency"]; f0=f0[f0>0]
    if len(f0)<5: return None
    p5,p50,p95=np.percentile(f0,[5,50,95])
    rng=12*np.log2(p95/p5) if p5>0 else 0
    cv=float(np.std(f0)/np.mean(f0))
    inten=snd.to_intensity(minimum_pitch=75)
    iv=inten.values[0]; iv=iv[np.isfinite(iv)]
    i5,i95=np.percentile(iv,[5,95]); idyn=i95-i5
    # voiced fraction = expressiveness/density proxy
    nframes=len(pitch.selected_array["frequency"])
    voiced=len(f0)/nframes if nframes else 0
    return dict(dur=round(dur,2),f0_med=round(p50),f0_min=round(p5),f0_max=round(p95),
        f0_range_st=round(rng,1),f0_cv=round(cv,2),int_dyn_db=round(idyn,1),
        voiced=round(voiced,2))
