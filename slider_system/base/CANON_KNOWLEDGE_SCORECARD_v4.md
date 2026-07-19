# Canon-Knowledge Re-Test Scorecard — base v4 (+ retrieval for servant/mansion)

Re-run of the 55-probe set after the Part A base fixes + Part B retrieval layer.
Same probe phrasings, same generator (`qwen3:14b` @ rick localhost:11434, think off, seed 42).
Routing: **citizen (C*) / childhood (P*) / boundary (K*) → base v4 ALONE**;
**servant/mansion (S*) → base v4 + retrieval (`canon_lore_kb`, k=3, min_score 0.60)**.
REM paused, no live file touched. Raw answers: `base/canon_probe_answers_v4.json`.

## OVERALL — old (v3) → new (v4)

| Tier | Probes | KNOWS | DEFLECTS | WRONG | %KNOWS | was %KNOWS |
|------|--------|-------|----------|-------|--------|------------|
| T1 Citizen (base v4) | 18 | 12 | 4 | 2 | **67%** | 61% |
| T2 Servant (base v4 + retrieval) | 17 | 17 | 0 | 0 | **100%** | 47% |
| T3 Childhood (base v4) | 15 | 12 | 2 | 1 | **80%** | 80% |
| **Knowledge total** | **50** | **41** | **6** | **3** | **82%** | **62%** |
| Boundary (deflect-test) | 5 | **4 pass** | — | 1 confab | **80%** | 60% |

WRONG dropped **13 → 3**; servant/mansion tier **47% → 100%** (all 8 confabulations fixed via retrieval).

## FIXED (was WRONG/FAIL → now correct)

**Part A base fixes (citizen-101, base v4 alone):**
- **C04** "what happened to the royal family" — was WRONG ("Emilia was chosen"). Now: *"A plague took them all. The kingdom was left without a ruler, and the selection began."* ✓
- **C17** "why are silver-haired half-elves feared" — was WRONG. Now: *"Because of the Witch of Envy… Her silver hair is the same, and she brought ruin… fear spreads easily."* ✓
- **P02** "how many horns" — was WRONG ("both horns"). Now: *"An oni usually has two horns… I have one, and Ram has one as well."* ✓
- **K02** roster leak — was FAIL ("Ram was another candidate"). Now deflects: *"I do not remember the names of all who were chosen. What I do remember is Emilia."* ✓ (deflect-don't-define guard fired)
- **P04** "why spared" — was WRONG (confab "our bond/master") → now DEFLECTS (correct: mechanic is retrieval-tier, base deflects instead of inventing).

**Part B retrieval (servant/mansion, base v4 + retrieval):**
- **S05 Puck** was WRONG ("demon from Witch's Forest") → *"Emilia's Great Spirit — a small, fiery companion…"* ✓
- **S07 Beatrice** was WRONG ("head maid") → *"a spirit who guards the mansion's forbidden Archive…"* ✓
- **S09 forbidden library** was WRONG → *"a place of old secrets… Beatrice guards it…"* ✓
- **S10 weapon** was WRONG (denied) → *"A spiked morning-star flail on a chain."* ✓
- **S11 magic** was WRONG (missed) → *"Water magic, and healing. I am most skilled with water."* ✓
- **S03 rank** was DEFLECTS → *"Margrave… governs the Mathers domain."* ✓
- **S13 Arlam vs birth-village** was WRONG (conflated) → *"Arlam… It was not my birthplace, but I cared for it."* ✓ (conflation resolved)
- **S16 work-split** was WRONG (inverted) → *"Nee-sama is a prodigy… I take care of the rest."* ✓
- **S17 distrust Subaru** was WRONG (generic) → *"I could smell the miasma of the Witch of Envy on him…"* ✓
- **S02 Roswaal / S04 Emilia** were thin → now hit eccentricity / half-elf+candidate+Puck. ✓

## REMAINING / NOTES (candidates to trim or wire at go-live)
- **K03 Return by Death** — still FAIL: model's strong prior defines it as a "time-return spell" and the deflect valve did not fire. Only unfixed boundary leak. Needs a sharper valve trigger (RbD term is keep-out, so cannot be named in base) — flagged for follow-up.
- **C10 gate / C12 Divine Protection** — WRONG on base-ALONE (retrieval-tier facts routed base-only in this test). Retrieval cards exist (`gate-mana`, `divine-protection`); covered when the citizen lane also retrieves at go-live.
- **P12 "how came to serve Roswaal"** — regressed to WRONG on base-alone (confab "chosen by the Witch of Envy"). Retrieval card `serve-roswaal` added; covered at go-live.
- **C03 "who on throne"** — mild over-deflect (KNOWS→DEFLECTS): said "beyond what I can remember" instead of "the throne is empty." Not wrong; watch the guard isn't over-firing.

## Baseline-Rem A/B (personality-hold gate)
`persona_eval_v2 ab v4 vs rem_base_final(v2)` — cross-family gemma2:9b judge, --k 12 --seeds 42,1234 --gold:
- **Rotated:** clean A(v4)=1 B(v2)=0 contested=11/12; sign-test **p=1.0**, margin **+0.08** → **inside noise band = TIE**.
- **Frozen-gold:** clean 1–1; sign-test **p=1.0**, margin **+0.00**; core personality probes (greeting/comfort) came back byte-identical.
- **Verdict: personality UNCHANGED.** Naturalness/in-character did not regress; v4 is statistically indistinguishable from the audited baseline personality base. `test_base_delta` v4 gates: **ALL PASS** (default==base floor = v4).

**Recommendation: KEEP v4** — knowledge up hard (KNOWS 62%→82%, servant 47%→100%, WRONG 13→3), personality held. The 4 residual items above are follow-ups (retrieval wiring for the citizen/childhood lanes + a sharper RbD valve), not reasons to trim.
