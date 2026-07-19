---
title: Rem Persona Knowledge DB — INDEX
project: rem
kb: persona
---

# Rem Persona Knowledge DB — INDEX

Persistent knowledge base on **character/persona design + consistency** for Rem: system-prompt persona vs LoRA, roleplay prompting, the tsundere devoted-but-savage craft, persona evals, and the internal persona-LoRA result.

- **Host of record:** `ricksanchez` (headless Linux). DB lives at `~/work/persona_knowledge_db/`.
- **Browse copy (OneDrive):** `C:\Users\m808b\OneDrive\Desktop\Rem_Review\docs\persona_knowledge_db\`.
- **Queryable:** Qdrant collection `persona_kb` on rick (:6333), embedded with `nomic-embed-text` on l3e7. See `QUERY.md` to search / re-ingest.
- **Family:** part of Rem's per-component knowledge DBs (`emotion_knowledge_db`, `brain_testing_knowledge_db`, `vision_knowledge_db`, `memory_architecture_knowledge_db`, `persona_knowledge_db`, `conversation_knowledge_db`, `proactivity_knowledge_db`, `methodology_knowledge_db`, plus `voice_training_db` / `motion_research_db`).
- **Last updated:** 2026-06-28 (15 entries — INDEX header corrected; entry 15 self-distill-v2-v3 present).

---

## Entries

01 [prompting/verified] System-Prompt Persona vs LoRA Fine-Tuning — fine-tune for voice/style, retrieve for facts, prompt first; hybrid is best; prompt usually wins for single-user companions.
02 [consistency/verified] Persona Consistency & Drift — drift is architectural (truncation/recency/no persona-supervision); fix with re-injection + persona-conditioned memory; persona vectors monitor the mask slipping.
03 [roleplay/verified] Roleplay Prompting & Character Cards — W++/PList/Ali:Chat formats; few-shot example dialogue is the strongest lever; pin narration/OOC conventions; keep rules positive.
04 [persona-design/verified] Tsundere / Devoted-but-Savage Craft — warmth must be the floor under the barbs; failure modes = just-mean and flanderized; swing needs a trigger; MekaHime/Amika as the bar.
05 [roleplay/verified] Benchmarks & Evals — CharacterEval/PersonaGym/InCharacter/RoleEval/CharacterBench; steal dimensions + InCharacter interview method into a Rem-specific test set (brain_eval already built).
06 [lora/evaluate] RP Models, Datasets & In-Character Safety — Pygmalion/PIPPA vs Character.AI approach; Rem follows the Character.AI pattern; keep refusals diegetic; clean style-only LoRA is the only FT worth considering.
07 [consistency/verified] Identity Grounding & Lore Bible — bible-as-retrieval (ChromaDB lore + mem0 identity); anchor Rem/made-by-z/Master each turn; guard the dual-canon to avoid lore-leak.
08 [persona-design/evaluate] Multi-Channel Persona Coherence — text/voice/avatar must agree; emotion lives in voice+motion (face secondary); top gap = prosody dynamism; fix emotion-tag/emo_map mismatch.
09 [internal/rejected] Rem's Persona-LoRA Result — c8 Qwen2.5-14B QLoRA LOST to prompt-persona (15-5-4, p≈0.041) and leaked 'Lord Roswell' lore; staged, not deployed; live brain = qwen3:14b + persona prompt.
10 [consistency/evaluate] Persona Vectors for Live Persona-Drift Monitoring on Local Models — extract a "Rem persona" direction in qwen activations, project each turn to flag the mask slipping (feasible locally, needs vLLM/transformers not ollama)
11 [roleplay/verified] SillyTavern Lorebook / World Info — keyed entries (Constant/Selective/Vectorized), secondary-key AND/NOT logic, scan depth, recursion, token budget, inclusion groups; the scalable lore-injection engine vs always-on persona; map Rem's canon to Constant + situational lore to Selective.

12 [internal/evaluate] Baking Persona Into Weights: Fair Re-Test — plain-SFT dub-LoRA loses on BOTH turfs; root cause = dub DATA (26% lore-leak, 1% "Master"); route that can beat prompt-only = self-distillation + ORPO/DPO + NEFTune (GATED).
13 [lora/evaluate] SOTA Persona-Baking 2025-2026 — data >> paradigm >> loss (loss ~1pp); LoRA==full-FT if all-linear; low rank for style; LIMA ~1k enough; train style/retrieve facts; persona-vector INOCULATION fixes baked-in identity leak; ablation matrix + specs in PERSONA_BAKING_RND.md (GATED).

14 [internal/adopted] Persona-Eval Framework (closeness-to-ideal-Rem) — persona-scoring layer on brain_eval: ideal-Rem spec + 42-probe suite (7 dims) + InCharacter trait fidelity + segment OOC + fused closeness(0-100) + head-to-heads vs prompt-brain baseline (Wilson/binomial); ranks all candidates; built+validated.

15 [internal/rejected] Self-Distill Persona Baking v2/v3 Judged Head-to-Head — neither baked model beats the prompt-brain (v2 pointwise 4.208, v3 4.357 vs 4.458; pairwise lose 0.885->0.835); +46% data scale-up closed ~half the gap and made v3 FASTER than baseline (p50 0.473s) => keep prompt-brain, v3 is the latency-play candidate (STAGED).


---

## How this DB is structured / how to add
See `SCHEMA.md` for the entry template and full add procedure. In short: new topic -> new `entries/<slug>.md` from the template -> note important citations in `sources/` -> add a line above -> add an object to `MANIFEST.json` -> re-ingest (`QUERY.md`) -> refresh the OneDrive copy.

## Open questions / next research
1. (ANSWERED 2026-06-27 → entry 10) Persona-vector drift monitoring feasible on qwen (dense 14B fine); NEXT: build the in-character vs plain-assistant contrastive set + layer sweep via vLLM/transformers and calibrate a drift threshold in the eval harness.
2. Register discipline under task load: does the ASSISTANT register drift toward plain-assistant over long threads; does COMFORT fully drop teasing in distress?
3. Prosody is the #1 multimodal gap: close Rem's ~half-of-Amika ST/pitch range via Chatterbox reference tuning vs adopting IndexTTS2.
4. Dual-canon hardening: prompt/retrieval structure to keep 'AI made by z' + the Re:Zero backstory non-contradictory (ground_examples.json lore-deflection).
5. Emotion-tag/avatar-map alignment: pin emitted tags to exact Live2D/VRM emo_map keys; settle the *action* narration convention so TTS doesn't speak stage directions.
6. In-character safety: keep refusals diegetic without OOC 'as an AI' breaks (PersonaGym Toxicity-Control-style probe).

## Related
[[rem/emotion_knowledge_db/INDEX]] [[rem/memory_architecture_knowledge_db/INDEX]] [[rem/conversation_knowledge_db/INDEX]] [[rem/proactivity_knowledge_db/INDEX]] [[rem/brain_testing_knowledge_db/INDEX]] [[rem/home_ai_knowledge_db/INDEX]] [[rem/latency_knowledge_db/INDEX]] [[rem/persona_knowledge_db/QUERY]]
