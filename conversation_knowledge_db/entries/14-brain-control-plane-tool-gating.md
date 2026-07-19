---
title: 'Brain Control-Plane Fix: Tool-Gating + Brevity + Context-Cap + Recall (T3
  LANE1)'
project: rem
kb: conversation
tags:
- anti-repeat
- conf-yaml
- context-cap
- internal
- live-state
- mcp
- mem0
- tool-gating
---

# Brain Control-Plane Fix: Tool-Gating + Brevity + Context-Cap + Recall (T3 LANE1)

- **Category/Tags:** internal | live-state, conf-yaml, tool-gating, mcp, anti-repeat, context-cap, mem0, telemetry
- **Status:** adopted (live)
- **Date:** 2026-06-28

## Summary
The Test 2 conversation meltdown was a **control-plane** problem, not persona or voice. This entry
records the easy, high-impact, reversible fixes applied live to the rick OLV backend on 2026-06-28 so
Rem answers directly from brain+memory in live voice instead of running blind web-searches and stacking
tool-loops. The remaining complex piece (turn lifecycle / barge-in cancel / stale-drop / back-pressure)
is specced separately in `BRAIN_TURN_LIFECYCLE_PLAN.md`.

## Key facts / findings
- **Top fix — web-search/tool-use GATED OUT of live voice:** `conf.yaml`
  `agent_settings.basic_memory_agent.use_mcpp: true → false`. In `basic_memory_agent.py::chat_with_memory`
  the tool branches are guarded by `if self._use_mcpp and tool_mode in {Claude,OpenAI}`; with `use_mcpp:false`
  every turn falls to the **"Starting simple chat completion."** single-pass branch — no DuckDuckGo, no
  tool-loop churn. This killed the AR-15 incident (was: "AR button" → DDG → AR-15 rifle read aloud) and the
  endless "Thinking…". `mcp_enabled_servers` trimmed to `[time]`. To re-enable tools but never web-search:
  `use_mcpp:true` + keep only `[time]`. [S1]
- **mem0 recall is branch-independent and now confirmed firing:** recall is injected into the system prompt
  at `chat_with_memory` *before* the branch split (lines ~800-825), so the simple branch keeps it. Verified
  live: `[mem0] recalled 4 memory line(s) injected into context` + a synthetic reply referenced a remembered
  "Rust project". [S1]
- **Anti-repeat sampling (kills the "moon is watching" / "tap-rack-bang" tics):** added ollama
  `frequency_penalty: 0.6`, `presence_penalty: 0.3`. CRITICAL GOTCHA: `stateless_llm_factory.py` enumerates
  kwargs explicitly — new conf keys are **silently dropped** unless the factory forwards them. Had to wire
  `frequency_penalty/presence_penalty/max_tokens` through `LLMFactory` → `OllamaLLM.__init__` →
  `AsyncLLM.__init__` → `client.chat.completions.create(...)`. Ollama honours these via its OpenAI-compatible
  endpoint. [S1]
- **Brevity = backstop, not tight cap:** `max_tokens: 600`. qwen3:14b with `/no_think` emits ~300-500
  output tokens of `*stage directions*`/`[emotion]` tags that the TTS preprocessor strips from speech but
  that still count as completion tokens — a tight 256 cap would truncate real answers. 600 lets normal
  replies through and only stops pathological runs (which tool-gating already mostly removed). Persona
  "keep replies short" does the actual brevity. [S1]
- **Context cap (was 15.3 k tokens, no trimming):** `basic_memory_agent._to_messages` now trims the COPY
  sent to the model to the last `REM_MAX_HISTORY_MSGS` (default 24) messages; `self._memory`, chat_history
  persistence, and mem0 are untouched. Verified prompt held ~1.6 k tokens across turns. [S1]
- **Telemetry:** per-turn `stt/ttft/ttfb` are true perf_counter deltas against a fresh per-turn `TurnCtx`;
  with tool-loops gated, each turn is a single LLM pass so `llm_ttft_ms` is the real first-token latency.
  `emit_turn_metrics(ctx, reply_text=...)` now persists Rem's final spoken TEXT (`reply_text`/`reply_len`)
  into the backend JSONL so analyses keep her words without re-transcribing audio (Test 2 lost this). [S1]

## How it applies to Rem
- This is the **live baseline for Test 3**. Before any further turn-taking work, start from: tools OFF in
  voice, single-pass branch, recall ON, penalties + 600-token backstop, 24-msg history cap.
- Pairs with entry 01/03/12 (barge-in, endpointing): the *lifecycle* overhaul in
  `BRAIN_TURN_LIFECYCLE_PLAN.md` is the next step — server-side barge-in cancel, stale-turn TTL (~9 s),
  size-1 coalescing back-pressure — to fix the 121-utterances/37-answered backlog.
- **Reverse any of this** via the `*.bak.t3lane1-20260628-010529` backups, or: flip `use_mcpp` back to
  true; delete the three sampling lines; set `REM_MAX_HISTORY_MSGS=0`.

## Sources
- [S1] internal: live rick OLV edits + verification 2026-06-28 — `conf.yaml`,
  `agent/agents/basic_memory_agent.py`, `agent/stateless_llm/{openai_compatible_llm,ollama_llm}.py`,
  `agent/stateless_llm_factory.py`, `rem_turn_telemetry.py`, `conversations/single_conversation.py`;
  journald `rem-avatar.service`; `logs/turn-events/synth*.backend.jsonl`.

## Status notes
adopted (live), verified by 2 synthetic turns (no tool call; concise in-character replies; recall fired;
prompt ~1.6 k; comp_tok ~300-400; brain 100% on the 4090, size_vram==size). Re-verify conf line numbers
before edits — they drift.

## Related
[[BRAIN_TURN_LIFECYCLE_PLAN]] [[auto-780ce6bfba]] [[auto-d4ccd4b6d8]] [[rem/conversation_knowledge_db/INDEX]] [[rem/conversation_knowledge_db/entries/01-barge-in-interruption-aec]] [[07-finetune-vs-retrieval-for-knowledge]] [[rem/memory_architecture_knowledge_db/entries/09-companion-memory-failure-modes]] [[auto-97ed003cc5]]
