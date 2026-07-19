#!/usr/bin/env python3
"""Generate motion_metrics_report.md from measurement JSONs in out/. Re-runnable.
Run measure_rem.py (--tag baseline / --tag after), measure_videos.py, then this."""
import os, sys, json, argparse, datetime, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

def load(p): return json.load(open(p)) if os.path.exists(p) else None
def med(xs):
    xs=[x for x in xs if x is not None and x==x]; return st.median(xs) if xs else float('nan')
def mean(xs):
    xs=[x for x in xs if x is not None and x==x]; return sum(xs)/len(xs) if xs else float('nan')
def corp(blob,key,sub="arm_agg"):
    return [r[sub].get(key) for r in blob["results"] if r.get(sub)]

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--before", default="baseline")
    ap.add_argument("--after", default="current")
    ap.add_argument("--outdir", default=os.path.join(HERE,"out"))
    a=ap.parse_args(); o=a.outdir
    before=load(f"{o}/rem_{a.before}.json"); after=load(f"{o}/rem_{a.after}.json")
    mek=load(f"{o}/mekahime_flow.json"); remvid=load(f"{o}/rem_rendered_flow.json")
    import numpy as np, smoothness as sm
    L=[]
    L.append("# Rem arm/body motion smoothness - metrics report")
    L.append(f"_Generated {datetime.datetime.now().isoformat(timespec='seconds')} by ~/work/motion_metrics/compare.py_")
    L.append("")
    L.append("TL;DR: Rem's per-gesture arm motion is measured ANALYTICALLY from the .motion3.json")
    L.append("curves (ground truth). The minimum-jerk model + Rem's own idle motions are the HARD")
    L.append("smoothness targets; MekaHime optical-flow is a soft corroborating reference (camera")
    L.append("noise + larger amplitude make her flow look rougher than she truly is).")
    L.append("")

    if before and after:
        L.append("## 1. Rem analytic arm-motion smoothness (param-curve gold standard)")
        L.append("")
        L.append(f"Sampled .motion3.json Bezier/linear/stepped curves @ {before['meta']['fs']:.0f} fps.")
        L.append(f"Arm params: {', '.join(before['meta']['arm_params'])}.")
        L.append(f"Only params moving > {before['meta']['move_thresh']} units are counted per gesture.")
        L.append("")
        L.append(f"- BEFORE tag `{a.before}` measured {before['meta']['measured_at']} (pre-smoothing snapshot)")
        L.append(f"- AFTER  tag `{a.after}` measured {after['meta']['measured_at']} (current/in-progress)")
        L.append("")
        rows=[("SPARC (arm mean) - less neg = smoother","sparc_mean"),
              ("LDLJ-V (arm mean) - less neg = smoother","ldlj_v_mean"),
              ("jerk_rms (arm max) - lower = smoother","jerk_rms_max"),
              ("max frame-delta (arm max) - the 'snap'","max_framedelta_max"),
              ("integrated sq jerk (sum)","int_sq_jerk_sum")]
        L.append("| metric | BEFORE median | AFTER median | BEFORE mean | AFTER mean |")
        L.append("|---|---:|---:|---:|---:|")
        for label,k in rows:
            L.append(f"| {label} | {med(corp(before,k)):.3f} | {med(corp(after,k)):.3f} | {mean(corp(before,k)):.3f} | {mean(corp(after,k)):.3f} |")
        L.append("")
        L.append("### Per-gesture scorecard (AFTER / current state, sorted by snap)")
        L.append("")
        L.append("| gesture | dur | arm SPARC mean | SPARC worst | LDLJ-V mean | jerk_rms max | max framedelta | mtime |")
        L.append("|---|--:|--:|--:|--:|--:|--:|--|")
        for r in sorted(after["results"], key=lambda x:x["arm_agg"].get("max_framedelta_max",0), reverse=True):
            ag=r["arm_agg"]
            L.append(f"| {r['motion'].replace('.motion3.json','')} | {r['dur_s']:.2f} | {ag.get('sparc_mean',float('nan')):.3f} | {ag.get('sparc_worst',float('nan')):.3f} | {ag.get('ldlj_v_mean',float('nan')):.3f} | {ag.get('jerk_rms_max',float('nan')):.0f} | {ag.get('max_framedelta_max',float('nan')):.3f} | {r['mtime'][11:]} |")
        L.append("")

    if mek and remvid:
        L.append("## 2. Cross-model optical-flow comparison (identical pipeline)")
        L.append("")
        L.append(f"Farneback dense flow on body ROI {mek['meta']['roi']}, {mek['meta']['win_s']}s windows,")
        L.append("speed = mean flow magnitude. SAME pipeline on Rem-rendered video and MekaHime clips.")
        L.append("")
        def cell(blob,k):
            c=blob["corpus_window_agg"].get(k,{}); return c.get("median",float('nan'))
        L.append(f"- MekaHime: {mek['meta']['n_clips']} clips, {mek['meta']['n_windows']} windows")
        L.append(f"- Rem-rendered: {remvid['meta']['n_clips']} clips, {remvid['meta']['n_windows']} windows")
        L.append("")
        L.append("| metric (window median) | Rem-rendered | MekaHime |")
        L.append("|---|---:|---:|")
        for k in ["sparc","ldlj_v","jerk_rms","vel_mean","max_framedelta"]:
            L.append(f"| {k} | {cell(remvid,k):.3f} | {cell(mek,k):.3f} |")
        L.append("")
        L.append(f"CAVEAT: MekaHime is REAL camera footage (vel_mean ~{cell(mek,'vel_mean'):.2f}, ~8x")
        L.append(f"Rem-rendered's ~{cell(remvid,'vel_mean'):.2f}) with compression/lighting noise that inflates")
        L.append("apparent roughness. Rem-rendered scores 'smoother' on flow mainly because it barely moves.")
        L.append("So absolute flow-SPARC is NOT a usable hard target; use sections 1 & 3.")
        L.append("")

    L.append("## 3. Reference smoothness anchors (the HARD targets)")
    L.append("")
    L.append("Minimum-jerk model: natural limb motion follows x(t)=A(10t^3-15t^4+6t^5), which")
    L.append("MINIMIZES integrated squared jerk (Flash & Hogan 1985). Its scores @60fps are the")
    L.append("theoretical 'maximally smooth' single-gesture anchor:")
    L.append("")
    L.append("| reference | SPARC | LDLJ-V | max framedelta |")
    L.append("|---|--:|--:|--:|")
    for dur,amp,nm in [(1.0,20,"min-jerk 1.0s amp20"),(1.5,20,"min-jerk 1.5s amp20"),(2.0,15,"min-jerk 2.0s amp15")]:
        n=int(dur*60)+1; t=np.linspace(0,1,n); pos=amp*(10*t**3-15*t**4+6*t**5)
        m=sm.position_metrics(pos,60)
        L.append(f"| {nm} | {m['sparc']:.3f} | {m['ldlj_v']:.3f} | {m['max_framedelta']:.3f} |")
    if after:
        idle=[r for r in after['results'] if r['motion'].startswith('act_normal')]
        if idle:
            ia=idle[0]['arm_agg']
            L.append(f"| Rem idle act_normal_w (in-engine ref) | {ia.get('sparc_mean',float('nan')):.3f} | {ia.get('ldlj_v_mean',float('nan')):.3f} | {ia.get('max_framedelta_max',float('nan')):.4f} |")
    L.append("")

    if after:
        L.append("## 4. Targets for the smoothing agent + gestures still failing")
        L.append("")
        L.append("HARD per-gesture arm targets (analytic param curves @60fps):")
        L.append("- max frame-delta < 0.5 units (the literal snap; idle ~0.008, min-jerk ~0.3)")
        L.append("- jerk_rms (max arm param) < 2000 (egao already ~1300; idle ~90)")
        L.append("- arm SPARC mean >= -1.9, SPARC worst >= -2.3 (min-jerk optimum ~ -1.4..-1.6)")
        L.append("- integrated squared jerk: flag any gesture > 5e7")
        L.append("")
        fails=[]
        for r in after['results']:
            ag=r['arm_agg']; bad=[]
            if ag.get('max_framedelta_max',0)>0.5: bad.append(f"framedelta {ag['max_framedelta_max']:.2f}")
            if ag.get('jerk_rms_max',0)>2000: bad.append(f"jerk_rms {ag['jerk_rms_max']:.0f}")
            if ag.get('sparc_worst',0)<-2.3: bad.append(f"SPARC_worst {ag['sparc_worst']:.2f}")
            if bad: fails.append((r['motion'].replace('.motion3.json',''), r['mtime'][11:], bad))
        fails.sort(key=lambda x:-len(x[2]))
        L.append(f"Gestures STILL exceeding targets (current state): {len(fails)} of {len(after['results'])}")
        L.append("")
        L.append("| gesture | mtime | failing metrics |")
        L.append("|---|--|--|")
        for nm,mt,bad in fails:
            L.append(f"| {nm} | {mt} | {'; '.join(bad)} |")
        L.append("")

    L.append("## 5. Research basis & metric selection (citations)")
    L.append("")
    L.append("Why these metrics capture 'snapping':")
    L.append("- Minimum-jerk model (Flash & Hogan 1985, J Neurosci 5(7):1688) - voluntary limb")
    L.append("  movement minimizes integrated squared JERK (3rd deriv of position). Lower jerk =")
    L.append("  more natural; snapping = jerk spikes. Primary physical anchor.")
    L.append("- Velocity/acceleration profile - natural reaches have a smooth bell-shaped velocity")
    L.append("  curve; snapping shows velocity spikes / acceleration discontinuities.")
    L.append("- max frame-delta - largest single-frame param change; most literal measure of a")
    L.append("  visible snap at render time.")
    L.append("- SPARC, Spectral Arc Length (Balasubramanian et al. 2015, IEEE TBME 62(4):1089;")
    L.append("  Balasubramanian et al. 2012, J NeuroEng Rehab 9:44) - arc length of normalized")
    L.append("  Fourier magnitude spectrum of the speed profile; dimensionless, amplitude-")
    L.append("  independent, lowest coefficient of variation of common metrics. Less neg = smoother.")
    L.append("- LDLJ-V, Log Dimensionless Jerk velocity-based (Balasubramanian 2015; ref impl")
    L.append("  github.com/siva82kb/smoothness) - dimensionless, amplitude+duration-normalized jerk.")
    L.append("  NOTE: misbehaves for very-low-amplitude long-duration motion (idle sway), so we")
    L.append("  weight SPARC + max-framedelta + raw jerk for cross-type comparison.")
    L.append("- VTuber/animation tooling judges motion by velocity-curve continuity / easing; abrupt")
    L.append("  keyframe transitions (linear/stepped segments, large inter-key jumps) create the")
    L.append("  high-frequency content that SPARC and jerk detect.")
    L.append("")
    L.append("Methodology (cross-model): Rem = analytic from curves (no measurement noise). MekaHime")
    L.append("has no accessible rig, so motion is estimated via dense optical flow on video, which")
    L.append("carries a noise floor + larger amplitude that inflates apparent roughness; hence flow")
    L.append("SPARC is a SOFT reference and the HARD targets come from the minimum-jerk model + Rem's")
    L.append("own idle motions. Prior study (MOTION_STUDY_FINDINGS.md, mekahime study_out) established")
    L.append("MekaHime's signature: slow continuous low-frequency sway (~0.04-0.10 Hz), body-as-unit,")
    L.append("emotion-driven amplitude - high TRUE smoothness with continuous motion (the qualitative goal).")
    L.append("")
    L.append("## 6. Re-running this measurement (prove the 'after')")
    L.append("")
    L.append("```")
    L.append("ssh ricksanchez")
    L.append("cd ~/work/motion_metrics")
    L.append("# after the smoothing agent finishes editing the motion files:")
    L.append("~/pw/bin/python3 measure_rem.py --tag after --fs 60")
    L.append("~/pw/bin/python3 compare.py --before baseline --after after")
    L.append("# (optional) re-render + re-flow Rem for the cross-model view:")
    L.append("~/pw/bin/python3 ~/run_harness_video.py")
    L.append("~/pw/bin/python3 measure_videos.py --glob '/home/redzeplin/rem_gesture_videos/0[1-6]_*.mp4' --tag rem_rendered")
    L.append("```")
    out=f"{o}/motion_metrics_report.md"
    open(out,"w").write("\n".join(L))
    print("wrote",out,"(",len(L),"lines )")

if __name__=="__main__":
    main()
