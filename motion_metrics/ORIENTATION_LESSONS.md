# Rem arm-ORIENTATION lessons (motion DB) — 2026-06-26

## Root cause of the "arm snap"
Rem's `ParamArmL/R` is a 3-state arm selector {0=down, 1=clasped, 2=up/out};
`ParamHandL/R` is palm in/out. The ORIGINAL gestures TOGGLED these mid-motion
(e.g. 0->2->0->1 within <1s) = rapid discrete jumps = the snap. NOT the curve jerk.

## Key research finding (Live2D Cubism docs + Mao/Hiyori samples)
- Two mechanisms for multi-pose arms:
  (a) CONTINUOUS deformer param w/ keyforms -> in-betweens are a geometric BLEND
      (valid when poses are close, e.g. an arm arc). Single 0->2 move = a SWEEP.
  (b) DISCRETE part-swap via `pose3.json` (opacity, STEP curves) -> for visually
      incompatible art; the canonical clean discrete switch (Mao.pose3.json does this).
- DO NOT rely on motion FadeInTime to blend a part-swap selector: motion fading does
  weighted VALUE blend (1.0 & 0.5 -> 0.875) => half-pose artifact. Manage part swaps
  in pose3.json separately, or switch only BETWEEN motions (at rest).
- **Rem has NO pose3.json** -> ParamArmL is a CONTINUOUS deformer param. So a single
  held-value transition (idle 0 -> gesture target) is a deformer SWEEP, not a teleport.
  The snap was purely from rapid mid-gesture toggling.
- Sources: docs.live2d.com/.../pose, /cubism-sdk-tutorials/attention-changepose,
  /about-fade, Mao.pose3.json (CubismWebSamples), pixi-live2d-display wiki.

## Solution applied (FINAL)
- Idle = orientation 0 (arms-down), selectors held constant, sway via CONTINUOUS
  params only (Shoulder/ForeArm/UpperArmB).
- Each EMOTION gesture = its intended orientation as a SINGLE HELD selector value
  (time-dominant value from the original rig). One clean change in (idle->gesture),
  held (NO mid-gesture toggle = no boundary-cross), one change back on exit.
- Express emotion via continuous params WITHIN that orientation's bounds + face + head/body + physics.

## Per-emotion orientation map (ParamArmL,ParamArmR / ParamHandL,ParamHandR)
- surprise (bikkuri):  2,2 / 0,0      arms UP
- happy (egao/egao02): 0,2 / -11,0    right arm up (asymmetric)
- worried (nayamu):    0,2 / -3,0     right arm up
- teary (uru):         1,2 / 0,0      asymmetric clasp+up
- think/serious (kangaeru/shinken/odoroku): 1,1 / 0,0   clasped
- pout (punpun):       1,1 / 0,0      clasped
- angry (ikaru):       0,0 / 24,-23   down + palms flared OUT
- pained (kurushimu):  0,0 / 16,-16   down + palms out
- sulk (suneru):       0,0 / 23,23    down + palms out
- sigh (tameiki):      0,0 / 0,-12    down
- gentle (hohoemu), nod (unazuku): 0,0   down

## Per-orientation safe CONTINUOUS bounds (stay inside to avoid tripping poses)
- ArmL=0 (down):    Shoulder +-10, ForeArm +-30, UpperArmB [-10,13]
- ArmL=1 (clasped): Shoulder [-4,10], ForeArm ~0, UpperArmB [-10,3]
- ArmL=2 (up):      Shoulder [-7,10], ForeArm ~0, UpperArmB [-4,6]
  (ForeArm ~0 in clasped/up: those poses are defined by the selector, not forearm.)

## Anti-snap rules (DB)
1. Discrete selectors are NEVER faded smoothly -> never toggle mid-gesture.
2. One orientation change in, hold, one out. Switch at rest (idle->gesture boundary).
3. Express within the orientation via continuous params; fast continuous != snap.
4. For a TRULY clean discrete swap, author a pose3.json (Step opacity) — future work.

## UPDATE (2026-06-27): in-orientation EMOTE recipes + LIFECYCLE + bounce envelope

