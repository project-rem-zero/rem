---
title: Recognizer Framework + Extensibility (OVERWATCH video recognition)
project: rem
kb: vision
---

# Recognizer Framework + Extensibility (OVERWATCH video recognition)

**Status:** built & live 2026-06-27 (l3e7). **Category:** architecture.

## What
A pluggable **recognizer registry** bolted onto the OVERWATCH capture pipeline so Rem
gets **structured tags** from each capture (screen + office webcam, ~10 min) on top of
the existing prose VLM description. Each recognizer is a small module that takes a
`RecognitionContext` (image + the already-computed description + foreground app + shared
local-VLM helpers) and returns a list of `Tag {type, label, confidence, details}`. The
store runs all registered recognizers after the describe step and persists the tags as
JSON in a new `captures.tags` column; `/status`, `/summary`, and `/recognizers` surface
them. Rem reads them via the existing OLV awareness hook (only when asked).

## Where (l3e7 `C:\rem\overwatch\`)
- `recognizers/base.py` — contract: `Tag`, `RecognitionContext` (lazy image b64 +
  `vlm_text`/`vlm_json` helpers hitting qwen2.5vl on local ollama), `Recognizer` base.
- `recognizers/__init__.py` — registry: auto-discovers every `r_*.py`, `run_all(ctx)`,
  `list_recognizers()`.
- `recognizers/r_*.py` — one recognizer per file.
- store patch in `overwatch-store.py`: `tags` column (ALTER), `_run_recognizers()` in the
  describe worker (flag-gated, failure-isolated), `_fmt_tags()` in `/summary`,
  `/recognizers` endpoint.

## The extension recipe (add a recognizer in 3 steps)
1. Create `recognizers/r_<name>.py` subclassing `Recognizer` (set `name`, `types`,
   `applies_to`, `enabled`, `available()`, `recognize(ctx)`).
2. Assign module-level `RECOGNIZER = YourRecognizer()`.
3. Restart the store task. The registry auto-discovers it; tags flow to `captures.tags`
   and `/summary`. (Add a branch to `_fmt_tags()` to render a new tag type in the
   one-line summary; it is always present in `/status` JSON regardless.)

## Design properties (why it's robust & extensible)
- **Failure isolation:** `run_all` wraps each recognizer in try/except; a broken or
  missing-dependency recognizer is logged and skipped — the core describe path never
  breaks.
- **`available()` gating:** a recognizer self-disables when its lib/model is absent
  (e.g. `objects` is unavailable until `ultralytics` is installed) — so you can stage
  heavy recognizers in the tree without risk.
- **`enabled` staging:** staged recognizers ship `enabled=False`; activation is a one-
  line flip (+ deps). `include_staged=True` runs them for testing.
- **Additive / reversible:** the whole stage runs only if
  `E:\rem\overwatch\RECOGNIZERS_ENABLED` exists; delete it to revert to describe-only.
  Store patch backed up at `overwatch-store.py.prerecog.*.bak`.
- **Shared VLM:** recognizers reuse `ctx.vlm_json()` (ollama `format:json`) so a new
  recognizer is often ~20 lines and needs no new dependency.

## Thermal / placement
All VLM + face inference on l3e7 (3090 / CPU for InsightFace). rick untouched (KB embeds
run on l3e7 ollama; only qdrant upsert — CPU/disk — lands on rick).

## Deployment gotcha (recorded)
The store runs as a **SYSTEM** scheduled task, whose profile lacks the `m808b`
`.insightface` model cache, so InsightFace must be pointed at a fixed `root`
(`E:\rem\overwatch\recognizers\models\buffalo_l`) rather than the default `~/.insightface`.
Any account-specific model/asset path will bite the same way under SYSTEM.

## Related
[[14-overwatch-recognizers-implemented-staged]] [[13-overwatch-ambient-awareness]] [[01-local-vlms-qwen25vl-family]] [[auto-261b7d8b57]] [[auto-f858890521]] [[06-user-face-recognition]] [[rem/memory_architecture_knowledge_db/entries/auto-8d87577c13]] [[rem/facetime_companion_knowledge_db/sources/06-streaming-video-understanding-live-vlm]]
