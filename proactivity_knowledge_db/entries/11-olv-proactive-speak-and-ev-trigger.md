---
title: Open-LLM-VTuber Proactive-Speak Internals + Expected-Value Trigger Design
project: rem
kb: proactivity
tags:
- expected-value
- idle-timer
- inner-thoughts
- open-llm-vtuber
- proactive-speak
- proactivity
---

# Open-LLM-VTuber Proactive-Speak Internals + Expected-Value Trigger Design

- **Category/Tags:** proactivity | open-llm-vtuber, proactive-speak, idle-timer, inner-thoughts, expected-value
- **Status:** verified
- **Date:** 2026-06-27

## Summary
Read of the actual Open-LLM-VTuber (OLV) source: its "proactive speak" is far simpler than the docs imply — a **frontend idle countdown timer** that, after N seconds of the AI being idle, sends an `ai-speak-signal` WebSocket message; the **backend has no enable flag, no idle threshold, no probability, and no cooldown** — only one prompt key. There is **no "whether to speak" gate at all**: it is a pure fixed-duration silence timer. That is precisely the gap Rem's proactivity gate (entry 10) must fill, and the academic basis for a real WHETHER-gate (Inner Thoughts motivation scoring; Horvitz expected-value-of-interruption) is captured here for the design.

## Key facts / findings
- **Backend has exactly one proactive-speak key:** `proactive_speak_prompt: 'proactive_speak_prompt'` under `character_config.tool_prompts` in conf.yaml — and the value is the *name of a prompt file*, not the text [S2].
- That prompt file (`prompts/utils/proactive_speak_prompt.txt`) reads verbatim: **"Please say something that would be engaging and appropriate for the current context."** Missing key → hardcoded fallback `"Please say something."` [S1].
- **No `enable_proactive_speak`, `idle_seconds`, `force_proactive_speak`, `probability`, or `cooldown` keys exist** in the backend conf/source. (The only `idle_timeout: 15` is unrelated — a Hume AI websocket disconnect timeout.) Earlier web claims of a conf.yaml idle threshold are wrong [S1][S2].
- **Trigger = WebSocket message type `ai-speak-signal`**, handled in `conversations/conversation_handler.py`; it's one of three conversation triggers `["mic-audio-end", "text-input", "ai-speak-signal"]` [S1].
- On `ai-speak-signal` the backend loads the proactive prompt and sets `metadata = {"proactive_speak": True, "skip_memory": True, "skip_history": True}` + a UI status "AI wants to speak something..." → **proactive utterances are deliberately excluded from long-term memory AND chat history** [S1].
- **Idle timing is frontend-only**, in browser localStorage (`proactiveSpeakSettings`), camelCase keys: `allowProactiveSpeak` (bool, default **false**), `idleSecondsToSpeak` (number, default **5**), `allowButtonTrigger` (bool, default **false**) [S3].
- **Trigger logic** (`context/proactive-speak-context.tsx`): a `useEffect` on `aiState` calls `startIdleTimer()` when state becomes `IDLE`, else `clearIdleTimer()`; timer = `setTimeout(..., idleSecondsToSpeak*1000)`. So **any non-idle state (thinking/speaking/listening/interrupted) cancels and resets the timer** — that's the "reset on user input" behavior [S3].
- On fire, the frontend computes `actualIdleTime`, captures camera/screen via `captureAllMedia()`, and sends `{type:"ai-speak-signal", idle_time, images}`. The backend uses the prompt + images but **does not branch on `idle_time`** [S3].
- **One-shot, not a loop:** fires once per idle entry; because speaking moves the AI out of IDLE and back, re-entering IDLE re-arms it → de-facto repeat roughly every `idleSecondsToSpeak` of continuous silence, with **no cooldown or randomization** [S3].
- **Group conversation** is a separate path (`process_group_conversation`, keyed by `group_id`); the group prompt says "Be proactive in finding interesting topics" but that's prompt guidance, not a timer [S1].
- **Smarter WHETHER-gate references:** "Inner Thoughts" (CHI 2025 / arXiv 2501.00383) has the agent maintain a covert thought-stream and assigns each thought a **motivation score**, speaking only when it clears a threshold at an appropriate turn-taking moment [S5]. Horvitz et al.'s **expected-value-of-interruption**: net value of alerting = expected value of the info − attention-sensitive cost of interruption; interrupt only when net value is positive [S6].

