---
title: Research-Before/After-Each-Step + a Living, Cited Knowledge Base
project: rem
kb: methodology
tags:
- citation-discipline
- knowledge-capture
- literature-review
- living-kb
- methodology
---

# Research-Before/After-Each-Step + a Living, Cited Knowledge Base

- **Category/Tags:** methodology | literature-review, living-kb, citation-discipline, knowledge-capture
- **Status:** adopted
- **Date:** 2026-06-27

## Summary
The practice this very database embodies: before building a lever, do a short literature review; after building it, write the result (win or fail) back into a persistent, cited knowledge base so the project compounds instead of relearning. Practitioners report 60-80% of LLM-app dev time goes to understanding the problem (error analysis + evaluation), not coding [S1] — a living KB is how that understanding is banked. The KB is only trustworthy if every claim carries an inline citation and failures are recorded as carefully as wins.

## Key facts / findings
- **Literature-review-then-build** prevents reinventing solved problems and surfaces the right metric/baseline before you commit compute (e.g. learning that GPT-SoVITS takes emotion from the reference, so calm data can't be fixed by a finetune — found by research, saving wasted training runs) [internal: voice_training_db/02_flatness_diagnosis].
- **Capture failures, not just wins.** A win/fail ledger is the highest-value artifact: it stops the team from re-trying a known dead end (Catmull-Rom overshoot, long-fade damping, trusting SPARC for snap) [internal: motion_research_db/findings/02].
- **Citation discipline:** every finding gets an inline source so a later reader (or future agent) can verify rather than trust; separate "measured/verified" from "evaluate/proposed" in status [internal: brain_testing_knowledge_db/SCHEMA, emotion_knowledge_db].
- **Make it queryable + appendable.** A KB that's hard to add to dies; structure it with an INDEX, a "how to append," and explicit open-questions so each cycle grows it [internal: motion_research_db/INDEX].
- Error analysis itself is a research method: open-code real traces into a failure taxonomy, iterate to saturation (~stop when 20 traces add no new category) [S1].

## How it applies to Rem
- The project runs **five sibling DBs** — emotion, brain_testing, voice_training, motion_research, and this methodology DB — each with INDEX/SCHEMA/sources, browse-copies in `Desktop\Rem_Review\docs\`, and several mirrored into a Qdrant collection for semantic query [internal: brain_testing_knowledge_db/INDEX, motion_research_db/INDEX]. This entry codifies that as the standard operating loop, not an ad-hoc habit.
- **Standing directive already in force:** run motion research as a continuous loop (ingest model → measure → translation-test → stage wins → annotate fails → append findings/NN + update INDEX) [internal: MEMORY/avatar-motion-emotion-study]. Generalize that loop shape to voice and brain work.
- Keep the cite-or-it-didn't-happen rule: a finding without a source or a measurement is an impression, parked as `evaluate`, not `verified`.

## Sources
- [S1] LLM Evals FAQ (error analysis as the core research activity; 60-80% of dev time) — https://hamel.dev/blog/posts/evals-faq/
- [S2] Reproducibility in Machine Learning (GeeksforGeeks) — https://www.geeksforgeeks.org/machine-learning/reproducibility-in-machine-learning/
- [internal: voice_training_db/02_flatness_diagnosis] research-found root cause that saved training runs
- [internal: motion_research_db/findings/02] win/fail ledger
- [internal: brain_testing_knowledge_db/SCHEMA, INDEX] KB structure + queryability

## Status notes
Adopted and demonstrably load-bearing: every major Rem decision this session is backed by one of these DBs. The discipline to maintain is failure-capture and status honesty (verified vs evaluate).

## Related
[[rem/methodology_knowledge_db/sources/05-research-before-build-living-kb]] [[rem/methodology_knowledge_db/INDEX]] [[rem/memory_architecture_knowledge_db/entries/auto-a048e9d226]] [[07-finetune-vs-retrieval-for-knowledge]] [[auto-0867365cf1]] [[rem/motion_research_db/SCHEMA]] [[rem/methodology_knowledge_db/sources/04-benchmarking-against-prior-art]] [[auto-32425704e3]]
