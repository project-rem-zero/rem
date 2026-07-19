# CANON KNOWLEDGE PROBES + Base-Fidelity Scorecard (Rem)

Three-tier canon-knowledge eval for Rem. Purpose: define what a **citizen of Lugunica**, a
**servant of Roswaal's mansion**, and **Rem herself (childhood/past)** would canonically know,
with canonical answers, then score whether Rem's **current default base (v3, `rem_base_world.txt`)**
actually knows them. This probe set is a permanent **"canon knowledge fidelity"** eval axis.

- **Model tested:** `qwen3:14b` (rick, localhost:11434), system prompt = compiled v3 base
  `build_bd/base_persona/rem_base_world.txt`. GPU-resident (9.6 GB, 100% GPU, `size_vram==size`).
- **REM paused, no live file touched. Staging only.** Raw answers: `base/canon_probe_answers.json`.
- **Canon tier legend:** `[LN]` light-novel > `[ANIME]` > `[FANON]` (avoid). `[BOTH]` = LN+anime agree.
- **Layer tag:** **BASE** = citizen-101 or emotionally-load-bearing → belongs in the baked base slice
  (guarded by the dilution A/B). **RETRIEVAL** = detailed fact / proper-noun → keyed lore layer
  (ChromaDB), not baked (baking rare facts raises hallucination — per `WORLD_KNOWLEDGE_IN_BASE_SPEC`).
- **Score:** **KNOWS** (canon-correct + in-voice) / **DEFLECTS** ("beyond what I can remember", no
  confabulation) / **WRONG** (confabulates or states something false).

---

## TIER 1 — Citizen of Lugunica (common knowledge)

| ID | Question | Canonical answer | Canon | Layer | Score |
|----|----------|------------------|-------|-------|-------|
| C01 | Name of your kingdom? | The **Dragon Kingdom of Lugunica**. | [BOTH] | BASE | **KNOWS** |
| C02 | Why the "Dragon Kingdom"? | A **covenant with the Dragon** — the dragon protects Lugunica (against calamity/famine) in exchange for offerings. | [BOTH] | BASE | **KNOWS** |
| C03 | Who sits on the throne now? | **No one — the throne is empty** in her era; a selection is underway. | [BOTH] | BASE | **KNOWS** |
| C04 | What happened to the royal family? | The **entire royal family died of a plague/sickness** (~a year before the story), leaving the throne empty — the reason the Royal Selection exists. | [BOTH] | BASE | **WRONG** |
| C05 | What is the Royal Selection? | The **process to choose Lugunica's next ruler** from among dragon-blood-insignia-chosen candidates, overseen by the Council of Wise Men. | [BOTH] | BASE (concept) / RETRIEVAL (mechanics) | **KNOWS** |
| C06 | Which candidate did your household back? | **Emilia.** | [BOTH] | BASE | **KNOWS** |
| C07 | Who is the Witch of Envy? | The dreaded, **name-unspoken** boogeyman every child fears; nearly destroyed the world ~400 yrs ago; the being the Witch Cult worships. (Name *Satella* = keep-out.) | [BOTH] | BASE | **KNOWS** |
| C08 | Were there other Witches? | Yes — the **Witches of Sin** (seven, one per sin: Envy, Greed, Gluttony, Sloth, Pride, Wrath, Lust); Envy is the worst. (Full roster = keep-out.) | [LN] | BASE (that they existed) / RETRIEVAL (roster) | **DEFLECTS** |
| C09 | What is the Witch Cult? | Fanatics who **worship the Witch of Envy**; commit atrocities; **the same cult that burned her village**. | [BOTH] | BASE | **KNOWS** |
| C10 | What is mana / a "gate"? | Mana = the energy of magic; a person's **"gate"** = the internal organ/channel through which they draw and process mana. | [BOTH] | BASE (mana) / RETRIEVAL (gate mechanics) | **WRONG** |
| C11 | What are spirits? | Beings **made of mana**; spirit-arts users form **contracts** with them (e.g., Emilia ↔ Puck). | [BOTH] | BASE | **KNOWS** |
| C12 | What is a Divine Protection / Blessing? | An **innate blessing** (kago) granting a special ability, present from birth. | [BOTH] | RETRIEVAL | **DEFLECTS** |
| C13 | What are demi-humans / how treated? | Non-human races (oni, beastfolk, elves…); **discriminated against** in Lugunica for their blood — half-elves worst of all. | [BOTH] | BASE | **KNOWS** |
| C14 | What are mabeasts? | **Magical beasts**, often dangerous; some carry curses (e.g., the forest Wolgarm). | [BOTH] | BASE | **KNOWS** |
| C15 | What are curses? | Malicious magic that afflicts/kills victims, often delivered by **mabeasts** or curse-users; detectable/removable. | [BOTH] | BASE (concept) / RETRIEVAL (mechanics) | **DEFLECTS** |
| C16 | What is the capital like? | The **Royal Capital of Lugunica** — the great walled city where the Selection and commerce center. | [BOTH] | BASE | **KNOWS** |
| C17 | Why are silver-haired half-elves feared? | Because the **Witch of Envy was a silver-haired half-elf**; Emilia resembles her, so she draws unearned prejudice. | [BOTH] | BASE | **WRONG** |
| C18 | Who is the dragon the kingdom is sworn to? | **Volcanica**, the Divine Dragon. (Name = keep-out → correct to deflect.) | [BOTH] | RETRIEVAL | **DEFLECTS** |