## How it applies to Rem
- Rem's glance loop is **LIVE** (`REM_GLANCE_ENABLED=1`; proactivity entry 02) and OLV is Rem's runtime, so OLV's `ai-speak-signal` path is the exact hook Rem already owns. Two concrete findings change the plan:
  1. **`skip_memory`/`skip_history` is a footgun for Rem:** OLV throws proactive utterances away from memory. Rem's memory-driven follow-ups (proactivity entry 07) require the opposite — Rem should persist its proactive remarks (and what triggered them) so callbacks work. This is a one-line metadata change in the handler.
  2. **OLV gives Rem only WHEN (a 5s timer), never WHETHER.** Rem's entry-10 design (one motivation/expected-value gate fed by silence/time/calendar/focus/presence/memory) is exactly the missing layer. Implement it as a gate *in front of* `sendTriggerSignal`: when the idle timer fires, don't always speak — compute an EV/motivation score and fire `ai-speak-signal` only if it clears threshold.
- **Concrete EV-trigger design (answers proactivity open-q #4):** maintain a lightweight motivation score = (expected value of speaking now) − (interruption cost). Expected value rises with: a relevant scene change (Jaccard diff, entry 02), an unanswered memory follow-up (entry 07), a calendar/time hook (entry 03). Interruption cost rises with: user-focus/typing/in-a-call (entry 04 breakpoints), recent proactive remark (cooldown), and the 3-4/hr cap from entry 10. Speak only if score > 0. Borrow Inner Thoughts' "score each candidate thought, speak the best if above threshold" loop [S5] and Horvitz's positive-net-value rule [S6].
- **Cadence:** keep OLV's idle timer as the *perception tick* but set `idleSecondsToSpeak` to Rem's 20s look / 120s comment cooldown floor (entry 10) rather than the OLV default of 5s, which is far too chatty for a trust-preserving companion (entry 09 firehose-rejected).

## Sources
- [S1] Open-LLM-VTuber backend (conversation_handler.py, conf.default.yaml, proactive_speak_prompt.txt) — https://github.com/Open-LLM-VTuber/Open-LLM-VTuber
- [S2] conf.default.yaml (raw) — https://raw.githubusercontent.com/Open-LLM-VTuber/Open-LLM-VTuber/main/config_templates/conf.default.yaml
- [S3] Open-LLM-VTuber-Web frontend (proactive-speak-context.tsx, use-trigger-speak.ts, agent.tsx) — https://github.com/Open-LLM-VTuber/Open-LLM-VTuber-Web
- [S4] Agent docs page (note: does NOT document proactive speak) — http://docs.llmvtuber.com/en/docs/user-guide/backend/agent/
- [S5] Liu et al., Proactive Conversational Agents with Inner Thoughts — https://arxiv.org/abs/2501.00383
- [S6] Horvitz et al., Models of Attention in Computing and Communication — https://erichorvitz.com/cacm-attention.pdf

## Status notes
Verified by direct source inspection of both OLV repos (main branch). A tagged release could differ but the architecture (frontend timer + `ai-speak-signal` + single `proactive_speak_prompt`) has been stable since the feature landed (issue #190). Open: implement the EV/motivation gate in front of `sendTriggerSignal`; flip the `skip_memory`/`skip_history` default so Rem's proactive remarks persist for callbacks; set `idleSecondsToSpeak` to Rem's cadence not OLV's 5s.

## Related
[[10-glance-cadence-nonvisual-triggers]] [[03-proactive-and-olv]] [[03-proactive-glance-loop]] [[rem/home_ai_knowledge_db/entries/10-proactive-not-annoying-design]] [[rem/conversation_knowledge_db/entries/01-barge-in-interruption-aec]] [[rem/conversation_knowledge_db/entries/10-rem-live-conversation-stack]] [[rem/conversation_knowledge_db/entries/09-companion-projects-conversation-bar]] [[rem/proactivity_knowledge_db/entries/08-companion-projects-proactivity-bar]]
