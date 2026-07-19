# Real products: how personality control ships (agent a606e9a6)

VERDICT: NO successful product ships a ~39-knob personality panel. 39 is ~6-13x what any comparable product exposes as primary controls. Sweet spot = ~3-7 PRIMARY choices, recurring across games + apps + UX theory.

## AI companion apps
- Character.AI: free-text Description+Definition(32k chars)+examples; HAS optional trait sliders (confidence/empathy/loyalty/wit+radar) = poster child for "sliders DON'T DO ANYTHING"; prose+examples carry the weight. Quick-create vs Advanced-Definition split.
- Kindroid (most-praised for control): free-text backstory + 150-char Response Directive + ONE numeric slider (Dynamism). Most controllable app DELIBERATELY AVOIDS trait sliders; power = tight char-limited directive + reinforcement + concision.
- Nomi.ai: pick 3-7 traits from ~20 (checklist) + notes. WARNS contradictory combos (Shy+Bold+Confident) = "fragmented" personality (= our overlap worry). Small pick-list not sliders.
- Replika: purchasable trait PACKS; users say bought traits "don't seem to do anything"; marquee issue = personality FLATTENING after updates.
- Paradot: ~5-10 personality sliders (warmth/humor/assertiveness) - rare literal-slider app; sliders DID affect behavior but only ~5-10 not 39.
- SillyTavern/Chub: card ecosystem ABANDONED structured pseudo-code (W++) for PROSE + example-dialogue (tokens + fidelity both favor NL). Tags = search-only, no behavior effect.
- Janitor: personality = token budget (~2500) re-sent every turn; more detail past budget DEGRADES memory. Chai: fix drift = repeat critical traits (reinforcement not more knobs).

## Games
- Sims 3: 5 traits from 63 (cut from 100+; point-buy REJECTED) - "too many waters down identity," must be memorable.
- Sims 4: 3 picked + aspiration; depth grows EMERGENTLY not on creation screen.
- CK3: ~3 personality traits (from 40+); opposites mutually exclusive to keep archetypes sharp; other trait types quarantined in separate buckets.
- D&D/Mass Effect/Fallout: 1-2 axes; ME lesson = keep axes INDEPENDENT so they don't average out.
- GURPS: hundreds = hobbyist NICHE counterexample; mass-market caps instead.

## Synthesis / patterns to borrow
1. Collapse to ~5-7 PRIMARY independent behavior-changing sliders; aggressively merge overlaps (the Sims 100->63->cap-5 move).
2. Lead with 4-6 curated ARCHETYPE PRESETS (each sets a coherent config); preset-first, tuning optional; 6 presets already "high end."
3. PROGRESSIVE DISCLOSURE: simple = archetype + few sliders; advanced = full set. Defer depth, don't delete.
4. GUARD CONTRADICTIONS (Nomi fragmentation): constrain opposing traits (CK3 mutual-exclusion) or show a "coherence" readout so Shy9+Bold9 doesn't = mush.
5. Sliders must WRITE BEHAVIOR not scalars: each position injects a concrete behavioral line/example (show-don't-tell) so it demonstrably moves output. CharacterAI guidance: "'Kind and brave' tells what she IS; 'she steps between strangers and trouble even when it costs her' tells what she DOES." A slider "80% sarcastic" = WEAK anchor; one example line = STRONG.
6. Keep authoritative persona in a tight REINFORCED text block re-injected each turn within a token budget; panel COMPILES DOWN to it (aligns w/ our persona-over-fine-tune finding).
7. DRIFT is every platform's #1 complaint (generic-agreeable revert in 20-30 msgs; flatten after model swap). MORE SLIDERS DON'T FIX IT. What holds personality = concise concrete behavioral definition + redundant reinforcement (same 2-3 core traits echoed in definition+examples+per-turn reminder) + memory-as-lived-recollection + defend against base-model swaps. Cap anchoring facts ~3.
8. Optional rigorous alt to slider-wall: Anthropic PERSONA VECTORS (steer traits in activation space) = credible path to real measurable dials vs prompt-level. [matches our Phase-2 control-vector idea]
