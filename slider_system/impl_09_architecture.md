# Build architecture for the layered restructure (agent a81e181b)

CORE INSIGHT: UPGRADE not rewrite. The existing 39 sliders become the FACET LAYER verbatim (all phrase ladders, two-value traits, guardrails, determinism, registry survive). Add ONE layer above (9 core dials) + ONE in front (presets + tiered UI). 3-level tree: family -> core_dial -> facet.

## (a) DATA MODEL
9 core dials, each owns existing sliders as facets (config in YAML not hardcoded):
1 Warmth/Affection [Rem home] : warmth(home),tenderness,encouragement,agreeableness
2 Sass/Edge [MekaHime] : sass,teasing_frequency,savagery,wit_banter,playful_smugness,crudeness
3 Assertiveness/Dominance [Cortana-Joi] : assertiveness,intellectual_dominance,dominance,pushback_spine | tail: controllingness(pinned low)
4 Confidence [Cortana-Joi] : confidence,self_worth(midpoint) | tail: arrogance(pinned low)
5 Devotion/Attachment [Rem] : devotion,self_sacrifice,protectiveness | tails: clinginess(high),autonomy(low),jealousy(high)
6 Playfulness/Humor [Rem] : playfulness,extraversion
7 Openness/Curiosity [Rem] : openness,curiosity
8 Composure/Diligence [Rem] : conscientiousness,diligence,neuroticism,emotional_volatility,shyness (composure GATES volatility)
9 AI-edge/Meta-awareness [Cortana-Joi] : transparency,flirtiness(home here) | tail: condescension(pinned low)
Honors Warmth->Rem, Flirtiness->dial9(AI). Each of 39 gets exactly one home.

PROPAGATION + DEVIATION (key mechanic): each facet has a response CURVE for how its default tracks parent macro:
- linear (default=macro), tail (low until macro extreme then rises: arrogance/clinginess/controllingness), inverse (10-macro: autonomy), pinned_low (~0-1 regardless; guardrail facets condescension/controllingness), partial(k) (round(k*macro)).
effective_facet = clamp0-10(default_from_curve(macro) + deviation). Vector stores ONLY deviation (default 0 = "track the macro"). Casual user sets 9 numbers; nightly loop still searches full 39-D by writing deviations.
Schema v2 additive/back-compat: {cores{dial:{value}}, facet_deviations{sparse signed deltas, *_delta subkeys for two-value/self_worth}, families(optional legacy mirror)}. migrate_v1_to_v2 INVERTS propagation -> compiles to BYTE-IDENTICAL persona_hash = proves lossless. v1 stays loadable forever (validate dispatches on schema_version). resolve_effective(vector)->flat39 so rest of compiler unchanged. registry.py UNCHANGED (loop gets richer core+deviation search space free).

