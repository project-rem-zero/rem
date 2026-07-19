---
title: Persona Vectors for Live Persona-Drift Monitoring on Local Models
project: rem
kb: persona
tags:
- activation-steering
- consistency
- drift-monitoring
- feasibility
- persona-vectors
---

# Persona Vectors for Live Persona-Drift Monitoring on Local Models

- **Category/Tags:** consistency | persona-vectors, activation-steering, drift-monitoring, feasibility
- **Status:** evaluate
- **Date:** 2026-06-27

## Summary
Anthropic's 2025 "Persona Vectors" work shows that high-level character traits live as approximately linear directions in a model's activation space, and that you can extract such a direction automatically from contrastive prompt pairs, then read out how strongly it is active by projecting hidden states onto it. Crucially for Rem, the paper demonstrates this as a *monitoring* signal: persona activation can be measured turn-by-turn to detect when a model's character is drifting, and the signal even fires predictively before the drifted text is generated. The method was validated on small open models (Qwen2.5-7B-Instruct, Llama-3.1-8B-Instruct) and is cheap to run with mature open tooling (transformers hidden states; repeng/steering-vectors libraries), so a "tsundere mask slipping" detector for qwen is technically feasible locally - the one real constraint is that you need white-box access to hidden states (transformers/vLLM), which ollama does not expose.

## Key facts / findings
- Anthropic defines persona vectors as directions in activation space underlying traits (e.g. evil, sycophancy, hallucination); traits are encoded as roughly linear directions in the model's high-dimensional internal representation [S1][S2].
- A single persona vector supports four uses: (1) monitoring persona shifts from prompting or finetuning, (2) mitigating shifts at deployment, (3) avoiding shifts during finetuning, (4) flagging bad training data - monitoring is the relevant one for drift detection [S1][S2].
- Extraction is automated and contrastive: given a trait name plus a natural-language description, the pipeline auto-generates prompts eliciting the trait vs its opposite, runs the model, records hidden activations per layer (teacher-forcing, mean over response tokens), and takes the mean difference between positive and negative activations at each layer as the vector [S1][S2][S5].
- Monitoring works by measuring persona-vector activation strength: "by measuring the strength of persona vector activations, we can detect when the model's personality is shifting... during a conversation," and these activations fire *predictively*, before the corresponding text is produced - enabling early drift detection [S1].
- Method was validated on open models Qwen2.5-7B-Instruct and Llama-3.1-8B-Instruct; the released code (safety-research/persona_vectors) is HuggingFace-transformers based, uses contrastive system prompts, produces prompt/response/last-token vectors (response vectors used in the paper), and ships a "calculate projection" step to measure alignment of activations with the vector - exactly the per-turn drift score [S1][S2][S5].
- Steering (separate from monitoring) is just vector arithmetic on a chosen layer: subtract the vector at inference to suppress a trait, add it during training to inoculate against acquiring one; in the repo example, steering is applied at a single layer (e.g. layer 20) [S2][S5].
- This is the representation-engineering / activation-addition (ActAdd) family. The general recipe: collect residual-stream activations at the answer-token position for each contrastive pair, take the difference, average across the dataset (mean-difference); repeng instead uses PCA over centered activation pairs [S3][S4].
- Cost is low. The repeng library trains a control vector in under sixty seconds, needs only transformers + a tokenizer + access to hidden states + a small contrastive dataset, and works on 7B models in fp16 (it even exports to GGUF for llama.cpp at any quant). Caveat: repeng vector training does not currently work with MoE models [S4]. The steering-vectors library supports LLaMa/Mistral/Gemma/Qwen-class HF models via mean-difference [S3][S6].

