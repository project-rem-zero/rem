---
title: Scene-Change Detection for the Glance Loop
project: rem
kb: vision
tags:
- jaccard
- perception
- phash
- pyscenedetect
- scene-change
---

# Scene-Change Detection for the Glance Loop

- **Category/Tags:** perception | scene-change, phash, jaccard, pyscenedetect
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
The glance loop should only "spend" a VLM call and a comment when something actually changed on screen/camera. This entry covers change-detection options — frame diff, perceptual hash, embedding distance, and the text-Jaccard method Rem currently uses — and how to layer them.

## Key facts / findings
- **PySceneDetect** offers several detectors usable as a pre-VLM gate [S1][S2]:
  - `detect-content` / `detect-adaptive`: HSV content difference (most accurate, more compute).
  - `detect-hash` (**pHash**): grayscale perceptual hash of adjacent frames, **Hamming distance normalized by hash size**, compared to a 0.0-1.0 threshold (lower = more sensitive). Very cheap; insensitive to color shifts if brightness is constant.
  - `detect-threshold`: fade-to-black style.
- **pHash tradeoff:** extremely cheap (no VLM, no GPU) and good for "did the visible frame change," but blind to semantic change that looks similar, and to color-only change (it grayscales) — e.g. Rem-blue vs Ram-pink would NOT register on pHash alone.
- **Embedding distance (CLIP/SigLIP):** cosine distance between frame embeddings catches *semantic* change a pixel/hash diff misses; heavier (needs a model pass) and PySceneDetect does not ship a CLIP detector [S2].
- **Rem's current method — text Jaccard:** compare the VLM's *description text* of consecutive frames; if Jaccard similarity drops below threshold (default change_threshold ~0.45) it counts as "changed" [internal: glance_gate.py]. This is semantic and free *given* you already ran the VLM — but it cannot save the VLM call itself.

## How it applies to Rem
- **Live:** `glance_gate.py` uses **Jaccard text-diff** on consecutive qwen2.5vl descriptions plus time cooldowns (20s/120s/30s). Adopted because it gates *speaking* on meaningful change with zero extra deps [internal: ~/ai-character/staged/vision_glance/glance_gate.py].
- **Recommended upgrade (evaluate):** add a cheap **pHash pre-gate** *before* the VLM call so we skip the describe entirely on identical frames — this saves the ~1-3s GPU call, which Jaccard cannot (Jaccard needs the describe to have already run). pHash + Jaccard = cheap firewall first, semantic gate second.
- For camera (not screen), embedding-distance or a person-present check is better than pHash (lighting noise inflates pixel/hash diffs).

## Sources
- [S1] PySceneDetect — https://www.scenedetect.com/
- [S2] PySceneDetect Detectors (detect-hash / content / adaptive) — https://www.scenedetect.com/docs/latest/api/detectors.html

## Status notes
Adopted (Jaccard) + evaluate (pHash pre-gate). Confidence high. The pHash pre-gate is a small, high-value addition that directly cuts GPU cost.

## Related
[[04-scene-change-pyscenedetect]] [[10-phash-pregate-before-vlm]] [[rem/proactivity_knowledge_db/entries/02-glance-loop-perceive-decide-speak]] [[03-proactive-glance-loop]] [[10-glance-cadence-nonvisual-triggers]] [[rem/proactivity_knowledge_db/sources/02-glance-loop-perceive-decide-speak]] [[06-user-face-recognition]] [[01-local-vlms-qwen25vl-family]]
