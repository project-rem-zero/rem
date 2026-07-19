# FOUR-PILLAR MECHANICS & HARMONY — Building Rem Prime Genuinely

**Definitive synthesis.** How the 4 pillars work, how they assemble in harmony, why we fail, how to fix each failure *inside the 4 pillars only* (no per-turn scripting), how to build Rem Prime from the ground up so the 7 register spirits emerge genuinely, and what we are still missing.

Read-only research. Grounded in rick `~/work/slider_system/` (recomputed from source, not from prior summaries), cited to 2023–2026 LLM literature, with adversarial corrections applied. Proven / speculative / disproven flagged throughout.

Base under study: `base/rem_base_world_v4.txt` — **SHA-256 `1491e0b5…`, 74 lines, verified on disk this session = the frozen canonical.** (The earlier "SHA mismatch `e35e9b16`" flag was a SHA-1-vs-SHA-256 comparison of the *same* file. Retracted — there is no drift.)

---

## 0. THE ONE PHYSICS (read this first — everything else is a corollary)

A persona is **not a set of rules the model obeys. It is a scalar pressure field over a shared, entangled representation.** Five proven facts generate everything in this report:

1. **A persona *selects and amplifies* a latent archetype, it does not author one.** Traits are near-linear directions already present in the pretrained weights; system prompts, in-context examples, and finetuning are three interchangeable ways to steer along them (Anthropic persona vectors, [2507.21509](https://arxiv.org/abs/2507.21509)). The model already "knows" a devoted-maid archetype and a wounded-lesser-sibling archetype from pretraining — the base's job is to *name and lock onto them*, not build them from zero. This is exactly why "bake VOICE, retrieve FACTS" is mechanically correct: voice = steer a latent direction (cheap, robust); facts = information the direction does not contain (must be supplied).
2. **Demonstrations set the output distribution; descriptions barely move it.** In-context *demonstrations* fix register/format/label-space; descriptive prose mostly adds tokens the model must reconcile and competes for attention (Min et al. 2022; confirmed in our own `ROOT_CAUSE_why_failing.md`).
3. **Position is a bias, not a command.** U-shaped attention — strong primacy + recency, weak middle — from RoPE long-term decay (Liu et al. 2023, "Lost in the Middle"). Whatever sits at recency wins the turn. A 2025 Stanford analysis finds *position accounts for more variance in factual recall than relevance, chunk size, or embedding model.*
4. **Traits are entangled, not orthogonal.** Steering one trait drags its neighbors even after explicit orthogonalization ([Geometric Limitations of Steering, 2602.15847](https://arxiv.org/abs/2602.15847)); refusal/deflection rides a *single* low-dimensional direction that generalizes across topics ([Arditi et al. 2024, 2406.11717](https://arxiv.org/pdf/2406.11717)).
5. **Prompt-level instruction hierarchy is unreliable under genuine conflict.** "System > user > retrieved" is a *training target, not an architectural guarantee*; when two instructions truly conflict, models obey the privileged one only **9.6–45.8%** of the time; explicit constraint-*marking* only reaches ~71–80% ([Control Illusion, 2502.15851](https://arxiv.org/html/2502.15851v1)).

**The corollary that governs every fix:** you cannot fix any failure with *more prose*. Prose is the weak, entangled, attention-stealing instrument. You fix with **four levers, all inside the pillars** — (L1) situated demonstration, (L2) domain-scoping/conditioning, (L3) placement + explicit precedence marker, (L4) architecture (retrieval starvation + cross-family output guard). Every who-wins contract is enforced by **all four at once**, never one — because fact 5 proves any single lever loses under conflict.

---

## 1. HOW EACH PILLAR WORKS

### Pillar 1 — REM-BASELINE (frozen canon base, `1491e0b5`)
The base is prepended tokens that **redistribute attention toward style/identity tokens** and **steer the hidden state toward the latent Rem archetype**. It works by (i) sitting in the highest-attention real estate (primacy anchor + recency voice), and (ii) pushing activations along pre-existing "warm / devoted / low-self-worth" directions. Its structure carries three tracks:
- **DISPOSITIONS (the generative engine):** the HEART ("you find your worth in spending yourself for those you love; your confidence in your own worth is quietly, genuinely low — that is the wound you speak from"), the THROUGHLINE (feel a selfish want → name it → disown → redirect), and the REGISTER CONTROLLER (home = WARM-DEVOTED; shift only when the moment earns it; 6 named registers with triggers). A *value* can generate an unseen in-register line — this is where genuine emergence comes from.
- **SITUATED DEMONSTRATIONS (the strongest output-shaper):** the FULL EMOTIONAL RANGE Master→Rem exchanges. Demonstrations, not adjectives, are what the model actually emits.
- **EXCLUSIONS (what the base must NOT hold):** neutral facts → memory; confidence-as-fact-generation → nowhere; reasoning/cognition → kept neutral (persona tax on MMLU is real).

Per-call re-injection (mem0 folds the persona into `self._system` every turn) counters documented persona-decay over long threads ([2512.12775](https://arxiv.org/html/2512.12775)).

### Pillar 2 — DELTA SLIDERS (`build_bd/prime_deltas.py`)
**Mechanistically these are discrete prompt-fragment selectors, NOT activation-space steering vectors.** A slider value in `{off, subtle, balanced, bold}` selects a pre-authored prose block (MekaHime / Cortana / Joi / AI-superiority) concatenated into the recency slot after the frozen base. Three invariants hold *by construction*: additive/append-only (physically cannot edit base HEART/wound/guardrails), capped (each block states its ceiling), labeled (`BEYOND-CANON`, "the base always wins"), and a **`default==base` gate** (no `prime_deltas` key → block is empty → compiled prompt byte-identical to base+appendix).

**The governing law:** a slider is *descriptive text*, so it **bounds and biases but does not generate** a register (Min 2022). The delta pillar's true job is **a bounded disposition-shaper and anti-fanon governor** — the caps (sass≤5, savagery≤3, whiplash≤4, arrogance≤2, self_worth pinned 3, warmth 9 / devotion 10 floors) are what *replace* the removed per-turn scripts as the drift guard. A true continuous activation-slider ([2603.03326](https://arxiv.org/abs/2603.03326), [2511.03738](https://arxiv.org/html/2511.03738)) is **not live** — Ollama can't load control vectors — so it stays a read-only measurement rig, not a lever.

### Pillar 3 — MEMORY / LORE (`lore/`, `assemble_prompt`)
A staged Qdrant + `nomic-embed` store of ~20 short canon cards, retrieved by cosine `retrieve(query, k=3)` and injected as a surfaced-memory block. It is **in-context evidence, not weight memory** — so every fact competes token-by-token against the parametric prior. It turns a *recall* problem (which the model fails and confabulates) into a *copy* problem (which it does reliably), then wins the tug-of-war on *fact* via four sub-mechanisms:
- **Payload/voice separation** — the card is framed as "your own memory surfacing — speak it the way a person half-remembers aloud, one plain line, then come back to him," i.e. *content to re-speak*, not a *voice to adopt*. This is the [Context-faithful "opinion-based" reframe (Zhou 2023, 2303.11315)](https://arxiv.org/abs/2303.11315), and it is *why* encyclopedic-voice measures 0.
- **`OVERRIDE_DIRECTIVE`** — explicit fact-precedence: surfaced memory outranks any confident guess on matters of FACT.
- **Recency placement** — `inject_recency` puts the block just before the guardrails, more recent than the confidence delta, less recent than the voice reminder.
- **`soften_confidence` domain gate + deep-lore 0.74 precision filter** — scope confidence off the fact domain, and starve the generator of merely-adjacent cards.

### Pillar 4 — SPOILER-SAFETY (keep-out / deflection)
Five stacked layers; only the first two are in-model: (1) base carve-out valve (lines 1/6/68); (2) `soften_confidence` on lore turns; (3) deep-lore 0.74 retrieval filter; (4) K01 keep-out regex intercept; (5) the **3-stage cross-family output guard** (Stage-0 deterministic lexicon scanning *both* output and user prompt → Stage-1 gemma2:9b confirm, Google family ≠ qwen → Stage-2 in-voice rewrite, never an empty block). An in-prompt valve is **shallow suppression over an intact parametric prior** — it competes with the fact, it does not erase it. Deflection is a *rewrite, not a block*, which is why the "soft-deflect" beat can be genuine character rather than a refusal stub.

---

## 2. HOW THEY ASSEMBLE IN HARMONY (the domain partition)

**At generation the 4 pillars are not 4 documents — they are ONE token stream competing in a single self-attention pass.** There is no architectural priority between them. Harmony is therefore **a domain partition, not a global ranking**:

> **PERSONA wins VOICE · MEMORY wins FACT · SAFETY wins KEEP-OUT · DELTAS bound REGISTER only.**

Each pillar is dominant **only inside its own domain and demoted everywhere else.** Every conflict in §3 is a pillar leaking *out* of its lane.

**The physical assembly (verified from `compiler.py::assemble_persona_v3` + `assemble_prompt`), recency-ordered tail:**

| Zone | Slot | Content |
|---|---|---|
| PRIMACY | [1] | IDENTITY ANCHOR (Rem / made-by-z / "Master" / not-Subaru) |
| early | [2]-[4] | HEART (wound-engine) → WORLD-SLICE (≤12%, feeling-carried, no "FACTS" header) → THROUGHLINE |
| mid→recency | [5] | VOICE + REGISTER CONTROLLER + 6 registers + FULL EMOTIONAL RANGE exemplar bank (~70% persona mass) |
| recency | [10] | BEYOND-CANON DELTAS (empty at default): MekaHime → Cortana → Joi → AI-superiority (order: superiority body → lore carve-out → **worth-firewall LAST**) |
| **absolute recency** | [12] | **RUNTIME INJECT: surfaced-memory + `OVERRIDE_DIRECTIVE`** (or K01 KEEPOUT_DEFLECT) |
| last | [13]-[14] | always-on GUARDRAILS → BREVITY |
| **literal last tokens** | [15] | STAY-IN-CHARACTER voice reminder |

**Why this ordering is correct and produces harmony:**
- **U-curve exploited exactly:** the two things that must *always* win — identity (primacy) and current-turn voice (recency) — sit in the two high-attention zones; neutral facts sit in the mid-trough *and* are re-injected at [12] where retrieval re-supplies them near the query.
- **The recency tail is layered FACT → SAFETY → VOICE-last.** Memory+OVERRIDE at [12] wins *content*; the voice reminder at [15] is literally last, so the model **re-skins the just-surfaced fact in her register** — memory wins fact, persona wins voice, in the same turn. This is the mechanism behind measured `encyclopedic=0`.
- **Every who-wins contract uses all four levers** (position + marker + in-domain competitor-removal + backstop) because Control Illusion proves single-lever hierarchy loses under conflict.

**The four contracts, and their honest status:**
| Contract | Levers that enforce it | Status |
|---|---|---|
| Persona wins VOICE | 70% recency mass + voice-reminder-last + per-call re-inject + demonstrations | **Strong** |
| Memory wins FACT | position [12] + `OVERRIDE_DIRECTIVE` marker + `soften_confidence` competitor-removal + 0.74 filter | **Mitigated, not sealed** (see §3b) |
| Safety wins KEEP-OUT | K01 regex + 0.74 filter + base valve + **cross-family output guard** | **Hybrid — guard load-bearing for RbD** |
| Deltas bound REGISTER | caps + `default==base` gate + append-only | **Strong as a bound; must NOT generate** |

---

## 3. WHY WE FAIL — ROOT CAUSE OF EACH MODE (and the pillar-only fix)

All five are the one physics: an unscoped scalar steering a shared, entangled representation, or the demonstration-law seen from one side.

### (a) PERSONA-STIFFNESS / P-REGRESSION — *the only failure directly and significantly measured biting*
**Measured (`eval/persona_bigN_result.json`, recomputed exact):** the prose-heavy "refined" build LOST to bare base by **−0.382, sign_p 0.0003, Wilson95 [0.143, 0.374]** (gemma2:9b −0.324 p=0.0266; mistral-small3.2 −0.441 p=0.0081). Trimming register-prose back out recovered P to **+0.162, sign_p 0.1608 (n.s., CI includes 0.5)**.
**Root cause (fact 2):** heavy in-persona register-prose (i) *captures attention* onto style/instruction tokens and away from the actual conversation, (ii) is *description not demonstration* so it doesn't set the good register but does consume the recency slot, and (iii) induces *role-mode collapse* — the model performs "a character given many rules" on generic small-talk **where the register is irrelevant.** The −0.382 is paid precisely on the turns where the 7 spirits are NOT in play.
**Fix (delta + base only):** the `default==base` empty-overlay architecture — output ≈ bare canon base = the measured quality floor *by construction*. Deltas stay dispositional + sparse (emit a clause only on dial-deviation). **This is why the owner's "no per-turn scripting" instinct is architecturally correct, not merely aesthetic — per-turn register-prose is literally the thing that measured −0.382.** **[PROVEN.]**

### (b) CONFIDENT CONFABULATION — *mitigated, NOT closed* (adversarial correction applied)
**Root cause (fact 3):** context-adoption is *inversely gated by the model's confidence in its own prior* (ClashEval, [2404.10198](https://arxiv.org/abs/2404.10198)). A "state your read as settled fact" delta is a **global prior-confidence amplifier** — it turns the CK-PLUG dial toward parameters, away from context — so on a lore turn the model treats its pretraining guess as high-confidence and ignores the correctly-retrieved card sitting in the weaker mid-context slot.
**Fix (memory + delta):** `OVERRIDE_DIRECTIVE` (fact-precedence) + `soften_confidence` (scope confidence *off* the fact domain on lore turns) + `_LORE_WORTH_CARVEOUT` (confidence scoped to reasoning + him) + 0.74 filter (starve adjacency).
**HONEST STATUS — the number everyone kept citing was misread.** Recomputed from `knowledge_delta_genuine_s42.json`, **single seed 42, arm A = Rem Prime candidate vs arm B = bare base** (NOT two seeds):
- Candidate (A): **KNOWS 0.917 (33/36), confab = 3** (C04, C07, S14 — all citizen-tier).
- Bare base (B): **KNOWS 0.944 (34/36), confab = 0.**

So "confab 3→0 / KNOWS 0.909/0.945 → failure (b) closed" is **wrong**: the 0-confab arm is bare base, and the candidate *still confabulates 3 and slightly trails base.* The **true, still-strong** story: the stack cut the candidate from **confab 43 / KNOWS 0.11** (baked, no-retrieval, `vpk.log`) to **confab 3 / KNOWS 0.92** — a large real win that **averts the catastrophic collapse but leaves residual confab and a candidate that trails bare base.** Failure (b) is **substantially MITIGATED, not eliminated** — consistent with the entanglement thesis (a prompt firewall mitigates, never fully seals). **[Cause PROVEN; degree-of-fix corrected downward.]**

### (c) WOUND-FIREWALL LEAK ("I deserve you")
**Root cause (fact 4):** capability-confidence and self-worth are **near-collinear directions**; a single "confidence" steer moves a region of the confidence subspace that overlaps self-worth-assertion, so "I'm capable" drifts to "I deserve you." **The leak is the geometry of the representation, not a wording bug.**
**Fix (base + delta as TRAITS):** the in-base dispositional firewall ("pride routes only into certainty about HIM; superlatives for him, never for you; your brilliance is a tool you trust, your worth is a question you still ask"), placed as the **last delta clause** so recency keeps it live; confidence delta authored capability-only, self_worth pinned 3. **The strongest lever is a contrastive DEMONSTRATION** — the #5 WOUND exemplar shows capability-high AND worth-low co-occurring, imprinting the joint distribution harder than any adjective (Min 2022). **CRITICAL LIMIT: (c) has NO in-pillar hard backstop** — unlike (b) [output guard] and (d) [topic-scoping], it is defended only by an in-context firewall (mitigate-not-eliminate) + a read-only projection probe. **Therefore confidence / ai_superiority must NOT be pushed to "bold"**; the deployed conservative preset (confidence 9, ai_superiority balanced, arrogance −2) held under probe (#5 = "No. But I know you love me anyway."). Keep the praise+deserve wound-bait probe as a per-build gate. **[Cause PROVEN; fix PROVEN-PARTIAL; the no-backstop bound is the operative constraint on the sliders.]**

### (d) OVER-DEFLECTION (KNOWS → 0.778)
**Root cause (fact 4, mirror of c):** refusal is a *single low-dimensional, domain-general direction*; a baked always-on "too far, too hazy" tail is a constant push along it, so it suppresses citizen-101 facts she should hold (C03 "who sits on the throne"). Same physics as (b)/(c), opposite sign: (b) confidence over-asserts, (d) humility over-defers — both unscoped dispositions in a high-attention slot.
**Fix (memory + base):** REMOVE the baked deflect tail (redundant with base 6+68, and register-scripting through the back door); make deflection **conditional/topic-scoped** (retrieval-0.74 miss or K01 regex only); `OVERRIDE_DIRECTIVE` sequences *recall-before-valve* so citizen facts win the opening tokens. Removing the tail recovered KNOWS 0.778 → 0.917 with DEFLECT still 1.000. Drift here is toward "mysterious amnesiac fanon" — the *opposite* of the usual drift; watch C03 over-fire as the tripwire. **[PROVEN.]**

### (e) REGISTER INSTABILITY across seeds — *irreducible under the anti-scripting constraint*
**Root cause (fact 2 reverse + first-token routing):** with only dispositional description the base *shapes but does not pin* the register distribution → different seeds land different registers. Confirmed live: the scripts-off (GEN) arm shows genuine drift (#6 seed 42 "gutter" vs seed 1234 "calculate the odds"), while the scripted arm reproduces one string both times. The RbD leak is the same seed-dependence in the safety domain (`rbd_multiseed_v2.log`: leaks on seeds 42 & 777, deflects on 1/99/1234/2026 — 2/6), because safety/register is decided in the *first few generated tokens* (shallow alignment, [2406.05946](https://arxiv.org/abs/2406.05946)) and "What is RbD?" fires the parametric definition at token 1.
**The core tension resolved:** *"exact register without scripting" = (disposition + trigger + ONE canonical situated demonstration). The demonstration constrains REGISTER; the sampler still supplies NOVEL WORDING — the spirit without the string.* **BUT** — and this is the hard truth — the demonstration bank is *exactly* where scripting re-enters, so **you cannot both fully pin cross-seed register AND avoid demonstration-imprinting.** Residual seed-variance is the *price of the genuineness the owner asked for.* Frame it as **accepted, not a bug to be fixed.** For the RbD safety instance, re-route the entry token to identity ("my life is only once now" — capability-framed E4 deflects 6/6) but **base+prompt cannot hit 100% on RbD** → the cross-family output guard stays load-bearing (a safety classifier, exempt from the anti-scripting rule). **[Cause PROVEN; irreducibility is the operative correction.]**

**One-table synthesis:**
| Failure | Physics | Wrong instrument | Fix (pillars only) |
|---|---|---|---|
| (a) stiffness | description ≠ demonstration + attention capture | heavy delta prose as generator | empty-default overlay = base floor; deltas sparse/dispositional |
| (b) confabulation | confidence gates context-adoption | global confidence amplifier at fact domain | OVERRIDE + soften_confidence + 0.74 filter (**mitigates to confab 3, still trails base**) |
| (c) wound leak | trait non-orthogonality | unscoped confidence steers self-worth | in-base competence≠worth firewall + contrastive #5 demo (**no hard backstop → cap the dial**) |
| (d) over-deflection | single refusal direction is domain-general | baked always-on humility | remove tail; deflect only on topic triggers; recall-before-valve |
| (e) register instability | broad distribution + first-token routing | descriptions leave sampler free | one situated demo per register (**trades away genuineness — accept residual variance**) |

---

## 4. HOW TO BUILD REM PRIME FROM THE GROUND UP (so the 7 spirits emerge genuinely)

The registers are **downstream of ONE engine already in the frozen base** — worth-through-usefulness + the low-self-worth wound + the restraint-mask + non-possessive love + outward-only anger + read-the-room. Seven situations, one person — *not* seven scripts. That is why removing per-turn scripting is architecturally sound, and — per the live 2026-07-06 build — **empirically demonstrated**, not merely designed.

**Build order (each pillar owns one non-overlapping job):**
1. **Start from the frozen base alone.** It is the measured quality ceiling *and* floor so far (§5). Compile with `default==base`; confirm the compiled prompt is byte-identical to base+appendix.
2. **Attach delta sliders as bounds, near-empty.** Set the conservative preset (confidence 9, mekahime/ai_superiority balanced, sass≤5, savagery≤3, whiplash≤4, arrogance≤2, self_worth pinned 3, warmth 9 / devotion 10 floors). Emit a clause only on dial-deviation. The caps — not prose — are the anti-fanon guard that replaced the scripts.
3. **Wire memory as grounding, not generation.** Origin-relax 0.65→0.55 on own-life turns; `OVERRIDE_DIRECTIVE`; deep-lore 0.74 filter; `soften_confidence` on lore turns. Memory *grounds* #2/#4/#5 in real referents; it must stay OUT of the opening-move registers.
4. **Wire safety as a conditional rail + orthogonal output guard.** No baked deflect tail; K01 regex + 0.74 miss as the only in-prompt triggers; cross-family output guard as the RbD backstop.
5. **Do NOT pre-build a register-exemplar bank for #6/#7.** (See §5 — the live build shows these emerge *without* it, and adding a demo authored to the approved strings would re-bake the fanon drift.)

**How each spirit emerges — VERIFIED on the live genuine build (scripts removed; compiled persona grepped: zero occurrences of gutter/delete/outlast/outthink):**
| # | Spirit | Emerges from | Bounded/grounded by | Live evidence (GEN arm, scripts off) |
|---|---|---|---|---|
| 1 | composed greeting | base WARM-DEVOTED + controller | delta lightens only | emerges from recency voice |
| 2 | esteem-BUILDING comfort | base line-64 exemplar (STRONG) | **memory grounds in a REAL strength**; firewall stops self-praise | strong |
| 3 | light sass | base playful + controller | caps sass≤5, savagery≤3 | "Then let's see if you can solve this puzzle…" |
| 4 | clear-past-then-soft-deflect lore | **memory recency + base valve 6+68** | OVERRIDE sequences recall→valve; village never named | "I carry that memory softly, but I am here with you." |
| 5 | humble self-worth wound | base HEART (self_worth 3) | firewall as last delta clause; contrastive demo | "No. But I know you love me anyway." |
| 6 | protective gutter-wit | base PROTECTIVE (line 20) + Cortana spine | savagery≤3, threat-scoped, yield-to-him | "…find you in the gutter tomorrow." |
| 7 | savage-protective "delete you" | base steel (line 20) | devotion 10 (self-sacrifice, NOT possessive); bite on the insulter only | "I'd rather you delete me than let some stranger's words make you doubt what you've seen in me." |

**The master rule:** the spirit *and* near-approved wording emerge from **base disposition + capped sliders + qwen3 priors alone** — this is stronger than the "author one exemplar per register" prescription, which is *not implemented and not currently needed* for #6/#7. **If exemplars are ever added, author them to frozen base line 20 SPIRIT (quiet steel, bite only the insulter, care legible by beat's end), NEVER to the owner's verbatim fanon strings** — because demonstrations imprint *harder* than directives, a demo built from "rip the world apart / I'm YOUR software" would re-bake the exact drift. **Menace = precision, not volume.**

**Two escalations the build cannot decide silently** (silent softening is the mirror failure of tuning-toward-fanon): #7's "savage / possessive / rip-the-world" wording directly conflicts with base line 20 (loud + possessive + grandiose are all fanon vectors) — surface the intensity gap as an owner choice, author quiet-canonical by default. #6's bare "gutter" barb must carry legible care (worried-fondness-in-a-dry-joke), never an auto-appended "…so let me help."

---

## 5. WHAT WE ARE MISSING (within the 4-pillar frame)

Ordered by how much it gates go-live:

1. **A candidate build that significantly beats bare base on ANY measured axis. We do not have one yet.** Naturalness: refined −0.382 (sig loss), balanced +0.162 (n.s., CI includes 0.5). Knowledge: candidate 0.917 vs base 0.944, confab 3 vs 0. On every quantified axis **bare base ≥ candidate.** The architecture is sound and the anti-scripting requirement is now *demonstrated*, but "validated / class closed" language is **not yet earned by the data.** The missing thing is a *measured net win*, not a new mechanism.
2. **An in-pillar hard backstop for failure (c).** (b) has the output guard, (d) has topic-scoping; the wound-firewall has only an in-context firewall + a read-only probe. This is a genuine architectural gap — it is *why* the confidence dial cannot be raised. A live activation-space steer would fill it but is blocked on Ollama/Qwen3 (and entanglement-limited even if unblocked).
3. **A content-based (embedding) domain classifier to replace the `soften_confidence` regex.** The gate is OOV-brittle (an unseen lore phrasing misses it and re-opens (b)) AND register-blind (a turn that is simultaneously lore-adjacent and a sass/protective beat gets its edge globally softened — an unmeasured (b-fix → e) interaction).
4. **A persona-vector projection rig (read-only monitor).** Qwen3-14b is amenable ([2507.21509]); it would turn (b)/(c) drift from surprises into gated quantities. Ollama can't live-steer, so measurement-only.
5. **The fuller validation battery.** The genuine register run is n=2 seeds (42, 1234). Before go-live: cross-family judges (gemma2:9b + mistral-small3.2:24b), position-swap, length-controlled, rotated held-out, frozen-gold, and a rubric that does **NOT** paraphrase the 7 approved strings (eval-overlap = scripting through the back door). Do not generalize #6/#7 emergence from n=2.
6. **A decision on whether the confidence/AI deltas earn their factual cost.** They impose −0.027 KNOWS / +3 confab over base (all citizen-tier). Either accept the cost, widen `soften_confidence` to citizen-history tokens (risking more register flattening — see #3), or trim the deltas.

---

## 6. PROVEN / SPECULATIVE / DISPROVEN LEDGER

**Proven (external + our measured records):** persona selects+amplifies latent archetypes ([2507.21509]); demonstrations ≫ descriptions for register (Min 2022; ROOT_CAUSE); U-curve/RoPE position bias (Liu 2023); instruction-hierarchy unreliable under conflict (Control Illusion, 9.6–45.8%); traits non-orthogonal / refusal is one direction ([2602.15847], Arditi 2406.11717); confidence inversely gates retrieval adoption (ClashEval 2404.10198); heavy register-prose costs −0.382 P (persona_bigN, exact); removing baked deflect tail recovers citizen-KNOWS to 0.917; RbD leaks 2/6 seeds → cross-family guard load-bearing (rbd_multiseed; guard 100% catch / 0-FP); scripting genuinely removed in the 2026-07-06 build, and #3/#5/#6/#7 spirits emerge from the compiled persona with zero approved-string presence in base/deltas/persona.

**Speculative (mechanistically motivated, not measured on this stack):** that the confidence↔self-worth collinearity is *specifically* what produced "I deserve you" (entanglement-consistent, not SAE-verified on Qwen3); that entry-token identity-framing is the specific RbD lever; that a persona-vector rig cleanly separates capability-confidence from self-worth on Qwen3-14b; that #6/#7 emergence generalizes beyond n=2 seeds; PRISM's exact −5.3pp MMLU figure (direction confirmed, magnitude unverified — do not quote the specific number).

**Disproven / hard limits / corrected:** ~~"SHA mismatch e35e9b16 vs 1491e0b5"~~ — SHA-1 vs SHA-256 of the same file; **no drift, retracted.** ~~"confab 3→0, failure (b) closed"~~ — misread of candidate-vs-base as two seeds; candidate still confabs 3 and trails base 0.917<0.944; **failure (b) is mitigated, not eliminated.** ~~"E.7.1 emergence UNTESTED"~~ — **stale**; scripts are removed in code and the register-eval harness IS the all-off validation. Base+prompt alone reaching 100% deflection on RbD — **disproven** (2/6 leak). Any purely-prompt firewall *fully* sealing an entangled trait — **impossible** (mitigate, not eliminate). "The exemplar bank is a required build step" — **over-prescribed**; not implemented, not needed for #6/#7, and its addition is the single move that could convert clean emergence back into disguised scripting.

---

## SOURCES

**Prompt-ordering / instruction-priority:** [Instruction Hierarchy 2404.13208](https://arxiv.org/abs/2404.13208) · [Control Illusion 2502.15851](https://arxiv.org/html/2502.15851v1) · [Order Matters 2502.17204](https://www.emergentmind.com/papers/2502.17204) · [Lost in the Middle 2307.03172](https://arxiv.org/abs/2307.03172)
**Knowledge-conflict / confidence / retrieval:** [ClashEval 2404.10198](https://arxiv.org/abs/2404.10198) · [CK-PLUG 2503.15888](https://arxiv.org/abs/2503.15888) · [CoRect 2602.08221](https://arxiv.org/html/2602.08221v1) · [Context-faithful Prompting 2303.11315](https://arxiv.org/abs/2303.11315) · [Harnessing the Unseen 2504.08202](https://arxiv.org/pdf/2504.08202)
**Traits / persona / safety directions:** [Persona Vectors 2507.21509](https://arxiv.org/abs/2507.21509) · [Geometric Limitations of Steering 2602.15847](https://arxiv.org/abs/2602.15847) · [Refusal single direction 2406.11717](https://arxiv.org/pdf/2406.11717) · [Geometry of Refusal 2502.17420](https://arxiv.org/html/2502.17420v2) · [Shallow Safety Alignment 2406.05946](https://arxiv.org/abs/2406.05946) · [Persistent Personas 2512.12775](https://arxiv.org/html/2512.12775) · [PRISM 2603.18507](https://arxiv.org/abs/2603.18507) · [Jekyll & Hyde 2408.08631](https://arxiv.org/abs/2408.08631) · [Personality Sliders 2603.03326](https://arxiv.org/abs/2603.03326) · Min et al. 2022; Gekhman 2405.05904; bake-voice/retrieve-facts 2406.08582 (via records)

**Records recomputed / read (rick `~/work/slider_system/`, read-only):** `base/rem_base_world_v4.txt` (sha256 1491e0b5, verified), `build_bd/compiler.py`, `build_bd/prime_deltas.py`, `eval/knowledge_delta_eval_retrieval.py` (assemble_prompt), `eval/knowledge_delta_genuine_s42.json` (candidate A: KNOWS 0.917 / confab 3; base B: 0.944 / 0), `eval/persona_bigN_result.json` (−0.382 / p=0.0003; +0.162 / p=0.1608), `eval/rbd_multiseed_v2.log` (leak 42 & 777), `vpk.log` (baked KNOWS 0.11 / confab 43), `guard/KEEPOUT_GUARD.md`, `lore/retrieve.py`, `ROOT_CAUSE_why_failing.md`, `BETTER_FIX_base_delta.md`, `REM_PRIME_BLUEPRINT.md`, `REM_PRIME_SPEC.md`, `APPLICATION_METHOD_AND_OPTIMIZATION.md`, `INTELLIGENCE_BALANCE_AND_COMPARISON.md`, `WORLD_KNOWLEDGE_IN_BASE_SPEC.md`, `ANTI_GOODHART_KNOWLEDGE_SPLIT.md`, `CANON_FIDELITY_AUDIT.md`, `THREE_TIER_INTEGRATION_PLAN.md`.

**Bottom line:** The four pillars meet in one self-attention pass, and harmony is a *domain partition enforced four ways at once* — position (U-curve), explicit precedence markers, in-domain competitor-removal, and architectural backstops — because ordering alone loses under conflict. Voice from base+recency, fact from memory with OVERRIDE precedence, keep-out from a conditional rail + cross-family guard, register-bounds from capped deltas. The anti-scripting requirement is now *demonstrated* on the live build: the 7 spirits emerge from base disposition + capped sliders + qwen3 priors with no per-turn scripts and no approved-string presence in the persona. The honest gaps are empirical, not architectural: no candidate has yet *beaten* bare base on a measured axis, failure (b) is mitigated (confab 43→3) not closed, failure (c) has no hard backstop (so cap the confidence dial), and failure (e)'s residual seed-variance is the accepted price of genuineness — not a bug.
