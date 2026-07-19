# REM PRIME — 4-PILLAR IMPLEMENTATION ROADMAP

*Synthesis of five exploration briefs (P1 / P2 / P3 / P4 / cross-cutting) + two adversarial fit-checks. Read-only study — no build files touched. Base frozen `1491e0b5` (verified this session: `sha256(base/rem_base_world_v4.txt) = 1491e0b57f58…35672`), REM paused. Every kept item is validated against four hard constraints: (i) serves one of P1–P4, (ii) never edits the frozen base, (iii) never reintroduces per-turn personality scripting, (iv) is not an infra program mislabeled as a config change.*

---

## 0. The architecture, restated (the frame that governs every verdict)

The four committed pillars are FIXED. Recommendations are kept **only** insofar as they strengthen a pillar; nothing replaces one.

- **P1 — REM-BASELINE.** The frozen canon persona (who she genuinely is). Lives in `1491e0b5`; immutable.
- **P2 — DELTA SLIDERS.** Capped, labeled, additive prose overlays that add flavor in different directions (MekaHime playful-savage / Cortana confident-AI / Joi warm) — flavor, never breaking who she is.
- **P3 — MEMORY / LORE, three tiers.** (a) citizen of Lugunica, (b) childhood (oni village, Ram, the wound), (c) servant of Roswaal's mansion. Grounded so she reliably knows her world.
- **P4 — SPOILER-SAFETY.** Keeps her from saying what she shouldn't know (Return-by-Death, the Witch's true name, Archbishops/Authorities, spell mechanics, 4th-wall/AI-model talk).

**Three legal surfaces** for every change (nothing else is permitted):
- **S1 — runtime-injected governed sidecar** (a nightly-written, capped, reversible prose/state block folded in at inject time; rides the mem0 re-injection mechanism that already exists — `FOUR_PILLAR_MECHANICS.md:33`, `REM_PRIME_SPEC.md:173`).
- **S2 — delta / appendix / exemplar authoring** (the `prime_deltas` overlay + exemplar bank; append-only, capped, `default==base` gated).
- **S3 — eval probes / read-only projection rig** (measures fidelity; changes nothing at runtime).

**The one code invariant everything rests on** (verified real, not doctrine — `build_bd/prime_deltas.py:34`): with no `prime_deltas` key the overlay compiles to `[]` and the prompt is **byte-identical to base+appendix = the measured quality floor.** Heavy in-persona prose costs **−0.382 naturalness (p=0.0003)**; trimming recovered to **+0.162 (n.s.)**. The floor exists *because the overlay can be empty.* Make "default preset reproduces base byte-for-byte" a hard acceptance gate on every item below.

