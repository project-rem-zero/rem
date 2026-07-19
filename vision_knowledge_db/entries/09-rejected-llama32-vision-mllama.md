---
title: 'Rejected: llama3.2-vision (mllama) as Rem''s Eye on the 3090'
project: rem
kb: vision
tags:
- llama32-vision
- mllama
- ollama
- rejected
- vlm
---

# Rejected: llama3.2-vision (mllama) as Rem's Eye on the 3090

- **Category/Tags:** vlm | rejected, llama3.2-vision, mllama, ollama
- **Status:** rejected
- **Date:** 2026-06-27

## Summary
Llama 3.2 Vision (11B) was an obvious candidate for Rem's vision model and is even the *default* env fallback in the code, but it was ruled out in practice. Documenting the rejection so we don't re-litigate it.

## Key facts / findings
- The vision hook's default is `REM_VISION_MODEL = "llama3.2-vision:11b"` and llama3.2-vision:11b (7.8GB) is present in Rem's ollama models [internal: basic_memory_agent.py; MEMORY/mekahime-tech-stack].
- In practice it was **unusable on l3e7's 3090** — the mllama (cross-attention) architecture was the blocker; the team switched the live model to **qwen2.5vl:7b** instead [internal: MEMORY/mekahime-tech-stack].
- Independent of the runtime issue, Qwen2.5-VL leads llama-class VLMs on the OCR/grounding tasks Rem actually needs (reading screen text for persona reactions) [see entry 01].

## How it applies to Rem
- **Rejected for live use.** Rem's eye is **qwen2.5vl:7b**, not llama3.2-vision, despite the stale code default. Action item: change the env default in `_rem_vision_describe` to qwen2.5vl:7b so the fallback isn't a broken model (currently masked because `REM_VISION_MODEL` is set in the environment).
- Keep llama3.2-vision off the candidate list for the 3090 path unless the ollama/mllama runtime situation changes materially.

## Sources
- [S1] (internal) Rem vision hook + model inventory — [internal: MEMORY/mekahime-tech-stack]
- [S2] Qwen2.5-VL OCR/benchmark superiority — see entry 01 (https://arxiv.org/pdf/2502.13923)

## Status notes
Rejected with high confidence (operational failure + benchmark inferiority). Minor cleanup pending: fix the stale code default.

## Related
[[01-local-vlms-qwen25vl-family]] [[10-rem-persona-lora-eval]] [[rem/persona_knowledge_db/entries/09-rem-persona-lora-result]] [[rem/conversation_knowledge_db/entries/06-end-to-end-s2s-models-rejected]] [[rem/methodology_knowledge_db/entries/10-speculative-eval-first-rejected]] [[08-comparable-projects-vision]] [[auto-93b4fb5c3f]] [[02-small-edge-vlms]]
