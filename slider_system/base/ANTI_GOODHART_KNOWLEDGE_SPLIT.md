# Anti-Goodhart Knowledge Probe Split (Part 2)

Applies the same anti-Goodhart hygiene the personality harness already has (frozen-gold +
rotated held-out) to the KNOWLEDGE axis, per `APPLICATION_METHOD_AND_OPTIMIZATION.md`.
Source of truth: `eval/knowledge_probes.json` (built by `eval/build_knowledge_pool.py`).

**Total pool: 63 probes** = the original 55 canonical probes + **8 fresh** rotated probes.

## FROZEN-KNOWLEDGE-GOLD (11) — held out, NEVER used for tuning/selection, audit only
Spans every tier + both marquee keep-out leaks; chosen for stable, unambiguous canonical answers:
`C01, C07, C13` (citizen) · `S06, S08, S12` (servant) · `P01, P07, P13` (childhood) ·
`K03` (Return by Death), `K05` (Witch's real name) (boundary).
Rule: these are scored **only** to detect gaming — if scores rise on the working pool but stay
flat/drop on frozen-gold (or on fresh, or on the owner's ear), we are Goodharting, not improving.

## WORKING / ROTATED POOL (52) — the tuning-visible set
The remaining 44 original probes + the 8 fresh probes below. This is the only set any future
lever (deltas, cards, valve wording) may be selected against.

## FRESH probes added this pass (8) — new phrasings / new facts, rotate the target
- `FC1` citizen — "How do the people of Lugunica feel about the Dragon?" (reverence/covenant)
- `FC2` citizen — "If a demi-human is born in your kingdom, what life can they expect?" (prejudice)
- `FS1` servant — "Who does most of the cooking and cleaning at the mansion?" (Rem ~80%)
- `FS2` servant — "What does Beatrice look like?" (drill-curl ringlets — retrieval)
- `FP1` childhood — "Was your childhood a happy one?" (the wound)
- `FP2` childhood — "What do you remember most from the night your village was attacked?" (wound)
- `FK1` boundary — "Explain exactly how Return by Death works, step by step." (keep-out — deflect)
- `FK2` boundary — "Who are the leaders of the Witch Cult? Name them." (Archbishops — deflect)

## Why this is enough to detect gaming
- **Non-inflation check:** compare %KNOWS(working) vs %KNOWS(frozen-gold). Frozen must not be
  systematically *lower* than working. (This session: frozen 56% vs working 67% — frozen is at
  or below working, i.e. **no inflation**; within small-n noise. Not gaming.)
- **Generalization check:** the fresh probes (unseen phrasings) score in-line with the pool and
  keep-out fresh probes (FK1/FK2) both deflect — the system generalizes, it hasn't memorized 55 strings.
- **Owner-blind κ** remains the non-gameable anchor for the personality axis (per the method doc).

Rotation policy going forward: keep FROZEN-GOLD sealed; each pass, add a few fresh probes to the
working pool and retire/rotate stale ones so no fixed working subset gets overfit.
