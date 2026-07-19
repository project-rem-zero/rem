# Slider-System Implementation Design Brief
(agent a09d0a70, completed 2026-07-05)

## TL;DR: two layers, one data model
1. SHIP NOW (weeks): templated system-prompt composition. trait-vector JSON (slider->0-10) compiles graded phrases into the persona prompt, written to an OLV config_alts/ character file, hot-swapped via OLV WebSocket `switch-config` (no restart). ONLY approach fully realistic on stock Ollama today; reuses existing persona-block + plain-text-mirror pattern.
2. LATER/optional: activation steering / control vectors (repeng->GGUF). Smooth sub-lexical control of "feel" traits (warmth/verbosity/confidence). Stock Ollama CANNOT load control vectors today -> must run llama-server directly (or patched Ollama PR#8148) behind OLV's OpenAI-compatible client. llama.cpp CV code is Llama-arch-targeted -> Qwen3 support UNPROVEN until tested. qwen3:14b is dense not MoE (good, repeng needs dense).

## (a) Four approaches
- (i) Templated prompt composition — YES on Ollama today, coarse/bucketed but reliable, HIGH impact LOW effort -> BUILD FIRST
- (ii) Control vectors — NO on stock Ollama (needs llama-server), continuous/smooth, HIGH impact HIGH effort -> Phase 2 gated
- (iii) Sampler/param nudges (temp, repeat_penalty) — YES, blunt, LOW -> tie-in for 1-2 sliders only
- (iv) Few-shot exemplar swapping — YES, medium-high pull, LOW-MED -> complement to (i) for hard-to-phrase traits

## (b) Data model
trait-vector JSON = single source of truth: {preset_id, schema_version, base_persona_ref, families{rem_canon{}, mekahime_flavor{}, superintelligent_ai{}}, sampler_overrides, control_vectors[], compiler_version}.
Compiler = pure deterministic compile(vector)->{persona_prompt, sampler_options, cv_plan}: (1) phrase resolution from trait_phrases.yaml ladder (data not code), (2) family assembly + CONFLICT RESOLUTION pass (e.g. high formal_maid + high savage -> reconciling line), (3) GUARDRAIL injection always-on (made-by-z, Rem memories, affectionate-not-cruel), (4) emit persona_prompt to OLV char file + plain-text mirror + content hash, (5) version+log to registry. Same vector+compiler_version => identical hash => trustworthy A/B. Store presets immutable/content-addressed like persona_lora v-history.

## (c) Backend UI
OLV persona loading (CITED): persona_prompt lives in character_config; one .yaml per character in config_alts/; hot-reload REAL + per-client via WebSocket `switch-config` -> ServiceContext.load_from_config -> handle_config_switch re-inits only affected engines, no WS drop, no server restart, doesn't affect other clients. DO NOT touch prompts/ folder (system prompts).
UI recommendation: tiny FastAPI + one static HTML page (vanilla input range). Endpoints GET/POST /preset: validate->compile->write config_alts/<preset>.yaml + mirror->log registry->optionally emit switch-config for LIVE apply. SAME endpoints the nightly loop calls = one control plane human+machine. Sliders write the trait-VECTOR never raw prompt. Bind tailnet-only (like :8443 avatar). Gradio = fast prototype but heavier/awkward to script; Streamlit fights side-effects; watched-file = fallback ingest only.

## (d) Nightly-loop integration
Sliders ARE the search space. preset = experiment config logged like other rows {preset_id, trait_vector, persona_hash, compiler_version, eval_scores}. Map each trait->rubric axis it should move (credit-assignment prior). Search cheap->rich: per-family coordinate sweeps (hold rem_canon, sweep superintelligent_ai) -> A/B/n gate on rubric deltas, promote only net-positive (NULL-aware, no eval-overlap inflation) -> later Bayesian/bandit. Guardrail = HARD CONSTRAINT compiler-injected always-on, loop optimizes WITHIN the box (can't drift to generic-mean).

## Phasing (impact-vs-effort)
1. trait-vector schema + deterministic compiler + registry logging (foundation) — LOW
2. FastAPI slider panel -> config_alts + mirror + switch-config live-apply — LOW
3. nightly loop hookup: presets as configs, per-family sweeps, A/B gating — MED, high leverage
4. few-shot exemplar bank for 2-3 hard traits — LOW-MED
5. control-vector spike (optional): repeng-train 1-2 vectors on Qwen3 GGUF, validate on llama-server, expose as continuous sliders — HIGH, gate on Qwen3-compat test + whether prompt-composition leaves a measurable gap

KEY RISK: control vectors require leaving stock Ollama; llama.cpp CV targets Llama-arch -> Qwen3 UNPROVEN until tested. Keep prompt-composition as guaranteed-working core.