### Lifecycle (all emotion gestures)
Structure = [sweep IN once via FadeIn 0.35] -> [LONGER ACTIVE HOLD] -> [smooth REVERT via FadeOut 0.6 back to idle].
Selectors held constant the whole gesture (single orientation; sweep happens only on the
idle<->gesture crossfade). Expressive arm+head+body do a SUSTAINED in-bounds oscillation
enveloped (smootherstep) 0->1->0 so they start/end at REST -> the crossfade only moves the
selector (clean), never the continuous params. NO mid-gesture selector toggle.

### Per-emotion emote recipe (hold_s, arm_freq Hz; head freq = arm*0.6)
- happy/egao 3.6s @0.55  | surprise/bikkuri 2.8s @0.6 | angry/ikaru 3.4s @0.8 (sharper/faster)
- pout/punpun 3.8s @0.42 (slow fidget) | teary/uru 3.8s @1.3 SMALL amp (tremble)
- sad/tameiki 4.4s @0.28 (slow droop+sway) | worried/nayamu 3.4s @0.5 | think/serious 3.4s @0.35
Final durations land ~4-6.4s (incl. fade-stretch to keep framedelta<3.04).

### IN-BAND amplitude caps for sustained oscillation (CRITICAL - sine jerk = (2*pi*f)^3*A)
For a sustained sine of freq f, amplitude A, keep BOTH:
  framedelta: A <= FD*60/(2*pi*f)        (ARM FD<=2.3, HEAD FD<=3.0)
  jerk_rms:   A <= jerk*sqrt2/(2*pi*f)^3 (analytic; measured ~1.8x via bezier, so target
              ARM jerk_analytic<=4800, HEAD<=7500 -> stays under gold ARM<10684 / HEAD<18215)
Also A <= rig_bound - |pose_center|. Use >=20 samples/period in build_segments or the
monotone-bezier adds spurious jerk. LOWER FREQ is the main lever (graceful big sways read
better + far less jerk than fast vibration). Head oscillates slower than arms.

### BOUNCE PHYSICS safe envelope (rem.physics3.json)
- Bouncier = raise Output Scale + Acceleration + Mobility(->less damping), DO NOT shorten
  Radius (short radius -> high fn -> 30fps solver buzzes/explodes). Keep fn < ~3.5Hz.
- Hard ceiling: fn > ~4.8Hz (omega*dt >~1.5) EXPLODES. Mobility cap ~0.97 (1.0=undamped buzz).
- Current live (bounce2, VERIFIED stable, no spasm in head-turn harness):
    breast Scale 2.59, Accel 1.9, Mobility 0.97, Delay 0.675 (driven by BodyAngleX/Y/Z+Breath)
    hair tips Scale up to 4.2, Accel up to 2.0, Mobility ~0.92-0.95
    skirt Scale up to 4.0, Accel 1.85, Mobility 0.92
  Keep ParamAngleY + ParamBodyAngleY 'Y' input drivers so nods bounce hair/cloth/breast.
  If a part buzzes/diverges: back its Mobility down ~0.03 (more damping).

## UPDATE (2026-06-27 #2): naturalness fix + LIVE firing path

### LESSON: do NOT replace artist choreography with procedural motion
Procedural sine-oscillation for the hold read MECHANICAL/unnatural. The rig's original
act_* gestures are HAND-AUTHORED natural arm acting -> USE THEM. Preserve only STRUCTURAL
fixes on top of the artist keyframes: (1) single-held selector (no mid-gesture toggle),
(2) monotone-bezier smoothness, (3) snap-fix (oneshot + time-stretch to keep jerk/fd in band),
(4) lifecycle fades. Never overwrite the artist's continuous keyframes.
Live state reverted to .bak.life-* (= amplified natural choreography + single-held selectors
+ snap-fixed, in-band) with FadeIn 0.4 / FadeOut 0.6. 0 mid-gesture selector toggles, 0 snap FAILs.

### LIVE emotion->motion firing path (VERIFIED end-to-end)
Emotions DO fire body act_* motions live:
- backend live2d_model.extract_emotion(): [happy] -> expression index (emotionMap).
- frontend bundle frontend/assets/main-remfix1.js (ACTIVE per index.html) patched the
  useLive2DExpression hook: after setExpression(name) it ALSO calls
  window.getLAppAdapter().getModel().startRandomMotion(name, 2)  (PriorityNormal).
