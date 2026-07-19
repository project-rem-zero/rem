---
title: Rem Vision Knowledge DB — INDEX
project: rem
kb: vision
---

# Rem Vision Knowledge DB — INDEX

Persistent, growing knowledge base on **companion VISION** for Rem: local VLMs, the proactive glance loop, scene-change detection, character/face ID (the Rem-vs-Ram detector), privacy, and how comparable projects do vision.

- **Host of record:** `ricksanchez` (headless Linux). DB lives at `~/work/vision_knowledge_db/`.
- **Browse copy (OneDrive):** `C:\Users\m808b\OneDrive\Desktop\Rem_Review\docs\vision_knowledge_db\`.
- **Queryable:** Qdrant collection `vision_kb` on rick (:6333), embedded with `nomic-embed-text` on l3e7. See `QUERY.md` to search / re-ingest.
- **Family:** part of Rem's per-component knowledge DBs (`emotion_knowledge_db`, `brain_testing_knowledge_db`, `vision_knowledge_db`, `memory_architecture_knowledge_db`, `persona_knowledge_db`, `conversation_knowledge_db`, `proactivity_knowledge_db`, `methodology_knowledge_db`, plus `voice_training_db` / `motion_research_db`).
- **Last updated:** 2026-07-05 (14 entries — added 13 recognizer-framework + 14 overwatch-recognizers).

---

## Entries

- [Local/Open VLMs for Companion Vision (Qwen2.5-VL family + peers)](entries/01-local-vlms-qwen25vl-family.md) — why qwen2.5vl:7b is Rem's eye; OCR/MMBench numbers + VRAM  [qwen2.5-vl, ocr, ollama]
- [Small / Edge VLMs (Moondream2, SmolVLM, Florence-2, MiniCPM-V)](entries/02-small-edge-vlms.md) — tiny VLMs as cheap glance pre-filters  [edge, moondream, florence-2]
- [Proactive Screen/Camera Glance Loop](entries/03-proactive-glance-loop.md) — unprompted vision; capture cadence + comment triggers (LIVE)  [proactive, cadence, autonomy]
- [Scene-Change Detection for the Glance Loop](entries/04-scene-change-detection.md) — Jaccard live + pHash pre-gate to save GPU calls  [scene-change, phash, jaccard]
- [Anime Character ID — the Rem-vs-Ram Problem](entries/05-anime-character-id-rem-vs-ram.md) — CCIP+hair-veto+WD14 ensemble, precision 1.0 (LIVE)  [anime, ccip, rem-likeness]
- [Recognizing the User's Face (InsightFace / ArcFace)](entries/06-user-face-recognition.md) — few-shot 512-d embeddings to know when z is on camera  [insightface, arcface, few-shot]
- [Privacy for an Always-Watching Companion](entries/07-privacy-always-watching-companion.md) — local-only + ephemeral frames + redaction + retention bar  [on-device, retention, consent]
- [How Comparable Companions Do Vision](entries/08-comparable-projects-vision.md) — Neuro-sama/OLV/AIRI/MekaHime patterns vs Rem  [neuro-sama, open-llm-vtuber, mekahime]
- [Rejected: llama3.2-vision (mllama) as Rem's Eye on the 3090](entries/09-rejected-llama32-vision-mllama.md) — mllama unusable on 3090; qwen2.5vl chosen  [rejected, llama3.2-vision, mllama]
- [pHash Pre-Gate Before the VLM Glance Call](entries/10-phash-pregate-before-vlm.md) — cheap pixel firewall that skips the GPU describe on unchanged frames  [phash, pre-gate, gpu-cost]
- [Local Few-Shot FACE-ID Enrollment of Owner "z" (InsightFace/ArcFace)](entries/11-owner-faceid-enrollment-z.md) — InsightFace enrollment + open-set cosine threshold so glance comments fire only when z is present  [insightface, enrollment, owner-id]
- [Live-Call Video Understanding: Frame-Cadence Sampling for a Two-Way VLM](entries/12-live-call-frame-cadence-vlm.md) — ~1 fps + downscale + reuse the pHash/Jaccard scene-gate so the phone front-camera feeds qwen2.5vl cheaply on a live call (companion: facetime_companion_kb)  [live-video, frame-sampling, facetime]
- [Recognizer Framework + Extensibility (OVERWATCH video recognition)](entries/13-recognition-framework-extensibility.md) - pluggable recognizer registry bolted onto the OVERWATCH capture pipeline; each capture (screen + webcam) gets structured tags on top of the prose VLM description (built & live 2026-06-27, l3e7)  [overwatch, recognizer-registry, structured-tags, extensibility]
- [OVERWATCH recognizers: implemented + staged, per-type tool research](entries/14-overwatch-recognizers-implemented-staged.md) - concrete recognizers built on the entry-13 framework + the researched best local/offline (RTX 3090) tool choice for each recognizer type  [overwatch, recognizers, perception, tool-selection]

---

## How this DB is structured / how to add
See `SCHEMA.md` for the entry template and full add procedure. In short: new topic -> new `entries/<slug>.md` from the template -> note important citations in `sources/` -> add a line above -> add an object to `MANIFEST.json` -> re-ingest (`QUERY.md`) -> refresh the OneDrive copy.

## Open questions / next research
1. (ANSWERED 2026-06-27 → entry 10) pHash pre-gate confirmed standard + cost-saving; NEXT: measure real VLM-skip rate + bit-flicker on screen vs webcam to lock the bit threshold (3-5/64).
2. Confirm the glance path never persists raw frames; define retention windows + OCR-secret redaction before any glance-to-memory persistence.
3. (ANSWERED 2026-06-27 → entry 11) Owner face-ID recipe set (buffalo_l, 8-15 shots, ~0.45-0.50 cosine); NEXT: pick T_accept on a real z-vs-others set + add temporal voting.
4. Tune live glance cadence with the owner (20s look / 120s comment); decide whether glances persist to history (see proactivity entry 10).
5. Fix the stale default REM_VISION_MODEL=llama3.2-vision:11b in basic_memory_agent.py to qwen2.5vl:7b.
6. Evaluate Florence-2 as a structured-perception primitive (OCR regions + boxes) feeding the glance gate + rem_likeness presence pass.

## Related
[[rem/brain_testing_knowledge_db/INDEX]] [[rem/emotion_knowledge_db/INDEX]] [[rem/facetime_companion_knowledge_db/INDEX]] [[rem/vision_knowledge_db/QUERY]] [[rem/memory_architecture_knowledge_db/INDEX]] [[rem/latency_knowledge_db/INDEX]] [[rem/home_ai_knowledge_db/INDEX]] [[rem/methodology_knowledge_db/INDEX]]
