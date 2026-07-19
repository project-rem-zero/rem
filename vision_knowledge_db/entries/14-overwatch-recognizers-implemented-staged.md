---
title: 'OVERWATCH recognizers: implemented + staged, per-type tool research'
project: rem
kb: vision
---

# OVERWATCH recognizers: implemented + staged, per-type tool research

**Status:** verified (implemented live; staged designed) 2026-06-27. **Category:** perception.

Concrete recognizers built on the OVERWATCH recognizer framework (see entry 13), plus
the researched best-tool choice for each type (local, RTX 3090, fully offline).

## Implemented & LIVE
- **activity** (`type:activity`, screen+webcam): qwen2.5vl closed-label JSON
  (`eating, drinking, typing/coding, reading, gaming, on-phone, on-call/meeting,
  writing, watching-video, away, other`) **fused** with the active foreground app
  (Code/terminal⇒coding, Steam⇒gaming, Zoom/Discord/Teams⇒on-call, etc.). On stills the
  VLM-prompt beats specialized video action models (VideoMAE needs ≥16-frame clips and
  doesn't map to coding/gaming). Verified: L3E7 screen ⇒ `typing/coding` 0.8.
- **face_owner** (`type:face`, webcam): **InsightFace buffalo_l** (SCRFD detect +
  ArcFace r50, 512-d normed embeddings); cosine ≥ 0.42 ⇒ enrolled person, else
  `unknown`. Reports face count + unknowns even pre-enrollment; drives "she sees you".
  Enroll owner z via `enroll_face.py` from 3-10 photos (averaged embeddings ⇒
  `faces/prototypes.json`). InsightFace still the best local/open face-ID choice.
  onnxruntime CPU is fine at 10-min cadence (GPU build needs CUDA/cuDNN match or it
  silently falls back to CPU anyway).
- **food_calories** (`type:food`, webcam): qwen2.5vl identifies each dish + estimates
  portion grams ⇒ local nutrition table (`data/nutrition.json`) scaled by portion;
  falls back to the VLM's own kcal when not in table. Reports a **range** (portion is
  the dominant error). VLMs identify dishes well but quantify calories poorly — anchor
  to a table. Upgrade path: **USDA FoodData Central** bulk CSV (CC0, offline) ⇒ SQLite,
  same `nutrition.lookup()` contract.

## Staged (designed, `enabled=False`, flip-on ready)
- **mess_clutter** (`type:mess`, webcam): **VLM rubric 0-10** (low temp + anchored
  examples; average over time). No off-the-shelf clutter model; MRoom-30k / UML-CoT
  (arXiv 2509.22628) is the only dataset if a fine-tune is ever wanted. Implemented,
  needs no new deps — verified output `messy 2/10` on a dim webcam frame.
- **scene_location** (`type:scene`, webcam): **Places365 ResNet50** (CSAILVision, 365
  classes, <1GB, ms) primary; qwen2.5vl free-form fallback already wired. Needs
  torch/torchvision + the released weights.
- **objects** (`type:object`, screen+webcam): **YOLO11** (ultralytics, COCO-80,
  real-time) closed-vocab; **YOLOE/YOLO-World** (same package) for open-vocab; Grounding
  DINO (55.7 AP LVIS zero-shot) for max accuracy when latency allows. Needs `ultralytics`.

## Sources
- InsightFace: github.com/deepinsight/insightface; insightface.ai/research/arcface
- Activity VLM vs video models: huggingface.co/MCG-NJU/videomae-base-finetuned-kinetics;
  qwen2.5vl model card
- Food/calorie: fdc.nal.usda.gov/download-datasets; PMC13092701; arXiv 2505.08747
- Scene: github.com/CSAILVision/places365
- Mess dataset: arXiv 2509.22628 (UML-CoT / MRoom-30k)
- Objects: ultralytics docs; github.com/ailab-cvc/yolo-world; arXiv 2502.16486

## Cross-cutting (local/Windows)
qwen2.5vl ~6-8GB VRAM; every specialized model <2GB, so VLM + any one specialized model
fit a single 3090 easily. Biggest deployment risk for the torch/onnxruntime-gpu
recognizers is CUDA/cuDNN version mismatch (silent CPU fallback) and VS C++ Build Tools
for compiled deps. At a 10-min cadence, CPU fallback is acceptable for face.

## Related
[[13-recognition-framework-extensibility]] [[13-overwatch-ambient-awareness]] [[06-user-face-recognition]] [[14-jarvis-home-ai-architecture]] [[06-insightface-arcface]] [[03-proactive-glance-loop]] [[11-owner-faceid-enrollment-z]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]]
