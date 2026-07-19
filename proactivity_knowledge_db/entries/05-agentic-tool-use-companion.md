---
title: 'Agentic Tool-Use for a Companion: When to DO vs Just Talk'
project: rem
kb: proactivity
tags:
- function-calling
- local-llm
- planning-loop
- react
- tool-use
---

# Agentic Tool-Use for a Companion: When to DO vs Just Talk

- **Category/Tags:** tool-use | function-calling, react, planning-loop, local-llm
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
A companion that can only talk is a chatbot; a companion that can *act* (set a reminder, search, control a device, write a note) is "Jarvis but waifu." The standard mechanism is tool/function calling driven by a ReAct-style loop: the model interleaves a Thought, an Action (tool call), and an Observation (tool result), iterating until done. The key design decision for Rem is the DO-vs-TALK split: most turns are conversational, but some intents should route to a tool instead of a reply.

## Key facts / findings
- **ReAct (Yao et al., 2022)** interleaves chain-of-thought Reasoning with Acting (tool calls) in a tight Thought -> Action -> Observation loop; each action is corrected by real tool output, reducing hallucination vs plan-it-all-upfront [S1][S2].
- Modern "function calling" is the productized form: the model emits a structured tool call, the runtime executes it, the result is fed back. The loop continues until the model emits a final answer instead of a tool call [S1].
- **Tool selection is the bottleneck at scale** — too many tools in context degrades selection; short-term tool-memory management (load only relevant tools) is an active research area (MemTool) [S3].
- Local models support this: qwen3 (Rem's brain family) supports tool-calling; AIRI drives real games via tools (Minecraft via Mineflayer, Factorio via RCON) on local LLMs (Ollama/vLLM) [S4][internal: MEMORY/tools-radar].
- For a companion, keep the tool surface small and high-value (timers/reminders, web search, memory write/recall, home/device control) — narrow scope also bounds the safety surface (entry 06).

## How it applies to Rem
- Rem is reactive + perceptive but has no action layer yet — "Local function-calling / agentic layer" is flagged EVALUATE in the radar [internal: MEMORY/tools-radar]. This is the "Jarvis" gap.
- First tools to wire (highest value, lowest risk): `remember()`/`recall()` (mem0 sidecar already live at :9899 — entry 07), set-reminder/timer, web search. These are read/append-mostly, easy to make safe.
- DO-vs-TALK routing: OLV's `basic_memory_agent.py` already has a tool-loop branch (`use_mcpp:true`) — that's the natural seam to add a small tool registry without rebuilding the brain [internal: MEMORY/companion-arch-research].
- Proactivity x tools is the powerful combination: the glance/context loop notices something (entry 02/03), and instead of just quipping, Rem *acts* (e.g., notices a calendar event approaching -> sets a reminder). Gate actions harder than speech (entry 06).

## Sources
- [S1] What is a ReAct Agent? (IBM, explainer of Yao et al. 2022 Thought-Action-Observation loop + function calling) — https://www.ibm.com/think/topics/react-agent
- [S2] ReAct Pattern: Interleaving Reasoning and Action for LLM Agents — https://mbrenndoerfer.com/writing/react-pattern-llm-reasoning-action-agents
- [S3] MemTool: Optimizing Short-Term Memory Management for Dynamic Tool Calling — https://arxiv.org/pdf/2507.21428
- [S4] AIRI (autonomous companion drives games via tools on local LLMs) — https://github.com/moeru-ai/airi
- [internal: MEMORY/tools-radar] — "Local function-calling / agentic layer" EVALUATE

## Status notes
EVALUATE — the model capability exists (qwen3 tool-calling) and a wiring seam exists in OLV; this is a build, not a research gap. Start with safe append/read tools before any device control.

## Related
[[rem/proactivity_knowledge_db/sources/05-agentic-tool-use-companion]] [[auto-1927590e73]] [[rem/proactivity_knowledge_db/entries/01-proactive-vs-reactive-agents]] [[rem/conversation_knowledge_db/entries/09-companion-projects-conversation-bar]] [[rem/home_ai_knowledge_db/entries/10-proactive-not-annoying-design]] [[auto-a409bc2151]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]] [[BRAIN_TURN_LIFECYCLE_PLAN]]
