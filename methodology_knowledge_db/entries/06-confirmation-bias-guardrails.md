---
title: Guarding Against Confirmation Bias — Read the Data, Don't Back-Fill the Conclusion
project: rem
kb: methodology
tags:
- cherry-picking
- confirmation-bias
- methodology
- pre-registration
- stop-signs
---

# Guarding Against Confirmation Bias — Read the Data, Don't Back-Fill the Conclusion

- **Category/Tags:** methodology | confirmation-bias, cherry-picking, pre-registration, stop-signs
- **Status:** verified
- **Date:** 2026-06-27

## Summary
Confirmation bias is the unconscious tendency to sample and interpret evidence so it fits a prior belief; cherry-picking is its operational form — keeping the data points that confirm and waving away the ones that don't [S1][S2]. It is especially dangerous in a solo build with subjective targets, where there is no second reviewer to catch a back-filled conclusion. The defenses are structural: commit to the decision rule (metric + threshold) *before* seeing results, read the *whole* dataset not a convenient slice, and treat a count/expectation mismatch as a hard stop [S3][S4].

## Key facts / findings
- **Cherry-picking = the fallacy of incomplete evidence:** selecting evidence for and suppressing evidence against a hypothesis; often unintentional, a side effect of selective attention under a prior belief [S2].
- **Agency drives it:** the bias effect *disappears* when evidence acquisition is fixed by an external protocol rather than chosen by the investigator — i.e. pre-committing the sampling/decision rule removes the room to cherry-pick [S2].
- **Pre-registration** (declare hypothesis, metric, threshold, and analysis before running) is the canonical guard; it also counters HARKing (hypothesizing after results) and p-hacking [S3][S4].
- **A count/estimate mismatch is a stop sign**, not a detail to wave away.
- A second blinded rater, or blinding yourself to prior scores, breaks the loop where you "see" the result you expect [S5][internal: human-eval entry 09].

## How it applies to Rem
- **The owner's own cautionary tale (cited as the canonical lesson):** decoding the USMC coin edge-binary, the answer was confidently called "Honor, Courage, Commitment" by pattern-matching the EGA emblem → googling "USMC core values" → then **cherry-picking a few clean OCR reads (a space, a capital C, an o) to fit the guess.** The real message was "Come and take them" (Molon Labe). Two red flags were waved away: OCR never cleanly read the *whole* ring, and the glyph-count estimate (~200) badly overshot the true 144 bits. Lesson: don't pattern-match a plausible answer and back-fill evidence — read the full data, and treat a count mismatch as a stop sign [internal: MEMORY/coin-binary-decode].
- **Operationalize for Rem builds:** before each voice/motion/brain pass, write the go/no-go gate (metric + number) in the scorecard header *first*, then run it — exactly the "fixed sampling" condition that neutralizes the bias [S2][internal: voice_eval]. The project already does this with pre-declared gates (fidelity ≥ ceiling AND range not collapsed) — keep it religious.
- When a metric "passes everything," distrust it (it may be measuring the wrong thing — the cosine-echo inflation) rather than celebrating [internal: voice_training_db/EXP_D_E_RESULTS].
- Read the whole set: the contaminated "clean Rem" reference set was caught only by listening past the convenient sample to the lines that didn't fit (a Subaru line scoring as Rem) [internal: MEMORY/mekahime-audio-prosody].

## Sources
- [S1] Confirmation Bias: cherry-picking information — https://www.linkedin.com/pulse/confirmation-bias-cognitive-trap-cherry-picking-pranesh
- [S2] Cherry-picking information: humans actively sample evidence to support prior beliefs (bioRxiv) — https://www.biorxiv.org/content/10.1101/2021.06.29.450332v1
- [S3] Cherry picking, HARKing, and P-hacking (JAAD) — https://www.jaad.org/article/S0190-9622(21)01985-X/abstract
- [S4] Understanding the Cherry-Picking Fallacy — https://rephrasely.com/usage/cherry-picking-fallacy
- [S5] Inter-rater reliability & blinding (NCBI) — https://www.ncbi.nlm.nih.gov/books/NBK92281/
- [internal: MEMORY/coin-binary-decode] the owner's confirmation-bias lesson (Molon Labe)
- [internal: voice_training_db/EXP_D_E_RESULTS] distrust a metric that "passes everything"

## Status notes
Verified, and personally load-bearing for this owner. The single most reusable rule: pre-commit the decision threshold before looking at results; a count/expectation mismatch halts the conclusion.

## Related
[[rem/methodology_knowledge_db/sources/06-confirmation-bias-guardrails]] [[02-llm-judge-biases-mitigations]] [[rem/methodology_knowledge_db/entries/04-benchmarking-against-prior-art]] [[rem/methodology_knowledge_db/entries/10-speculative-eval-first-rejected]] [[rem/methodology_knowledge_db/entries/05-research-before-build-living-kb]] [[rem/methodology_knowledge_db/entries/01-eval-driven-development]] [[g-eval-and-stats]] [[rem/methodology_knowledge_db/entries/02-llm-as-a-judge-methodology]]
