---
title: Recognizing the User's Face (InsightFace / ArcFace)
project: rem
kb: vision
tags:
- arcface
- embeddings
- face-id
- few-shot
- insightface
---

# Recognizing the User's Face (InsightFace / ArcFace)

- **Category/Tags:** face-id | insightface, arcface, embeddings, few-shot
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
For camera presence, Rem should know *who* she's looking at — specifically recognize "z" (the user) versus a stranger, and notice when he's there at all. This is the real-photo counterpart to the anime Rem-vs-Ram problem and uses a different toolchain.

## Key facts / findings
- **InsightFace / ArcFace** is the standard open-source stack: ArcFace (CVPR 2019) adds an additive angular margin so same-person embeddings cluster tightly on a normalized hypersphere [S1][S2].
- Embeddings are **512-dim**; verification = **cosine similarity** between L2-normalized embeddings vs a threshold [S1].
- **Few-shot / enrollment friendly:** you don't train — you store a few reference embeddings of the user and compare at inference (the same min-distance-to-references pattern Rem already uses for the anime CCIP matcher) [S1].
- **Embedded option:** InspireFace (C/C++ SDK, 2024) gives a smaller footprint for on-device use [S1].
- **Open-set caveat:** a fixed cosine threshold is needed to reject *unknown* faces (don't force every face to the nearest enrolled identity). Threshold choice trades false-accept vs false-reject — tune on a small held-out set, mirror the precision-first stance used in `rem_likeness`.

## How it applies to Rem
- **Evaluate / candidate** — not yet wired. Add an InsightFace enrollment of z (a handful of frames -> reference embeddings on disk), then on camera glances compute cosine-to-z; above threshold = "z is here," below = unknown/absent.
- Reuses Rem's existing pattern: reference crops + min-distance + a precision-first threshold (same philosophy as `~/rem_likeness/`), just with photo embeddings instead of CCIP.
- Privacy: enrollment + matching are on-device; store only the **embedding vectors**, not raw face images, and keep them local (see privacy entry).
- Payoff: lets the glance loop personalize ("welcome back" / presence-aware nagging) and gates camera comments to "only react when z is actually on camera," cutting noise.

## Sources
- [S1] InsightFace: Open-Source 2D/3D Face Recognition (BrightCoding) — https://www.blog.brightcoding.dev/2025/09/24/insightface-the-open-source-powerhouse-for-2d-3d-face-recognition-detection-and-swapping/
- [S2] ArcFace: Additive Angular Margin Loss (InsightFace research) — https://www.insightface.ai/research/arcface

## Status notes
Evaluate. Open: pick a cosine threshold via a small z-vs-others validation set; decide retention (embeddings only). Low effort given the existing reference-matching pattern.

## Related
[[06-insightface-arcface]] [[11-owner-faceid-enrollment-z]] [[05-anime-character-id-rem-vs-ram]] [[15-avatar-framing-mekahime-match]] [[14-persona-eval-framework]] [[14-overwatch-recognizers-implemented-staged]] [[10-persona-vector-drift-monitoring]] [[04-scene-change-detection]]
