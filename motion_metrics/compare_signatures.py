#!/usr/bin/env python3
"""Cross-project motion signature comparison.
Reads reftrack/*_grid.json (reference clips, dense-flow grid) + Rem analytic
fingerprint CSVs, and emits comparison figures + a machine-readable summary.
"""
import os, sys, json, glob, csv
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = "/home/redzeplin/work/motion_metrics"
RT = os.path.join(ROOT, "reftrack")
FP = os.path.join(ROOT, "fingerprint")
OUT = os.path.join(ROOT, "compare_out"); os.makedirs(OUT, exist_ok=True)

LABEL = {
 "ref_hiyori": "Live2D official\nHiyori sample",
 "ref_showcase": "Faf 2.0 rigging\nshowcase",
 "ref_vtuber": "2wintails\nVTuber talk",
 "ref_companion": "Desktop AI\nCompanion",
 "mh_0001": "MekaHime 01", "mh_0004": "MekaHime 04", "mh_0007": "MekaHime 07",
}
ORDER = ["ref_hiyori","ref_showcase","ref_vtuber","ref_companion","mh_0001","mh_0004","mh_0007"]

def load_ref():
    out = {}
    for tag in ORDER:
        p = os.path.join(RT, f"{tag}_grid.json")
        if not os.path.exists(p): continue
        d = json.load(open(p)); sig = d["signature"]; cells = d["cells"]
        rms = np.array([c["rms_speed"] for c in cells])
        thr = 0.15 * rms.max()
        out[tag] = {"sig": sig, "active_cells": int((rms > thr).sum()),
                    "n_cells": len(cells)}
    return out

def fp_active(tag):
    p = os.path.join(FP, f"{tag}_params.csv")
    if not os.path.exists(p): return None
    rows = list(csv.DictReader(open(p)))
    act = [r for r in rows if float(r["range"]) > 1e-4]
    return {"n_total": len(rows), "n_active": len(act),
            "regions": sorted(set(r["region"] for r in act))}

def main():
    ref = load_ref()

    # Fig 1: dominant frequency + global motion energy
    tags = [t for t in ORDER if t in ref]
    dom = [ref[t]["sig"]["global"]["dom_freq_hz"] for t in tags]
    rms = [ref[t]["sig"]["global"]["rms_speed"] for t in tags]
    fig, ax = plt.subplots(1, 2, figsize=(14, 5))
    ax[0].bar(range(len(tags)), dom, color="#1f77b4")
    ax[0].axhspan(0.04, 0.18, color="green", alpha=0.12, label="idle-sway band 0.04-0.18 Hz")
    ax[0].set_xticks(range(len(tags))); ax[0].set_xticklabels([LABEL[t] for t in tags], fontsize=7)
    ax[0].set_ylabel("dominant motion frequency (Hz)")
    ax[0].set_title("Dominant motion frequency per reference clip\n(dense-flow grid global speed)", fontsize=10)
    ax[0].legend(fontsize=8)
    ax[1].bar(range(len(tags)), rms, color="#d62728")
    ax[1].set_xticks(range(len(tags))); ax[1].set_xticklabels([LABEL[t] for t in tags], fontsize=7)
    ax[1].set_ylabel("global RMS flow speed (px/frame @300w)")
    ax[1].set_title("Overall motion energy\n(MekaHime higher = real camera footage + noise)", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "cmp_freq_energy.png"), dpi=120); plt.close(fig)

    # Fig 2: region energy share (vertical bands top/mid/bottom)
    fig, ax = plt.subplots(1, 2, figsize=(14, 5))
    tb = ["top","mid","bottom"]; lr = ["left","center","right"]
    bottom = np.zeros(len(tags)); colors = ["#ffbb78","#ff7f0e","#8c564b"]
    for i, b in enumerate(tb):
        vals = [ref[t]["sig"]["region_energy_share"][b] for t in tags]
        ax[0].bar(range(len(tags)), vals, bottom=bottom, label=b, color=colors[i]); bottom += vals
    ax[0].set_xticks(range(len(tags))); ax[0].set_xticklabels([LABEL[t] for t in tags], fontsize=7)
    ax[0].set_ylabel("energy share"); ax[0].legend(); ax[0].set_title("Vertical motion distribution (top=head/hair-top)", fontsize=10)
    bottom = np.zeros(len(tags)); colors = ["#aec7e8","#1f77b4","#9467bd"]
    for i, b in enumerate(lr):
        vals = [ref[t]["sig"]["region_energy_share"][b] for t in tags]
        ax[1].bar(range(len(tags)), vals, bottom=bottom, label=b, color=colors[i]); bottom += vals
    ax[1].set_xticks(range(len(tags))); ax[1].set_xticklabels([LABEL[t] for t in tags], fontsize=7)
    ax[1].set_ylabel("energy share"); ax[1].legend(); ax[1].set_title("Horizontal motion distribution (left/center/right hair)", fontsize=10)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "cmp_region_share.png"), dpi=120); plt.close(fig)

    # Fig 3: motion RICHNESS - number of independent moving signals
    rich_labels = []; rich_vals = []; rich_col = []
    for t in ["idle_sway","idle_rest","idle_onehand"]:
        a = fp_active(t)
        if a: rich_labels.append(f"Rem {t}\n(current)"); rich_vals.append(a["n_active"]); rich_col.append("#d62728")
    for t in ["gesture_egao","gesture_bikkuri","gesture_nod"]:
        a = fp_active(t)
        if a: rich_labels.append(f"Rem {t}\n(orig rig)"); rich_vals.append(a["n_active"]); rich_col.append("#2ca02c")
    for t in tags:
        rich_labels.append(LABEL[t] + f"\n(grid {ref[t]['n_cells']})"); rich_vals.append(ref[t]["active_cells"]); rich_col.append("#1f77b4")
    fig, ax = plt.subplots(figsize=(14, 5.5))
    ax.bar(range(len(rich_labels)), rich_vals, color=rich_col)
    for i, v in enumerate(rich_vals): ax.text(i, v + 0.4, str(v), ha="center", fontsize=8)
    ax.set_xticks(range(len(rich_labels))); ax.set_xticklabels(rich_labels, fontsize=7, rotation=0)
    ax.set_ylabel("# independent moving signals")
    ax.set_title("Motion RICHNESS: Rem idle (red, params>1e-4) vs Rem original gestures (green) "
                 "vs reference clips (blue, active grid cells of 64)\n"
                 "Rem's NEW idles move ~6 signals; original rig gestures move 50-70; references light up dozens of points", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "cmp_richness.png"), dpi=120); plt.close(fig)

    # summary json
    summ = {"reference": {t: ref[t]["sig"] for t in tags},
            "reference_active_cells": {t: ref[t]["active_cells"] for t in tags},
            "rem_idle": {t: fp_active(t) for t in ["idle_sway","idle_rest","idle_onehand"]},
            "rem_gesture": {t: fp_active(t) for t in ["gesture_egao","gesture_bikkuri","gesture_nod"]}}
    json.dump(summ, open(os.path.join(OUT, "comparison_summary.json"), "w"), indent=1)
    print("wrote figs + comparison_summary.json to", OUT)
    for t in tags:
        s = ref[t]["sig"]["global"]
        print(f"{t:14s} domHz={s['dom_freq_hz']:.3f} rms={s['rms_speed']:.2f} activecells={ref[t]['active_cells']}/{ref[t]['n_cells']}")

if __name__ == "__main__":
    main()
