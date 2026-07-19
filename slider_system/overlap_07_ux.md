# UX/decision-science: how many controls (agent a09343bf)

BOTTOM LINE: no research-blessed magic number. "7+-2 controls" = MYTH (misread of Miller 1956 memory-span; irrelevant to visible on-screen options). "More choice always bad" = overstated (Scheibehenne 2010 meta, 63 conditions, mean effect ~ZERO). BUT choice overload IS real under Chernev 2015's 4 MODERATORS: high task difficulty, hard-to-compare options, high PREFERENCE UNCERTAINTY, weak decision goal. Our 39-slider personality tuner triggers ALL FOUR ("what does Warmth=7 feel like?", sliders interact invisibly, no right answer) -> the owner's worry is legit, not because 39 is magic-big but because it's a high-uncertainty hard-to-compare space.

Hick's law (decision time ~ log options) is REAL but narrow: models single N-way picks not many small independent adjustments; grouping/relevance matter more than raw count. Note: over-NESTING costs more than one longer list (4x5-option steps > 1x15 menu) -> don't fragment into deep trees either.

## Best-supported patterns
1. PROGRESSIVE DISCLOSURE (NN/G) - show few important options first, reveal rest on request; improves learnability+efficiency+errors. HARD RULES: initial view must cover frequent needs; MAX 2 LEVELS (deeper = users lost).
2. DEFAULTS dominate - large majority (~80%, use directionally) never change defaults; power users find settings, regular users don't -> invest in defaults+presets, make advanced FINDABLE not PROMINENT.
3. GROUPING/CHUNKING - our 3 families = an asset, keep as labeled sections.
4. Cost of too FEW is REAL too - strips agency, feels shallow. Answer is NOT minimize controls; it's minimize what's shown BY DEFAULT while preserving depth on demand.

## Sliders specifically
Right when only approximate RANGE matters + REAL-TIME feedback (scrub & see). WRONG when: precision matters (fine-motor/steering law -> use numeric/steppers), OR no instant feedback. AI personality change is NOT instantly observable -> weakens raw-slider case. Many-slider problems: (1) FALSE PRECISION of 0-10 (Sarcasm 6 vs 7 not meaningfully predictable), (2) invisible interaction effects, (3) fiddling-makes-worse with no ground truth. Alternatives: PRESETS (pick don't build), tags/toggles for discrete traits, natural-language description mapped to values, fewer high-level dials.

## "God-tier defaults + shallow-by-default, deep-on-demand" (pro tools)
Cameras Auto vs Manual; audio-plugin PRESET LIBRARY as on-ramp + full params underneath; game Easy/Normal/Hard presets + Custom. Principle: PRESETS ARE THE PRODUCT for most users; full control surface is the product for the few. Depth retained but opt-in.

## RECOMMENDATION (defensible structure, no false number)
DEFAULT (shallow) view = ~3-7 decisions total not 39:
- PRESETS FIRST: ~4-8 named hand-tuned personalities (highest leverage; most users pick one & never open more).
- ~1 MACRO dial per family (3 total) driving correlated sub-traits together.
- optional natural-language "describe her personality" box.
ADVANCED (deep) view = all sliders one "Advanced/Custom" toggle away, organized by the 3 families, MAX 2 LEVELS. Coarsen 0-10 -> 0-5 or Low/Med/High unless model truly resolves 11 levels (kills false precision). Show value-as-text next to each; linked slider+number for experts.
KEEP THE DEPTH - move sliders, don't lose them.
Cites: Iyengar&Lepper00 jam, Scheibehenne10 meta, Chernev15 moderators, UXMyths/LawsofUX Miller-myth, Cowan01 (~4 chunks), IxDF Hick's-law-limits, NN/G progressive-disclosure + cognitive-load + slider-design + sliders-knobs, UXPlanet defaults, Production-Expert plugin-presets.
