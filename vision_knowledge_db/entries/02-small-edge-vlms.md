---
title: Small / Edge VLMs (Moondream2, SmolVLM, Florence-2, MiniCPM-V)
project: rem
kb: vision
tags:
- edge
- florence-2
- moondream
- smolvlm
- vlm
---

# Small / Edge VLMs (Moondream2, SmolVLM, Florence-2, MiniCPM-V)

- **Category/Tags:** vlm | edge, moondream, smolvlm, florence-2
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
For a high-frequency "glance loop" the cost driver is how often we can afford to run the VLM. Tiny VLMs (1-2B) could let Rem look every few seconds on cheap hardware, or run a fast pre-filter before invoking the heavier qwen2.5vl. This entry evaluates the small-model field as candidates for that cheap-glance / pre-filter role.

## Key facts / findings
- **Moondream2**: ~**1.9B** params; quantized fits in **~1.2GB RAM**; SigLIP vision encoder + compact LM; runs on a Raspberry Pi / laptop. Moondream3 (preview, Sept 2025) is a 9B MoE with ~2B active params [S1][S2].
- **SmolVLM / SmolVLM2** (Hugging Face TB): **256M–2.2B** variants, **Apache 2.0**, released Feb 2025 — among the smallest usable VLMs [S3][S4].
- **Florence-2** (Microsoft): task-prompt model (caption/detection/OCR/grounding via special tokens) rather than a free-form chat VLM — excellent for structured perception primitives (boxes, OCR regions) but not conversational [S5].
- **MiniCPM-V 2.6**: 8B, "GPT-4V-level," strong OCR and single/multi-image/video on-device — bigger than the others but phone-targeted [S6].
- Tradeoff: sub-2B models trade reasoning/OCR accuracy for speed and footprint; good enough for "did the scene change / is there text / is a person present," weaker for nuanced description.

## How it applies to Rem
- **Candidate role: cheap pre-filter, not the main eye.** A Moondream2/SmolVLM pass (or Florence-2 detection) could gate whether the expensive qwen2.5vl:7b describe even runs — complementary to the Jaccard scene-change gate already in `glance_gate.py`.
- **Florence-2** is the most interesting for structured signals: cheap OCR-region + object boxes could feed both the glance gate and the face/character pipeline without a full VLM describe.
- Keep qwen2.5vl:7b as the describing model (accuracy for persona reactions); evaluate a tiny model only if we want a much faster look cadence or to offload the gate to CPU/iGPU.
- Moondream is already present in Rem's ollama model list (1.7GB) [internal: MEMORY/mekahime-tech-stack] — zero-cost to A/B test as a pre-filter.

## Sources
- [S1] Moondream2: A 1.9B VLM That Runs on a Raspberry Pi — https://pristren.com/blog/moondream2-edge-vision-model/
- [S2] Moondream 2: Multimodal and Vision Analysis (Roboflow) — https://blog.roboflow.com/moondream-2/
- [S3] SmolVLM — small yet mighty (HF blog) — https://huggingface.co/blog/smolvlm
- [S4] SmolVLM: Redefining small and efficient multimodal models (arXiv 2504.05299) — https://arxiv.org/html/2504.05299v1
- [S5] Florence-2 (Roboflow Playground) — https://playground.roboflow.com/models/microsoft/florence-2
- [S6] MiniCPM-V (OpenBMB) — https://github.com/OpenBMB/MiniCPM-V

## Status notes
Evaluate. Open question: is a tiny-model pre-filter actually cheaper end-to-end than just running the Jaccard text-diff gate on qwen2.5vl output? Needs a measured A/B.

## Related
[[02-small-vlms]] [[01-local-vlms-qwen25vl-family]] [[auto-a88ba05b32]] [[08-comparable-projects-vision]] [[auto-c8df4ece85]] [[04-scene-change-detection]] [[03-proactive-glance-loop]] [[auto-9b91a05b20]]