## (b) COMPILER writes BEHAVIOR not scalars
Pipeline extends current 5 passes: 1 Resolve (+propagate_and_deviate -> flat39 -> existing resolve_all), 2 GATE (new: pick exemplar variant per gated facet from macro band), 3 Assemble (behavior+budget), 4 Conflict-resolve (existing CONFLICT_RULES kept), 5 Guardrails verbatim, 6 emit+hash.
trait_phrases.yaml restructured: per facet, bands (low/med/high) each carry do: (behavioral show-don't-tell) + say: (in-voice example dialogue), + GATED variants say_when_warm/say_when_cold. Existing prose -> do: lines; NEW work = authoring say: exemplars. Bands=on-screen Low/Med/High but finer 0-10 buckets stay under the hood for loop (bucket_for internal selector).
GATES static rule table applied pass 2: warmth gates sass/savagery/teasing/wit variant (warm->say_when_warm, cold->say_when_cold) = anti-mean guardrail formalized; composure gates volatility. Gating only SELECTS among pre-written variants keyed on band -> identical vector -> identical hash (reproducibility + A/B integrity preserved).
TOKEN BUDGET + reinforcement (personality held by tight reinforced block NOT more text): always-include spine (identity+guardrails+9-dial summary + do: lines for top 2-3 dials Warmth/Devotion/Sass); include-if-budget say: exemplars for signature/deviated dials first (Sass,AI-edge); drop whole exemplar blocks when budget hit (SillyTavern block eviction). Echo top 2-3 traits redundantly (anti-drift). Optional depth-injection mirror (1-2 line "who you are now") for OLV every N turns (SillyTavern proven anti-drift). Target ~500-700 tok persona block; log realized size to registry. COMPILER_VERSION->2.0.0.

## (c) COHERENCE GUARD (graded)
Now mostly at CORE-dial level (facets tracking macro can't self-contradict). L0 opposition matrix + SOFT WARN (recommended default): static table of fighting pairs+severity (composure vs assertiveness = shy/bold; clinginess vs autonomy; etc) -> compiler returns coherence[] -> panel shows live Nomi-style readout, non-blocking. L1 reconcile = existing CONFLICT_RULES (emit one reconciling line; blend-not-sum); extend to new core oppositions. L2 CK3-style MUTEX (optional per-preset toggle, OFF by default): raising one auto-lowers opposite. SHIP L0+L1, L2 as flag.

## (d) TIERED UI (existing FastAPI + vanilla JS, no framework change)
Tier0 preset gallery (cards: Rem-Prime/Canon-Pure/Extra-Sassy/Soft&Tender/AI-Forward) = front door. Tier1 simple ~6 core dials (Warmth,Sass,Playfulness,Confidence,Devotion,AI-edge) as Low/Med/High segmented buttons (write 0-10 midpoints Low2/Med5/High8 under hood). Tier2 advanced (toggle): all 9 cores grouped under the 3 FAMILY sections, each a native <details> (1 disclosure level) expanding to facet DEVIATION sliders (-5..+5 default 0 "vs dial default"), showing effective resolved value live. New: GET /cores (tree metadata). POST /preset accepts v2. /apply_live stays disabled stub. Reuse existing sliderRow/twoValueRow/selfWorthRow widgets.

## (e) PRIOR ART
SillyTavern Character Card V2: depth_prompt (in-chat injection at fixed depth = anti-drift reinforce), post_history_instructions (late high-authority block), mes_example <START> blocks evicted block-by-block when full = the budget/reinforce model for pass 3. W++->prose lesson = compile to tight NL block, don't expose raw structure to model. Nomi contradiction warning->L0. Kindroid tight-directive+reinforcement->budget discipline. CK3 mutex->L2; Sims/Mass Effect->9-orthogonal-dials-presets-first.
Phase-2 gated rigorous path: Anthropic PERSONA VECTORS (direction in activation space from NL description, monitor+steer; arXiv 2507.21509; github safety-research/persona_vectors) + repeng (dense-only, qwen3:14b qualifies, exports GGUF) + llama.cpp CV (PR#5970) + jukofyork/control-vectors. OLLAMA GAP real (PR#8148/issue#8110 only path; llama.cpp CV Llama-arch-targeted -> Qwen3 UNPROVEN till tested). Keep prompt-compilation as guaranteed core; CV = gated spike mapping a few feel-dials (Warmth,Confidence).

## Impact/effort (mapped to files) + BUILD ORDER
1. schema.py: core layer+curves+resolve_effective+v2 validate/schema, v1 loadable (High/Med) — prove lossless via identical hash FIRST (de-risks all)
2. compiler.py: propagate+gate+budgeted behavior assembly, bump version (High/Med)
3. trait_phrases.yaml: facets: do/say + gate variants; author say: exemplars (High/Med) — where felt-quality jump lives
4. coherence: extend CONFLICT_RULES + OPPOSITIONS, optional MUTEX (Med/Low)
5. panel index.html tiered + app.py /cores (High+Med/Med+Low)
6. presets/*.json as v2 core-vectors (High/Low)
7. control-vector spike (High/High) — only after prompt-composition ships + measured residual gap; gate on Qwen3 CV-arch test
registry.py = NO change. Net: ~1 focused build pass, reorganize-not-rewrite; 39 sliders become facets not deleted; loop gains richer core+deviation search space.