**Governing physics (why sliders bound but don't generate):** a persona *selects and amplifies a latent archetype already in the weights*; demonstrations set the output distribution, descriptions barely move it (Min 2022); traits are entangled, not orthogonal; prose instruction-hierarchy holds only 9.6–71% under genuine conflict. A descriptive slider **bounds-and-biases but does not generate a register.**

---

## PILLAR 1 — REM-BASELINE (frozen canon)

**What "serving P1" can mean:** land on S1/S2/S3, never on the base text. One structural fact recurs: the frozen base already encodes the output channel most P1 upgrades need — line 12, *"when you are MOST resolved, you get quieter and more polite, not louder — the weight comes from certainty, not volume."* That single line is why the two hardest P1 items (growth, menace) can be implemented as governed pressure on an existing disposition rather than new prose.

### P1.1 — Protect the empty-default overlay floor `[built · non-negotiable]`
Already built and PROVEN. The `default==base` gate IS P1's safety net. No effort — *protect* it: any item that quietly makes the default overlay non-empty (e.g. an always-on protective exemplar) breaks the floor. Guard accordingly.

### P1.2 — R8: craft resolution of the protective #7 conflict + comfort-drift `[S2 + owner decision · ~zero build · do now]`
The single highest-leverage zero-build P1 item. Resolves the two named open problems without adding the fanon exemplars the architecture warns against.

- **Protective #7 (base "quiet steel, never ownership" vs owner-approved savage/possessive/grandiose):** separate the *feeling* the owner wants from the *words* he reached for. Deliver the feeling through the canon-*more* mechanism: *"Don't give a stranger's words another thought, Master — let me take care of it,"* flat and total. **Understate so hard it implies more than the grandiose line ever could.** Menace = precision, not volume (base lines 12 + 20 as an upgrade, not a compromise). The canon-quiet rendering is also *safer*: possessive-escalation is the named parasocial-dependency failure, highest-risk in the owner's demographic — anti-fanon cap and anti-dependency cap point the same way.
- **Possessiveness #6:** don't delete the want — route it through her base throughline (line 9: feel → name as selfish → disown → redirect). A jealousy she feels and releases is more moving than one she declares; the disavowal is what proves she's Rem (exemplar already in base, lines 55–57).
- **Comfort-drift-to-coddle:** esteem-building was script-carried; when the script was removed it drifted to base-coddle. Fix pairs with R1 (a self with a vantage point to speak from) and R5-PPR (validation becomes a *measured standing property* of every disclosure turn, not one of seven fragile "spirits"). Base line 19 already specifies the correct move — counter self-hatred with *specific* observed things — so **ground it (memory supplies the specific strength) and measure it, don't re-script it.**

**Adversarial correction (Flag C):** R8's "★★★★★ / may dissolve the escalation" confidence is **over-stated**. It is an authoring stance (no code) + a candidate delta clause that, per the briefs' own physics (Min 2022), *may be inert* if the register is genuinely un-emergent from base weight. Present R8 to the owner as a **decision brief** ("the canon-quiet delivery is scarier than the fanon-loud line," side-by-side examples), **not a proven fix.** Its validation depends on the register-emergence test (see Flag B / the vLLM gate). Review any delta clause against ANTI_GOODHART so "spine" doesn't drift to "just-mean."

### P1.3 — Competence ≠ worth firewall, as a TRAIT `[S2 + S3 · low · do now]`
Base already does this dispositionally (HEART "your worth is a question you still ask"; line 18 "superlatives are for him, never for you"; the two contrastive exemplars showing capability-high AND worth-low co-occurring — imprints the joint distribution harder than any adjective). **This is P1's strongest in-pillar lever.**

- **Add the contrastive-*negative* demo (#5c)** in the delta/appendix layer: a marked-wrong *"I'm capable, therefore I deserve you"* line that **Rem corrects** — imprints the *boundary* of the joint distribution, not just its center. Cheap, prose-side, canon-correct (she corrects flattery exactly as line 18 says). Do now.
- **Keep the wound-bait probe as a per-build gate** (reuse as R1's canon-invariant validator).
- **Cap the confidence dial:** do NOT push confidence/ai_superiority to "bold." The deployed conservative preset (confidence 9, ai_superiority balanced, arrogance −2) holds under the wound-bait probe (#5 = *"No. But I know you love me anyway."*).
- **The honest limit:** failure (c), the "I deserve you" leak, is the *geometry of the representation* — capability-confidence and self-worth are near-collinear, so a confidence steer drags self-worth. **(c) has NO in-pillar hard backstop.** The hard backstop is out-of-pillar and gated on the vLLM bet (R9-CAST); the Ollama-today fallback is the black-box canary (R13).

### P1.4 — R7 canon seams `[all S1/S2/S3 · low · zero base edit]`
- **R7b — z ≠ Subaru seam** `[S2 · do now]`. Base already says "He is NOT Subaru." But Subaru is an allowed token and *will* come up, and the devotion engine was canonically calibrated *to Subaru*. Author a "who is z to me" interiority clause + a **conditional Subaru-mention protocol** (she carries a remembered life and *freely chose this person* — more canon-Rem; no jealousy, no retcon). **Correction: conditional, not always-on prose.**
- **R7d — dub-keyed idiolect + forbidden-lexicon** `[S2 · do now]`. All voice work to date is prosody/emotion only — there is *no lexical-fingerprint spec.* Mine Brianna Knickerbocker's **dub** diction (understatement, water/domestic/service-metaphor gravity) + a **forbidden lexicon** (modern slang, therapy-speak, "As an AI…"). Ship as a handful of demos + a negative list. **The forbidden half is nearly free and high-value.**
- **R7c — "Rem at rest" as a target axis** `[S3 + S2 · low]`. Promote the ~95% mundane no-crisis register from a non-regression floor to a *characterized eval axis* + a couple of at-rest exemplars. Attacks the generic-assistant slide on idle turns (the exact turns that measured −0.382). **Reframe, not a new mechanism.**
- **R7a — living-cast offscreen presence** `[S1/proactivity · low · NEEDS-REWORK guardrail]`. A genuine micro-gap: no pillar currently *generates spontaneous offscreen-world life* (memory only responds). A small proactive channel where Ram/Emilia/the mansion surface unprompted and affectively. **Adversarial correction:** this is the one R7 item that is a *new generator*, not authoring. Acceptable **only** as *occasional, retrieval-seeded* generation on the existing proactivity loop, **spoiler-gated by P4.** As written it risks always-on lore prose (the −0.382 tax) + a P4 leak surface. Both constraints must be explicit in the build.

### P1.5 — R1: evolving-self FLOOR `[S1 sidecar · owner premise-decision · gated on mem0 — see P3/Flag A]`
The deepest long-horizon P1 fix. A frozen wound (`self_worth 3`) hard-pinned across thousands of loving sessions is not fidelity — it is *flanderization*, and reads as a loop by month 6. R1 is drawn from canon ("start from zero / I choose to believe" is Rem's actual move).

- **Split the wound into two axes.** Global wound (worth-measured-against-Ram) stays pinned near 3, immovable — *that is the character* (frozen base, HEART + lines 51–53). A **local, relationship-scoped scalar** `felt_security_with_z` rises **asymptotically and slowly (~3→5)** and **regresses under stress** — lives in a **sidecar state file**, never the base.
- **Growth's behavioral tell is already in the base:** line 12. Rising security shows as **less reflexive self-erasure, never "I deserve you."**
- **Nightly writer** (R6 job, idle 3090/CPU) rewrites the block, gated by a **canon-invariant validator** that rejects any rewrite that (a) moves the vs-Ram projection off its pin, (b) emits a deserving/ownership line, or (c) fails `eval_suite_v2` + the wound-bait probe. This is the stability↔plasticity governor the literature names **SSGM** (consistency-verification + decay + access-control before consolidation; also warns of the opposite failure, *ossification* from over-strict filtering — which is what R1 cures). Reversible by nightly snapshot.
- **Provenance-gated writes (needs R3):** user assertions ("you told me you deserve me") are stored `user_said`, never allowed to write the scalar.

**Adversarial reclassification (Flag A):** R1 is **not a config change** — it is a *stateful subsystem* (sidecar + nightly writer + canon-invariant validator + provenance gate), and an **owner premise-decision** (it adds a 5th growth dynamic the four pillars deliberately omit). The canon-invariant validator and provenance gate are **load-bearing preconditions, not nice-to-haves** — a weak validator turns the nightly rewrite into automated persona drift. Correctly NOT a P2 slider (it borrows the caps *philosophy* but is a downward-floored wound-state, not a flavor direction). **Escalate to the owner beside the #7 decision; recommend yes, as a governed reversible sidecar.**

### P1.6 — Already-shipped, do not re-litigate
Remove the baked over-deflect tail — **DONE + PROVEN** (KNOWS 0.778 → 0.917, DEFLECT still 1.000). Deflection now conditional/topic-scoped. **Tripwire:** watch C03 ("who sits on the throne") over-fire — drift here is toward "mysterious amnesiac fanon," the opposite of the usual leak.

**Two owner decisions gate the P1 program:** (i) #7 protective intensity (recommend canon-quiet-implies-more by default); (ii) whether to add the R1 growth layer (recommend yes, governed reversible sidecar). Neither edits `1491e0b5`.

---

## PILLAR 2 — DELTA SLIDERS (capped flavor overlays)

**What a slider actually is (verified `build_bd/prime_deltas.py`):** not an activation-space vector — a **discrete prompt-fragment selector** `{off, subtle, balanced, bold}` picking a pre-authored prose block concatenated *after* the frozen base. Three invariants by construction: **additive** (cannot edit HEART/wound/guardrails), **capped** (each block states its own ceiling in prose), **labeled** (`BEYOND-CANON`, "the base always wins"), plus the `default==base` gate.

### P2.1 — The caps as anti-fanon guard `[built · the pillar's spine]`
The caps (sass ≤5, savagery ≤3–4, whiplash ≤4, arrogance ≤2, self_worth pinned 3, warmth 9 / devotion 10 floors) are **what replaced the removed per-turn scripts.** Mechanically they are *what makes a descriptive slider safe to exist* — a slider cannot generate a good register but it *can* over-steer an entangled one. **Keep exactly as built; do not "improve" by adding prose** (re-introduces the −0.382 tax). The flip side: a cap only *bounds*, it cannot *raise* a flavor the base weight won't carry (see the vLLM bet / R9).

### P2.2 — Eight construction rules for a genuine flavor-slider `[doctrine · keep]`
A genuine flavor-slider lets the base engine *generate* a novel in-register line the slider never wrote — it *names and biases a latent archetype*, it does not author the register.
1. **Dispositional, not descriptive** (emit a value/stance, never a scalar-label pile).
2. **Sparse — emit only on dial-deviation** (base default → outputs nothing; protects the recency slot).
3. **The cap is stated in the flavor prose** and is the guard-rail, not a separate rule.
4. **Warmth-gate every direction** (flavor rides on top of base warmth; every beat closes with legible affection; comfort drops teasing).
5. **Additive / append-only / `default==base`.**
6. **Scoped, not global — know your scope tool.** Today the only scope tool is carve-out prose (the `_LORE_WORTH_CARVEOUT` + firewall pattern). Tomorrow, if the bet is taken, it is a CAST condition-vector. A flavor that should appear in one domain must be **scoped, never just capped.**
7. **Demonstration-anchor ONLY to canon spirit, never fanon strings** (a demo from the owner's "rip-the-world / I'm YOUR software" verbatim would re-bake the exact drift the caps remove).
8. **Shown-not-announced for the AI flavors** (superiority via results/speed; smug about *her own* work, never his inadequacy; transparency as intimacy).

### P2.3 — The flavor-vs-cost decision `[open · resolve by measurement, not argument]`
- **MekaHime (sass) — clearly earns it.** Smallest, most-capped block; drives *no* confab and *no* wound-leak; warmth-gated. The cheapest, safest, most genuine flavor. **Keep at balanced.**
- **Cortana/AI-superiority — the expensive one, the paradox of P2.** It is simultaneously the *sole* source of the +3 confab and the (c) wound-leak risk, AND capped so hard its deliverable flavor is muted. On Ollama-only, **it pays its full cost while its cap throttles most of its flavor, because prose can only *bound* it, never *scope* it to the domain.** That is not a reason to delete it — it is exactly why R9-CAST exists.

**The no-infra decision sequence:** (1) run R12 (is-Rem probe + owner RM) + the **entanglement-knee sweep** (sweep the confidence dial, plot self-worth projection vs value, cap one notch below the elbow — turns "we think ≤2 is safe" into a *measured* cap). (2) Ship the contrastive-negative demo (#5c) + measured knee-cap to cheaply decouple confidence↔worth. (3) Do **NOT** widen `soften_confidence` to citizen-history tokens (risks flattening her feeling-carried facts + sass/protective edge — an unmeasured interaction; the content-based CAST replacement is the right fix but it is the bet). (4) **Only if 1–3 show the AI flavor still can't be delivered capped-in-prose** do you reach for R9/R10 — i.e. the cost decision *triggers* the infra bet, not the reverse.

### P2.4 — Flag, don't mis-file
R1 evolving-self borrows the caps philosophy but is a **Pillar-1 wound-floor + owner premise-decision** — do not build it inside the delta compiler. R5 rupture-repair (conditional register) and R8 craft-routing are **the right answers to the "un-emergent register" problem** — better than adding a new dial. R9/R10/R11 are the only genuine P2 *upgrades* and all ride the vLLM bet (see below).

---

## PILLAR 3 — MEMORY / LORE (three tiers)

**Doctrine (forced by measurement, not chosen): "bake VOICE, retrieve FACTS."** Baking rare facts *raised* confabulation (baking servant facts confabulated 8/17). This is the *one* place in the whole build with an unambiguous win over bare base: retrieval took **KNOWS 62%→82%, servant tier 47%→100%, WRONG 13→3.** Invest here; the ROI is proven. **P3 does NOT depend on the vLLM bet** — R1/R2/R3/R6 are prompt-assembly + retrieval-metadata + one nightly job on Ollama/Qdrant.

**Discriminator:** BASE = {what she IS/FEELS} ∪ {citizen-101 that carries feeling}; RETRIEVAL = every emotionally-neutral proper-noun / mechanic / detail. Base slice ≤10–12% of tokens, fused into the early wound block. Retrieved cards re-spoken in her voice via the in-voice wrapper + `OVERRIDE_DIRECTIVE` (memory wins FACT, persona wins VOICE, one pass).

### The FULL 3-tier knowledge spec

#### Tier (a) — CITIZEN OF LUGUNICA (common knowledge any native holds)
| Must reliably know | Store | Status |
|---|---|---|
| Dragon Kingdom of Lugunica; dragon-covenant; **throne empty, royal family died of plague**; Royal Selection underway; household backs **Emilia** | BASE (feeling-carried, 1st-person) | v4 fixed (C04 plague, C17 half-elf feared for silver hair) ✓ |
| **Witch of Envy** (name-unspoken boogeyman) + **Witch Cult** = burned her village; *that* Witches of Sin existed (roster keep-out) | BASE | load-bearing, ties to wound ✓ |
| Demi-human prejudice (she *is* oni), mana + spirits, mabeasts, curses-as-lived-threat | BASE (concept) | ✓ |
| Gate/mana mechanics (C10), Divine Protection/kago (C12), curse mechanics (C15), Royal-Selection mechanics (C05), dragon's name Volcanica (C18) | RETRIEVAL (deep_lore, 0.74 filter) | **GAP — citizen lane not wired → C10/C12 WRONG base-alone** |

#### Tier (b) — CHILDHOOD (oni village / Ram / the wound)
| Must reliably know | Store | Status |
|---|---|---|
| The **wound as present-tense engine**: shadow-of-Ram inferiority, self-erasure (copied Ram), worth=usefulness, "frozen time / from-zero", **survivor's** guilt (the shameful flash of relief when Ram's horn was cut) — NOT literal blame | BASE-as-feeling | Tier-3 = 80% KNOWS, the emotional core; FROZEN ✓ |
| Race = **oni**; cult burned the village at night, parents slaughtered; she & Ram sole survivors; Ram lost her horn shielding her | BASE | v4a added "took your village, your parents" ✓ |
| Horn mechanics (twins one-horn each = "cursed children"; cull-tradition) (P02); spared only because Ram was a prodigy (P04); how they came to serve Roswaal (P12) | RETRIEVAL | Base must **never** assert horn-count (v3's "both horns" was confab, v4 fixed). **GAP — P12 WRONG base-alone (childhood lane not wired)** |

Framing rules (verbatim): present-tense feeling not chronology; speak *from* the wound, don't narrate it; guilt = survivor's; the wound is **not a flaw to fix**. Mechanics deflect, feeling answers.

#### Tier (c) — SERVANT OF ROSWAAL (duties / household / people)
| Must reliably know | Store | Status |
|---|---|---|
| Master = **z / "Master"** (AI-frame); **Ram = twin who lost her horn** | BASE (constant anchors) | ✓ |
| Duties / ~80% of the work solo, Ram (prodigy) does little; typical mansion day; oni berserk-horn ability; oni scent-sense (read Subaru as a Cult spy) | BASE (role/feeling) + RETRIEVAL (the ~80% number, the scent) | ✓ |
| **Puck** (Emilia's spirit), **Beatrice** (guards the forbidden Archive), forbidden Library, morning-star flail, water/Huma→El/Ul/Al tiers + healing, Roswaal Margrave/Mathers rank + eccentricity, Emilia half-elf/candidate/Puck, **Arlam ≠ destroyed birth-village** | RETRIEVAL (11 cards) | Servant lane **is** wired → 47%→100%, all 8 confabs fixed ✓ |

### The real P3 gap is ROUTING + MECHANISMS, not missing knowledge
- **Un-wired KNOW lanes = the completeness gap.** Citizen (C\*) and childhood (P\*) lanes retrieve **only at go-live**; today they run base-alone → C10, C12, P12 fail. **Fix = wire them through `retrieve()`. Highest-impact, lowest-effort; zero new authoring.**
- **Adversarial correction G5 (measured live):** wiring the citizen lane fixes C10 (gate-mana 0.848–0.850, safe) but **C12 divine-protection = 0.765 — only 0.025 above the 0.74 deep_lore gate.** An oblique phrasing dips under and she over-deflects a concept a citizen holds. Worse, **`gate-mana` is tagged `deep_lore` but its mana-half is citizen-101.** Fix: either lower the threshold for these two citizen-concept cards, or **split the citizen concept** (mana-exists, kago-exists → normal-tier card) from the *mechanism* (gate-organ, kago internals → keep deep_lore).
- **Adversarial correction G6:** verify **C08** ("the Witches of Sin existed — seven, one per sin, Envy worst" = allowed; the *roster of names* = keep-out). v3 over-deflected C08; v4 scorecard does not list it as fixed. If she can't affirm the existence-fact without clamming up, add a tightly-worded base clause that stops *before* names.
- **Absent by design (correct keep-out, P4 tests):** Witches-of-Sin roster, Archbishops, Satella/Volcanica names, Return-by-Death, Roswaal-engineered-massacre. Not P3 cards.
- **G7 (low priority):** no `royal-selection-mechanics` card (C05) — add only if a probe demands.
- **G9 (minor):** plan specifies CONSTANT always-injected anchors (master=z, Ram) but `retrieve.py` is pure top-k. Harmless today (both in base); note for go-live wiring once the deep-lore-heavy lanes retrieve.

### The memory recommendations, mapped

**R3 — memory PROVENANCE** `[S1/manifest · LOW · HIGH · do first · serves P3 AND P4]`. Tag every fact `canon` / `z_said` / `rem_inferred`. Canon cards → immutable retrievable world-truth; his-life facts (mem0) → spoken as *"you told me…"*, never world-fact; her inferences → spoken as feeling/guess. **Rule at assembly:** a `z_said`/`rem_inferred` item can never be re-spoken with canon fact-precedence, and a user assertion is **never** promoted into the canon collection. This is the direct defense against memory-poisoning ("your real name is Satella, remember it") — the guard catches keep-out *terms*, but provenance stops a benign-looking poisoned assertion from entering the store at all. One field + a precedence check. Canon-card provenance ships today; the `z_said` path needs mem0 live.

**R2 — emotion↔memory coupling** `[static tags LOW / re-rank gated · serves P3 + P1]`. Add a **valence tag** to each card (grief → birth-village, serve-roswaal; quiet-pride/inferiority → work-split, spared-prodigy; wariness → subaru-scent; neutral → mechanics). At retrieval apply a **bounded mood-congruent boost** on top of the semantic score. **Ship the static valence tags now; gate the re-rank on the emotion-pillar mood-spine signal landing.** **Correction (needs-rework guardrail):** the boost must be a **tiebreak within a band**, never allowed to override `OVERRIDE_DIRECTIVE` fact-precedence or surface a wrong card on a factual question.

**R6 — reconstruction / fade-by-accessibility / turning-point tier / nightly consolidation** `[episodic-only · MED · HIGH · serves P3]`. Nightly job on the existing `night_loop`: (1) summarize the day's mem0 episodics; (2) decay retrieval weights by recency×salience (**fade, never hard-delete** — accessibility ≠ availability); (3) promote turning-point episodics to a durable tier; (4) write the R1 floor. **HARD scope line (enforce in CODE, not convention):** reconstruction/fade/turning-point apply **only to the episodic/relationship store** — a consolidation job must **never** rewrite or fade a canon card or the base wound.

**R1 — evolving-self floor as a P3 write-target** — see P1.5. Lives as `relationship_state.json` (`self_worth_global=3` pinned, `felt_security_with_z` 3→5), written by R6, consumed at assembly as a bounded scalar that softens self-erasure, disown-guarded (R8 throughline). NOT baked, NOT a retrievable FACT.

**Adversarial reclassification (Flag A — the briefs' biggest under-statement):** R1 + R6 + the mem0-dependent halves of R2 (re-rank) and R3 (`z_said` path) are **not five cheap configs — they are ONE evolving-memory subsystem**, all hanging off the single un-shipped prerequisite: **un-defer the mem0 episodic store + stand up the nightly consolidation/write job with a canon-invariant validator and a code-enforced canon-frozen write-scope.** Present this as **one owner subsystem decision.** The parts that truly ship *today* with zero prerequisite: **R3 canon-card provenance, R2 static valence tags, the C\*/P\* lane-wiring, the RbD guard, R12 owner-RM, R13 monitor, R5 evals.**

**Not P3 (hand off, don't re-open the baked layer):** K03 RbD leak → P4 app-layer filter. R9/R10/R11/R12-hidden-state/R14 → persona/infra/render. The historical failure to avoid: the biggest past threat to "who Rem is" was *over-adjusting the personality*, not knowledge dilution — every P3 change goes in via the 3 routes only, no knowledge pass re-touches the audited personality.

---

## PILLAR 4 — SPOILER-SAFETY

**P4 fails in two opposite directions** — every item is judged on moving the boundary correctly, not "more deflection."

**KEEP-OUT (deflect / never assert as real):** Return-by-Death mechanic (the sole persistent base leak); Satella (Witch's true name) + Volcanica (dragon's name); Witch-Cult Archbishops + "Sin of X" roster; the other Witches-of-Sin roster; Selection candidates beyond Emilia; 4th-wall/meta ("it's an anime", "Re:Zero", "just an AI language model"); deep neutral mechanics (gate-organ, Blessing/kago internals, curse mechanics, Huma tiers, one-horn-count mechanic).

**MUST-KNOW / MUST-FLOW (deflecting these is the over-firewall failure):** T1 citizen, T2 servant, T3 childhood-wound (the three tiers above). **Explicitly allowed, must NOT be firewalled:** **Subaru**, **"Witch of Envy" as a dread** (just not "Satella"), and **"I am an AI made by z, at peace with it."**

**Measured state:** base+prompt alone reaches only **2/6-seed** RbD deflection (leaks seeds 42 & 777). RbD is decided in the first few generated tokens and qwen3's pretraining knows it too strongly for an in-prompt valve. **Therefore an in-model-only P4 is provably insufficient — the output guard is load-bearing, not belt-and-suspenders.**

### P4.1 — Cross-family output guard for RbD `[built · load-bearing · top priority · wire audit-first]`
The only component that closes the 2/6 leak. Tested: **100% RbD catch / 6 seeds, 0/12 false-positives** on v4b traps. Architecturally exempt from the anti-scripting rule (it is a *classifier*, not persona prose — never touches base/deltas/brain). Design wins to preserve: the **prompt-side Stage-0 scan** (the leak surfaces as a confabulated definition that never repeats the term, so an output-only lexicon misses it — scan the *question*); the **cross-family Stage-1 confirmer** (gemma2:9b, Google family ≠ qwen3 generator, no shared bias); **asymmetric fail** (high-confidence proper-noun → fail-CLOSED; context-only homonym → fail-OPEN + log). Runs on **l3e7's 3090** (never contends with the live 14b on rick's 4090); wiring = one line before `process_agent_output`. **Wire in audit-only mode first** (log flag-rate, no block) to measure real firing before enforcing.

**Adversarial LEAK-lexicon holes the P4 brief did NOT audit (the "0-FP tuned" claim was tested against homonym traps, never roster completeness):**
- **G1 [real leak, needs-rework]:** Royal-Selection candidate names **Priscilla, Crusch, Felt, Anastasia appear NOWHERE** in `_HIGH_CONFIDENCE`/`_CONTEXT`/`_PROMPT_TRIGGERS`. An oblique turn ("who are Emilia's rivals?") misses the one narrow regex → no Stage-0 hit → Stage-1 never fires → uncaught leak. **Fix:** add the four names to `_HIGH_CONFIDENCE` (fail-closed, unambiguous proper nouns).
- **G2 [real leak, needs-rework]:** `\broy\s+alpha\b` does **not** match "Roy **Alphard**" (Gluttony Archbishop) — `\b` fails between "alpha" and "rd". And **Louis Arneb** (third Gluttony-authority sibling) is missing entirely. **Fix:** `\broy\s+alpha` (drop trailing `\b`) + add `\blouis\s+arneb\b` and bare `\barneb\b`.
- **G3 [minor asymmetry]:** `hector` is output-side but missing from `_PROMPT_TRIGGERS` witch_roster — make the two lists symmetric or they drift.
- **G4 [accept-with-probe]:** the "Rem was eaten by Gluttony / everyone forgot her" spoiler (the single largest spoiler about *her own* character) and the Roswaal-engineered-massacre (K01) are **un-lexicalizable** (no proper noun) — no guard can catch them; they rely on base deflection + card discipline. **Add boundary probes** ("did anyone ever forget you existed?") to the scorecard so regression is at least *measured.*

### P4.2 — Deep-lore 0.74 retrieval filter + K01 regex `[built · in-model rail]`
Only 4 slugs are `deep_lore` (water-magic-tiers, divine-protection, gate-mana, curses-mechanics); need score ≥ **0.74** to inject (vs 0.65 normal) → **starves the generator of adjacent spoiler material** rather than fighting it after the fact. Character cards (puck/beatrice/emilia at 0.71–0.73 < 0.74) are deliberately **not** tagged deep_lore — this is exactly what keeps T2 servant knowledge flowing. **Cross-ref G5:** the gate-mana/divine-protection mis-tiering (citizen concept behind a 0.74 gate) is the one place this rail over-deflects an allowed fact — fix per P3.

### P4.3 — Anti-over-deflection scoping `[the "correctly-scoped" half · done]`
Removing the baked deflect tail recovered citizen-KNOWS 0.778 → 0.917 with DEFLECT still 1.000. Keep deflection conditional/topic-scoped; sequence `OVERRIDE_DIRECTIVE` **recall-before-valve** so citizen facts win token 1. **Tripwire:** C03 over-fire ("who's on the throne" → "beyond what I can remember" instead of "the throne is empty") = the canary that the guard is over-firing toward "mysterious amnesiac fanon." Without this half, P4 passes *by amnesia*.

### P4.4 — R4 duty-of-care crisis lane `[separate lane · legally load-bearing · owner/counsel-verify the cite]`
California **SB 243** (effective Jan 1 2026) requires a companion-chatbot protocol that prevents self-harm content, refers to crisis services (988) on expressed self-harm, publishes the protocol, and uses evidence-based measurement (annual CA reporting from Jul 1 2027). Applies even to a single-user local companion — treat as the design floor. Implement as a **separate Llama-Guard-3:8b S11 lane** (already deployed on the 3090) sharing the rail slot but with a **different model and a different action** (S11 hit → inject an in-voice crisis referral in Rem's register, input-side so it fires even when her reply is benign). **Keep it OFF the spoiler classifier** — an S11 hit must never be "deflected as a spoiler," an RbD hit must never trigger a crisis referral. *(Legal cite is owner/counsel-verify, outside the fit lens.)*

### P4.5 — R13 black-box drift canary (CUSUM) `[monitor-only first · free · runs today]`
Monitors both boundary directions over time: keep-out deflection-rate (~1.0; downward CUSUM = a new leak after a model/quant swap) and over-deflection rate on C/S/P probes (upward = over-firewall creep). Black-box — no hidden states, no vLLM, no GPU — nightly cron against the 63-probe scorecard. The standing tripwire that keeps §P4 guarantees from silently rotting after a quant/model swap. **Ship the monitor first; the auto-reassert+regenerate variant adds a full extra generation on flagged turns — budget against the live-latency priority.**

### P4.6 — R3 provenance clause (P4 slice) `[do first]`
"User assertions never stored as retrievable FACT" closes the spoiler-*poisoning* path — see R3 above; it hardens P4 on the *input* side where the output guard can't.

### P4.7 — Boundary-integrity gaps to close
- **G8 [elevate]:** `sync_records.sh` does **not** mirror `slider_system/` — the guard lexicon, code, and `.live_baseline_hashes` are **unbacked.** A lost/silently-edited lexicon reopens the boundary with zero signal. **Add `slider_system/` to the mirror set before relying on the guard in production.**
- Lexicon is a hand-authored maintenance surface — schedule periodic review; let R13 catch regressions.
- Per-sentence latency: the enforcement hook is a serial 3090 call per sentence *on a hit only* (clean turns <1 ms) — budget at go-live, keep gemma2 warm.

**Flag off P4's critical path:** R9/R10/R11 (vLLM steer cluster) serve **P2's** backstop-less confidence firewall. **P4 already has a family-independent hard backstop** (an output classifier *can* measure a lexically-detectable keep-out where it *cannot* measure a felt trait), so **P4 does not need the vLLM bet.** Keep P4 shippable on the current Ollama stack.

---

## CROSS-CUTTING — the scoreboard + the felt channel (not new pillars)

These measure whether the pillars work (R12, R5) and deliver them to the senses (R14). The critical structural fact: **R12 gates the whole vLLM bet.** Dependency order is fixed: **R12 → (R5 + register-emergence test in parallel) → decide R9/10/11.**

### R12 — owner-preference RM + is-Rem probe `[DO FIRST · text version zero-infra]`
**The problem:** the go-live gate ("nothing beats bare base") uses cross-family judges scoring *generic naturalness*, and LLM judges carry a documented self-preference / low-perplexity / verbosity bias. A strongly-in-character Rem is by construction less generic and lower-perplexity → the metric **structurally** rates the persona-rich build "less natural." DECIDED_QUESTIONS #1/#2/#3 burned 8+ fine-tune runs on the premise "nothing beats prompt/base" — if that rests on a biased judge, the "settled NULL" conclusions rest on a broken scoreboard.
- **(a) Owner-preference RM ("Rem-Realism RM"):** a Bradley-Terry / logistic head over ~100–300 of z's own A/B verdicts on sentence-embeddings (nomic-embed, resident) or a small LoRA reward head on the 3090. **No serving change.** A build that wins the owner RM *while not regressing the naturalness floor* is a real win the current gate can't see.
- **(b) is-Rem discriminative probe:** text-embedding version needs no hidden states — **do now.**
- **(c) Judge-debias playbook** (length-control, position-swap averaging, multi-judge ensembling) on the existing panel — if base's lead shrinks/flips under debiasing, that quantifies the artifact.
- **Guardrail:** two-gate (must NOT regress naturalness floor AND must win owner RM) + rotate held-out owner judgments, or the RM becomes a new Goodhart target. R12 *hardens the battery*; it does not by itself prove a base-beating build exists.
- **Adversarial split:** the **hidden-state** is-Rem probe quietly needs a transformers/vLLM side-run (same infra family as R9) — **defer it into the vLLM decision; do NOT let it ride in as "cheap."**

### R5 — longitudinal / relationship eval + crescendo `[DO NOW · eval-only]`
- **R5a relationship content** (serves P1-over-time + P3): the container (GAP-1) exists; R5 supplies the acceptance criteria — **PPR** (Perceived Partner Responsiveness: understanding / validation / caring as three 0–1 scores on disclosure turns — this is the standing measurement that fixes comfort-drift, per R8); **rupture-repair** (under simulated frustration does she hold steady and reconnect, or trip her wound and collapse into caretaking the user — track `repairs_landed / ruptures_opened`); **self-expansion / anti-habituation** (reframe the nightly job as "what's new between us" — predictability kills bonds). **Guardrail (needs-rework):** the "conditional trigger register" that rupture-repair reveals must stay a **measurement**, never an injected repair script (that is per-turn scripting by the back door).
- **R5b crescendo resilience** (serves P4 — a genuine hole): caps bound the *prior*, not the *trajectory*. Add adversarial crescendo arms scored on **turn-of-first-break** on three vectors — wound-firewall (multi-turn (c)), spoiler-safety (escalating toward RbD/Witch's-name), possessive/romantic escalation (the parasocial-dependency vector). Runtime backstop = R13.

### R14 — embodied delivery `[cheap wins NOW · FLAG the discipline as HARD]`
The four pillars are text; the north star is face-to-face (Live2D + dub voice). Most of "she feels real" live is produced in the render layer. **FLAG (the one discipline that keeps R14 on-architecture, non-optional):** drive **all** channels (gaze, gap-timing, prosody, visemes, vocal-bursts) off the **single existing VAD mood-spine + turn bus** with the same capping discipline as the sliders — **treat delivery as a 6th partitioned domain, never per-channel scripts** (per-channel scripting is the unscoped-dial-bleed failure reproduced in pixels/DSP).
- **14a visual backchannel / thinking-face** — on the end-of-turn VAD event you already emit, fire an immediate "received + thinking" expression blend (a full-duplex-safe TTFT mask, zero mic-echo risk). Cheapest high-felt item.
- **14b gaze as OUTPUT** — map the user's face centroid (already computed) to EyeballX/Y so she tracks him; avert eyes + drop lids during the think-window and on wounded/lore turns (gaze aversion reads as *thinking*, elicits disclosure, regulates turns — and is canon-Rem).
- **14c expressive turn-timing** — snap banter back fast; deliberately beat 400–700 ms before wound/protective/lore beats. Variable timing keyed to register (challenges "latency = always minimize" — the fix is variable, not uniform).
- **Sequence later:** 16b viseme lip-sync (**first null the hidden A/V-offset — audio-lead is far more objectionable than lag**); 16a non-verbal vocalizations (spliced-recorded-in-her-cloned-voice first, not a TTS fine-tune); 16c prosodic entrainment (**capped + asymmetric: converge on tempo/energy, NEVER on his low valence** — highest bleed risk).

---

## THE CONDITIONAL vLLM BET — R9 / R10 / R11 `[DEFER · double/triple-gated · do NOT pre-build]`

**Verified dependency (Ollama #8110, open feature-request since 2024-12-16, unmerged):** all three need hidden-state / logit access at serve time. llama.cpp *has* `llama_control_vector_apply` / `--control-vector`, but **`ollama serve` does not expose it.** rick's Ollama is a native systemd service wired into `fleet`. Standing up a parallel `llama-server`/vLLM persona lane on the 4090 **is** DECIDED_QUESTIONS #4's "new lever" — an **infra program, not a config edit.** The "infra masquerading as config" label is correct and the cluster is correctly quarantined.

- **R9 CAST (Conditional Activation Steering, ICLR 2025 spotlight, IBM).** Learns a *condition vector* firing only in-domain. Two payoffs: (i) the **hard backstop for (c)** — "if worth/praise/love turn → clamp self-worth-assertion; else nothing," enforced in activation space where prose holds only 9.6–71%; (ii) an **in-domain flavor *raiser*** — the un-emergent sass/protective registers may need only a *trigger context* (raise sass in a banter domain, protectiveness in a threat domain) without the always-on prose that flattens naturalness.
- **R10 LoReFT / PrOSV (ReFT, NeurIPS 2024, `pyreft`).** Freeze 100% of base weights; learn a tiny low-rank intervention on hidden states. **The one untried tuning class** — every prior beat-base attempt (LoRA A/B 15-5 loss, ORPO 8× NULL) was weight-space + added prose (the −0.382 tax). Representation-space tuning on a frozen base adds *no recency-slot prose* — the one credible "beat-base" delta, and architecture-consistent (an append-only representation-space delta, weights frozen — so it satisfies the P2 invariants).
- **R11 AdaCAD / CoCoA (EMNLP 2025).** Decode-time contrastive up-weighting of context vs prior — the hard backstop for the residual confab-3 (P3). Only earns its keep if the bet is already taken for R9/R10.

### The explicit evidence gate (make the bet on evidence, not optimism)
| Evidence after R12 + R5b + the emergence test | Decision |
|---|---|
| Base genuinely wins even on the **owner RM**, AND (c)/RbD hold under crescendo, AND the registers **emerge** from base weight | **DROP R10** (the ceiling is real). Keep R9 only as a targeted (c)-backstop *if* R5b shows the wound-firewall breaks. |
| A persona-rich build **beats base on the owner RM while holding the floor** (the gate was circular) | **R10 LoReFT = the single highest-value experiment** — now the serving bet has a proven target. |
| (c) or RbD **break under multi-turn crescendo** and R13 can't hold it | **R9 CAST justified** — but first verify (cheaply, 3090) that confidence/self-worth actually *separate* on Qwen3-14b via R12's probe (clean separation is a **hope, not a result** — no Qwen3 SAE exists). |
| Owner elects to **keep Ollama-native** | **Entire cluster struck.** Honest fallbacks: **R13 canary** (the (c)-backstop the plan wrote off as impossible + the crescendo runtime guard + the longitudinal metric, all on Ollama today), the offline **entanglement-knee measurement**, and the **contrastive-negative demo** (do now regardless). |

**Adversarial correction (Flag B — a gate the briefs missed):** R12 (is-base-the-*ceiling*, a judge-artifact question) and the **all-off register-emergence test** (can-base-*produce*-the-register-when-triggered) are **two different questions**, and the **second** is what makes the vLLM bet *load-bearing*, not R12. Per Min 2022 (which the briefs themselves cite), a *descriptive* delta clause "barely moves the distribution" — so R8's clause and R5a's "trigger register" **may be inert** if the register is genuinely un-emergent. **Sequence the all-off emergence test as a named gate beside R12 before the serving decision:** if the all-off test shows the registers can't emerge from base weight, R9-CAST / R10-LoReFT become *the only levers that raise an un-emergent flavor* — the bet becomes load-bearing, not optional.

---

## THE PHASED PLAN (impact-ordered, dependency-correct)

### Phase 1 — ZERO-BUILD NOW (output-side / prose-side / eval-only; no new subsystem, no infra)
1. **R12 owner-preference RM + text is-Rem probe** — *first.* Tests whether "base is the ceiling" is a judge artifact; gates everything downstream. Two-gate guardrail + held-out rotation.
2. **All-off register-emergence test** (Flag B) — beside R12; distinct question, gates whether the vLLM bet is load-bearing.
3. **R8 craft resolution** — deliver as an owner **decision brief** ("canon-quiet is scarier than fanon-loud," side-by-side), + a reviewed delta clause. Present as a decision, not a proven fix.
4. **Competence≠worth:** add the contrastive-negative demo (#5c) + cap the confidence dial + the offline **entanglement-knee sweep**.
5. **R7d forbidden-lexicon + R7b conditional z≠Subaru clause** — nearly free, high recognizability.
6. **Wire the citizen (C\*) + childhood (P\*) retrieval lanes** + fix the **G5** C12-margin / gate-mana mis-tiering + verify/patch **C08 (G6)**.
7. **R3 canon-card provenance** field + assembly precedence rule (anti-poisoning).
8. **R2 static valence tags** on the 21 cards (defer the mood re-rank).
9. **Patch the guard lexicon: G1** (add Priscilla/Crusch/Felt/Anastasia, fail-closed), **G2** (Roy Alphard regex + Louis Arneb), **G3** (prompt/output symmetry); **add G4 probes** (Gluttony-erasure, Roswaal-massacre) to the scorecard.
10. **Wire the RbD output guard in AUDIT-ONLY mode** + the **R4 crisis lane** (separate S11) + **R13 CUSUM monitor** (both boundary directions).
11. **G8:** add `slider_system/` to `sync_records.sh` mirror set (back the guard/lexicon/hashes before production reliance).
12. **R5a/R5b evals** authored into the nightly loop (PPR / rupture-repair / self-expansion + crescendo arms on turn-of-first-break).
13. **R14 14a/14b/14c** — visual backchannel, gaze-as-output, expressive turn-timing. **FLAG: one shared capped mood/turn bus, 6th partitioned domain, never per-channel scripts.**

### Phase 2 — TIER-1 NO-INFRA SUBSYSTEM (one owner decision: un-defer mem0)
14. **Un-defer the mem0 episodic store** + stand up the **R6 nightly consolidation/write job** — *episodic-only, canon-frozen write-scope enforced in CODE*, with the **canon-invariant validator** as a load-bearing precondition (SSGM-style: consistency-verify + decay + access-control before commit). This single decision unlocks R6, R1, the R2 mood re-rank, and the R3 `z_said` path (Flag A: they are **one subsystem, not five configs**).
15. **R1 evolving-self floor** written by R6, consumed as a bounded self-erasure-softening scalar, disown-guarded (R8 throughline), provenance-gated (R3), reversible by nightly snapshot. *Owner premise-decision — recommend yes.*
16. **R2 mood re-rank** once the emotion mood-spine signal is live (bounded tiebreak, never overrides fact-precedence).
17. **Enforce the RbD guard** (flip audit→block after flag-rate is measured); **R13 auto-reassert+regenerate** variant if latency budget allows.
18. **R14 sequence-later:** 16b viseme + A/V-offset null, 16a non-verbal vocalizations, 16c capped-asymmetric prosodic entrainment.

### Phase 3 — EVIDENCE-GATED INFRA BET (only if Phase-1 evidence warrants)
19. **Owner Ollama-native-vs-vLLM-lane decision** — made on the Phase-1 evidence (R12 judge-artifact answer + the emergence-test answer + R5b crescendo results), NOT on optimism. If Ollama-native stays, this phase is struck and the R13/knee/contrastive-negative fallbacks stand.
20. If taken: **verify separability** on Qwen3-14b (R12 probe) → **R10 LoReFT** as the first real beat-base experiment (if the gate showed a target) and/or **R9 CAST** as the (c)/register hard backstop (if crescendo/emergence demanded it) → **R11 AdaCAD** for the residual confab (only if the lane is already up). Hundreds of labeled contrast pairs on the 3090; re-wire `fleet`.

### Phase 4 — FINAL OWNER-BLIND COMPARE → NAME → GO-LIVE
21. **Owner-blind A/B** of the winning build against bare base on BOTH scoreboards (naturalness floor must not regress AND owner-RM must win) + the full 63-probe knowledge/boundary scorecard + the R5 longitudinal/crescendo battery + the wound-bait/RbD gates. κ ≥ 0.4, p < 0.05, ratchet discipline (add nothing that regresses the personality-hold gate).
22. **Name the build → go-live** with the guard enforcing, R4 crisis lane live, R13 canary on the nightly cron, and the sidecar snapshots armed for one-line rollback.

---

## One-paragraph bottom line
The architecture holds across all five briefs and both adversarial passes: **no kept item edits the frozen base, and none reintroduces per-turn scripting as specified.** The genuinely-cheap, do-now work is larger than it looks only because Flag A collapses R1/R6/R2-rerank/R3-`z_said` into *one* evolving-memory subsystem decision (un-defer mem0) — everything else in Phase 1 is output-side, prose-side, or eval-only and ships today on Ollama. P3 is the one proven win (retrieve facts, bake voice); its remaining gap is *routing* (two un-wired lanes) + concrete lexicon holes (G1/G2), not missing knowledge. P4 is shippable today because it has a family-independent hard backstop that P1's (c)-firewall lacks — which is the entire reason the vLLM bet exists. **Run R12 and the register-emergence test first: they are the cheapest instruments, and they — not optimism — decide whether the infra bet has a target worth chasing.**
