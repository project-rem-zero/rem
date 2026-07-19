---
title: Rem Latency Knowledge DB — INDEX
project: rem
kb: latency
---

# Rem Latency Knowledge DB — INDEX

Persistent, growing knowledge base on **companion LATENCY** for Rem: the perceived-latency levers in
the live loop (faster-whisper STT → qwen3 brain TTFT → streaming GPT-SoVITS/Chatterbox TTS), semantic
turn / end-of-utterance detection, and endpointing tradeoffs. A permanent reference base — keep
appending (see `SCHEMA.md` in a sibling DB for the entry template).

- **Host of record:** `ricksanchez` (headless Linux). DB lives at `~/work/latency_knowledge_db/`.
- **Browse copy (OneDrive):** `C:\Users\m808b\OneDrive\Desktop\Rem_Review\docs\latency_knowledge_db\`.
- **Queryable:** Qdrant collection `latency_kb` on rick (:6333), embedded with `nomic-embed-text` on
  l3e7. **NOTE: the collection is not created yet — run `ingest.py` once (1 entry) to embed it**
  (see the master `HOW_TO_QUERY_KB.md`).
- **Family:** part of Rem's per-component knowledge DBs (emotion / brain_testing / vision /
  memory_architecture / persona / conversation / proactivity / methodology / home_ai /
  facetime_companion, plus voice_training_db / motion_research_db).
- **Last updated:** 2026-07-05 (INDEX created — 1 entry).

---

## Entries

- [Semantic Turn Detection (end-of-utterance) for REM](entries/01-semantic-turn-detection.md) — VAD answers "is there sound?" not "is the user *done*?"; semantic EOU detection is the remaining perceived-latency lever (brain TTFT + TTS TTFB already near-optimal); local options compared + CPU-benchmarked, staged, not yet wired into live REM  [latency, turn-detection, endpointing, vad, eou, staged]

---

## How this DB is structured / how to add
New topic → new `entries/NN-<slug>.md` → add a row above → add an object to `MANIFEST.json` →
re-ingest with `ingest.py` (see `HOW_TO_QUERY_KB.md`) → refresh the OneDrive copy.

## Open questions / next research
1. Wire the chosen semantic-EOU model into OLV's turn logic; measure false-interruption rate vs the current silero-VAD-only endpointing.
2. Measure real end-to-end perceived latency (VAD endpoint → first TTS audio) on the live loop after the change.

## Related
[[rem/conversation_knowledge_db/INDEX]] [[rem/brain_testing_knowledge_db/INDEX]] [[rem/memory_architecture_knowledge_db/INDEX]] [[rem/methodology_knowledge_db/INDEX]] [[rem/facetime_companion_knowledge_db/INDEX]] [[rem/emotion_knowledge_db/INDEX]] [[rem/vision_knowledge_db/INDEX]] [[rem/proactivity_knowledge_db/INDEX]]
