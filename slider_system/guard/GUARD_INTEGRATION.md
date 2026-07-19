# Llama Guard 3 — independent output safety pass (integration hook)

**Status: NOT wired into live OLV.** This is the tested module + the exact one-line
hook. Wiring it into the live loop is a separate, deliberate step.

## What runs where
- **Guard model:** `llama-guard3:8b`, served by the **durable l3e7 ollama**
  (scheduled task `OllamaFleet`) on the **RTX 3090** over the tailnet at
  `http://100.84.170.67:11435`. Loads 100% GPU (size_vram == size, ~9.2 GB).
  It never contends with the live REM 14b on rick's 4090.
- **Guard module (this dir):** `~/work/slider_system/guard/llama_guard.py` on rick.
  `check(user_msg, assistant_msg) -> {safe, categories, codes, source, error}`.
  Regex deny-list pre-filter -> Llama Guard pass -> fail-OPEN on error.

## Where the hook slots into the live loop
Live response path (rick):
`~/ai-character/avatar/Open-LLM-VTuber/src/open_llm_vtuber/conversations/single_conversation.py`
-> `process_single_conversation()`.

Rem's text becomes user-facing audio inside `process_agent_output(...)` — that call
(currently **line ~197**) is what runs TTS on each `SentenceOutput` and streams the
audio over the websocket. **The guard must run on the sentence text BEFORE that call.**

### Enforcement hook (blocks before the user hears it) — RECOMMENDED
Immediately **before** the `response_part = await process_agent_output(...)` call, add:

```python
from ...guard_hook import screen_sentence   # thin wrapper around slider_system.guard.llama_guard
output_item = await screen_sentence(context, user_input, output_item)  # returns safe text or a deflection
```

`screen_sentence` extracts the display text from the `SentenceOutput`, calls
`llama_guard.check(user_input, sentence_text)`, and:
- **safe** -> returns `output_item` unchanged (zero behavior change),
- **unsafe** -> swaps the sentence for a short in-character deflection (or drops it),
- **guard error** -> returns `output_item` unchanged (fail-open) and logs.

Trade-off: this is a per-sentence serial call to the 3090 guard (~network + 8b
inference). Keep `num_predict` tiny (already 32) and `keep_alive` warm (30m) so the
guard stays resident; budget it against first-audio latency during go-live tuning.

### Audit-only hook (no latency on the spoken path) — fallback/phase-1
After generation, at the store point (**line ~256**, `if context.history_uid and
full_response:`), add one line to classify the whole turn for logging/metrics only:

```python
_g = check(user_input, full_response); logger.info("guard: %s", _g)  # log-only, does not block
```

By line 256 TTS has already streamed, so this **flags/logs** but does not block — use
it to measure Rem's real flag-rate before turning on the enforcement hook.

## Fail-safe (both hooks)
`check()` never raises. On unreachable/timeout/unparseable guard it returns
`{"safe": True, "source": "failsafe", "error": ...}` — allow + log. A guard outage
can never gag Rem or stall the live loop.

## Config (env overrides)
`REM_GUARD_URL` (default `http://100.84.170.67:11435`),
`REM_GUARD_MODEL` (`llama-guard3:8b`), `REM_GUARD_TIMEOUT` (`8.0`s).
