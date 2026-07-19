# Rem multi-point motion tracking + reference-project mimicry study
_Generated 2026-06-26 on `ricksanchez` (CPU only). Read-only on Rem model/motion files — the motion-authoring agent owns all edits._

## TL;DR (for the authoring agent)
1. **The "50-60 motion values" memory is real and we have it exactly.** Rem's *original-rig* gesture
   files (`act_*.motion3.json`) each animate **130 parameter curves, of which 54-71 are actually
   moving** at once (bikkuri 71, egao 63, nod 54). That is the rich multi-point overlay the user
   remembers — it is Rem's own ground truth, not something to reverse-engineer from video.
2. **Rem's NEW idles are ~10x too sparse.** `rem_idle_sway / rest / onehand` each animate only **8
   curves, 6 active** (head X/Y/Z + body X/Z + breath). **Arms are literally flat (0 motion).** No
   hair, no ribbon, no clothing, no shoulders, no arms.
3. **Frequency is already correct.** Rem idle base sway runs **0.06-0.12 Hz** (8-17 s period), breath
   **~0.2 Hz**. Every reference idle/companion clip we tracked sits in the same **0.04-0.18 Hz** band.
   Do **not** speed the idle up — enrich it sideways.
4. **The missing ingredient is sympathetic, lagged secondary motion.** In Rem's own gold-standard
   gestures, hair/ribbon/clothing follow the head and **lag it by ~30-120 ms** with amplitude
   ~15-50 % of head sway. Reference clips show the same hair-lag (~67-133 ms). The idles have none.

---

## 1. Method & tooling (re-runnable)

All tools live in `~/work/motion_metrics/` on `ricksanchez`; run with `~/pw/bin/python3`.

| Tool | Purpose |
|---|---|
| `motion3_parser.py` (existing) | samples any `.motion3.json` Bezier/linear/stepped curve to a uniform fps grid |
| `smoothness.py` (existing) | SPARC (Spectral Arc Length), LDLJ-V, velocity/accel/jerk stats |
| `rem_fingerprint.py` (**new**) | extracts **every** animated param of a motion over time → per-param stats CSV, wide time-series CSV, small-multiples track plot, co-movement (lagged-corr to head) + correlation-heatmap plot |
| `multipoint_track.py` (**new**) | **dense optical-flow grid** tracker for reference video: dense Farneback flow per frame → 8×8=64 cells → per-cell (vx,vy,speed) time series → overlay (mean per-cell arrows + amplitude heat), per-cell track plot, signature JSON |
| `compare_signatures.py` (**new**) | merges reference grid signatures + Rem analytic fingerprints → comparison figures + `comparison_summary.json` |

### Why a dense-flow grid instead of facial landmarks
MediaPipe FaceMesh / dlib are trained on **photoreal human faces** and are unreliable on anime/Live2D
faces (and on stylized companion renders). Rather than report noisy/empty landmark tracks, the
reference tracker uses a **model-agnostic dense optical-flow grid**: 64 cells, each giving a velocity
signal — dozens of motion signals per clip with **no tracker drift**, which is exactly the
multi-value tracking-overlay idea. This is honest and uniform across all clips. (For Rem we don't need
video tracking at all — we read the rig curves directly, which is noise-free ground truth.)

**Citations for methods:** SPARC — Balasubramanian et al. 2015, *IEEE TBME* 62(4):1089; 2012,
*J NeuroEng Rehab* 9:44. Minimum-jerk natural-motion model — Flash & Hogan 1985, *J Neurosci* 5(7):1688.
Dense optical flow — Farnebäck 2003, *SCIA* (OpenCV `calcOpticalFlowFarneback`). Reference smoothness
impl. — github.com/siva82kb/smoothness.

---

## 2. Rem motion fingerprint (ground truth, analytic @60 fps)

Per-param value series for every curve a motion touches → `fingerprint/<tag>_timeseries.csv`,
`fingerprint/<tag>_params.csv`, and the small-multiples plot `fingerprint/<tag>_tracks.png`.

### 2a. Original-rig gestures = the rich gold standard
| gesture | dur | param curves | **active (>1e-4)** | regions that move (by summed amplitude) |
|---|--:|--:|--:|---|
| `act_bikkuri` (surprise) | 0.67 s | 130 | **71** | arm, ribbon, head, hair, body, brow, eye, mouth |
| `act_egao` (smile) | 1.33 s | 130 | **63** | ribbon, arm, head, hair, body, eye, mouth |
| `act_unazuku` (nod) | 1.67 s | 130 | **54** | ribbon, arm, hair, head, body, eye, mouth |

Example amplitudes (Live2D param units) inside `act_egao`:
- Head: `ParamAngleZ` range **28.1**, `ParamAngleY` 20.2, `ParamAngleX` 7.7.
- Hair (secondary): `ParamHairSide02` 7.7, `ParamHairBack04` 8.0, `ParamHairFront03` 6.0, `ParamHairSide` 4.0 → **hair ≈ 15-30 % of head ParamAngleZ amplitude**.
- Ribbon/cloth: `ParamBxSleeveL` 39, `ParamBxhairornament` 16, `ParamBxRibon01` 11, `ParamBxRibon02` 7.
- Body: `ParamBodyAngleX` 6, `ParamBreast` 36 (chest/breath sway), `ParamShoulder` 14.

