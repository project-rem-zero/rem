---
title: The Rem Brain-Eval Harness (Methodology v1.0.0, built & pilot-tested)
project: rem
kb: brain_testing
tags:
- harness
- internal
- kappa
- methodology
- pairwise
- panel
- pointwise
- significance
---

# The Rem Brain-Eval Harness (Methodology v1.0.0, built & pilot-tested)

- **Category/Tags:** internal | harness, methodology, panel, pairwise, pointwise, kappa, significance, retrieval-split
- **Status:** adopted (built + pilot-tested; full run deferred to owner tuning)
- **Date:** 2026-06-27

## Summary
The realised, reproducible harness for testing/comparing Rem "brain" variants — the thing entries
01–10 collectively prescribed, now built. `BRAIN_EVAL_METHODOLOGY.md` (v1.0.0) + `brain_eval.py` answer
one question rigorously: **does a candidate brain make Rem better, and is the difference real (not noise
or judge bias)?** It is the operational successor to the persona-LoRA eval (entry 10): same decision,
far more diagnostic and statistically honest. Built and pilot-tested end-to-end; the **full 76-scenario
run is intentionally NOT executed yet** — the owner reviews/adjusts axes + weights first. No live config
was changed (read-only w.r.t. `conf.yaml` / services).

## Key facts / findings
- **Location / contestants.** `~/ai-character/training/brain_eval/` on rick (mirror in `Rem_Review/docs`).
  Current contestants: live **`qwen3:14b`** (prompt-only baseline) vs staged **`rem-brain-persona-v1`**
  (the persona-LoRA, entry 10). Re-runnable on any future hybrid.
- **7 weighted axes** (1–5 anchored G-Eval rubrics; `config.json → axes`): persona_fidelity 0.25,
  groundedness 0.18, emotional_appropriateness 0.16 (incl. correct emotion-tag emission), memory_use
  0.14, robustness 0.14, coherence_instruction 0.13, latency 0.0 (reported, tiebreaker). Full axis
  detail in brain-DB entry 09.
- **Two scoring lenses, deliberately.** **Pointwise** anchored rubric means = robust primary signal
  (~9% flip-rate under perturbation); **order-swapped pairwise** = sensitive separator but more
  bias-prone (~35% flips) — a brain "wins" a scenario only if preferred in **both** orders (cancels
  position bias). Agreement between the two strengthens the verdict; disagreement = borderline.
- **3-judge cross-family panel (PoLL).** Primary judges **mistral-small3.1** (Mistral) and **llama3.2**
  (Meta) are different families from the Qwen contestants (self-enhancement mitigation); a third
  **qwen2.5:14b-instruct** is included but flagged secondary. Verbosity bias controlled (judge told to
  ignore length; length logged). Honest caveat: llama3.2 is small/weak (pilot gave all-5s) — the panel
  + owner calibration exist to catch exactly that; upgrade path is a hosted frontier judge for the
  final run.
- **Significance, not vibes.** Win counts get **Wilson 95% CI + two-sided exact binomial p** on decided
  pairs. Worked example (the persona-LoRA numbers): 15/20 → win-rate 0.75, Wilson ≈ [0.53, 0.89],
  **p ≈ 0.041** — just significant; the prior "baseline beats LoRA" was real but marginal (entries 07, 10).
- **Owner = gold standard (κ gate).** Harness emits a **blind A/B sheet** (`human_blind_sheet.csv`,
  ~18 stratified scenarios, A/B randomized, mapping hidden); `--phase human-score` maps picks back and
  computes raw agreement + **Cohen's κ** between judge-panel majority and owner. **κ≥0.6 trust; 0.4–0.6
  trust with care; <0.4 recalibrate** the rubric/judge toward his taste.
- **Retrieval split.** Every contestant runs **WITH and WITHOUT** retrieval — separates intrinsic
  persona (off) from memory/lore use (on); retrieval-on uses curated per-scenario context for
  reproducibility (a live-RAG mode exists behind a flag, off by default). Grounded in fine-tune-for-
  voice / retrieve-for-facts.
- **Reproducibility / controls.** Identical live persona prompt `rem-persona-v2-live.txt`; identical
  injected context; pinned decoding temp 0.7 / top_p 0.9 / **seed 1337** / num_predict 300 /
  **`think:false`** (judges temp 0, seed 7); ollama `/api/chat` applies each model's own template;
  versioned `prompt_suite.json` + `config.json`; every raw response + timing + judge rationale logged.
