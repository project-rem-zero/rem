---
title: Local Few-Shot FACE-ID Enrollment of Owner "z" (InsightFace/ArcFace)
project: rem
kb: vision
tags:
- arcface
- enrollment
- face-id
- insightface
- owner-id
---

# Local Few-Shot FACE-ID Enrollment of Owner "z" (InsightFace/ArcFace)

- **Category/Tags:** face-id | insightface, arcface, enrollment, owner-id
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Rem can recognize "z" fully locally with InsightFace's `FaceAnalysis` app using the `buffalo_l` pack (SCRFD detector + ResNet50 ArcFace head, 512-d L2-normalized `normed_embedding`). Enroll z from a handful (5-15) of varied pose/lighting shots, store the per-crop 512-d vectors (plus their mean) as the reference template, and decide identity by cosine similarity. Use a precision-first (open-set) threshold so the system answers "z / unknown / nobody": accept z only when similarity clears a conservative cutoff (start ~0.45-0.5 cosine similarity, tuned on a small z-vs-others set), otherwise reject as unknown. Store embeddings only, never raw face images.

## Key facts / findings
- `FaceAnalysis` loads `buffalo_l` by default and returns per-face box, landmarks, and a 512-d recognition embedding; `face.normed_embedding` is already L2-normalized so a raw dot product equals cosine similarity [S1][S2].
- Model packs span edge->server: `buffalo_s` (~159MB, MBF/mobile), `buffalo_m` (~313MB), `buffalo_l` (~326MB, ResNet50@WebFace600K, server default), `antelopev2` (~407MB, ResNet100@Glint360K, highest accuracy) [S2].
- Runs on GPU or CPU via ONNXRuntime: `FaceAnalysis(providers=['CUDAExecutionProvider','CPUExecutionProvider']); app.prepare(ctx_id=0)` - falls back to CPU automatically if no CUDA [S2].
- Official InsightFace threshold guidance: 1:1 verification thresholds for these packs land in the **~0.30-0.45 cosine** range at a target FMR (false-match rate) of 1e-4 to 1e-5; you should fix a target FMR first, then set the threshold at the score quantile where (1-FMR) of impostors fall, computed on held-out data and frozen before use [S1].
- Thresholds are model-specific: never reuse a threshold across model packs or preprocessing changes - those silently shift FMR. Calibrate via EER (FAR=FRR) or, for a security/owner-ID bias, pick a stricter operating point (lower FMR) [S1]. A practitioner blog cites a higher acceptance band (~0.65-0.75 cosine) for ArcFace, illustrating that the "right" number depends heavily on normalization and operating point - measure it, don't trust a single literature value [S5].
- Multi-image enrollment matters: averaging the embeddings of several enrollment images sharply reduces intra-identity distance vs a single shot (reported 0.291 vs 0.699 mean distance), which both raises true-accept rate and widens the margin against impostors. Common practice averages ~10 faces per subject for the template [S4].
- Open-set rejection (the "is this z / unknown / nobody" problem) needs an explicit threshold derived from intra- vs inter-identity distance distributions; intra-distance sets the lower bound, inter-distance the upper bound, and queries below the match threshold are rejected as unknown rather than forced to the nearest gallery identity [S4].
- Lightweight alternative: **InspireFace** (from the InsightFace project) is a C/C++ SDK with a `pip install inspireface` Python wheel, MobileFaceNet models under ~5MB, CPU/GPU(CUDA+TensorRT)/NPU backends, built-in liveness/anti-spoof, and ~32 FPS on a Snapdragon 778G - a good CPU/edge fallback if the 3090 is busy [S3].

