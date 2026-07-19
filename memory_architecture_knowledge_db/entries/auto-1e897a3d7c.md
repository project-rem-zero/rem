---
title: 'Securing LLM-Agent Long-Term Memory Against Poisoning: Non-Malleable, Origin-Bound
  Authority with Machine-Checked Guaran'
project: rem
kb: memory_architecture
tags:
- arxiv
- auto-harvest
- memory
- research-harvest
---

# Securing LLM-Agent Long-Term Memory Against Poisoning: Non-Malleable, Origin-Bound Authority with Machine-Checked Guaran

- **Category/Tags:** research-harvest | memory, auto-harvest, arxiv
- **Status:** evaluate
- **Date:** 2026-07-07

## Summary
Auto-harvested candidate lever for the memory module (night-loop research branching). Source flagged `evaluate` until an internal experiment reproduces any claim.

## Key facts / findings
- LLM agents increasingly rely on persistent long-term memory, which creates a critical vulnerability that we study here: memory poisoning. An adversary can store untrusted content in one session that later steers a consequential action, such as a payment, a setting change, or data exfiltration, in a future session. Existing defenses base a memory item's authority to act on either its content (detec
- Derived idea: Test non-malleable, origin-bound memory tags using cryptographic hashing in session transitions
- Hypothesis: If memory items are tagged with origin-bound cryptographic hashes that cannot be altered across sessions, then poisoning attempts via untrusted content will be detected and rejected, as the hash mismatch will invalidate the item's authority.

## How it applies to Rem
- Candidate direction: Cryptographic hashing of memory item origins with machine-checked validation at session boundaries

## Sources
- [S1] Securing LLM-Agent Long-Term Memory Against Poisoning: Non-Malleable, Origin-Bound Authority with Machine-Checked Guaran — http://arxiv.org/abs/2606.24322v1 (retrieved 2026-07-07)

## Status notes
Auto-harvested; numeric claims are quotes, not facts, until measured internally.

## Related
[[auto-d3d43164ed]] [[auto-780ce6bfba]] [[auto-5fa9163fe2]] [[auto-d72ae7a688]] [[auto-6c3d2e33da]] [[auto-b9a20ad8e0]] [[rem/memory_architecture_knowledge_db/entries/auto-8d87577c13]] [[auto-7f3c6f260d]]
