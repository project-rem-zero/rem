---
title: BRAIN TURN-LIFECYCLE OVERHAUL — PLAN (T3 LANE1, complex item — NOT yet built)
project: rem
kb: conversation
---

# BRAIN TURN-LIFECYCLE OVERHAUL — PLAN (T3 LANE1, complex item — NOT yet built)

- **Status:** PLAN ONLY (write, don't build) — awaiting owner go-ahead
- **Date:** 2026-06-28
- **Author lane:** T3 LANE1 (rick OLV backend)
- **Sibling done-work:** the easy control-plane fixes (tool-gating, anti-repeat, context cap, recall,
  telemetry reply-text) are APPLIED + verified live this session — see "Already shipped" at bottom.

## Why this is needed (Test 2 evidence)
Test 2 (`7xbhu8k2`) melted down not on per-turn speed but on **turn lifecycle**: 121 utterances,
120 turn-starts, **only 37 turns ever reached the user; 78 were flagged `was_interrupted`.** Replies
surfaced tens of seconds — sometimes minutes — late, fully desynced ("all of the input I gave it
earlier is coming in"). Open-mic + 116 barge-ins fed the serial brain faster than it could drain.

## Root cause (confirmed in code, read-only)
`conversations/conversation_handler.py :: handle_conversation_trigger` does, per utterance:
```python
current_conversation_tasks[client_uid] = asyncio.create_task(
    process_single_conversation(...))
```
It **overwrites the task-dict entry WITHOUT cancelling the previous task.** So when a new utterance
arrives mid-turn, the old turn is *orphaned but keeps running* (still generating tokens + synthesizing
TTS), and a new one starts on top. Concurrent orphaned turns = the backlog + desync. There is:
- **No server-side cancel-on-new-turn.** `handle_individual_interrupt` *does* `task.cancel()` + persist
  a partial — but it only fires on an explicit client `interrupt-signal`, never automatically when the
  next utterance begins.
- **No staleness / TTL.** A turn queued/late still plays whenever it finally finishes, however old.
- **No back-pressure / coalescing.** Every utterance spawns a turn; nothing caps or merges a flood.

## Design — three coordinated changes

### 1. Barge-in cancels the in-flight turn, server-side (single-flight per client)
Before dispatching a new turn for `client_uid`, if `current_conversation_tasks[client_uid]` exists and
is not done: `task.cancel()`, `await` it to swallow `CancelledError`, and call
`context.agent_engine.handle_interrupt(partial_text)` so the partial assistant text + `[Interrupted by
user]` land in memory (same path `handle_individual_interrupt` already uses). Then start the new turn.
Net: only ONE turn per client is ever live; a newer utterance always supersedes an older in-flight one.

### 2. Stale / queued-turn TTL (drop turns older than ~8-10 s)
Stamp each utterance at arrival with a monotonic `enqueue_ts` (prefer a client-supplied capture
timestamp in the WS message if present; else `time.monotonic()` on arrival). At the moment a turn is
about to START brain work, if `now - enqueue_ts > REM_TURN_TTL_S` (default 9 s), **drop it**: emit a
telemetry `turn-dropped` event (reuse `was_interrupted`/a new `TTS/BRAIN-`code), send the client a
`force-new-message`/chain-end so its UI clears, and do not generate. This kills the "answering a
question from 90 s ago" effect.

### 3. Queue back-pressure via a size-1 coalescing "latest pending" slot
Replace "spawn a task per utterance" with a per-client model: **one in-flight turn + one pending slot.**
A new utterance while a turn is in-flight does NOT spawn a second turn — it (a) triggers the cancel in
#1 (true barge-in) OR (b) if we choose to let the current turn finish, replaces the single pending slot
(newer utterance overwrites the older pending one). Under a flood (121 utterances) this collapses to
"answer the latest", not "stack 121". Make the policy a flag: `REM_TURN_POLICY=barge` (cancel-and-replace,
recommended for open-mic) vs `queue1` (finish-then-answer-latest).

## Files to touch
- `conversations/conversation_handler.py` — the dispatch/cancel/coalesce logic (primary).
- `websocket_handler.py` — where triggers are routed + `received_data_buffers`; add `enqueue_ts`
  capture and (optionally) the per-client pending slot + a tiny `TurnManager` helper.
- `conversations/single_conversation.py` — already raises `CancelledError` cleanly on cancel; add a
  pre-generation TTL check (drop) and a `turn-dropped` telemetry emit; ensure partial-reply persist.
- `agent/agents/basic_memory_agent.py :: handle_interrupt` — already stores partial + `[Interrupted by
  user]`; verify it's idempotent when called from the new auto-cancel path.
- (NEW, optional) `conversations/turn_manager.py` — small per-client state (in-flight task, pending
  utterance, enqueue_ts, policy) to keep `handle_conversation_trigger` readable.
- Lane 2 (assets/\*.js) — NOT in this lane. Server can infer turn boundaries; client mic-mode buttons
  (PTT / open-mic / mute) from the Test-2 P0 list remove most of the flood at the source and should be
  built in parallel.

## Risks & mitigations
- **Cutting Rem off mid-sentence** when auto-cancelling: that's the intended barge-in behavior; persist
  the partial so context isn't lost. Make it policy-gated (`queue1`) for users who dislike it.
- **Races on the task dict** (cancel vs. completion vs. new dispatch): guard with a per-client
  `asyncio.Lock`; always `await` the cancelled task before reassigning the slot.
- **Double-persist** of partial + final: dedupe (the agent already de-dups identical consecutive
  messages in `_add_message`).
- **Telemetry gaps for dropped turns:** explicitly emit a `turn-dropped`/`was_interrupted` event so
  drop-rate is measurable in Test 3 (this is how we'll prove the fix).
- **Cancellation leaks** (orphaned TTS tasks): `process_single_conversation`'s `finally:
  cleanup_conversation(...)` runs on cancel; verify TTS child tasks are gathered/cancelled there.

## Effort
~0.5-1 focused day: change #1 (cancel-on-new-turn) is ~1-2 hrs and delivers most of the benefit; #2
(TTL) ~1-2 hrs; #3 (coalescing slot + policy flag + TurnManager refactor) ~3-4 hrs incl. test harness.
Reversible (flag-gated; backups). Validate with a synthetic flood (N utterances faster than drain) and
confirm: 1 live turn at a time, stale turns dropped, drop-rate logged, no orphaned TTS.

## Verification plan (Test 3)
- Synthetic: fire 20 utterances 0.5 s apart → expect ~1 answered (the latest) + 19 dropped/superseded,
  zero answers older than TTL, telemetry shows the drop count.
- Live: open-mic talk-over should make Rem stop and answer the newest thing, never replay an old queue.

---

## Already shipped this session (the EASY fixes — context for whoever builds the above)
Applied + verified live on rick, all reversible (`*.bak.t3lane1-20260628-010529`):
1. **Tool/web-search gated out of live voice** — `conf.yaml use_mcpp: false` → every turn routes to the
   clean single-pass chat branch (no DuckDuckGo, no tool-loop churn). Killed the AR-15 incident + endless
   "Thinking…". Verified: synthetic "what does the AR button do" answered as *augmented reality*, no tool call.
2. **One concise answer/turn** — single-pass branch + brevity backstop (`max_tokens: 600`) + persona brevity.
3. **Context cap** — `basic_memory_agent._to_messages` trims history to last `REM_MAX_HISTORY_MSGS` (24)
   for the model call; full history still persisted. Prompt held ~1.6 k tokens (was 15.3 k in Test 2).
4. **Anti-repeat** — ollama `frequency_penalty: 0.6`, `presence_penalty: 0.3` (wired through the LLM
   factory). No repeated tics; completion tokens dropped ~516→394.
5. **Memory recall restored in the live branch** — verified `[mem0] recalled 4 memory line(s)`; a reply
   referenced the remembered "Rust project".
6. **Telemetry** — per-turn deltas now sane (single-pass turns), and Rem's final reply TEXT is persisted
   into the turn-metrics record (`reply_text`/`reply_len`) so analyses keep her words without re-transcribing.

## Related
[[14-brain-control-plane-tool-gating]] [[auto-20a26cc933]] [[rem/proactivity_knowledge_db/entries/05-agentic-tool-use-companion]] [[rem/conversation_knowledge_db/entries/03-turn-taking-endpointing-smart-turn]] [[auto-3e16c36295]] [[01-semantic-turn-detection]] [[SUMMARY_FOR_RouterAgent]] [[auto-d4ccd4b6d8]]