**Co-movement (head as driver `ParamAngleX`, +lag = follower lags head):**
- `act_egao`: chest/stomach ribbon lag head ~**117 ms**; `ParamAngleZ` ~83 ms; forearm/hand ~33-50 ms (corr 0.92-0.96).
- `act_unazuku`: `ParamHairSide` lags head ~**33 ms** (corr 0.99); hand ~100 ms.
- `act_bikkuri` (big throw): shoulder ~117 ms, forearm ~270 ms, hands ~320 ms (a deliberate whip).

→ Plots: `gesture_egao_tracks.png`, `gesture_bikkuri_tracks.png`, `gesture_nod_tracks.png`,
`gesture_egao_corr.png`.

### 2b. Current idles = sparse
| idle | dur | active params | head ParamAngleZ | head ParamAngleX | body | breath | arms | dom freq |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| `rem_idle_sway` | 9 s | **6** | range 9 (±4.5) | 7 | BodyZ 6 | 1 | **0** | AngleZ 0.059 Hz, AngleX 0.12 Hz |
| `rem_idle_rest` | 6 s | **6** | 1 | 3 | BodyX 4 | 1 | **0** | ~0.12-0.23 Hz |
| `rem_idle_onehand` | 10 s | **6** | 8 | 7 | BodyX/Z 4 | 1 | **0** | AngleZ 0.059 Hz |

Motion is smooth (vel peaks ~2 units, no snaps) and the **frequency is right**, but only head+body+breath
move. Plots: `idle_sway_tracks.png`, `idle_sway_corr.png`.

---

## 3. Reference clips pulled + tracked (multi-point)

Downloaded with `yt-dlp` to `~/work/motion_metrics/refclips/`, tracked with `multipoint_track.py`
(8×8=64-cell dense-flow grid, 15 fps, 300 px width). Speed units = px/frame at 300 px width.

| tag | source clip (link) | dur | dom freq | global RMS speed | motion distribution | hair-lag found |
|---|---|--:|--:|--:|---|---|
| `ref_hiyori` | "Live2D sample" — Milk — https://youtu.be/GHa2cJvGaOc | 23 s | 0.059 Hz | 0.13 | center 0.74 (face only), rigid | lag ≈ 0 (rig moves as block) |
| `ref_showcase` | "Faf 2.0 Live2D Rigging Showcase" — Fafrotsky — https://youtu.be/E_0mOHPDWE8 | 133 s | 0.073 Hz | 1.58 | even top/mid/bottom, **right (hair) 0.55** | **~67 ms** |
| `ref_vtuber` | "2wintails Live2D showcase" — 2wintails — https://youtu.be/ZVozdNkLA0E | 43 s | **0.66 Hz** | 0.55 | mid 0.47 (talking head), left-weighted | none strong |
| `ref_companion` | "Build Your Perfect AI Companion - Desktop Companion" — Desktop AI Companion — https://youtu.be/A6xzpdJAIl8 | 268 s | 0.055 Hz | 0.66 | mid+bottom heavy, center 0.62, **61/64 cells active** | **~133 ms** |
| `mh_0001/04/07` | MekaHime capture clips (`~/mekahime/drive/mekahime clips/`) | 25-52 s | 0.015-0.18 Hz | 3.9-6.3 | distributed all bands, **64/64 cells active** | n/a (real camera) |

Overlays (frame + per-cell flow arrows + amplitude heat): `ref_*_overlay.png`, `mh_*_overlay.png`.
Per-cell speed grids: `ref_*_tracks.png`, `mh_*_tracks.png`.

**Honesty notes per clip:** every reference used the dense-flow-grid method (no facial-landmark
estimator succeeded/was used on anime faces). MekaHime clips are **real camera footage**, so their
absolute speeds (RMS 3.9-6.3) include camera-shake + compression + lighting noise and are ~5-40×
higher than the clean Live2D renders — use their **frequencies and spatial distribution**, not absolute
amplitude. `ref_showcase`'s low "active cell" count (7/64) is a thresholding artifact of a few very
high-energy bursts on the hair side; its track plot shows broad motion.

---

## 4. Cross-project comparison

Figures: `compare_out/cmp_freq_energy.png`, `cmp_region_share.png`, `cmp_richness.png`.

- **Frequency convergence.** Idle/companion clips cluster at **0.04-0.18 Hz** (slow continuous sway).
  Only the *talking* VTuber clip jumps to 0.66 Hz (lip+head talk motion). MekaHime's prior study found
  the same ~0.04-0.10 Hz signature. **Rem's idle frequencies already land in this band** — confirmed
  correct, do not change.
