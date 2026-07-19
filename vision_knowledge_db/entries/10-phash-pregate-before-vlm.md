---
title: pHash Pre-Gate Before the VLM Glance Call
project: rem
kb: vision
tags:
- glance-loop
- gpu-cost
- perception
- phash
- pre-gate
---

# pHash Pre-Gate Before the VLM Glance Call

- **Category/Tags:** perception | phash, pre-gate, glance-loop, gpu-cost
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
A perceptual-hash (pHash) pre-gate computes a tiny ~64-bit fingerprint of the raw frame and compares it (by Hamming distance) to the last frame *before* any GPU work. If the frame is essentially unchanged, the expensive VLM "describe" call is skipped entirely. This is the textbook "cheap detector gates expensive model" cascade pattern from video analytics, it is cheap enough to be free at Rem's 20s cadence, and it fixes the structural flaw in her current gate: text-Jaccard runs *after* the GPU call and so can never save it. Recommendation: add it.

## Key facts / findings
- pHash is a standard, established technique. The Python `imagehash` library (JohannesBuchner) ships `phash` (DCT-based), `average_hash`, `dhash` (all luminance/grayscale), `whash`, plus `colorhash`; default `hashsize=8` -> a 64-bit hash. It explicitly says thresholds are use-case-dependent: "you may want to adjust the hashsize or require some ... distance (hash1 - hash2 < threshold)" [S1].
- pHash is extremely cheap relative to similar-image detectors and to a VLM: it reduces an image to a few DCT coefficients and a 64-bit compare. PySceneDetect notes its hash detector is "very computationally efficient compared to detect-content or detect-adaptive" [S2]. The dominant cost saved is the ~1-3s qwen2.5vl call on the 3090, not the hash itself.
- Hashing is exactly how production scene/frame-change detection works. PySceneDetect's `detect-hash` (HashDetector) "calculates a hash for a frame and compares that hash to the previous frame's hash. If the hashes differ by more than the defined threshold, then a scene change is recorded." It uses `phash` from the `imagehash` library; defaults are threshold `0.395`, size `16`, lowpass `2`; the raw Hamming distance is **normalized by size x size** before comparing to the threshold [S2].
- Hashing is grayscale/luminance by design: PySceneDetect warns the hash "is insensitive to changes in colors if the brightness remains constant" [S2]; `imagehash`'s phash/ahash/dhash/whash all operate on luminance [S1]. This is the main accuracy limitation (see below).
- The "cheap pre-filter feeds expensive model" cascade is a documented, measured pattern. Cerberus (cascaded VLMs for video anomaly detection) uses temporal differencing to "drop static frames" before the VLM and reports a top-k setting that "discards over 50% of frames" while preserving >95% recall, and the full cascade achieves a "151.79x speedup" over a VLM-only baseline (57.68 fps on an L40S at 1% anomaly rate) at "97.2% accuracy" [S3]. The savings scale with how static the scene is - i.e. exactly Rem's case (a mostly-idle screen/desk).
- Concrete threshold guidance for 64-bit hashes: pHash is robust, with one benchmark measuring an average Hamming distance of only ~1.12 across many benign modifications of the *same* image (dHash ~1.44) [S4]. There is no single universal cutoff - `imagehash` and the benchmark both stress you must tune it against your own false-positive/false-negative balance [S1][S4].

## How it applies to Rem
- **Do add it.** Insert a pHash pre-gate in `~/ai-character/staged/vision_glance/glance_gate.py` (or just upstream of the VLM call in the glance loop) that runs on the raw captured frame *before* the qwen2.5vl describe. The existing text-Jaccard gate stays as the second-stage semantic gate. Order: pixel firewall (pHash) -> GPU describe -> semantic gate (Jaccard).
- **Recommended config:** `imagehash.phash(img, hash_size=8)` (64-bit). Keep the previous frame's hash; if `hamming(curr, prev) <= ~3-5` bits, treat the frame as unchanged and **skip the VLM call** (reuse the last description, keep the comment-cooldown clock running). Start conservative (threshold 3) to avoid suppressing real changes, then tune up toward ~5 if too many near-identical frames still get described. (Equivalently, PySceneDetect's normalized default 0.395 ~ a large fraction of bits - that is tuned for hard scene *cuts* in video, so it is far too loose for "is this basically the same frame"; use a small absolute bit threshold instead [S2].)
- **Cadence:** run the hash on every 20s capture. The hash costs microseconds-to-low-milliseconds vs the 1-3s VLM call, so there is no reason to subsample; the pre-gate is essentially free and only ever saves GPU time on static frames. Expected win is large because a screen/desk is static most of the time - directly analogous to the >50% static-frame drop measured in [S3].
- **Watch the limitations (why it's a pre-gate, not a replacement):** pHash is grayscale, so it is blind to pure color changes at constant brightness (e.g. a theme/wallpaper recolor, a colored notification) [S1][S2]; it can also miss semantically meaningful but pixel-small changes (a new line of text, a small UI badge), and conversely camera lighting/auto-exposure noise on the webcam path can flip a few bits and falsely mark "changed." Mitigations: keep the threshold low (let borderline frames fall through to the VLM rather than be suppressed), and rely on the downstream Jaccard gate to catch "frame changed but meaning didn't." For the webcam input specifically, expect more bit-flicker than the screen path, so consider a slightly higher threshold there.

## Sources
- [S1] JohannesBuchner/imagehash - A Python Perceptual Image Hashing Module (GitHub) - https://github.com/JohannesBuchner/imagehash
- [S2] Detectors (HashDetector / detect-hash) - PySceneDetect 0.7 documentation - https://www.scenedetect.com/docs/latest/api/detectors.html
- [S3] Cerberus: Real-Time Video Anomaly Detection via Cascaded Vision-Language Models - https://arxiv.org/html/2510.16290
- [S4] Testing Different Image Hash Functions - content-blockchain.org - https://content-blockchain.org/research/testing-different-image-hash-functions/

## Status notes
Confidence: high that pHash is a standard, cheap, effective pre-gate and that the cascade pattern is established with measured large savings on static-heavy video [S2][S3]. Medium on the exact bit threshold - there is no universal value; 3-5 of 64 bits is a sound starting point but must be tuned empirically on Rem's real screen+webcam frames [S1][S4]. Open follow-ups: (1) measure Rem's actual VLM-skip rate and bit-flicker distribution on screen vs webcam over a few hours to lock thresholds; (2) decide whether to also gate on `colorhash` to recover color-blindness on the screen path; (3) confirm the chosen threshold doesn't suppress small-but-important text/UI changes before trusting it in production.

## Related
[[04-scene-change-detection]] [[04-scene-change-pyscenedetect]] [[02-small-edge-vlms]] [[rem/latency_knowledge_db/entries/auto-e25db46cbd]] [[rem/facetime_companion_knowledge_db/entries/06-streaming-video-understanding-live-vlm]] [[rem/voice_training_db/entries/auto-e25db46cbd]] [[06-user-face-recognition]] [[rem/proactivity_knowledge_db/entries/02-glance-loop-perceive-decide-speak]]