- REM.model3.json has motion groups NAMED after emotions:
  happy->[act_egao,act_egao02,act_hohoemu], angry->[act_ikaru], surprised->[act_odoroku,act_bikkuri],
  pout->[act_punpun,act_suneru], sad->[act_uru,act_tameiki], teary->[act_uru], pained->[act_kurushimu],
  worried->[act_nayamu], serious->[act_shinken*], nod->[act_unazuku*], think->[act_kangaeru], etc.
- So emotion -> random act_* from that group plays at priority 2 (overrides Idle p1), one-shot,
  then Idle resumes = idle -> sweep into orientation -> natural emote -> return. WORKS LIVE.
- Stock OLV does NOT do this (stock bundle only setExpression). CAVEAT: main-remfix1.js is a BUILT
  artifact; a frontend rebuild/restore loses the patch -> re-add startRandomMotion(name,2) in the
  useLive2DExpression callback. No OLV config key exists for emotion->motion.
- Priority note: rapid back-to-back emotions (same priority 2) can skip; single emotions fire reliably.

## UPDATE (2026-06-27 #3): RICH natural emote (lots of movement, still natural)
PROBLEM: artist one-shot gestures (~1.5-2.6s) = natural but too brief -> emote lacked movement/presence.
SOLUTION that gave the MOST movement while staying natural = TILE the artist gesture (loop it
2-4x) + organic AMBIENT underneath. Built ~/work/motion_metrics/build_rich_emote.py -> rem_emote_<emotion>.motion3.json:
 - TILE artist gesture EXACT anchors N times (N=ceil(hold/dur), hold~3.6-4.6s -> total ~5-6.6s).
   DETREND-CLOSE each cycle (vs -= (v_end-v_start)*t_frac) so end==start -> seamless loop, NO seam snap.
   Tiling EXACT artist anchors (not 60fps resample) keeps framedelta/jerk = source (in band).
   (Resampling at 60fps step=1 AMPLIFIES numerical jerk -> HEAD jerk blew to 30k+. Use sparse anchors:
    HEAD/BODY = artist anchor times + 0.28s grid; ambient/breath on 0.2s grid.)
 - ARM eased to REST at bookends (envelope 0->1->0) so idle sway shows before/after + clean selector sweep.
 - HEAD/BODY = env*tiled_gesture + slow ORGANIC ambient sway (0.10-0.19 Hz, amp 2-3.5). Breathing 0.25Hz.
 - SELECTOR held constant (single orientation) the whole emote.
 - Loop=False, FadeIn 0.4 / FadeOut 0.6. All 15 emotes IN BAND (ARM jerk<10684 fd<3.04, HEAD jerk<18215 fd<4.19);
   4 needed a 1.18x time-stretch to clear marginal head-jerk/arm-fd.
 - model3: emotion motion groups (happy/angry/surprised/pout/sad/teary/worried/serious/...) now point to the
   single rem_emote_<emotion> composite so live startRandomMotion(emotion,2) plays the rich version.
REJECTED: chaining different act_* variants in a group (e.g. happy has egao=one-arm-up + hohoemu=down) ->
 would SWITCH orientation mid-hold = the snap we avoid. So loop ONE same-orientation variant + ambient.
FULL CYCLE now reads: idle-sway -> sweep into orientation -> sustained natural emote (artist choreo x N + ambient,
 ~5-6s, lots of movement) -> return -> idle-sway. Verified in render (C_happy/C_angry full-cycle strips).

## UPDATE (2026-06-27 #4): CALMER emote (user: "a little too much movement")
Dialed in-emote movement back ~25% in build_rich_emote.py (lifecycle/naturalness unchanged):
 - GS=0.78  -> gesture (arm + head/body) amplitude scaled to 78% about its mean (calmer choreography)
 - AMBIENT roughly HALVED: head sway amps 3.0/3.5/2.0 -> 1.5/1.8/1.0; body 2.5/2.0 -> 1.3/1.0; breath 0.5->0.4
 - HOLDS x0.88 (slightly shorter; several emotes dropped 3->2 loop repeats, e.g. shy/relaxed 6.0->4.0s)
All 15 still in band (0 FAIL). Reads alive + clearly emoting but more restrained/natural, not busy.
Prior "busy" composites backed up as rem_emote_*.bak.busy-*.
