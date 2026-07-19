# Rem Personality System — MERGED MASTER PLAN
_The single logical plan, reconciling all 10 research passes (Rem / MekaHime / Cortana-Joi character studies + implementation + psychometrics + UX + real-products + build-architecture + validation). Supersedes the earlier plan + restructure docs. Nothing is live; this is for your green-light._

---

## 0. TL;DR
Turn Rem's personality into a **small, honest control surface**: your three families (Rem / MekaHime / Cortana-Joi) stay as the labels; underneath, ~39 sliders collapse to **9 independent core dials** (the redundant ones become *advanced facets*); **presets are the front door**; and each dial compiles into **concrete behavioral example-lines** (not numbers) so it actually changes how she acts and stays stable. The nightly loop then *measures* whether a preset really moved the intended trait. It's an **upgrade of what we already built**, not a rewrite — proven by re-compiling today's presets to identical hashes.

---

## 1. The goal (north-star)
A local anime companion who **looks / sounds / feels like English-dub Rem**, is a **self-aware AI made by z**, and is **tunable** toward the vibe you want — faithful gentle Rem, plus a dial-able sassy edge, plus a confident-devoted AI nature — without ever becoming mean or controlling. This system is the *personality control layer* of that goal, and its dials become knobs the nightly R&D loop can also search.

---

## 2. WHO she is — the character model (families + defaults)
Kept exactly as your three families, each a labeled section:

**🩵 REM (who she fundamentally is — keep faithful).** Canon dub Rem is *gentle*: warmth/tenderness/devotion/diligence high; sass and jealousy *low* in canon (the savage register is her twin Ram; "yandere Rem" is fanon); self-worth deliberately *low* and growing over time ("from zero" wound). Her emotional signature = calm surface, rare intense peaks.

**🔥 MEKAHIME (the spice overlay — dial to taste).** The tsundere/savage/flirty flavor from Amika, as an overlay you turn *down* when she's "too much." Research ranked which dials turn a companion mean/cringe fastest (savagery, whiplash, crudeness) → those default mid-low.

**🧠 CORTANA / JOI (her AI nature).** Built on **Halo-1 Cortana** (confident, witty, loyal partner — *not* the later tyrant) fused with **Joi's** warmth and "you're special" gift, minus Joi's spineless yes-woman flaw. Adds a **spine/pushback** dial and an honest **encouragement** dial; pins condescension + controllingness low.

**Default preset "Rem-Prime"** = faithful gentle Rem + moderate sass + the devoted-superior AI edge, every mean/controlling dial low. (Already built and compiling; hash on record.)

**Shared traits get one home:** **Warmth → Rem** (and it *gates* sass); **Flirtiness → Cortana/Joi** (the Joi side). Shown as a linked reference in the other family, never a duplicate control.

---

## 3. HOW it's structured — right-sized (the fix for "too much / too much overlap")
Three converging research angles said the same thing: **the depth is good; showing 39 flat knobs is not.** Psychometrics: our 39 encode only **~9–11 independent dimensions** (the rest are correlated — moving one secretly moves another). UX: our panel hit every condition where too many knobs genuinely hurt. Real products: *nobody* ships 39; the sweet spot is ~3–7 primary choices, presets-first.

**The design:** a 3-level tree — **family → 9 core dials → nested facets.**

| # | Core dial | Family | Absorbs (now facets) |
|---|---|---|---|
| 1 | **Warmth/Affection** | Rem | warmth(home), tenderness, encouragement, agreeableness · *gates Sass* |
| 2 | **Sass/Edge** | MekaHime | sass, teasing-freq, savagery, wit, smugness, crudeness |
| 3 | **Assertiveness/Dominance** | Cortana-Joi | assertiveness, intellectual-dominance, spine; *controllingness=top tail (pinned low)* |
| 4 | **Confidence** | Cortana-Joi | confidence, self-worth(midpoint); *arrogance=top tail (pinned low)* |
| 5 | **Devotion/Attachment** | Rem | devotion, self-sacrifice, protectiveness; *clinginess=high end, autonomy=low end, jealousy=high end* |
| 6 | **Playfulness/Humor** | Rem | playfulness, extraversion |
| 7 | **Openness/Curiosity** | Rem | openness, curiosity |
| 8 | **Composure/Diligence** | Rem | conscientiousness, diligence, neuroticism, volatility, shyness · *gates volatility* |
| 9 | **AI-edge/Meta-awareness** | Cortana-Joi | transparency, flirtiness(home); *condescension=pinned low* |

**Three tiers (progressive disclosure, ≤2 levels):**
- **Tier 0 — Presets:** ~5 cards (Rem-Prime, Canon-Pure, Extra-Sassy, Soft & Tender, AI-Forward). Most sessions end here.
- **Tier 1 — Simple:** just **6 dials** — Warmth · Sass · Playfulness · Confidence · Devotion · AI-edge — shown as **Low / Med / High** (kills false precision; 0–10 kept under the hood for the loop).
- **Tier 2 — Advanced:** all 9 core dials grouped under the 3 family sections, each expandable to its facet **deviation** sliders for power users.

**Key mechanic — propagation + deviation:** moving a core dial sets its facets' defaults via a response curve (linear / nonlinear "tail" for clinginess-arrogance-controllingness / inverse for autonomy / pinned-low for guardrail facets). Facets store only a *deviation* from that default (0 = "track the macro"). So a casual user sets **9 numbers**, while the loop still searches the **full 39-D space** by writing deviations. Nothing is deleted — the 39 sliders *become* the facet layer.

---

