# Psychometrics: ~39 sliders -> ~9-11 independent dims (agent a9bad63)

CORE FINDING: word/slider count != dimension count. 90yrs of trait psych: big vocabularies collapse to a handful of factors (Allport&Odbert 18k words -> Big Five; Cattell's 16 didn't replicate -> 5). Facets WITHIN a factor are correlated BY DESIGN (NEO-PI-R 6 facets x 5 domains). Our 39 effectively encode ~6-12 dims; the rest are facet re-descriptions.

MULTICOLLINEARITY = the defect: correlated dials (|r|>0.7) = illusory control (can't tell what each does), contradiction/undefined states (savagery10/teasing0), wasted DOF (N dials ~1 real dim). Fix = reduce to (near-)ORTHOGONAL factors (PCA/EFA), expose factors as primary dials, keep correlated descriptors as facets/loadings.

INTERACTIONS (not merges - GATES): personalities aren't free combos of orthogonal parts. 3 mechanisms: (1) macro->facet propagation (one high dial sets its facets); (2) BLENDS not sums - "high warmth + high savagery" = affectionate-teasing = a POINT in warmth x antagonism space, NOT a contradiction; warmth GATES the meaning of savagery (high warmth=ribbing, low warmth=hostility) = our anti-mean guardrail formalized; (3) constrained combos - devotion/clinginess/autonomy = ONE attachment axis (clinginess=maladaptive high end, autonomy=low end).

## RECOMMENDED REDUCED CORE (~9 independent dials)
1. Warmth/Affection (de-dup the double warmth; GATES Sass)
2. Sass/Edge (macro for sass+teasing-freq+savagery+wit+smugness; those become advanced facets)
3. Assertiveness/Dominance (macro; intellectual-dominance=facet; controllingness=coercive top tail)
4. Confidence/Self-assurance (self-worth=stable midpoint; arrogance=inflated top tail)
5. Devotion/Attachment (autonomy=low end, clinginess=high end; 1 axis nonlinear tail)
6. Playfulness/Humor (OPTIONAL split from Sass - lets "warm-goofy" vs "sharp-savage" be independent)
7. Openness/Curiosity-Intellect
8. Conscientiousness/Composure-Diligence (gates emotional volatility)
9. AI-edge/Meta-awareness (NON-BigFive, domain-specific: how much she foregrounds being an AI, made-by-z; orthogonal -> earns own dial)
= 9 core (10-11 with optional splits). Inside the psychometric 6-12 expectation.

The other ~28 sliders -> ADVANCED FACETS nested under their parent core dial, default to parent-implied value (macro->facet propagation); casual users never see them, power users nudge as deviations. Preserves ALL texture, kills redundancy + impossible states.

GATING RULES to encode: warmth gates sass (affectionate vs hostile); confidence-top=arrogance / devotion-top=clinginess / dominance-top=controllingness (nonlinear ends not separate dials); composure gates volatility.

FAITHFUL-REM = a FIXED POINT in the 9-D space (high warmth/devotion, mid-high sass w/ warmth-gate ON, high confidence low arrogance, high composure). The 2 dials the user actually wants to move = Sass(2) + AI-edge(9) around that fixed point. Most of the 39 aren't just redundant - they HOLD CONSTANT the parts of Rem that should stay constant = another reason to demote to advanced defaults.

Detection recipe if we log vectors/ratings: corr matrix -> flag |r|>0.7 -> parallel analysis for k -> EFA oblique -> traits loading >0.5 same factor = collapse.
Cites: Allport&Odbert36, Tupes&Christal61, Goldberg90, John&Srivastava99, Costa&McCrae92 NEO, Ashton&Lee HEXACO, Digman97/DeYoung metatraits, Jolliffe PCA, Fabrigar99 EFA, Horn65 parallel analysis, O'Brien07 VIF, Wiggins circumplex, Bartholomew&Horowitz91 attachment.
