---
title: Finding 03 - Tool inventory
project: rem
kb: motion_research
---

# Finding 03 - Tool inventory

_Pass 1 - 2026-06-26. Software/libraries + our own scripts. Sources in sources.csv (S22-S25, etc.)._

## Trackers (video -> drivable values), headless CPU
| Tool | Output | License | Headless CPU from video | Drives Live2D | Note |
|---|---|---|---|---|---|
| MediaPipe Face Landmarker | 478 landmarks + 52 ARKit blendshapes + 4x4 head pose; Pose 33; Hands 21x2 | Apache-2.0 | YES | No (you map) | RECOMMENDED for license-clean bake |
| OpenSeeFace | 66/68 landmarks; head pose; gaze; eye-open; 14 features (~30 scalars) | BSD-2 | YES | No | Lighter cross-check, closer to Live2D params |
| VTube Studio | ~20 webcam inputs; 52 ARKit (iOS) | Closed freemium, no Linux | No (GUI) | Native; can record motion3.json | QA only on GUI box |
| VSeeFace | OSF + 52 ARKit via phone; VMC body | Closed, Windows | No | VRM only | n/a |
| nizima LIVE (Live2D official) | General+Hands+PerfectSync 52+mocopi | Free non-comm/paid; Win/Mac | No (GUI, accepts video) | Native; bakes motion3.json | Validate hand-rolled baker against it |
| Kalidokit | solver over MediaPipe | MIT (deprecated) | math/CPU | live-drive VRM+Live2D | blink-stabilize logic portable |

## Metric / analysis tools (ours, on rick, run with `~/pw/bin/python3`)
- `~/work/motion_metrics/motion3_parser.py` - sample any motion3.json Bezier/linear/stepped curve to uniform fps grid.
- `~/work/motion_metrics/smoothness.py` - SPARC, LDLJ-V, velocity/accel/jerk stats, jerk_rms, max_framedelta.
- `~/work/motion_metrics/rem_fingerprint.py` - per-param stats + wide timeseries + small-multiples plot + lagged-corr to head.
- `~/work/motion_metrics/multipoint_track.py` - dense Farneback optical-flow 8x8 grid tracker for reference video.
- `~/work/motion_metrics/compare_signatures.py` / `compare.py` - merge/compare reference grids + Rem fingerprints.
- `~/work/snappiness/{measure_corpus,analyze,drilldown,plots}.py` + `revalidate.sh` - build gold standard + score Rem PASS/FAIL.

## Authoring / transform scripts (ours)
- `~/work/motion_metrics/reauthor_smooth.py` - monotone Fritsch-Carlson re-author (T1).
- `~/work/motion_metrics/smooth_gestures_v3.py` - restore discrete + time-stretch (T2).
- `~/work/motion_metrics/idle_enrich.py` - add lagged secondary curves (T4).
- `~/work/motion_metrics/scale_idle.py` - affine amplitude scaling (T5).
- `~/work/motion_transplant/retarget.py` - pro-curve retarget (T6); `render_transplant.py` - harness render.

## Render / verify harness
- Headless Playwright + swiftshader renders a NON-DESTRUCTIVE staging model (`live2d-models/_transplant/stage.model3.json`)
  that references Rem moc/textures/physics so the live `rem/` dir stays untouched. Outputs mp4 comparison reels.

## Pipeline libs
- OpenCV (decode + Farneback flow), numpy, matplotlib (plots), yt-dlp (pull reference clips).
- Bake format ref: live2d-motion3 (EasyLive2D, MIT) read/write helper; spec CubismSpecs motion3.json (S24).
- Smoothing filters: EMA, one-euro (adaptive low-pass) for live drive.

## Related
[[01_consolidated_prior_work]] [[04_reference_project_data]] [[02_what_worked_what_failed]] [[04-free-assets-tools]] [[enrich-tooling-ef10fe077c95]] [[enrich-tooling-1c92546cf162]] [[05_new_research_live2d_physics]] [[enrich-tooling-bebdfdf66b51]]
