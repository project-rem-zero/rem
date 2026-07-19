---
title: Benchmarks & Evals for Character Fidelity
project: rem
kb: persona
tags:
- characterbench
- charactereval
- eval-axes
- incharacter
- personagym
- rolebench
- roleplay
---

# Benchmarks & Evals for Character Fidelity

- **Category/Tags:** roleplay | charactereval, personagym, incharacter, rolebench, characterbench, eval-axes
- **Status:** verified
- **Date:** 2026-06-27

## Summary
A cluster of 2023-2025 benchmarks defines how character fidelity is measured: persona consistency, character knowledge (with hallucination), engagement/attractiveness, empathy, and personality fidelity. The single most transferable method is **InCharacter's interview-don't-self-report** (probe the character with in-character questions, judge the transcript). None of these run plug-and-play for a single English Re:Zero companion (several are Chinese, all multi-character), so the play is to **steal their dimensions** into a Rem-specific test set.

## Key facts / findings
- **CharacterEval** — Chinese RPCA benchmark: 1,785 multi-turn dialogues, 77 characters, **13 metrics / 4 dimensions** (conversational ability; character consistency = knowledge + persona, incl. *hallucination*; attractiveness incl. empathy; personality back-testing); trained reward scorer [S1].
- **RoleLLM / RoleBench** — 168,093 samples, 100 roles (95 EN + 5 ZH); metrics = Rouge-L + GPT/human eval of speaking style, accuracy, role knowledge; produced RoleLLaMA/RoleGLM [S2].
- **PersonaGym** — first *dynamic* persona-agent eval; **PersonaScore** (decision-theory grounded, human-aligned); 5 axes: Action Justification, Expected Action, Linguistic Habits, Persona Consistency, **Toxicity Control**; finding: bigger ≠ better persona adherence [S3].
- **InCharacter** — personality fidelity via **psychological interviews** (BFI etc., not self-report); 32 characters, 14 scales; SOTA RPAs match human-perceived personality up to **80.7%**. Method = interview the character, judge the transcript [S4].
- **CharacterBench** — largest bilingual generative RP benchmark: 22,859 human-annotated samples, 3,956 characters, **11 dimensions / 6 aspects** (memory, knowledge, persona, emotion, morality, human-likeness); ships trained **CharacterJudge** (beats GPT-4-as-judge) [S5].
- **RoleEval** — bilingual MCQ knowledge probes (memorization/utilization/reasoning); 6,000 parallel ZH-EN questions, 300 characters — a template for testing lore/backstory recall [S6].
- **Character-LLM** — trains figures via "Experience Reconstruction"; interview-based tests of backstory recall, in-character behavior, anti-hallucination [S7].

## How it applies to Rem
- Don't run these wholesale; build a **versioned Rem test set** that borrows: dimensions from CharacterEval/CharacterBench (conversational ability, persona consistency, knowledge + *hallucination*, attractiveness/empathy), **InCharacter's interview method** (probe her personality in-character, judge the transcript — far more robust than asking her to self-rate), **RoleEval-style MCQ probes** of Re:Zero lore + her own backstory (does ChromaDB/mem0 surface correct facts, does she confabulate?), and **PersonaGym's Toxicity Control axis** (a real check given her savage register) [internal: 05-persona-roleplay-benchmarks].
- This is already partly built: the internal `brain_eval` harness implements a 7-axis G-Eval rubric, Wilson CI + binomial p, owner-blind κ gate, pinned decoding (seed 1337), and a cross-family 3-judge panel — i.e. the methodology the persona-LoRA eval should have used (entry 09) [internal: 10-rem-persona-lora-eval].
- A "knowledge: hallucination" / RoleEval-MCQ axis is the exact instrument that would have *quantified* the persona-LoRA's "Lord Roswell" lore-leak (entry 09) instead of just catching it qualitatively.

## Sources
- [S1] CharacterEval — https://arxiv.org/abs/2401.01275
- [S2] RoleLLM / RoleBench — https://arxiv.org/abs/2310.00746
- [S3] PersonaGym — https://arxiv.org/abs/2407.18416
- [S4] InCharacter — https://arxiv.org/abs/2310.17976
- [S5] CharacterBench — https://arxiv.org/abs/2412.11912
- [S6] RoleEval — https://arxiv.org/abs/2312.16132
- [S7] Character-LLM — https://arxiv.org/abs/2310.10158
- [internal: 05-persona-roleplay-benchmarks] rick `~/work/brain_testing_knowledge_db/entries/05-persona-roleplay-benchmarks.md`
- [internal: 10-rem-persona-lora-eval] rick `~/work/brain_testing_knowledge_db/entries/10-rem-persona-lora-eval.md` (+ `~/ai-character/training/brain_eval/BRAIN_EVAL_METHODOLOGY.md`)

## Status notes
`verified`. The deliverable is a Rem-specific test set feeding the existing G-Eval/A-B harness; the benchmarks are the blueprint, not the test.

## Related
[[05-persona-roleplay-benchmarks]] [[persona-roleplay-benchmarks]] [[rem/persona_knowledge_db/sources/05-character-benchmarks-and-evals]] [[auto-80f4f132a1]] [[14-persona-eval-framework]] [[09-eval-axes-companions]] [[rem/persona_knowledge_db/entries/06-rp-models-datasets-safety]] [[rem/persona_knowledge_db/sources/06-rp-models-datasets-safety]]
