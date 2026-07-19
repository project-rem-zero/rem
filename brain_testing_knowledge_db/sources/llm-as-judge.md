---
title: 'Source: LLM-as-a-Judge (Zheng 2023) + Chatbot Arena'
project: rem
kb: brain_testing
---

# Source: LLM-as-a-Judge (Zheng 2023) + Chatbot Arena

- **Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena** — https://arxiv.org/abs/2306.05685
- **Chatbot Arena: An Open Platform for Evaluating LLMs by Human Preference** — https://arxiv.org/abs/2403.04132
- **LMSYS blog — Elo/Bradley-Terry leaderboard update** — https://lmsys.org/blog/2023-12-07-leaderboard/

## Key takeaways
- Strong LLM judge (GPT-4) agrees with humans **~80%+** — about as often as humans agree with each
  other (exact: ~85% S2 GPT-4-vs-human, ~81-82% human-human). This is the license for automated eval.
- MT-Bench = curated multi-turn open-ended questions (incl. roleplay). Chatbot Arena = crowdsourced
  pairwise battles → human preference at scale.
- Named biases to control: **position, verbosity, self-enhancement** + limited math grading.
  Mitigations: swap positions, reference-guided judging, CoT/few-shot.
- Rating: moved from online Elo to **Bradley-Terry MLE**, with **bootstrap (1,000 resamples) 95% CIs**;
  rank by non-overlapping CIs. Tight CIs need thousands of votes.
- For Rem: legitimizes LLM-judge A/B; use Bradley-Terry + bootstrap when comparing >2 candidates; spot-
  check judge↔z agreement.

## Related
[[01-llm-as-judge-foundations]] [[rem/methodology_knowledge_db/entries/02-llm-as-a-judge-methodology]] [[rem/methodology_knowledge_db/sources/02-llm-as-a-judge-methodology]] [[02-llm-judge-biases-mitigations]] [[06-judge-human-agreement]] [[rem/methodology_knowledge_db/sources/09-human-eval-owner-as-judge]] [[g-eval-and-stats]] [[rem/brain_testing_knowledge_db/INDEX]]