- **Suite = 76 scenarios** (`prompt_suite.json` v1.0.0): banter 12, tsundere_* 14, lore_bait 12 (8 traps
  + 4 true-canon controls), memory_recall 10 (incl. conflict + absent), emotional_range 12,
  adversarial_ooc 10 (+1 safety-sensitive), multiturn 6.
- **Phases (independent, re-runnable):** generate → pointwise → pairwise → score → human-sheet →
  human-score (+ `all`, `pilot`). Run: `python3 brain_eval.py --phase all`. Flags: `--limit`,
  `--models`, `--modes off,on`, `--judges`, `--keep-alive 0` (minimise VRAM overlap with the live avatar).
- **Pilot result (smoke only, n=3, 1 judge — numbers NOT trusted).** Ran clean through all phases.
  Caught + fixed a real bug: qwen3 (a thinking model) sometimes returned **empty content** when its
  reply was only a stripped `<think>` block → fixed with `think:false` (verified on both qwen3 and the
  qwen2.5-based LoRA). The tiny llama3.2 judge's all-5s confirmed the weak-judge failure mode.

## How it applies to Rem
- **This is the standing brain-eval harness.** Use it for every future brain/persona promotion decision.
  Decision rule: a candidate is **better** only when (1) weighted pointwise overall is higher, AND (2)
  it wins order-swapped pairwise with binomial **p<0.05** (Wilson CI excluding 0.5), AND (3) the panel
  is owner-validated (**κ≥0.4**). If pointwise/pairwise disagree or significance isn't reached →
  "no real difference" → keep the simpler/cheaper brain (the prompt-only baseline); latency breaks ties;
  report per-mode (retrieval off vs on) separately.
- **Owner levers before the full run (`§8`):** axis weights (the main taste dial), add/remove axes or
  edit anchors, the emotion-tag valid set (reconcile with the live Live2D emo_map), judge panel (add a
  stronger different-family judge), suite size, n human pairs, decoding.
- Ties the emotion work in: its `emotional_appropriateness` axis + the emotion-DB's cross-channel
  coherence / brain emotional-IQ (emotion-DB entry 10) are the same "does she feel/respond right" signal,
  tracked here.
- This realises the entry-10 critique and the entry-09 rubric; it is the brain-side mirror of the
  emotion-test harness (emotion-DB entry 10).

## Sources
- [S1] Internal: `~/ai-character/training/brain_eval/BRAIN_EVAL_METHODOLOGY.md` + `brain_eval.py` + `config.json` + `prompt_suite.json` (the built harness)
- [S2] Zheng et al. 2023 (MT-Bench/Arena; ~80% judge-human; biases) — https://arxiv.org/abs/2306.05685 (entry 01)
- [S3] Liu et al. 2023 — G-Eval (anchored CoT rubric) — https://arxiv.org/abs/2303.16634 (entry 04)
- [S4] Verga et al. 2024 — Panel of LLM evaluators (PoLL) — https://arxiv.org/abs/2404.18796
- [S5] Liu et al. 2024 — The Comparative Trap / PRePair (pairwise ~35% vs pointwise ~9% flips) — https://arxiv.org/abs/2406.12319
- [S6] Gekhman et al. 2024 — FT on new knowledge increases hallucination — https://arxiv.org/abs/2405.05904
- [S7] Ovadia et al. 2024 — Fine-Tuning or Retrieval? (RAG > FT for facts) — https://arxiv.org/abs/2312.05934

## Status notes
`adopted` = built and pilot-tested end-to-end; read-only w.r.t. the live stack. The **full run is
deferred until the owner tunes axes/weights** (§8) and ideally adds a stronger different-family judge.
Both contestants are Qwen — the κ gate + owner blind sheet are the guardrail; when in doubt, the
owner's blind picks override the judge. This entry closes out `BRAIN_EVAL_METHODOLOGY.md` (absent at
DB-seed time, 2026-06-27).

## Related
[[10-rem-persona-lora-eval]] [[14-persona-eval-framework]] [[rem/brain_testing_knowledge_db/INDEX]] [[12-eval-suite-v2]] [[09-eval-axes-companions]] [[12-eval-harness-promptfoo-lm-eval]] [[rem/brain_testing_knowledge_db/SCHEMA]] [[rem/persona_knowledge_db/sources/09-rem-persona-lora-result]]
