---
title: Local/Open VLMs for Companion Vision (Qwen2.5-VL family + peers)
project: rem
kb: vision
tags:
- ocr
- ollama
- qwen25-vl
- vlm
- vram
---

# Local/Open VLMs for Companion Vision (Qwen2.5-VL family + peers)

- **Category/Tags:** vlm | qwen2.5-vl, ocr, ollama, vram
- **Status:** verified
- **Date:** 2026-06-27

## Summary
The core decision for Rem's "eyes" is which local vision-language model converts a screen/camera frame into accurate text the text-only brain (qwen3:14b) can react to. Qwen2.5-VL is the current sweet spot: strong OCR/grounding, three sizes (3B/7B/72B), and it is already what Rem runs (qwen2.5vl:7b on the 3090). This entry captures the externally-sourced numbers used to justify and revisit that choice.

## Key facts / findings
- Qwen2.5-VL ships in **3B / 7B / 72B** sizes spanning edge to datacenter [S1][S2].
- Qwen2.5-VL-72B scores **88.6 on MMBench-EN** and sets SOTA on OCR parsing/understanding (CC-OCR, OmniDocBench, OCRBench), beating InternVL2.5-78B and exceeding Gemini 1.5-Pro on OCRBench_v2 by ~9.6% (EN) / 20.6% (ZH) [S1][S2].
- Architecture: window attention in the visual encoder makes inference cost scale ~linearly with patches (cheaper than full-attention predecessors) and supports dynamic resolution — relevant for fast glance-loop calls [S1][S2].
- **VRAM (practical, inferred):** 7B at Q4 runs comfortably on a 24GB 3090 alongside other models; the article ran experiments on a 10GB RTX 3080 and noted min/max-pixel tuning to avoid OOM on 8GB cards [S1]. Exact per-size VRAM tables were not published in the sources — treat 7B≈6-9GB Q4, 3B≈3-5GB Q4 as field estimates (internal/inferred).
- Peer context: **InternVL2.5** reaches OCR performance "comparable to Qwen2-VL-72B" across scales [S3]; **MiniCPM-V 2.6** is 8B (SigLip-400M + Qwen2-7B) and claims OCRBench SOTA over GPT-4o/4V/Gemini 1.5 Pro [S4]. All three are credible alternatives if Rem's vision quality plateaus.
- Measured live latency for Rem's 7B on the 3090: **~1.4s warm describe** [internal: MEMORY/mekahime-tech-stack].

## How it applies to Rem
- Rem's live vision = **qwen2.5vl:7b on l3e7's 3090** (ollama at http://192.168.50.85:11434), called by `_rem_vision_describe` in `~/ai-character/avatar/Open-LLM-VTuber/src/open_llm_vtuber/agent/agents/basic_memory_agent.py`; the factual description is injected as text so qwen3:14b reacts in persona [internal: MEMORY/mekahime-tech-stack].
- Keep 7B as the default: best accuracy-per-VRAM that still leaves room for the brain + TTS on the fleet. Revisit 72B only if a second large GPU frees up; revisit 3B if we want the glance loop to fire more often at lower cost.
- OCR strength matters: Rem should be able to read on-screen text (chat, code, game UI) for the "savage roast" persona to land — Qwen2.5-VL's OCR lead is the reason to prefer it over generic captioners.

## Sources
- [S1] Qwen2.5-VL: Architecture, Data, Benchmarks and Inference — https://debuggercafe.com/qwen2-5-vl/
- [S2] Qwen2.5-VL Technical Report (arXiv 2502.13923) — https://arxiv.org/pdf/2502.13923
- [S3] InternVL2.5 — Expanding Performance Boundaries... (arXiv 2412.05271) — https://arxiv.org/pdf/2412.05271
- [S4] MiniCPM-V (OpenBMB) — https://github.com/OpenBMB/MiniCPM-V

## Status notes
Verified on benchmark/architecture claims; exact per-size VRAM is inferred (sources omit a clean table). Confidence high on model choice, medium on numeric VRAM.

## Related
[[02-small-edge-vlms]] [[08-comparable-projects-vision]] [[rem/vision_knowledge_db/INDEX]] [[auto-c8df4ece85]] [[auto-581878544f]] [[02-small-vlms]] [[auto-3ef446215a]] [[01-qwen25vl]]
