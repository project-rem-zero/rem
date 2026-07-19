---
title: Small / edge VLMs
project: rem
kb: vision
---

# Small / edge VLMs

- Moondream2: https://pristren.com/blog/moondream2-edge-vision-model/ , https://blog.roboflow.com/moondream-2/
  - ~1.9B params, quantized ~1.2GB RAM, SigLIP + compact LM, runs on Pi/laptop. Moondream3 preview (Sept 2025) 9B MoE / 2B active.
- SmolVLM: https://huggingface.co/blog/smolvlm , https://arxiv.org/html/2504.05299v1
  - 256M–2.2B variants, Apache 2.0, Feb 2025.
- Florence-2: https://playground.roboflow.com/models/microsoft/florence-2
  - Task-prompt model (caption/detect/OCR/grounding via tokens), not free-form chat. Good for structured perception primitives.
- MiniCPM-V 2.6: https://github.com/OpenBMB/MiniCPM-V
  - 8B (SigLip-400M + Qwen2-7B), GPT-4V level, OCRBench SOTA vs GPT-4o/4V/Gemini 1.5 Pro, on-device/phone.

## Related
[[02-small-edge-vlms]] [[01-local-vlms-qwen25vl-family]] [[08-comparable-projects-vision]] [[auto-a88ba05b32]] [[08-comparable-projects]] [[01-qwen25vl]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]] [[rem/vision_knowledge_db/sources/12-live-call-frame-cadence-vlm]]
