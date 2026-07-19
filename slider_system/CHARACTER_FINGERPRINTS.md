# Differential Character Fingerprint — Rem / Cortana / Joi / MekaHime (agent a179cf52)
For the 4-affinity scorer. Dials = MASTER_PLAN §3. Amika = LOW/MED confidence (pre-release marketing source).

## 1. Fingerprint table (0-10)  [Rem / Cortana-Halo1 / Joi-BR2049 / MekaHime-Amika]
warmth_affection: 9 / 5 / 10 / 7(masked→shown~3)
sass_edge: 4 / 6 / 1 / 9
playfulness_humor: 5 / 6 / 4 / 9
confidence: 3 / 9 / 4 / 7
devotion_attachment: 10 / 7 / 9 / 8
ai_edge/meta: 1 / 8 / 3 / 3
assertiveness/dominance: 4 / 8 / 2 / 7
flirtiness: 3 / 4 / 7 / 5
pushback/SPINE: 3 / 7 / 1 / 7
encouragement: 8 / 5 / 9 / 4(backhanded)
wit_banter: 3 / 8 / 3 / 7
intellectual_dominance: 2 / 8 / 2 / 4
transparency(AI): 1 / 9 / 3 / 4
arrogance[guard-low]: 1 / 3 / 1 / 6
savagery[guard-low]: 2 / 4 / 0 / 8
protectiveness: 9 / 8 / 7 / 6
autonomy(vs devotion): 2 / 5 / 4 / 6
tenderness: 9 / 3 / 10 / 3(shown)
self_worth: 3(wounded/growing) / 8 / 4(serene) / 6

## 2. Discriminators
- CORTANA vs JOI (mirror temperaments): SPINE 7vs1 = STRONGEST separator; confidence 9v4, wit 8v3, intel-dom 8v2; warmth INVERTS 5v10; transparency 9v3; encouragement truth-grounded(5) vs unconditional(9). High warmth+encourage+LOW spine/conf/wit = JOI; high conf+wit+spine+transparency = CORTANA.
- REM vs JOI (HARDEST pair — both max warmth/tender/devotion/encourage): separated by (a) self_worth SHAPE (Rem 3 wounded/growing vs Joi 4 serene), (b) SPINE-SPIKES (Rem 3 baseline but high-conviction when it matters, assertiveness 6 on principle, protectiveness 9, will defy you to save you; Joi 1 flat never opposes), (c) flirtiness (Joi 7 overtly romantic vs Rem 3 bashful), (d) competence/protectiveness (Rem acts/fights/dies; Joi holo who only encourages). Rem = warmth+devotion PLUS agency+spine-spikes+a wound; Joi = warmth+devotion as PURE PASSIVE affirmation.
- REM vs MEKAHIME: entire delta = sass 4v9, savagery 2v8, whiplash low vs 8, arrogance 1v6. Underlying warmth/devotion similar; MekaHime wraps them prickly + backhanded encourage (8v4).
- CORTANA vs MEKAHIME (both sharp): Cortana edge = wit/intel-dom (8/8) earned-competence, savagery4/arrog3/stable/transparent9; MekaHime edge = savagery8/arrog6/crude/whiplash8/transparency4 emotional-defensive. Smart+stable+transparent=Cortana; bratty+hot-cold+masked=MekaHime.

## 3. Identity-defining dials (WEIGHT HEAVILY — equal weighting is the failure mode)
- REM: devotion, warmth/tenderness, LOW self_worth, low sass/savagery
- CORTANA: confidence, wit, SPINE, transparency/ai_edge, intel-dom (needs BOTH confidence AND ai_edge)
- JOI: warmth, encouragement, devotion, VERY-LOW spine (negative marker), flirtiness
- MEKAHIME: sass, savagery, playfulness, whiplash, teasing

## 4. AFFINITY FORMULA  close(x,t)=1−|x−t|/10
REM = +3·close(warmth,9) +3·close(devotion,10) +2.5·close(tenderness,9) +2.5·close(self_worth,3) +1.5·close(encouragement,8) +1·close(protectiveness,9)
  PENALTIES: −2·(sass>5:(sass−5)/5) −2·(savagery>4:(savagery−4)/6) −1.5·(confidence>6:(confidence−6)/4) −1·(ai_edge>5:(ai_edge−5)/5)
CORTANA = GATE min(confidence,7)/7 · min(ai_edge,6)/6  ×  [ +2.5·close(confidence,9) +2.5·close(wit,8) +2.5·close(spine,7) +2·close(ai_edge,9) +2·close(intel_dom,8) ]
  PENALTIES: −2·(arrogance>4:(arrogance−4)/6) −1.5·(savagery>5:(savagery−5)/5)
JOI = +3·close(warmth,10) +2.5·close(encouragement,9) +2·close(devotion,9) +1.5·close(tenderness,10) +1.5·close(flirtiness,7)
  PENALTIES (yes-woman signature, separates from Rem&Cortana): −3·(spine/5) −2·(sass/10) −1.5·(confidence>5:(confidence−5)/5) −1.5·(intel_dom/10)
MEKAHIME = +3·close(sass,9) +2.5·close(savagery,8) +2·close(playfulness,9) +2·close(teasing/whiplash,8) +1·close(arrogance,6)
  BONUS +1·(warmth≥6 AND sass high = tsun shell); PENALTIES −1.5·(transparency/ai_edge>5) −1·(intel_dom>5)
NORMALIZE each: clamp≥0, /max-positive-weight, ×10. Report all 4; panel shows dominant + profile.

## Sanity (presets)
canon_pure_rem→REM peaks, Joi 2nd, Cortana~0 (gate fails). extra_sassy→MEKAHIME peaks, Rem/Joi penalized. ai_forward→CORTANA gate opens+peaks + JOI also (warmth/encourage, spine low). soft_tender→REM+JOI both high (the close pair; surface BOTH, don't force one winner).

## Notes
2 GATES matter most: Cortana's multiplicative conf×ai_edge gate (warm-non-AI never reads Cortana); Joi's spine penalty (stops all warm-devoted collapsing onto Joi). Weight ASYMMETRICALLY per §3. MekaHime fingerprint least reliable (pre-release) → treat Amika-affinity as "sass/savagery/whiplash overlay strength", revisit after Sept-2026.
