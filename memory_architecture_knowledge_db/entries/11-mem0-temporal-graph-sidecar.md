---
title: Temporal Knowledge-Graph Sidecar (Zep/Graphiti) vs mem0's Own Update/Delete
  for Contradictions & Recency
project: rem
kb: memory_architecture
tags:
- contradiction
- graphiti
- knowledge-graph
- mem0
- temporal
- zep
---

# Temporal Knowledge-Graph Sidecar (Zep/Graphiti) vs mem0's Own Update/Delete for Contradictions & Recency

- **Category/Tags:** knowledge-graph | mem0, zep, graphiti, temporal, contradiction
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
For a single-user companion with conversational life-facts, mem0's built-in extract -> ADD/UPDATE/DELETE update phase already handles the core "I work at X" -> "I quit X" contradiction case, and mem0 even ships a graph variant (mem0g) for temporal reasoning. A Zep/Graphiti bi-temporal graph sidecar measurably helps on temporal benchmarks, but the margin over mem0 is single-digit and the headline vendor numbers are openly disputed. For Rem's workload (one user, ~900 flat Qdrant points), a temporal graph is not yet justified; add explicit recency weighting first and only revisit if a measured contradiction/stale-fact rate proves mem0's update phase is missing supersessions.

## Key facts / findings
- **Zep/Graphiti is bi-temporal.** It tracks four timestamps per fact - created/expired (ingestion/system time) and valid/invalid (real-world time). On contradiction it *invalidates* the superseded edge rather than deleting it, preserving history while preventing stale facts from resurfacing [S1].
- **Zep's reported benchmarks:** 94.8% vs MemGPT's 93.4% on Deep Memory Retrieval (DMR) - only a 1.4 pt gain - and up to +18.5% accuracy with ~90% lower latency on the harder LongMemEval [S1]. DMR is near-saturated, so the small DMR lead is not meaningful; LongMemEval is the stronger claim.
- **mem0 already does contradiction handling without a graph.** Its update phase retrieves similar memories and an LLM picks ADD / UPDATE / DELETE (remove memories contradicted by new info) / NOOP [S2]. mem0 also ships **mem0g**, a directed labeled graph variant (Neo4j) that marks conflicting relationships invalid for temporal reasoning [S2].
- **Head-to-head on LOCOMO temporal subset (from mem0's own paper):** temporal-reasoning J-score = mem0 55.51%, mem0g 58.13%, Zep 49.31%; overall J = mem0 66.88%, mem0g 68.44%, Zep 65.99% [S2]. By mem0's measurement its graph beats Zep on temporal by ~9 pts - the *opposite* of Zep's marketing.
- **Vendor-bias caveat (important):** the two vendors openly dispute LOCOMO methodology. Zep first claimed 84%; mem0 recomputed it to 58.44% alleging bad categories; Zep rebutted with 75.14%, alleging mem0 misconfigured Zep (timestamps appended to messages instead of the `created_at` field, both speakers given the user role, sequential not parallel search inflating latency) [S3][S4]. Neutral guidance: "treat any single benchmark figure with caution" [S3]. Every number above is a self-report by an interested party.
- **Independent verdict on when a temporal graph pays off:** "For single-user conversational use, temporal tracking matters less... a meaningful but not transformational improvement for basic chatbots." The real value is enterprise entity-evolution and multi-user governance, not consumer copilots, where "simpler vector retrieval often suffices" [S3].
- **mem0 cost/latency profile** that Rem already enjoys: ~92.5% LOCOMO with ~7k tokens/retrieval vs 25k+ for full-context; mem0g roughly doubles latency (p95 1.44s -> 2.59s) and search latency triples (0.148s -> 0.476s) for its temporal gain [S2][S5].

## How it applies to Rem
- **Verdict: not yet.** Rem is the textbook "single-user conversational" case where independent analysis says a bi-temporal graph is a marginal, not transformational, win [S3]. Rem's flat mem0-over-Qdrant store with the LLM-driven UPDATE/DELETE pass already resolves the canonical "quit X" supersession [S2].
- **Cheaper first move - recency weighting on the flat store.** Before adding any sidecar, bias retrieval toward newer points (timestamp-decay on the Qdrant score, or store an `updated_at` and tie-break on it). This buys most of the "recent facts win" behavior a temporal graph gives, with zero new infrastructure and no extra latency [S3].
- **Stay in-ecosystem if a graph is ever needed.** If contradictions do leak, enable **mem0g** (mem0's own Neo4j graph mode) rather than bolting on Zep/Graphiti - it keeps one extraction pipeline and reportedly leads Zep on temporal in mem0's tests [S2]. Accept the ~2x latency cost only if justified.
- **The signal that would flip the decision:** instrument Rem to log when a retrieved fact is *stale/contradicted* by a later one the model should have known. If that rate is low (a handful out of ~900 points), the graph is dead weight; if "she keeps citing my old job" errors recur after recency weighting, escalate to mem0g, and only consider Zep if mem0g still under-invalidates.

## Sources
- [S1] Zep: A Temporal Knowledge Graph Architecture for Agent Memory (arXiv 2501.13956) - https://arxiv.org/abs/2501.13956
- [S2] Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory (arXiv 2504.19413, HTML) - https://arxiv.org/html/2504.19413v1
- [S3] Zep vs Mem0: Benchmarks, Pricing, and When to Use Each (Atlan, independent) - https://atlan.com/know/zep-vs-mem0/
- [S4] Is Mem0 Really SOTA in Agent Memory? (Zep blog, vendor rebuttal) - https://blog.getzep.com/lies-damn-lies-statistics-is-mem0-really-sota-in-agent-memory/
- [S5] AI Memory Research / mem0 LOCOMO + token-efficiency claims (Mem0) - https://mem0.ai/research

## Status notes
Confidence: medium-high on the architectural facts and the "not yet for a single user" verdict; low-to-medium on the exact benchmark deltas because both vendors dispute each other's LOCOMO setup and all numbers are self-reported. Open follow-ups: (1) measure Rem's *actual* contradiction/stale-fact rate before any build; (2) implement timestamp-decay recency weighting on Qdrant and re-measure; (3) only then pilot mem0g and compare invalidation behavior. No fully independent, third-party temporal benchmark of mem0 vs Zep was found - a gap worth watching.

## Related
[[03-evolving-memory-frameworks]] [[auto-728071a66b]] [[auto-5d74b13347]] [[02-agent-memory-frameworks-2026]] [[auto-509deeb6eb]] [[auto-d3d43164ed]] [[02-mem0-deep-dive]] [[01-mem0-research]]
