---
title: Anime Character ID — the Rem-vs-Ram Problem
project: rem
kb: vision
tags:
- anime
- ccip
- face-id
- rem-likeness
- wd14
---

# Anime Character ID — the Rem-vs-Ram Problem

- **Category/Tags:** face-id | anime, ccip, wd14, rem-likeness
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
Rem needs to recognize herself (and not confuse herself with Ram, her near-identical twin) when she sees Re:Zero footage or fan art — both for the avatar's self-awareness and for the visual-presence pass that grounds episodic memory. Generic face recognition fails on stylized anime faces; this entry covers the anime-specific stack and Rem's working `rem_likeness` ensemble.

## Key facts / findings
- Generic photo face models (ArcFace) are trained on real faces and degrade on anime art; the anime ecosystem uses different tools [S1][S2].
- **Detection:** anime-face detectors like AniSeg / YOLO anime-face models locate faces in illustrations [S1]. Rem uses `yolov8x6_animeface.pt` [internal].
- **Tagging/ID:** **DeepDanbooru** and **WD14 tagger** are multi-label classifiers that emit Danbooru tags including *character* tags (e.g. `rem_(re:zero)` / `ram_(re:zero)`) [S1][S2]. The Danbooru2018 character-recognition dataset covers ~1M images / ~70k characters [S1].
- **Same-character matching:** CCIP (Contrastive Character Image Pretraining, via dghs-imgutils) is purpose-built to decide whether two anime crops are the *same* character [internal].
- **The twin trap:** Rem and Ram are visually identical except **hair color (Rem=blue, Ram=pink)** — so a color signal is the one reliable discriminator that embeddings/taggers can miss [internal].

## How it applies to Rem
- **Live internal pipeline `~/rem_likeness/rem_match.py`** — a 3-signal ensemble tuned for PRECISION over recall (rather miss Rem than admit Ram):
  1. **CCIP** min-difference vs 22 clean Rem reference crops (threshold CCIP_T 0.14; default ~0.178) [internal: thresholds.json].
  2. **Hair color** HSV blue-vs-pink veto — a pink-dominant head is hard-rejected as Ram even if CCIP is unsure (BLUE_MIN_FRAC 0.2, PINK_VETO_RATIO 1.1) [internal].
  3. **WD14 character tag** as tertiary confirm/veto (rejects if "ram more than rem").
- **Measured validation:** precision **1.0**, recall **0.684** (tp 26, **fp_ram 0, fp_emi 0**, fn 12) across Rem/Ram/Emilia references [internal: thresholds.json]. Zero false Ram/Emilia admits = the design goal met.
- Used by the **visual-presence pass** to confirm Rem was on-screen in a scene (grounding EPISODIC_WITNESSED memory beyond subtitles) [internal: MEMORY/companion-arch-research].
- For live glance/camera, the same hair-color veto + CCIP pattern can confirm "that's Rem on screen" cheaply.

## Sources
- [S1] Danbooru AI directory / character recognition (gwern) — https://gwern.net/doc/ai/anime/danbooru/index
- [S2] DeepDanbooru (HF Space) — https://huggingface.co/spaces/hysts/DeepDanbooru

## Status notes
Adopted (precision-first ensemble, validated). Recall 0.684 is intentional. Open: raise recall without admitting Ram (e.g. relax CCIP only when hair-veto strongly says blue).

## Related
[[05-anime-id]] [[06-user-face-recognition]] [[MEMORY_AUDIT_REORG]] [[07-mekahime-amika-emotion-model]] [[15-avatar-framing-mekahime-match]] [[11-owner-faceid-enrollment-z]] [[rem/persona_knowledge_db/INDEX]] [[rem/persona_knowledge_db/sources/08-multichannel-persona-coherence]]
