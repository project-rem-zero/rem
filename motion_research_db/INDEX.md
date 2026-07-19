---
title: Rem Avatar Motion Research Database — INDEX
project: rem
kb: motion_research
---

# Rem Avatar Motion Research Database — INDEX

Persistent, growing knowledge base on the **avatar motion / movement problem**: how to make Rem
(a Live2D Cubism model) move with clean, smooth, lifelike motion. Consolidates everything learned
on this project so far + new external research. Keep appending.

- **Host of record:** `ricksanchez` (headless Linux, CPU). DB lives at `~/work/motion_research_db/`.
- **Browse copy (OneDrive):** `C:\Users\m808b\OneDrive\Desktop\Rem_Review\docs\motion_research_db\` (INDEX + SUMMARY).
- **Constraint:** READ-ONLY on the live avatar files (`.../live2d-models/rem/`). Other agents own edits. This DB only reads them for reference.
- **Last updated:** 2026-06-26 (pass 2 — model ingestion + translation test + physics numeric envelope).

---

## What's in here

| Path | What it holds |
|---|---|
| `INDEX.md` | This file. Map of the DB + how to add + open questions / next research. |
| `SUMMARY_FOR_RouterAgent.md` | The distilled, actionable current best-practice recipe (read this first if you only read one). |
| `sources.csv` | Every external source: title, link, type, key takeaway, how it applies to Rem. |
| `techniques.md` | Catalogue of motion-authoring techniques (curve re-author, time-stretch, transplant, idle enrich, physics tune, audio2motion). |
| `metrics-reference/metrics_and_thresholds.md` | Every smoothness/snap metric, what it measures, its blind spots, and the numeric pass/fail thresholds. |
| `metrics-reference/gold_standard.csv` | The pro-corpus smooth band + snap thresholds (machine-readable, copied from snappiness study). |
| `findings/01_consolidated_prior_work.md` | One-page digest of all prior project reports (metrics, snappiness, transplant, tracking, MekaHime). |
| `findings/02_what_worked_what_failed.md` | The win/fail ledger — Catmull-Rom overshoot fail, long-fade fail, SPARC-misses-snap, what worked. |
| `findings/03_tool_inventory.md` | Software/library inventory: trackers, bakers, metric tools, our own scripts. |
| `findings/04_reference_project_data.md` | Reference-clip + pro-model measured data (frequencies, hair-lag, richness, Rem's own gold-standard gestures). |
| `findings/05_new_research_live2d_physics.md` | NEW: Live2D physics3.json tuning best practices (official + community). |
| `findings/06_new_research_bouncy_secondary_physics.md` | NEW: bouncy secondary physics — spring-bone / pendulum jiggle for hair/cloth/breast; natural vs glitchy. |
| `findings/07_new_research_animation_principles_idle.md` | NEW: 12 animation principles + idle/co-speech motion design applied to Rem. |
| `findings/08_new_research_audio2motion_smoothmath.md` | NEW: audio2motion / co-speech pipelines (2025-26) + smooth-motion math (min-jerk ≈ easing). |
| `recipes/reusable_targets_and_recipes.md` | Concrete copy-paste targets, caps, easing constants, physics constants — the "do this" sheet. |
| `findings/09_model_ingestion_20260626.md` | NEW (pass2): ingested Haru Greeter (clean) + Senko + Wanko; which curves TRANSLATE to Rem vs INCOMPATIBLE (arms/hair) + lessons. |
| `findings/10_physics_bounce_numeric_envelope_20260626.md` | NEW (pass2): bouncy-not-glitchy NUMERIC envelope (fn/zeta), 30fps explosion ceiling, breast target, L/R-independence (Reflect not pendulum#). |
| `metrics-reference/corpus_v2_percentiles.md` | NEW (pass2): extended corpus percentiles; confirms pass-1 gold_standard thresholds still hold. |

---

## How this DB is structured (so it grows cleanly)

- **Append, don't rewrite.** New findings get a new dated `findings/NN_*.md` file. Update the table above.
- **Every external claim cites a source** that also lives as a row in `sources.csv`. Add the row when you add the finding.
- **Metrics + thresholds are the spine.** If a new metric or a revised threshold appears, edit
  `metrics-reference/metrics_and_thresholds.md` and bump `gold_standard.csv` (keep the old value in a note).
- **Recipes are the payload.** When research yields a concrete number/curve/constant, put it in
  `recipes/reusable_targets_and_recipes.md` so the authoring agent never has to re-derive it.
- **Dates everywhere.** Each finding file starts with a generated-date line and the pass number.

### How to add to this DB (procedure)
1. `ssh ricksanchez` → `cd ~/work/motion_research_db`.
2. New research note → `findings/NN_<topic>.md` (next free NN). Start it with `# Title`, `_Pass N — YYYY-MM-DD_`, then `## Sources` block.
3. For each source used, append a row to `sources.csv` (one line; quote fields containing commas).
4. If it changes a target/number → also edit `recipes/reusable_targets_and_recipes.md`.
5. If it changes a metric/threshold → also edit `metrics-reference/metrics_and_thresholds.md`.
6. Add a row to the table in this INDEX. Update the "Last updated" line and the "open questions" list below.
7. Refresh the OneDrive browse copy: `scp INDEX.md SUMMARY_FOR_RouterAgent.md` to the desktop path (or re-run the copy step).
8. Move any answered question from "Open questions" into the relevant finding file.

