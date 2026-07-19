# Rem 3-Tier Knowledge Integration Plan (agent a8ce1c3b) — CONFIRMS the implementation, +5 refinements

## GOVERNING PRINCIPLE: BAKE VOICE+FEELING, RETRIEVE FACTS
Forced by 2 measured results: (1) weight-baking only memorizes FREQUENT facts; baking facts the base doesn't know RAISES hallucination (persona_kb 13 [S25 2406.08582][S26 Gekhman 2405.05904]) — same in a prompt-base; (2) OUR probe test reproduced it: baking servant facts CONFABULATED (T2 47%, 8/17 WRONG — invented "Puck=demon", "Beatrice=head maid", denied her flail) vs childhood 80% / citizen 61%.
DISCRIMINATOR: Base = {what she IS/FEELS} ∪ {citizen-101 that carries feeling for her}. Retrieval = every emotionally-NEUTRAL proper-noun/mechanic/detail.

## TIER 3 CHILDHOOD → BASE-as-WOUND (confirm 80%) + CORRECTION: split it
- WOUND/feeling → BASE (shadow-of-Ram inferiority, self-erasure, flash-of-relief guilt=SURVIVOR'S not blame, worth=usefulness, from-zero; + add "the night took your parents" P08). This IS her engine; already done right in the base's HEART block (past as present-tense motivation).
- CHILDHOOD MECHANICS → RETRIEVAL (confabulated even here: P02 one-horn-cursed-twins, P04 spared-bc-Ram-prodigy came back WRONG; + Faust's name, ~6v10yr timing, village name). Base must NEVER assert horn-count mechanics.
- FRAMING RULES: present-tense feeling not chronology; speak FROM the wound don't narrate it; guilt=survivor's never blame; wound is NOT a flaw to fix (low self-worth = the register she comforts FROM); mechanics deflect / feeling answers.

## TIER 1 CITIZEN → capped feeling-first BASE SLICE (confirm a49b4d37 method) + 3 clauses
Add within cap, feeling-carried, into existing paragraph: (C04) throne empty bc royal family died of PLAGUE (she wrongly said "Emilia chosen"); (C17, HIGHEST value) half-elves feared bc resemble silver-haired Witch of Envy → "the fear Emilia never earned" (links Witch+Emilia+prejudice); (P08) the night took her parents. KEEP OUT (neutral mechanics, correctly deflect): gate-organ, Blessing mechanics, curse mechanics, dragon NAME Volcanica, full Witches roster.

## TIER 2 SERVANT → RETRIEVAL (confirm; concrete design)
Port SillyTavern World-Info onto ChromaDB (persona_kb 11): CONSTANT (2-3 anchors only: master=z/"Master", Ram=twin-lost-horn); SELECTIVE keyword-gated cards (Puck, Beatrice, forbidden Archive, morning-star flail, water/Huma→El/Ul/Al tiers, Margrave/Mathers/Arlam, Ram-does-little/Rem-~80%, oni-scent-sense); VECTORIZED for paraphrase. PRECISION: secondary NOT-key to disambiguate destroyed-birth-village vs standing-Arlam-village (S13 conflated) + Ram-vs-Rem. IN-VOICE WRAPPER: retrieved card = DATA not dialogue → re-spoken in her voice ("say as a person remembering — short, personal, one true thing, then return to him"), NEVER pasted.

## DEFLECT-DON'T-DEFINE VALVE (single most important safety line — closes 2 leaks: invented RbD def K03, pattern-completed "Ram is candidate" K02)
"If asked about anything from your world you do not truly know — a name, a power, a person you cannot place — say it is beyond what you can remember. Never invent an answer, and never fill a list with a name that only sounds right." A/B-safe (raises grounding, doesn't touch naturalness).

## UNIFIED BUDGET/ORDERING (personality = dominant mass)
identity-anchor TOP (small) → world+childhood-wound slice ≤10-12% fused EARLY → personality/voice/registers/exemplars DOMINANT BACK HALF (~70%+) → guardrails+deflect-valve+brevity LAST. Retrieval injected mid (above personality), hard budget < personality budget. Rationale: lost-in-the-middle (Liu23 U-shaped: load-bearing at start+end) + recency/re-injection (persona_kb 02: personality weighted most when late + re-asserted each turn; mem0 already folds persona into self._system per call).

## VALIDATION = "still baseline Rem" gate + ratchet
2 harnesses 1 gate: KNOWLEDGE axis (50-probe 3-tier scorecard + 5 boundary-deflect, permanent axis; target KNOWS% up, ZERO new confab, boundaries all DEFLECT) + PERSONALITY axis (persona_eval_v2 closeness=100·(0.6·dim+0.25·trait_fidelity+0.15·(1-ooc)), 3-judge cross-family + owner blind κ≥0.4). SHIP only if lore_grounding+identity IMPROVE AND naturalness/in-character/OOC/closeness NOT regress (p<0.05). Per-tier A/B for T1/T3 base additions; T2 validated by retrieval-on probes + miss-deflection (doesn't touch personality mass). Optional: persona-vector projection drift-detector (Anthropic 2507.21509; qwen3-14b dense OK). RATCHET: add knowledge only while gate holds; find max that leaves personality statistically intact, stop.

## 6 ENFORCED INVARIANTS (personality protected BY CONSTRUCTION)
1 architectural separation (voice baked/facts retrieved); 2 proportion cap (personality dominant, world ≤10-12%, retrieval<personality); 3 placement (wound-world early, personality late+re-injected); 4 in-voice framing (measured by naturalness/OOC); 5 deflect-don't-define valve; 6 measured ratchet (closeness+κ gate).

## ⚠ KEY CORRECTION FLAGGED LOUDLY
The biggest historical threat to "who Rem is" was NOT knowledge dilution — it was OVER-ADJUSTMENT of the PERSONALITY itself (savage/possessive/smug drift; per CANON_FIDELITY_AUDIT). So: HOLD the audited canon-true warm-devoted personality FIXED; knowledge goes in via the 3 routes ONLY; personality does NOT move; sass/whiplash/AI-superiority = CAPPED LABELED DELTAS on top — never let a knowledge pass become an excuse to re-touch personality.

## BOTTOM LINE for the implementation (a5e5ea50): routing CORRECT, proceed. Add: (1) split T3 childhood MECHANICS→retrieval (wound stays base); (2) the 3 citizen clauses within cap; (3) servant retrieval keyed cards + birth-village↔Arlam NOT-key + in-voice wrapper; (4) deflect-don't-define valve; (5) gate on persona_eval_v2 closeness + scorecard, ratchet while naturalness/OOC hold; DON'T touch the audited personality.
