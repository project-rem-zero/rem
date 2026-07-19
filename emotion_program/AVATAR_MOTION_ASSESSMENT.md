# Avatar Motion Assessment & Improvement Program — 2026-07-12

Owner questions: are we using all her motions? more effectively? more realistically?
tied to the right emotions? how to get fluid emotion-driven motion? — with the history
of every change honored so we don't retread past mistakes.

## 1. Current state (measured from the rig tonight)

- **122 motion files on disk; only ~20 were reachable** by the emotion system.
  ~80 motions sit in an *unnamed* group the engine can never trigger by emotion:
  the entire `act_*` one-shot library (30 full-body gestures), the `face_*` loop
  library (30+ face-only overlays), `add_select_*` poses, cheek/blush toggles,
  and talk-intensity presets.
- **16 expressions, 15 emotion motion groups, but only ONE motion per group** —
  the engine picks randomly *within* a group, so single-entry groups = the same
  gesture every time = the repetitiveness we see.
- **12 of 15 emotion motions still keyed the mouth** (8 mouth curves each). Only
  startled/smug/relaxed had been stripped after the stuck-mouth bug. Every other
  emotion could fight lip-sync mid-speech the same way.
- Idles are healthy: 5 body-only loops (the 2026-07-05 arm-raise fix holds).
- Notable stranded assets: `face_tere_w` + `face_cheek_on` = a native **blush
  layer** (the brain already emits [blushing] — tonight's agreement probe caught
  it as an unmapped tag); `act_zerokara` = a **"from zero" gesture**; `act_uru`
  (welling tears), `act_suneru` (sulk), `act_tameiki02` (long sigh), `nod`/`think`
  groups wired but never triggered by any code path.

## 2. The mistake ledger (from memory, baks, and motion_research_db)
1. **Curve TRANSFORMATION is forbidden** — my generated variants (2026-07-11)
   aborted the Cubism loader. Only whole-curve REMOVAL is proven safe (v3 files).
2. **Mouth curves in motions fight lip-sync** — the startled stuck-open mouth.
   Whole-curve mouth-strip is the standing fix.
3. **Long fades failed; Catmull-Rom re-authoring overshot** (motion_research_db
   findings/02 win/fail ledger) — no re-authoring of keyframes, no fade inflation.
4. **Looping arm-raise idle** — idles must stay body-only procedural loops.
5. **Register-driven motion** (MekaHime study): body motion follows the EMOTION
   REGISTER, not audio loudness — Rem's early rig had this backwards.
6. Physics already tuned (bounce passes 2026-06-26); don't churn it blindly.

## 3. Applied tonight (proven-safe class only; stack was down)
- **Mouth-strip completed across the board**: all 12 remaining emotion motions
  now have v4 mouth-free copies wired in (same method as the proven v3s).
- **Variety unlocked**: 11 stranded `act_*` one-shots (mouth-stripped copies)
  added as second entries in matching groups — sad now sometimes plays the
  "from zero" gesture, teary the welling-tears act, pout the native sulk,
  relaxed the long sigh, etc. Random in-group selection gives her gesture
  variety with zero code changes.
- **8 new tag aliases** (blushing/blush/warmly/sweet/proud/sigh/gentle/tender)
  mapped so those brain tags now reach the avatar instead of being dropped.
- All changes backed up (`.bak-motionbatch-*`, `.bak-alias-*`); every edited
  JSON reloaded and validated.

## 4. Research program — fluid, emotion-driven motion (queued)
- **R1 Layered mood (the big one).** Two-channel design: sustained MOOD carried by
  a face_* overlay loop + expression (minutes-scale, driven by the E3 mood spine),
  momentary EMOTION punctuated by act_* one-shots (seconds-scale, tag-driven).
  The face_* library is loop-safe face-only — exactly built for this. Needs a small
  frontend hook (play a looping face motion on a parallel track); prototype offline
  first. This also closes audit finding F6 (mood never reaches the avatar).
- **R2 Conversational micro-motions.** Wire the dormant `nod` group to affirmation
  cues ("yes, Master", agreement sentences) and `think` (act_kangaeru) to fire while
  waiting on the brain — turning dead latency into a natural "she's considering it"
  beat. Cue detection server-side (sentence-divider tags), trigger via the existing
  motion channel.
- **R3 Blush layer.** [shy]/[blushing] triggers face_cheek_on + face_tere_w overlay
  and clears on register change. Depends on R1's parallel track.
- **R4 Emotion-motion fit pass.** With variety in place, ear/eye-test per register
  against dub reference scenes (does angry read as Rem-angry or generic?); swap
  entries per group accordingly. Uses the same session-review loop as voice.
- **R5 Idle mood coloring.** Bias which idle plays by mood valence (rest/clasp when
  somber, sway when bright). Config-level weighting, no re-authoring.
- **Validation constraint:** headless can't render Cubism — artifacts-only checks
  offline (curve inspection, loader sanity) + live-session eye tests with you.
  The loop's live2d_motion_emotion adapter needs a baseline_compare metric before
  its verdicts count (logged as loop_adapters_baseline_compare).

## 5. Answers to your questions, direct
- **Are we using all her motions?** No — we were using ~16%. Tonight's batch takes
  reachable coverage to ~35%; R1-R3 unlock the face-overlay layer (most of the rest).
- **Could we use them more effectively?** Yes — variety entries (done), mood overlays
  (R1), micro-motions (R2) are the three effectiveness multipliers.
- **More realistic manipulation?** Not by editing curves (proven dangerous) — realism
  comes from LAYERING authored motions (mood + emotion + idle) and from R5's mood-
  biased idle selection. The motion_research_db animation-principles findings back
  this: layered secondary motion beats re-authored curves.
- **Tied to the correct emotions?** Mostly, with three fixes applied tonight (mouth
  conflicts, missing aliases, native acts matched to their true registers — sulk to
  pout, tears to teary, "from zero" to sad/comfort). R4 ear/eye-tests the rest.
- **Fluid emotion-based triggers?** The design is R1+R2+R3: slow mood layer, fast
  emotion punctuation, conversational micro-beats — each driven by signals we
  already compute (mood spine, tags, sentence cues).