---

## Open questions / next research pass

Priority order. Tick off and move to a finding when answered.

1. **[DONE pass2 — live agent already applied]** AngleY hair driver: Rem's LIVE rem.physics3.json now has
   ParamAngleY (Type Y, weight 60) on Hair Front (and AngleY weight 25 on Breast). Structural gap closed in live; verify on other hair settings.
2. **[ANSWERED pass2 -> finding 10 / R8]** Bouncy-not-glitchy envelope = **fn 1.0-1.6 Hz, zeta 0.25-0.45**;
   NATURAL = zeta 0.7-1.0; **explosion boundary = fn > ~4.8 Hz at 30fps (omega*dt>~1.5)**. Remaining: map these
   onto exact Cubism Radius/Mobility/Delay numbers per region via a calibrated sim (current map is approximate).
3. **[ANSWERED pass2 -> finding 10 / R9]** Breast bounce target = fn ~1.27 Hz, zeta ~0.30 (overshoot 20-40%, peaks<=3,
   settle<1.8s, buzz<5). Bounce-quality metric built (jiggle_sim.py). NOTE new blocker: Rem has only ONE ParamBreast
   (no L/R deformers) -> true L/R-independent breast needs a Cubism Editor RIG EDIT (deformer split) before physics can express it.
4. **License-clean idle generation.** Replace sample-data transplant with own-performance MediaPipe→bake pipeline
   (Task-1 in transplant report) so idles are shippable, not personal-use-only.
5. **Validate a hand-rolled motion3.json baker** against nizima LIVE / VTS "Record Animations" output on a GUI box.
6. **Co-speech layer.** Decide the discourse/emotion gain model (MekaHime finding: motion is emotion-driven, NOT
   loudness-driven) and how to drive only mouth + micro-nods from the voice envelope. Possibly adapt a 2025-26
   diffusion co-speech model (BEAT dataset) — feasibility on CPU?
7. **Snap re-validation loop.** After the v3 agent applies the 5 FAIL fixes (bikkuri/kurushimu/ikaru/tameiki02/unazuku02),
   re-run `~/work/snappiness/revalidate.sh` and record the PASS flip here.
8. **A single "bounce/jiggle quality" metric** analogous to jerk_rms-for-snap: something that detects glitchy
   spring overshoot/buzz that dimensionless metrics miss (parallels the SPARC-misses-snap lesson).
9. **One-euro vs EMA filter** comparison for live-driven (not baked) motion smoothing on CPU.

---

## Provenance (consolidated prior artifacts on rick)
- `~/work/motion_metrics/` — smoothness metrics + multipoint tracking + fingerprints (`out/motion_metrics_report.md`, `out/motion_tracking_report.md`).
- `~/work/snappiness/` — snappiness gold standard (`SNAPPINESS_REPORT.md`, `data/gold_standard.csv`).
- `~/work/motion_transplant/REPORT.md` — pro-curve transplant + physics tuning + tracking-tool research.
- `~/ai-character/staged/avatar/MOTION_STUDY_FINDINGS.md` — MekaHime/Amika motion signature.
- Live model (read-only): `~/ai-character/avatar/Open-LLM-VTuber/live2d-models/rem/`.

10. **[pass2 NEW] Rig edit for L/R breast.** Add ParamBreastL/ParamBreastR deformers in Cubism Editor so the staged
    L/R anti-phase template (opposite Reflect on X) can apply. Blocked on GUI/editor access.
11. **[pass2 NEW] Calibrate the spring-damper sim to Cubism's real solver** on a GUI box (record VTS/nizima physics output,
    fit Radius/Mobility/Delay -> fn/zeta) so the numeric envelope maps to exact JSON dial values, not approximate.
12. **[pass2 NEW] Merge decision for staged Haru Greeter idle/gestures** — compare `rem_idle_harugreeter` against the live
    agent's current idle and pick/blend. Ship-clean (Live2D Free Material License).


---

## Vector index (added 2026-06-27)
This store is now mirrored into a **Qdrant** collection `motion_kb` (rick `:6333`,
`nomic-embed-text` on l3e7, 768-dim). The existing findings above were enumerated into
`MANIFEST.json` and embedded — content unchanged. Added: `SCHEMA.md` (how to add new
standard entries), `QUERY.md` (search/re-ingest), `ingest.py`, `query.py`.
See `QUERY.md` to search or re-ingest.

## Related
[[rem/motion_research_db/QUERY]] [[07_new_research_animation_principles_idle]] [[rem/motion_research_db/SCHEMA]] [[techniques]] [[rem/emotion_knowledge_db/INDEX]] [[rem/vision_knowledge_db/INDEX]] [[rem/voice_training_db/INDEX]] [[rem/brain_testing_knowledge_db/INDEX]]
