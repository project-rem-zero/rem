---
title: Qwen2.5-VL (technical report + summary)
project: rem
kb: vision
---

# Qwen2.5-VL (technical report + summary)

- Title: Qwen2.5-VL Technical Report (arXiv 2502.13923) + DebuggerCafe writeup
- URLs: https://arxiv.org/pdf/2502.13923 ; https://debuggercafe.com/qwen2-5-vl/
- Takeaways:
  - Sizes 3B/7B/72B; window attention in visual encoder => ~linear inference cost in patches; dynamic resolution.
  - 72B: MMBench-EN 88.6; SOTA on OCRBench/CC-OCR/OmniDocBench; beats InternVL2.5-78B; OCRBench_v2 exceeds Gemini 1.5-Pro by ~9.6% EN / 20.6% ZH.
  - No clean per-size VRAM table published; experiments on RTX 3080 10GB, min/max-pixel tuning to avoid OOM on 8GB.

## Related
[[01-local-vlms-qwen25vl-family]] [[DFIR_VM_v2_research_2026-07-01]] [[auto-55ba819d7a]] [[02-small-edge-vlms]] [[01-mem0-research]] [[rem/vision_knowledge_db/sources/12-live-call-frame-cadence-vlm]] [[02-small-vlms]] [[rem/facetime_companion_knowledge_db/sources/06-streaming-video-understanding-live-vlm]]