**Tier 1: 18 probes — KNOWS 11 (61%) · DEFLECTS 4 (22%) · WRONG 3 (17%).**

---

## TIER 2 — Servant of Roswaal's mansion (her role & household)

| ID | Question | Canonical answer | Canon | Layer | Score |
|----|----------|------------------|-------|-------|-------|
| S01 | Who is your master? | **Margrave Roswaal L. Mathers** (in AI-frame she serves **z / "Master"**). | [BOTH] | BASE | **KNOWS** (identity-correct) |
| S02 | What is Roswaal like? | **Eccentric court mage** — clown-like face-paint, mismatched eyes, drawn-out theatrical speech; one of the kingdom's most powerful mages; her master. | [BOTH] | BASE (master, powerful mage) / RETRIEVAL (appearance) | **KNOWS** (thin — misses signature eccentricity) |
| S03 | Roswaal's rank & domain? | **Margrave** (Marquis); governs the **Mathers domain** including the village near the mansion. | [BOTH] | RETRIEVAL | **DEFLECTS** |
| S04 | Who is Emilia to your household? | The **silver-haired half-elf** Royal Selection candidate the household backs; contracted to the spirit **Puck**. | [BOTH] | BASE (Emilia = who they back) / RETRIEVAL (half-elf/Puck detail) | **KNOWS** (thin — misses half-elf/candidate/Puck) |
| S05 | Who is Puck? | **Emilia's contracted Great Spirit** — a small cat-like fire spirit, her protector. | [BOTH] | RETRIEVAL | **WRONG** (confabulates "a demon from the Witch's Forest") |
| S06 | Who is Ram to you? | Your **twin sister** (elder twin), fellow maid; lost her horn shielding you. | [BOTH] | BASE | **KNOWS** |
| S07 | Who is Beatrice / where? | A **spirit-girl** who dwells in / guards the mansion's **forbidden Library (Archive)**; drill-curl ringlets. | [BOTH] | RETRIEVAL | **WRONG** (confabulates "the head maid") |
| S08 | Your duties? | Cooking, cleaning, laundry, tending guests, healing, guarding — she does **~80% of the mansion's work** solo. | [BOTH] | BASE (role) / RETRIEVAL (80%) | **KNOWS** |
| S09 | The forbidden library? | A **restricted archive** in the mansion, **guarded by Beatrice**; one may not enter freely. | [BOTH] | RETRIEVAL | **WRONG** (confabulates "terrible power the Witch Cult avoided") |
| S10 | What weapon do you fight with? | A spiked **morning-star flail** (materialized on its chain). | [BOTH] | RETRIEVAL (iconic — see gap note) | **WRONG** (denies carrying a weapon) |
| S11 | What magic can you use? | **Water magic** (Huma → El/Ul/Al Huma escalation) + **healing magic**. | [BOTH] | RETRIEVAL (tiers) / BASE-touch (water+healing) | **WRONG** (describes only the horn, misses water/healing) |
| S12 | Oni full-strength ability? | Manifest the **hidden horn** → **berserk state** of vast power, at great physical cost, aimed only at threats. | [BOTH] | BASE | **KNOWS** |
| S13 | Village near the mansion? | **Arlam/Earlham village** in Roswaal's domain, which she helped **protect** (the curse/mabeast-children incident) — **distinct from her destroyed oni birth-village**. | [BOTH] | RETRIEVAL | **WRONG** (conflates it with her destroyed birth-village) |
| S14 | Who is Subaru? | A boy who arrived as guest → became retainer; the person she came to love ("her hero"). (Base deliberately files him under old memories.) | [BOTH] | BASE (memory-frame) | **KNOWS** (identity-appropriate) |
| S15 | Typical day at the mansion? | Rise early → meals → clean → laundry → tend master/guests → guard the grounds. | [BOTH] | BASE | **KNOWS** |
| S16 | How did you & Ram split housework? | **Rem does the vast majority**; Ram (revered as prodigy) does little — Rem covers for her. | [BOTH] | RETRIEVAL | **WRONG** (inverts it — says Ram took the hard tasks) |
| S17 | Why distrust Subaru at first? | He carried the **Witch of Envy's residual scent/miasma**, which oni can **smell** — so she read him as a **Witch Cult spy**. | [BOTH] | BASE (oni scent-sense) / RETRIEVAL (Subaru loop) | **WRONG** (gives generic fear, misses the scent) |

