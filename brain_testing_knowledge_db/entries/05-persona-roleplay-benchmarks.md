---
title: Persona / Roleplay Benchmarks
project: rem
kb: brain_testing
tags:
- benchmark
- characterbench
- charactereval
- incharacter
- personagym
- rolebench
- roleeval
---

# Persona / Roleplay Benchmarks

- **Category/Tags:** benchmark | charactereval, rolebench, personagym, incharacter, characterbench, roleeval
- **Status:** verified
- **Date:** 2026-06-27

## Summary
The published benchmarks for role-play / persona agents — what each measures and how. None is
plug-and-play for a single English-speaking Re:Zero companion (several are Chinese, all are
multi-character), but their *dimensions and methods* are the blueprint for a Rem-specific eval:
persona consistency, character knowledge (with hallucination), attractiveness/engagement, and
personality fidelity measured by interview rather than self-report.

## Key facts / findings
- **CharacterEval** [S1] — Chinese RPCA benchmark: 1,785 multi-turn dialogues, 77 characters, **13
  metrics across 4 dimensions** (conversational ability; character consistency = knowledge + persona;
  role-play attractiveness incl. empathy; personality back-testing), scored by a trained reward model.
- **RoleLLM / RoleBench** [S2] — framework + dataset: **168,093 samples across 100 roles** (95 EN +
  5 ZH); metrics Rouge-L + GPT/human eval of speaking style, accuracy, role knowledge. Produced
  fine-tuned RoleLLaMA/RoleGLM. (Also the source of the FT-for-persona evidence — see brain split.)
- **PersonaGym** [S3] — first **dynamic** persona-agent eval; metric **PersonaScore** (decision-theory
  grounded, human-aligned); 200 personas, ~10k questions; **5 axes**: Action Justification, Expected
  Action, Linguistic Habits, Persona Consistency, Toxicity Control. Finding: scale ≠ better persona adherence.
- **InCharacter** [S4] — measures **personality fidelity** via **psychological interviews** (not
  self-report); 32 characters, 14 psych scales (BFI etc.); SOTA RPAs match human-perceived personality
  up to **80.7%**. The "interview, don't ask it to rate itself" method is the key transferable idea.
- **Character-LLM** [S5] — trains models to embody figures via "Experience Reconstruction"; interview-
  based tests of backstory recall, in-character behavior, anti-hallucination.
- **CharacterBench** [S6] — largest bilingual generative role-play benchmark: 22,859 human-annotated
  samples, 3,956 characters, **11 dimensions across 6 aspects** (memory, knowledge, persona, emotion,
  morality, human-likeness); ships a trained evaluator **CharacterJudge** (beats GPT-4-as-judge).
- **RoleEval** [S7] — bilingual MCQ benchmark for **role-knowledge memorization/utilization/reasoning**;
  6,000 parallel ZH-EN questions, 300 characters.

## How it applies to Rem
- Build a **Rem-specific test set** modeled on these rather than running them wholesale (they're
  multi-character / mostly Chinese). Borrow:
  - **Dimensions** (CharacterEval/CharacterBench): conversational ability, persona consistency,
    character knowledge + **hallucination**, attractiveness/engagement, empathy → entry 09's axes.
  - **InCharacter's interview method**: probe Rem's personality through in-character questions and
    judge the transcript, instead of asking her to self-rate — more robust persona measurement.
  - **RoleEval's MCQ knowledge probes**: a small bank of Re:Zero + her-own-backstory MCQs to test that
    retrieval (ChromaDB lore + mem0 identity) actually surfaces correct facts and she doesn't confabulate.
  - **PersonaGym's Toxicity Control axis**: a safety check appropriate for her savage register.
- These directly diagnose the persona-LoRA failure mode (entry 10): lore-leak/hallucination ("Lord
  Roswell") is exactly what a CharacterEval "knowledge: hallucination" metric or a RoleEval MCQ probe
  would have caught quantitatively.

## Sources
- [S1] CharacterEval — https://arxiv.org/abs/2401.01275
- [S2] RoleLLM / RoleBench — https://arxiv.org/abs/2310.00746
- [S3] PersonaGym — https://arxiv.org/abs/2407.18416
- [S4] InCharacter — https://arxiv.org/abs/2310.17976
- [S5] Character-LLM — https://arxiv.org/abs/2310.10158
- [S6] CharacterBench — https://arxiv.org/abs/2412.11912
- [S7] RoleEval — https://arxiv.org/abs/2312.16132

## Status notes
`verified`. The deliverable these point to = a versioned Rem test set (dialogue probes + lore/identity
MCQs + personality interview) feeding the G-Eval rubric (entry 04) and pairwise A/B (entry 03).

## Related
[[rem/persona_knowledge_db/entries/05-character-benchmarks-and-evals]] [[persona-roleplay-benchmarks]] [[rem/persona_knowledge_db/sources/05-character-benchmarks-and-evals]] [[14-persona-eval-framework]] [[auto-80f4f132a1]] [[rem/persona_knowledge_db/entries/06-rp-models-datasets-safety]] [[09-eval-axes-companions]] [[rem/persona_knowledge_db/sources/02-persona-consistency-drift]]
