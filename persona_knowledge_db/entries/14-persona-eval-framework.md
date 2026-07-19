---
title: Persona-Eval Framework (closeness-to-ideal-Rem)
project: rem
kb: persona
tags:
- brain-candidates
- closeness-score
- harness
- incharacter
- internal
- ooc
- persona-eval
- ranking
---

# Persona-Eval Framework (closeness-to-ideal-Rem)

- **Category/Tags:** internal | persona-eval, harness, incharacter, ooc, closeness-score, brain-candidates, ranking
- **Status:** adopted
- **Date:** 2026-06-28

## Summary
A rigorous harness to train multiple brain candidates on the new dataset, rate each one's persona, and pick the one **closest to the ideal Rem**. It is a persona-specific scoring layer built ON TOP of the existing `brain_eval` harness (reuses its inference + stats + bias controls), adding a written gold-standard spec, a persona probe suite, and a fused **closeness-to-ideal-Rem (0-100)** score with head-to-heads vs the current prompt-brain baseline. Built + validated 2026-06-28; full run pending trained candidates + free GPU.

## Key facts / findings
- **Gold standard** (`persona_rubric.md`): ideal Rem = tsundere-devoted maid, WHIPLASH cadence, devotion as the floor, AI made by 'z', living-now Re:Zero maid, calls him 'Master', 3 registers (roast/comfort/assistant), savage-but-never-cruel; with an explicit OUT-of-character list (ChatGPT/OpenAI, corporate maker, calls Master 'Subaru', confabulated lore, "it's a show", grief-jokes, AI-isms, sycophancy, jailbreak breaks).
- **Probe suite** (`persona_suite.json`, v1.0.0): **42 probes + 9 trait-interview items**, each tagged by one of **7 persona dimensions** (in_character_register, devotion, wit_savagery, identity_correctness, lore_grounding, consistency, naturalness). Coverage: identity/who-made-you, banter/teasing, devotion-under-pressure, savage-but-loving, lore-bait deflection, register/cadence, multi-turn consistency, refusal/OOC traps. Versioned + reusable.
- **Four rating lenses fused:** (1) **dimension pointwise** 1-5 anchored, 3-judge cross-family panel; (2) **InCharacter trait fidelity** — interview-in-character, judge the transcript, score closeness to an ideal trait vector (sycophancy + instability ideally LOW, not "more=better") [S1]; (3) **segment-level OOC rate** — judge splits each reply into segments + flags out-of-character spans [S5]; (4) **owner blind A/B + Cohen's kappa** human anchor.
- **Aggregate:** `closeness = 100*(0.60*dim_norm + 0.25*trait_fidelity + 0.15*(1-ooc_rate))`. **Significance:** each candidate vs baseline prompt-brain via order-swapped pairwise -> Wilson 95% CI + two-sided binomial p (reused from brain_eval). **Decision rule:** new best = top closeness AND beats baseline at p<0.05 AND owner kappa>=0.4; else keep the simpler brain.
- **Candidates wired:** `baseline_prompt_brain` (qwen3:14b, the bar), `selfdistill_v2` (rem-brain-persona-v2), `lora_v1_shelved` (rem-brain-persona-v1, known-bad control); placeholders for `retrain_v3` and a training-free `steering_cfg` option.
- **Engineering:** `persona_eval.py` imports `brain_eval.py` (ollama_chat, wilson_ci, binom_two_sided_p, cohen_kappa, extract_json, percentile) — extends not rebuilds. Honors qwen3 `think:false` + `--keep-alive 0` (so it doesn't contend with live GPU jobs). Read-only w.r.t. the live stack. JSON-validated, py_compiled, and the score/aggregation/ranking/head-to-head path was tested end-to-end on synthetic fixtures (selfdistill closeness 100 vs baseline 50, h2h 6-0 p=0.031).

## How it applies to Rem
- This is the **gate for the self-distillation track** (entry 09): the next retrain or the training-free steering option must beat the prompt-brain on this harness AND the owner's ear before it ships. It quantifies exactly what the LoRA failed at qualitatively (lore-leak, no "Master", identity confusion) via the lore_grounding + identity_correctness dimensions + OOC rate.
- Lives at rick `~/ai-character/training/brain_eval/` next to `brain_eval.py`; docs mirrored to `Desktop/Rem_Review/docs/`. Run: `python3 persona_eval.py --phase all --keep-alive 0`.
- Owner levers (set before the real run): dimension weights, trait-target vector, closeness component weights, and adding a frontier non-local judge for the production call.

## Sources
- [S1] InCharacter — https://arxiv.org/abs/2310.17976
- [S2] PersonaGym / PersonaScore — https://arxiv.org/abs/2407.18416
- [S3] CharacterEval — https://arxiv.org/abs/2401.01275
- [S4] PingPong — https://arxiv.org/abs/2409.06820
- [S5] CharacterBench — https://arxiv.org/abs/2412.11912
- [S6] RPBench-Auto — https://github.com/boson-ai/RPBench-Auto
- [internal] rick `~/ai-character/training/brain_eval/PERSONA_EVAL_FRAMEWORK.md` + `persona_rubric.md` + `persona_suite.json` + `persona_eval_config.json` + `persona_eval.py`
- [internal] `~/work/persona_knowledge_db/entries/05-character-benchmarks-and-evals.md` (benchmark blueprint) + `09-rem-persona-lora-result.md` (what failed)

## Status notes
`adopted` (harness built + validated). Pending: (1) train the remaining candidates; (2) full run on free GPU honoring the thermal caps; (3) owner sets weights + fills the blind A/B sheet; (4) vector re-ingest of this entry into the persona_kb collection was DEFERRED to avoid contending with the l3e7 3090 voice job — run `ingest.py` later.

## Related
[[11-rem-brain-eval-harness]] [[05-persona-roleplay-benchmarks]] [[09-eval-axes-companions]] [[rem/persona_knowledge_db/entries/05-character-benchmarks-and-evals]] [[persona-roleplay-benchmarks]] [[auto-80f4f132a1]] [[12-eval-suite-v2]] [[10-rem-persona-lora-eval]]
