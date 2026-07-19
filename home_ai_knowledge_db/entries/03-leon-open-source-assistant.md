---
title: Leon (open-source personal assistant)
project: rem
kb: home_ai
tags:
- llm
- nodejs-python
- project
- self-hosted
- skills-engine
---

# Leon (open-source personal assistant)

- **Category/Tags:** project | self-hosted, skills-engine, nodejs-python, llm
- **Status:** verified
- **Date:** 2026-06-27

## Summary
Leon, by Louis Grenard, is a long-running open-source personal assistant that runs entirely on your own server. It pairs a Node.js/TypeScript runtime with Python services and aims for privacy and offline operation. As of mid-2026 it is in an active "2.0 Developer Preview" rewrite that reorients the project around an LLM-first, agentic, tool-using core. It is a full assistant framework, not a companion-avatar stack.

## Key facts / findings
- Active and popular: 17.3k stars, 1.5k forks, 2,456 commits on the develop branch, last touched 2026-03-29 [S1].
- Stack: TypeScript 69.2%, Python 17.6%, JavaScript 9.7%; components are server/ (runtime + HTTP API), app/ (web UI), bridges/ (Node.js and Python toolkits), and a Python tcp_server/ [S1]. Requires Node.js >= 24 [S1].
- Skills model: modular Skills -> Actions -> Tools -> Functions (-> Binaries), with both "native skills for controlled actions and agent skills" [S1].
- Privacy/offline: "Leon lives on your server and you decide if you wish to make use of any third party"; offline TTS/STT alternatives exist [S2].
- TTS providers: Google Cloud, AWS, IBM Watson, CMU Flite. STT: Google Cloud, IBM Watson, Coqui STT [S2].
- LLM direction: roadmap milestone is an "LLM-first engine"; 2.0 adds tools/context/memory/agentic execution [S1][S2].

## How it applies to Rem
- Not a base for Rem: Rem already has OLV + qwen3:14b + mem0/Qdrant, so adopting Leon's runtime would be a regression in capability and avatar/TTS quality. Treat as rejected-as-foundation.
- Transferable ideas only: Leon's Skills -> Actions -> Tools taxonomy and its hybrid intent routing (cheap classifier first, LLM fallback) are a clean pattern for giving Rem deterministic, low-latency "do-stuff" commands (timers, smart-home, file ops) without burning a full qwen3 turn.
- Its Python bridge / TCP-server split mirrors Rem's own offload model (l3e7 doing TTS/embeds), so Leon's skill-package format could inspire a lightweight tool layer Rem calls over Tailscale.

## Sources
- [S1] leon-ai/leon GitHub repository — https://github.com/leon-ai/leon
- [S2] Leon official site (getleon.ai) — https://getleon.ai/

## Status notes
Verified actively maintained June 2026 (2.0 dev preview). Docs site flagged "not ready yet," so 2.0 specifics are in flux.

## Related
[[rem/home_ai_knowledge_db/sources/03-leon-open-source-assistant]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]] [[rem/home_ai_knowledge_db/entries/02-home-assistant-assist-llm-voice]] [[rem/proactivity_knowledge_db/sources/07-memory-driven-proactivity]] [[rem/home_ai_knowledge_db/entries/08-neuro-sama-always-on-presence]] [[rem/home_ai_knowledge_db/sources/02-home-assistant-assist-llm-voice]] [[rem/home_ai_knowledge_db/entries/06-open-interpreter-01-device]] [[rem/home_ai_knowledge_db/entries/07-autogpt-agentic-home]]