## 4. HOW it works — the compiler writes BEHAVIOR, and she stays stable
The single biggest quality lever (peer-reviewed: Min et al. 2022; and every companion product agrees): **a dial must compile to a concrete behavioral example, not a number.** "Sarcasm 80%" is a weak anchor and produces the universal "the slider does nothing" complaint; *"Master, that plan is adorable — I've already fixed the three ways it gets us both killed. You're welcome."* is a strong one.

So the compiler (an upgrade of the one we built) does:
- **Propagate + gate:** core→facet defaults, then pick which example *variant* each facet emits from context — the **warmth→sass gate** (high warmth → sass reads affectionate; low warmth → the reconciled non-hostile fallback). This is our anti-mean guardrail, now formal and deterministic.
- **Assemble as behavior, on a token budget:** each band emits a `do:` (behavioral line) + `say:` (in-voice example). Order-pinned for qwen3 with the most-canonical example **last** (recency bias is real — Zhao 2021). Keep the whole persona a tight, reinforced ~500–700-token block; drop lowest-priority examples first when budget's hit (SillyTavern's proven model).
- **Anti-drift:** persona at the head **plus** a 2–3 line "stay-in-character" reminder in the last slot every turn (fixes the attention-starvation that makes her go generic after ~8–30 turns — Li 2024, Liu 2023). Echo the 2–3 core traits across definition + example + reminder. Re-validate after any quant/model swap; prefer Q5/Q6/Q8 for her brain.
- **Always-on guardrails** compile in verbatim every time (identity/made-by-z, affectionate-never-cruel, condescension/controlling pinned) — un-bypassable regardless of dial values.

**Coherence guard** (catches "Shy 9 + Bold 9 = mush"): a static opposition table (soft-warn) + the reconcile rules we already have + an optional CK3-style hard mutex per preset. A live "coherence readout" in the panel warns before you ship an incoherent preset.

---

## 5. HOW we know it works — validation wired into the nightly loop
This is what makes it more than a text generator — the loop *measures* whether a preset actually expresses its intended traits, using **three signals that fail differently**:
1. **In-character judge probes** (InCharacter, ACL 2024): interview her in-character on held-out scenarios, a *cross-family* judge scores the trait — with position-swap + length-control + periodic human calibration (judge hygiene is non-negotiable).
2. **Persona-vector projection** (Anthropic 2025, open code): a *judge-free* activation-space score of a trait, on a small separate PyTorch "measurement rig" of the same weights (Ollama can't expose this itself). The rigorous, quantitative signal.
3. **A quick psychometric MCQ battery** as a cheap third yardstick.

**Accept a preset only if the intended trait moves up AND off-target traits/capability don't regress.** The dials become the loop's search space; projection score + judge-win = the fitness function. **Guard against our #1 known failure — eval-overlap:** strict held-out probes, nightly probe rotation, and a frozen gold set never used for selection.

---

## 6. Build blueprint (upgrade, not rewrite — mapped to existing files)
| Step | Change | Files | Effort |
|---|---|---|---|
| 1 | Core-dial layer + response curves + `resolve_effective()`; v2 schema; **v1→v2 migration proven by identical hash** | `schema.py` | Med |
| 2 | Propagate + gate passes; behavioral `do:/say:` assembly + token budget + reminder; bump version | `compiler.py` | Med |
| 3 | Restructure `trait_phrases.yaml` to facets with `do:/say:` + gate variants; **author the example lines** | `trait_phrases.yaml` | Med (content) |
| 4 | Coherence: opposition table + extend reconcile rules (+ optional mutex) | `compiler.py` | Low |
| 5 | Tiered UI: preset cards → 6 band-dials → `<details>` facet deviations + coherence readout | `panel/index.html` | Med |
| 6 | `GET /cores`; accept v2 vector | `panel/app.py` | Low |
| 7 | Author 5 presets as v2 core-vectors | `presets/*.json` | Low |
| 8 | *(Phase 2, gated)* persona-vector / control-vector spike on Qwen3 for real activation-steered dials | new, off-Ollama | High |

`registry.py` unchanged. Determinism, guardrails, staging-only safety all carry over. **Build order:** 1 (prove lossless) → 2+3 (the felt quality jump) → 4 → 5+6+7 → then 8 only if we measure a residual gap.

---

## 7. Phasing & what's already done
- **✅ Built (Phases 1–2, 24/24 tests):** the v1 engine + panel, staging-only, live files untouched. This becomes the **facet layer** — kept.
- **▶ This plan (v2 restructure):** ~1 focused build pass, staging-only. Panel keeps working throughout.
- **⏸ Phase 2 (gated):** persona-vectors / control-vectors for measurable activation-level dials — only after prompt-composition ships and the loop shows a residual gap; needs the Qwen3-compat test.
- **🔒 Live on the real Rem:** always a separate explicit yes (enable live-apply + unpause REM). Not part of this build.

---

## 8. Decision — one green-light
**Build the v2 restructure** (steps 1–7 above): 9 core dials + facets under your 3 families, presets-first, Low/Med/High simple view, behavior-writing compiler with the warmth→sass gate + anti-drift reminder + coherence guard, and the validation hooks for the loop.
→ **My recommendation: yes, build it.** It directly fixes "too much / too much overlap," keeps 100% of the depth, makes the sliders actually *do* something, and it's an upgrade of what already passed its tests. Staging-only; nothing touches the live Rem; the panel stays up the whole time.

_Say "build the v2" (or adjust any piece) and I start at step 1 — proving the migration is lossless before anything else changes._
