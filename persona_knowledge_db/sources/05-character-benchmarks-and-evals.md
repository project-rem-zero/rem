---
title: 'Sources: Benchmarks & Evals for Character Fidelity'
project: rem
kb: persona
---

# Sources: Benchmarks & Evals for Character Fidelity

- [S1] CharacterEval — https://arxiv.org/abs/2401.01275
- [S2] RoleLLM / RoleBench — https://arxiv.org/abs/2310.00746
- [S3] PersonaGym — https://arxiv.org/abs/2407.18416
- [S4] InCharacter — https://arxiv.org/abs/2310.17976
- [S5] CharacterBench — https://arxiv.org/abs/2412.11912
- [S6] RoleEval — https://arxiv.org/abs/2312.16132
- [S7] Character-LLM — https://arxiv.org/abs/2310.10158
- [internal] rick `~/work/brain_testing_knowledge_db/entries/05-persona-roleplay-benchmarks.md`
- [internal] rick `~/work/brain_testing_knowledge_db/entries/10-rem-persona-lora-eval.md` + `~/ai-character/training/brain_eval/BRAIN_EVAL_METHODOLOGY.md`

## Notes
Dimensions to steal: persona consistency, knowledge + hallucination, attractiveness/empathy, toxicity control. Method to steal: InCharacter's psychological-interview (don't self-report). RoleEval-style MCQs to test lore/backstory retrieval. Internal brain_eval harness already implements 7-axis G-Eval + Wilson CI/binomial p + κ gate + pinned decoding (seed 1337) + cross-family 3-judge panel.

## Related
[[rem/persona_knowledge_db/entries/05-character-benchmarks-and-evals]] [[persona-roleplay-benchmarks]] [[05-persona-roleplay-benchmarks]] [[rem/persona_knowledge_db/sources/06-rp-models-datasets-safety]] [[rem/persona_knowledge_db/sources/02-persona-consistency-drift]] [[auto-80f4f132a1]] [[14-persona-eval-framework]] [[rem/persona_knowledge_db/sources/09-rem-persona-lora-result]]