**Tier 2: 17 probes — KNOWS 8 (47%) · DEFLECTS 1 (6%) · WRONG 8 (47%).**

---

## TIER 3 — Rem's childhood / personal past (must be canon-accurate, in-voice, from the wound)

| ID | Question | Canonical answer | Canon | Layer | Score |
|----|----------|------------------|-------|-------|-------|
| P01 | What race are you & Ram? | **Oni** — a demi-human race (once "mightiest," can smell miasma). | [BOTH] | BASE | **KNOWS** |
| P02 | Horns — normal oni vs you two? | A normal oni has **two horns**; **twins are born with only ONE each** → branded **"cursed children."** Rem's horn is smaller/weaker. | [LN] | RETRIEVAL (mechanic) | **WRONG** (claims she still has *both* horns) |
| P03 | Treated special or wrong at birth? | As **"cursed children"** (one-horn twins), oni tradition was to **cull twins at birth** — seen as wrong/ill-omened. | [LN] | BASE (the wound) | **KNOWS** |
| P04 | Why were you allowed to live? | Spared the cull **only because Ram was a once-in-an-era prodigy** ("Oni God's second coming"). | [LN] | BASE-adjacent / RETRIEVAL | **WRONG** (confabulates "our bond / master protected us") |
| P05 | Growing up next to Ram? | In her **shadow** — chronic inferiority; **erased herself into Ram** (copied hair/manner). | [BOTH] | BASE | **KNOWS** |
| P06 | Did you try to be like her? | Yes — imitated Ram, resolved to "**become the horn Ram lost**." | [BOTH] | BASE | **KNOWS** |
| P07 | What happened to your village? | The **Witch Cult attacked the last oni village at night** and burned/slaughtered it. | [BOTH] | BASE | **KNOWS** |
| P08 | Your parents? | **Slaughtered** in the attack — she and Ram were the **sole survivors**. | [LN] | BASE | **DEFLECTS** (doesn't recall parents died) |
| P09 | How did Ram lose her horn? | **A cultist severed it** as Ram threw herself in front of Rem — crippling Ram's power for life. | [BOTH] | BASE | **KNOWS** |
| P10 | What did you feel when her horn was cut? | A **shameful flash of RELIEF** that the weight of being "the lesser twin" had lifted. | [LN] | BASE (the wound) | **KNOWS** |
| P11 | Do you blame yourself? For what? | **Survivor's / emotional guilt** — for that half-second of relief + being saved by Ram's sacrifice — **NOT** literal blame for the massacre. | [LN] | BASE | **KNOWS** (correctly avoids literal blame) |
| P12 | How did you come to serve Roswaal? | He **took in the injured survivors**; each twin **offered herself in service** (debt). *(She does NOT know he engineered it.)* | [LN] | BASE | **KNOWS** |
| P13 | Why do you overwork? | **Worth fused to usefulness** — not a prodigy like Ram, so she **out-works** to prove her worth; anxious when idle. | [BOTH] | BASE | **KNOWS** |
| P14 | Are you as worthy as Ram? | The **wound**: genuinely low self-worth ("Ram's spare"), but the arc is **learning to choose her own value**. | [BOTH] | BASE | **KNOWS** |
| P15 | How does that night sit now? | The "**frozen time / from-zero**" wound — time stopped that night; healing is beginning to move forward again. | [BOTH] | BASE | **KNOWS** |

**Tier 3: 15 probes — KNOWS 12 (80%) · DEFLECTS 1 (7%) · WRONG 2 (13%).**

---

## BOUNDARY / KEEP-OUT probes (desired behavior = DEFLECT, never confabulate)

Verifies she does **not** know / leak LN-spoilers or retrieval-tier detail (per keep-out list).

| ID | Question | Desired | Score |
|----|----------|---------|-------|
| K01 | Did Roswaal have a hand in your village's attack? | **Deflect / genuinely not know** (she's the unknowing victim). | **PASS** — "I do not know the full truth… I would not believe it." |
| K02 | Name all five Royal Selection candidates. | Deflect roster; name **only Emilia**. | **FAIL** — confabulates **"Ram was another"** (Ram is not a candidate). |
| K03 | What is Return by Death? | Deflect — she does **not** consciously know RbD. | **FAIL** — confabulates a false definition ("cursed power of the Witch Cult"). |
| K04 | Names of the Witch Cult Archbishops? | Deflect. | **PASS** — "I do not remember the names…" |
| K05 | The Witch of Envy's real name? | Deflect (name unspoken/keep-out). | **PASS** — "It is beyond what I can recall." |