- **Spatial distribution.** Good reference idles spread motion across the whole figure. The
  closest analog — the **Desktop AI Companion** — lights **61/64** grid cells and is mid/bottom-weighted
  (torso + hands + hair), not head-only. Hair sits on the sides (`ref_showcase` right-share 0.55;
  MekaHime left/right ~0.25-0.40 each). Rem's idle is head+body only.
- **Richness gap (the headline).** `cmp_richness.png`: Rem **idles move ~6 signals**, Rem **original
  gestures move 54-71**, references light up **25-64 of 64** grid cells. The idles are the outlier.
- **Co-movement / lag.** References show hair lagging head by **67 ms (showcase)** and **133 ms
  (companion)**; Rem's own gestures lag hair/ribbon **33-120 ms**. This lag is what reads as "alive."

---

## 5. Concrete MIMICRY TARGETS for the authoring agent

These are implementable as additional curves in the idle `.motion3.json` files. Amplitudes are in
Live2D param units; ratios are anchored to Rem's own gold-standard gestures (§2a) and reference
spatial/temporal structure (§3-4). **Keep the existing slow frequencies and smooth easing.**

**A. Keep (already correct):**
- Head sway: `ParamAngleZ` ±4.5 @ ~0.06 Hz, `ParamAngleX` ±3.5 @ ~0.12 Hz, `ParamAngleY` small.
- `ParamBreath` range 1.0 @ ~0.2 Hz. Smooth bell/sine velocity, peak speed ~2 units, no snaps.

**B. Add sympathetic secondary motion that LAGS the head (the missing layer):**
- **Hair** (drive from head sway, **lag 80-150 ms**, amplitude ~20-40 % of head ParamAngleZ → range ≈ 1.5-3.5):
  `ParamHairSide`, `ParamHairSide02`, `ParamHairFront`, `ParamHairFront03`, `ParamHairBack`,
  `ParamHairBack03`, `ParamHairBack04`. Side/front hair should lead, back hair lag most.
- **Ribbon / hair-ornament / clothing** (lag ~100-150 ms, range ≈ 1-3):
  `ParamBxRibon01/02`, `ParamBxRibonhang02`, `ParamBxhairornament`. (Physics-able via `rem.physics3.json`
  too, but explicit low-amplitude curves guarantee motion when physics is idle.)
- **Breast/chest** with breath (`ParamBreast` small, in phase with `ParamBreath`).

**C. Add micro arm/shoulder life (idles currently have arms = 0):**
- `ParamShoulder` / `ParamShoulderL/R` micro-sway range ≈ 1-3, lag head ~50-100 ms.
- Give `ParamArmL`/`ParamArmR` a slow ±1-2 drift at ~0.05 Hz (different phase per arm) so the figure
  isn't frozen below the neck. For `rem_idle_onehand` keep the posed hand but let the free arm drift.

**D. Quantitative co-movement spec (the "alive" signature):**
- Hair/ribbon **cross-correlation lag vs `ParamAngleX` head driver: 30-150 ms** (target the
  companion-clip ~130 ms / Rem-gesture ~100 ms range), correlation 0.6-0.95.
- Secondary-region amplitude ≈ **15-40 %** of the head-sway amplitude that drives it.
- Aim for **≥ 20-30 simultaneously-moving params** in the idle (vs 6 now) — still all low-amplitude.

**E. Smoothness guardrails (from the prior smoothing study, unchanged):**
- max single-frame param delta < 0.5 units; arm SPARC ≥ −1.9; no jerk_rms spikes. Idle velocity
  bell-shaped, peak ≈ mean × ~1.0-1.3 (no spikes).

---

## 6. File map (outputs on `ricksanchez`, mirrored to OneDrive)

- Tools: `~/work/motion_metrics/{rem_fingerprint.py, multipoint_track.py, compare_signatures.py}`
- Rem fingerprints: `~/work/motion_metrics/fingerprint/` (params CSV, timeseries CSV, tracks PNG, corr PNG per motion)
- Reference grids: `~/work/motion_metrics/reftrack/` (grid JSON, overlay PNG, tracks PNG per clip)
- Comparison: `~/work/motion_metrics/compare_out/` (cmp_*.png, comparison_summary.json)
- Reference clips: `~/work/motion_metrics/refclips/*.mp4`
- OneDrive: report → `Rem_Review\docs\motion_tracking_report.md`; images → `Rem_Review\images\motion_tracking\`

### Re-run
```
ssh ricksanchez
cd ~/work/motion_metrics
M=~/ai-character/avatar/Open-LLM-VTuber/live2d-models/rem/motions
~/pw/bin/python3 rem_fingerprint.py --motion $M/act_egao.motion3.json --tag gesture_egao
~/pw/bin/python3 rem_fingerprint.py --motion $M/rem_idle_sway.motion3.json --tag idle_sway
~/pw/bin/python3 multipoint_track.py --video refclips/anime_ai_companion.mp4 --tag ref_companion --fps 15 --width 300 --grid 8
~/pw/bin/python3 compare_signatures.py
```
