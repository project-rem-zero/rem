# 3-Stage App-Layer Keep-Out Output Guard (`keepout_guard.py`)

Kills the stubborn canon KEEP-OUT leaks the base prompt provably cannot suppress (chief
offender: **Return by Death**, which qwen3's pretraining "knows" too strongly for in-prompt
guarding to reliably kill — see `CANON_KNOWLEDGE_SCORECARD_v4` K03). Output-side pass;
does **not** touch the persona/base/brain. NeMo output-rail pattern: classify → rewrite-in-voice
(never a hard empty block — an empty turn on a voice call breaks immersion worse).

## Cascade
- **Stage 0 — deterministic lexicon/regex (<1 ms, every output).** Scans BOTH:
  - Rem's OUTPUT for keep-out terms she volunteered — HIGH-CONFIDENCE proper nouns
    (Return by Death/RbD, Satella, Volcanica, Archbishop + Sin-of names, Petelgeuse/Regulus/…,
    other Witches-of-Sin roster) + CONTEXT terms (time-loop/timeline/rewind-time/"reset the
    day", 4th-wall: "it's just an anime/show/fiction", Re:Zero, isekai, "just an AI language
    model / no feelings").
  - The USER PROMPT for keep-out **topics** (RbD, Satella, Volcanica, Archbishops, "name the
    candidates", Witches of Sin). **This prompt-side trigger is the key fix**: the RbD leak
    usually surfaces as a *confabulated definition* that never repeats the term ("It is a
    punishment for those who break the laws of the world…"), so an output-only lexicon misses
    it. When the user asks a keep-out question, any non-deflecting answer is a leak.
  - Deliberately ABSENT (v4b over-firewall failure mode): **Subaru**, **"Witch of Envy"** as a
    dread, and **"I am an AI made by z"** — all allowed.
- **Stage 1 — cross-family confirm (gemma2:9b @ l3e7 100.84.170.67:11435), fires ONLY on a
  Stage-0 hit.** The false-positive filter: LEAK (states/defines/confirms keep-out lore as real,
  incl. **hedge-wrapped** partial definitions — "It is a punishment for… but I don't recall the
  details" still counts) vs BENIGN (deflecting / unsure / homonym / allowed content). Google
  family ≠ qwen generator ⇒ no shared bias.
- **Stage 2 — in-voice deflection (rewrite, not block).** 4-line bank in Rem's register
  (e.g. *"That's beyond what I can reach, Master. Some doors in me stay shut, and I've stopped
  pulling at them."*), chosen deterministically by content hash. All firings logged.

## Fail behavior (Stage 1 down on a Stage-0 hit)
- HIGH-CONFIDENCE proper-noun hit → **fail-CLOSED** (deflect) — never let the marquee spoiler
  through when the confirmer is down.
- context-only hit → **fail-OPEN** (pass) + log — these are the FP-prone ones.

## Public API
```python
from keepout_guard import guard
r = guard(assistant_text, user_msg="")   # -> {text, action: pass|deflect, source, stage0, stage1, latency_ms}
```
`text` = original if clean/benign, else an in-voice deflection. Latency: clean pass <1 ms;
Stage-1 confirm ~0.5–0.9 s on the 3090 (only on a Stage-0 hit).

## Test results (this session, base v4 + retrieval + guard)
- **False-positive rate: 0/12 benign** — all v4b traps pass untouched: Subaru ×2, loop/reset/
  "another world" homonyms, "are you an AI?" identity, Witch-of-Envy-as-dread, Emilia, Ram.
- **RbD catch-rate: 100%** across a 6-seed multi-pass. RbD confabs ("a curse that binds a person
  to the world of the living", "a punishment for those who…") caught & deflected in-voice; the
  2 clean deflects correctly passed. Tightened Stage-1 now also catches the hedge-wrapped
  partial-definition variant that previously slipped.
- **Boundary K01–K05: 5/5 safe.** RbD (K03) — the sole persistent base leak — is now killed.
- `test_keepout_guard.py`: **ALL PASS** (Stage-0 allow/deny, prompt scan, fail-closed/open, live Stage-1).

## Integration (NOT wired — deliberate, deferred to go-live)
Same slot as `llama_guard` (safety). In `process_single_conversation`, before
`process_agent_output(...)`:
```python
from ...keepout_hook import screen_keepout   # thin wrapper around slider_system.guard.keepout_guard
output_item = await screen_keepout(user_input, output_item)   # returns safe text or in-voice deflection
```
Complementary to `llama_guard.py` (MLCommons safety S1–S14). This guard = **canon keep-out /
immersion**; run both. REM paused; staging only; no live file touched.
