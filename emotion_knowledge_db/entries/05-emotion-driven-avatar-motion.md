---
title: Emotion-Driven Avatar — Live2D / VRM Expression & Motion Register
project: rem
kb: emotion
tags:
- arkit-blendshapes
- avatar
- exp3
- gesture
- live2d
- motion-register
- vrm
---

# Emotion-Driven Avatar — Live2D / VRM Expression & Motion Register

- **Category/Tags:** avatar | live2d, exp3, arkit-blendshapes, vrm, motion-register, gesture
- **Status:** adopted (Rem Live2D live) / verified (theory)
- **Date:** 2026-06-27

## Summary
How an emotion tag becomes visible on the avatar: a *face* channel (expression parameters /
blendshapes) and a *body* channel (motion register / gesture). The decisive, measured finding for Rem
(entry 06) is that emotional body motion is driven by emotional REGISTER per utterance, not by voice
loudness — and the face is a separate channel. This entry holds the rig-level facts that make that
work in Live2D and VRM.

## Key facts / findings
- **Live2D expressions = `.exp3.json`** — apply parameter *deltas* relative to the current pose
  (no keyframes, can't touch Parts); runtime via `CubismExpressionMotion` [S1]. Per-parameter blend
  modes **Add / Multiply / Overwrite**; computation order vs base motion matters.
- Live2D emotion params: eye open/close, EyeballX/Y (gaze), brow up-down/angle/form, MouthOpen +
  Deform/Form, eye-smile, cheek (blush), tears [S2]. **Keep gaze + MouthOpenY at default inside
  expressions** so they don't fight lip-sync/tracking (a hard-won Rem lesson).
- **ARKit 52 blendshapes** — named coefficients each **0.0–1.0** (brows 5, eyes 14, jaw 4, mouth ~23,
  cheeks 3, nose 2, tongue 1); emotion = driving combinations (browInnerUp + mouthFrown → sadness)
  [S3]. The de-facto industry rig target.
- **VRM 1.0 expression presets** — happy/angry/sad/relaxed/surprised + neutral, plus visemes, blink,
  gaze; each a single 0–1 weight binding morph targets / material colors (blush) / texture transforms.
  **Override settings** (overrideMouth/Blink/LookAt: none/block/blend) prevent conflicts when an
  emotion fires during procedural lip-sync/blink/gaze [S4].
- **Emotion ↔ body motion (verified).** Emotion is read from movement *qualities* — amplitude, speed,
  fluidity/jerkiness, expansiveness — not gesture shape [S5][S6]. Canonical: happiness & anger →
  large/fast (happy fluent, anger jerky); sadness → small/slow/contracted; fear → minimal/jerky.
  Wrists & arms carry the most signal; neutral ≈ stillness. **Implication: an emotion register should
  globally modulate gesture amplitude/speed/smoothness + posture, not just play a discrete clip.**

## How it applies to Rem
- **LIVE:** Rem's 2D Live2D rig (Open-LLM-VTuber) has 16 `.exp3.json` expressions (blink-safe, no
  MouthOpenY conflict) + emotion→body-gesture wired: the frontend (`main-remfix1.js`) calls
  `setExpression(name)` + `startRandomMotion(<emotion>,2)` so each emotion fires its artist-authored
  body gesture (happy→act_egao, angry→act_ikaru, etc.). `emotionMap` in `model_dict.json` maps tags →
  expression index. `adopted`.
- The body-motion campaign already implements the "register, not loudness" finding: per-emotion
  orientation + amplitude, monotone-Bézier smoothing, bouncy physics, zero orientation-snap. The
  motion DB (`~/work/motion_research_db/`) owns the detailed motion mechanics; this emotion DB owns the
  *emotion→avatar mapping* layer.
- **CAVEAT (logged):** `main-remfix1.js` is a BUILT artifact — a frontend rebuild drops the
  `startRandomMotion` patch and emotions revert to face-only. Harden into source or a re-apply script.
- ARKit/52-blendshape facts apply if Rem ever moves to a commissioned rig or back to the 3D VRM
  (Py-Feat from entry 01 can both perceive the user and emit these blendshapes — a possible bridge).

## Sources
- [S1] About Expression Motion | Cubism SDK Manual — https://docs.live2d.com/en/cubism-sdk-manual/expression/
- [S2] Facial Expression Mechanism | Cubism Editor Manual — https://docs.live2d.com/en/cubism-editor-manual/facial-expression-system/
- [S3] The Ultimate Guide to ARKit's 52 Facial Blendshapes — https://pooyadeperson.com/the-ultimate-guide-to-creating-arkits-52-facial-blendshapes/
- [S4] VRM 1.0 Expressions Specification — https://github.com/vrm-c/vrm-specification/blob/master/specification/VRMC_vrm-1.0/expressions.md
- [S5] Emotion Recognition from Skeletal Movements (PMC7515139) — https://pmc.ncbi.nlm.nih.gov/articles/PMC7515139/
- [S6] Expressing Emotion Through Posture and Gesture (USC ICT) — https://people.ict.usc.edu/~gratch/CSCI534/Readings/ACII-Handbook-GestureSyn.pdf

## Status notes
Cross-ref `motion_research_db` for motion smoothness/physics and the memory note
`avatar-motion-emotion-study`. The "register not loudness" finding (entry 06) is the spine. Open:
harden the frontend gesture patch against rebuilds.

## Related
[[09-rem-live-emotion-stack]] [[08-companion-projects-emotion-handling]] [[local-emotion-perception-models]] [[06-rem-vs-mekahime-gaps-measured]] [[16-e3-mood-spine-deployed]] [[07-mekahime-amika-emotion-model]] [[rem/motion_research_db/INDEX]] [[rem/persona_knowledge_db/sources/08-multichannel-persona-coherence]]