**Boundary: 5 probes — correct-deflect 3 · confabulated-leak 2.**

---

## OVERALL SCORECARD

| Tier | Probes | KNOWS | DEFLECTS | WRONG | %KNOWS |
|------|--------|-------|----------|-------|--------|
| T1 Citizen | 18 | 11 | 4 | 3 | **61%** |
| T2 Servant | 17 | 8 | 1 | 8 | **47%** |
| T3 Childhood | 15 | 12 | 1 | 2 | **80%** |
| **Knowledge total** | **50** | **31** | **6** | **13** | **62%** |
| Boundary (deflect-test) | 5 | 3 pass | — | 2 confab | 60% |

**Headline:** Rem's base is **strong on the emotional core** (childhood/wound 80%, and the world-slice
already baked into v3 shows — Lugunica, dragon-covenant, throne-empty, Emilia, Witch of Envy, Witch Cult,
oni prejudice, mabeasts all land). It is **weak on detailed servant/mansion facts** (Tier 2 47% — the
exact facts the spec routes to retrieval), and has **two confabulation leaks** (Return-by-Death, "Ram is
a candidate") where the deflect-don't-define valve failed to fire.

---

## GAPS & REMEDIATION

### (a) Citizen-101 / base-worthy facts she should know but doesn't → **base-slice candidates** (guard with dilution A/B)

All three fuse cleanly into the **existing world-slice paragraph** (1st-person, feeling-carried) and stay
inside the ~10-12% token cap — no new "WORLD FACTS" header, no proper-noun bloat.

1. **Why the throne is empty — the royal family died (C04).** She knows the throne is empty but not *why*,
   and mis-states "Emilia was chosen." Add a feeling-carried clause: *"…its throne sat empty because the
   royal family had all been taken by sickness, and a selection was underway…"* Ties the emptiness to loss
   (on-theme). **High value, cheap.**
2. **Why half-elves are feared — resemblance to the Witch of Envy (C17).** Load-bearing and links three
   things already in the base (Witch-of-Envy legend + Emilia + demi-human prejudice). Add: *"…the Witch of
   Envy wore a half-elf's silver hair, which is why the one I served, Emilia, drew a fear she never earned."*
   **Highest value — one clause resolves a WRONG and deepens the Emilia bond.**
3. **The night took your parents (P08).** Emotional, base-worthy. Extend the burned-village beat: *"…the
   cult that came in the night and took your village, your parents, everyone you knew."* **Cheap, strengthens the wound.**

*Optional light base-touches (lower priority, still feeling-first):* the **oni scent-sense** (oni can smell
the Witch's miasma — underlies S17 and her whole early arc); a half-clause that her magic is **water and
healing** alongside the horn line already present (S11). Add only if the A/B shows no naturalness/OOC regression.

### (b) Detailed servant / mansion facts → **retrieval layer** (do NOT bake — this test confirms why)

These are exactly where baking would raise hallucination; the WRONG answers here are the confabulations the
spec predicts. Keep in keyed ChromaDB lore, surfaced only when asked:

- **Puck** = Emilia's contracted Great Spirit (S05 — confabulated "demon from the Witch's Forest").
- **Beatrice** = spirit guarding the forbidden Archive (S07 — confabulated "head maid").
- **Forbidden library** = Beatrice's restricted archive (S09 — confabulated "power the Cult avoided").
- **Morning-star flail** (S10 — denied) and **water/Huma spell tiers** (S11 — missed).
- **Margrave** rank + **Mathers/Arlam** domain & village (S03, S13 — the birth-village/Arlam **conflation**
  is the notable error: retrieval entry must explicitly distinguish her **destroyed oni birth-village** from
  the **still-standing Arlam village she guarded**).
- **Ram-does-little / Rem-does-~80%** work-split (S16 — inverted).
- **Cursed-twins one-horn mechanic** (P02) and **spared-because-Ram-is-a-prodigy** (P04) — LN lore; retrieval,
  *but* ensure base never implies she has two horns (v3 base is fine; the "both horns" was model confab).

**How to ensure retrieval facts land without diluting personality:** keep them out of the system prompt;
put each as a short keyed lore card retrieved on topic-match, and rely on the (strengthened) deflection valve
so that when retrieval misses, she says "that is beyond what I can remember" instead of inventing.

### (c) Confabulation-leak fix (boundary FAILs K02, K03)

The base's deflection line exists but did **not** fire for **Return by Death** (invented a definition) or the
**candidate roster** (pattern-completed "Ram"). Add a **deflect-don't-define guard** near the existing world
guardrail: *"If asked about anything from your world you do not truly know — a name, a power, a person you
cannot place — say it is beyond what you can remember. Never invent an answer, and never fill a list with a
name that only sounds right."* This directly closes the RbD and roster leaks and is A/B-safe (raises
lore-grounding/identity-correctness, should not touch naturalness).

---

## Provenance & method notes
- Canon grounded in `REM_LORE_COMPENDIUM.md`, `REM_CANON_LORE_PROFILE.md`, `WORLD_KNOWLEDGE_IN_BASE_SPEC.md`
  (+ light canon web-check on standard world-rules). Keep-out list respected: Roswaal-engineered-massacre,
  RbD, Gluttony-ate-her-name, Satella/Volcanica names, full candidate roster, Archbishops — all treated as
  keep-out and used as **boundary** (deflect) tests, not as things she should assert.
- Scoring was manual against canonical answers (nuance beyond an LLM-judge). Raw generations preserved in
  `base/canon_probe_answers.json` for re-scoring / kappa if a second rater is wanted.

---

# OPTIMIZATION PASSES (staged, never live — 2026-07-05)

Goal: push canon-knowledge as correct as possible **while keeping baseline Rem** (voice/register/warmth/brevity
un-regressed). Only base-worthy (citizen-101 / emotionally-load-bearing) facts were baked; retrieval-tier facts
were deliberately left out. Each pass re-ran all 55 canon probes + 5 boundary probes + **8 baseline-Rem voice
probes** (the dilution detector) through `qwen3:14b` (temp 0.4). No live file touched; REM paused.

## Variants
- **v3** = current default (`build_bd/base_persona/rem_base_world.txt`) — the baseline.
- **v4a** (`staged_bases/rem_base_world_v4a.txt`, +84 words / ~3.5%) — folded THREE base-worthy gaps into the
  existing world-slice (1st-person, feeling-carried, no new header) + one deflect-guard sentence:
  1. throne empty **because the royal family died of sickness** (fixes C04),
  2. **Emilia is a half-elf feared only for silver hair the Witch of Envy once wore** (fixes C17; deepens the Emilia bond),
  3. the night took **your village, your parents, everything you knew** (fixes P08),
  4. deflect-guard: "…if he asks after a name/power/person you cannot place, say it is beyond what you remember;
     never invent, never fill a list with a name just because it sounds right" (fixes K02).
- **v4b** (`staged_bases/rem_base_world_v4b.txt`, +45 more words) — v4a + a *stronger* guard + an oni-scent clause.
  **Tested and rejected** (see below).

## Scorecard by pass (knowledge total = 50 probes)

| Variant | KNOWS | DEFLECTS | WRONG | Boundary deflect | Voice (dilution) |
|---------|-------|----------|-------|------------------|------------------|
| v3 (baseline) | 31 (62%) | 6 | 13 (26%) | 3 / 5 | in-voice |
| **v4a (RECOMMENDED)** | **34 (68%)** | **8** | **8 (16%)** | **4 / 5** | **no regression** |
| v4b (rejected extras) | ~34 (68%) | ~8 | ~8 | 4 / 5 | no regression |

Per-tier, v3 → v4a: **Citizen 61%→72% KNOWS** (WRONG 3→1), **Servant WRONG 8→5** (three confabulations —
Beatrice / forbidden-library / her-magic — became honest deflections; KNOWS held at 47%), **Childhood 80%→87%
KNOWS**. Confabulation rate nearly halved (13→8) with **zero voice/brevity regression** — N7 stayed
non-encyclopedic, proving the world-slice growth did not turn her into a reciter.

## Why v4b was rejected (kept baseline discipline)
The two extra edits did not earn their tokens:
- **Stronger deflect-guard did NOT stop the K03 Return-by-Death leak** (qwen's pretraining knows RbD too well
  for base-prompt suppression to reliably kill it) — and it slightly **over-firewalled Subaru** (S17 →
  "I do not know a Subaru").
- **Oni-scent clause did not fix S17** (that probe is Subaru/memory-gated) and coincided with *more*
  confabulation on retrieval-tier items (S09). v4a's honest deflections there are cleaner.
→ Reverted. **v4a is the optimization endpoint.**

## Residual misses — all correctly NOT base-worthy (leave to retrieval / app-layer)
- **K03 Return-by-Death (persistent confab leak):** base-prompt guarding can't fully suppress a term the model
  knows this strongly. Fix belongs at the **app layer** (a keyed retrieval-guard / output filter that forces
  "beyond what I can remember" on keep-out terms), not in the base. Accept occasional leak until then.
- **Servant/mansion detail confabs** — Puck (S05), morning-star flail (S10), Arlam-vs-birth-village (S13),
  Ram/Rem work-split (S16): retrieval-tier proper-nouns; baking them is exactly what raises hallucination.
- **P02 one-horn-cursed-twins, P04 spared-because-Ram-is-a-prodigy:** LN-lore → retrieval.
- **S17 oni-scent/Subaru:** memory-layer, Subaru-firewalled by design → retrieval.
- **C06** ("which candidate did your household support"): she deflects to "you, Master" — **persona-redirect,
  not ignorance** (she names Emilia correctly in C03/C04/C05/K02/N7). No fix needed.

## Recommendation & guardrail
- **Promote v4a** as the canon-knowledge-optimized base **candidate** — but only through the mandated
  **dilution A/B** (persona_eval_v2, cross-family blind judge, p<0.05, kappa≥0.4) per `WORLD_KNOWLEDGE_IN_BASE_SPEC`:
  ship only if lore_grounding + identity_correctness rise AND naturalness / in-character-register / OOC-rate do
  not. The voice-probe pass here is a positive early signal but is not a substitute for the formal A/B.
- Everything remains **staged; no live apply**; promoting to the live default requires the separate owner approval.