## How it applies to Rem
- Verdict: feasible and cheap. The published method targets exactly Rem's model class (Qwen2.5-7B was a test model; qwen3-14b is a dense model, so the MoE caveat from repeng does not bite - the dense 14B is fine, unlike the qwen3-30b-a3b MoE).
- Minimal path: (1) build a small contrastive set - system prompts/snippets that are clearly "in-character tsundere devoted-but-savage Rem" (positive) vs "plain helpful assistant register" (negative); (2) run them through qwen with `output_hidden_states=True` in transformers (or hidden-state capture in vLLM), mean over response tokens, take the mean-difference per layer to get a "Rem-persona direction" - or just use repeng/steering-vectors to do this in well under a minute; (3) pick a mid/upper layer (the repo uses ~layer 20 for a 7B; sweep a few layers and keep the one whose projection best separates held-out in-character vs broken-character responses); (4) at eval/runtime, project each assistant turn's mean hidden state onto the unit persona direction to get a scalar "in-character score," and flag a turn as mask-slipping when the score drops below a calibrated threshold (or falls steadily across a long conversation).
- Where it plugs in: this becomes a cheap automatic metric in Rem's eval harness - a per-turn persona-projection score replacing/augmenting today's manual judgment of "did she break character." Because the signal can be read predictively, it could later gate live re-injection (trigger the persona re-inject only when the score dips) instead of blind periodic re-injection. Optionally the same vector can be *added* back at a layer to steer her in-character, but monitoring is the low-risk first step.
- Hard constraint to log: ollama (Rem's current serving path) does not expose hidden states, so the projection cannot be computed there. This needs a side-run of qwen3-14b under transformers or vLLM (with hidden-state output) - either as an offline eval-harness pass over logged transcripts, or as the live inference backend if you want a real-time signal. Plan for a vLLM/transformers instance for the persona-monitor, separate from the ollama chat path.
- Cross-refs: builds directly on the persona-drift entry (02) - this is the automatic detector that entry was missing - and feeds the eval harness as a new consistency metric.

## Sources
- [S1] Persona vectors: Monitoring and controlling character traits in language models - Anthropic - https://www.anthropic.com/research/persona-vectors
- [S2] Persona Vectors: Monitoring and Controlling Character Traits in Language Models (arXiv:2507.21509) - https://arxiv.org/abs/2507.21509
- [S3] steering-vectors - Pytorch/HuggingFace steering-vector library (mean-difference, contrastive pairs) - https://github.com/steering-vectors/steering-vectors
- [S4] repeng - RepE control-vector library (sub-60s training, hidden states, 7B/quantized, MoE caveat) - https://github.com/vgel/repeng
- [S5] safety-research/persona_vectors - official code (Qwen2.5-7B, transformers, mean-diff, projection) - https://github.com/safety-research/persona_vectors
- [S6] Dialz: A Python Toolkit for Steering Vectors (arXiv:2505.06262) - survey of repeng/steering-vectors extraction methods - https://arxiv.org/html/2505.06262v1

## Status notes
Confidence: high on the method, the open-model validation (Qwen/Llama), and the low cost; high that monitoring-by-projection is the intended use. Medium on exact engineering choices for Rem - best layer and a calibrated drift threshold must be found empirically (a quick layer sweep on labeled in-character vs broken transcripts). Open follow-ups: (1) confirm vLLM hidden-state capture path vs a transformers offline pass for the harness; (2) decide offline-eval-only vs live gating; (3) test whether one persona direction is enough or whether "devoted" and "savage" need separate vectors monitored jointly; (4) validate that mean-over-response-token projection is stable across long contexts (drift may need a moving-average over turns, not a single-turn threshold).

## Related
[[rem/persona_knowledge_db/sources/02-persona-consistency-drift]] [[auto-80f4f132a1]] [[rem/persona_knowledge_db/entries/02-persona-consistency-drift]] [[14-persona-eval-framework]] [[MEMORY_AUDIT_REORG]] [[rem/persona_knowledge_db/sources/08-multichannel-persona-coherence]] [[rem/persona_knowledge_db/sources/06-rp-models-datasets-safety]] [[auto-897b4557b2]]
