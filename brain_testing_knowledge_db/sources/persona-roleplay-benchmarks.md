---
title: 'Source: Persona / roleplay benchmarks'
project: rem
kb: brain_testing
---

# Source: Persona / roleplay benchmarks

- **CharacterEval** — https://arxiv.org/abs/2401.01275
- **RoleLLM / RoleBench** — https://arxiv.org/abs/2310.00746
- **PersonaGym** — https://arxiv.org/abs/2407.18416
- **InCharacter** — https://arxiv.org/abs/2310.17976
- **CharacterBench** — https://arxiv.org/abs/2412.11912
- **RoleEval** — https://arxiv.org/abs/2312.16132
- **Character-LLM** — https://arxiv.org/abs/2310.10158

## Key takeaways
- **CharacterEval:** 4 dims / 13 metrics — conversational ability, character consistency (knowledge +
  persona, incl. *hallucination*), attractiveness (incl. empathy), personality back-testing; trained reward scorer.
- **PersonaGym:** dynamic eval, PersonaScore; 5 axes incl. Persona Consistency + Toxicity Control (safety).
- **InCharacter:** personality fidelity by *psychological interview* (not self-report); up to 80.7% match.
  The transferable method: interview the character, judge the transcript.
- **CharacterBench:** largest bilingual; 11 dims / 6 aspects (memory, knowledge, persona, emotion,
  morality, human-likeness); ships CharacterJudge evaluator (beats GPT-4-as-judge).
- **RoleEval:** MCQ knowledge probes — good template for testing Rem's lore/backstory retrieval.
- For Rem: don't run wholesale (multi-character/Chinese); steal the *dimensions* + InCharacter's
  interview method + RoleEval's MCQ probes to build a Rem-specific test set (entries 05, 09).

## Related
[[05-persona-roleplay-benchmarks]] [[rem/persona_knowledge_db/entries/05-character-benchmarks-and-evals]] [[rem/persona_knowledge_db/sources/05-character-benchmarks-and-evals]] [[14-persona-eval-framework]] [[auto-80f4f132a1]] [[rem/persona_knowledge_db/sources/02-persona-consistency-drift]] [[09-eval-axes-companions]] [[rem/persona_knowledge_db/sources/06-rp-models-datasets-safety]]