## How it applies to Rem
Concrete recipe for enrolling z:
1. **Stack:** InsightFace `FaceAnalysis(name='buffalo_l')` on the 3090 (CUDA provider), CPU fallback available. 512-d `normed_embedding` per detected face.
2. **Enrollment set:** capture **8-15 frames** of z spanning pose (frontal + 3/4 left/right + slight up/down), lighting, and with/without glasses. Detect the largest face per frame; discard low-detection-score crops.
3. **Reference template:** compute each crop's `normed_embedding`, store (a) all individual vectors and (b) their L2-renormalized mean. This mirrors `~/rem_likeness/`'s "reference crops + min-distance" philosophy - keep multiple refs so a single off-angle shot doesn't define z [S4].
4. **Scoring at glance time:** for each live face, cosine-sim against the mean ref AND take the **max similarity over the stored crops** (min-distance pattern). Use the max-over-crops score as the decision value.
5. **Open-set decision:** `score >= T_accept` -> "z"; `score < T_accept` -> "unknown person"; no face detected -> "nobody". Start with **T_accept ~ 0.45-0.50 cosine similarity** (precision-first; above InsightFace's 0.30-0.45 1:1 band to bias against false-accepts in a single-owner setting), then tune on a small z-vs-others set to hit a low FMR (~1e-4) [S1][S5].
6. **False-accept handling:** (a) keep T_accept strict and require **N consecutive frames** above threshold before firing a "z is here" comment (temporal voting kills one-frame flukes); (b) add a margin gate - accept only if top score exceeds second-best/unknown baseline by a small delta; (c) optionally enable InspireFace liveness to block photo/screen spoofs [S3]; (d) re-calibrate the threshold whenever the model pack changes [S1].
7. **Privacy:** persist **only the 512-d float vectors** (the mean + crop embeddings) to disk; delete the raw enrollment images after embedding extraction. Embeddings are not reversible to a usable photo and satisfy the "store vectors, not faces" requirement.

## Sources
- [S1] Choosing a Face Recognition Model: 1:1, 1:N Testing, and Threshold Selection - https://www.insightface.ai/guides/choose-face-recognition-model-and-evaluate
- [S2] deepinsight/insightface - Python package & model_zoo (FaceAnalysis, buffalo_l/antelopev2, normed_embedding) - https://github.com/deepinsight/insightface
- [S3] InspireFace cross-platform face recognition SDK - https://github.com/HyperInspire/InspireFace and https://www.insightface.ai/services/inspireface-face-recognition-sdk
- [S4] Efficient aggregation of face embeddings for decentralized face recognition deployments - https://arxiv.org/pdf/2212.10108
- [S5] ArcFace vs. CosFace: Deep Dive into Face Matching - https://didit.me/blog/arcface-vs-cosface-deep-dive-into-face-matching-algorithms/

## Status notes
Evaluate. Deeper enrollment/thresholding companion to entry 06. Open: pick T_accept on a real z-vs-others validation set; add temporal voting + margin gate; decide CPU (InspireFace) vs 3090 (buffalo_l) path; store embeddings only.

## Prototype result
**PROTOTYPE CONFIRMED 2026-06-27 (on l3e7):** InsightFace installed; `buffalo_l` loaded and ran end-to-end — all five models incl. the 512-d ArcFace recognition head `w600k_r50.onnx` + SCRFD detector `det_10g.onnx`. Stack works. **Finding:** it ran on **CPU** — `onnxruntime-gpu` is installed but the CUDA execution provider was not picked up ("CUDAExecutionProvider is not in available providers"; needs matching cuDNN runtime DLLs on PATH). For the real face-ID cadence (one frame every ~30-60s in ACTIVE, ~10 min in IDLE) CPU is fast enough and thermally cheaper, so CUDA setup is optional. Next: enroll z (10-15 photos -> embeddings, delete raw), pick T_accept on a z-vs-others set, add temporal voting + margin gate, wire verdict into the OVERWATCH webcam path as the active-mode gate. See proactivity_kb #14 + JARVIS_VISION.md.

## Related
[[06-user-face-recognition]] [[06-insightface-arcface]] [[05-anime-character-id-rem-vs-ram]] [[10-persona-vector-drift-monitoring]] [[rem/facetime_companion_knowledge_db/QUERY]] [[auto-6c1ac465d6]] [[local-emotion-perception-models]] [[auto-9b91a05b20]]
