# Rem Personality System — INTEGRATION PLAN (into our current systems) + Followed Process
_Synthesis of the internal systems-map (what our stack actually is) + external best-practice research, reconciled. This is how the personality system becomes a proper, rigorous part of the existing REM stack — and the process to keep it that way. Nothing here is live; it's the plan + backlog for your review._

## 0. TL;DR + the correction that grounds everything
The compile/stage/describe/affinity half is **built, deterministic, and safe today** (staging-only, guardrails compiled verbatim, live-apply is a hard 403 stub). What remains to be "properly integrated" is the **measurement** side (so the loop can prove a preset works) and the **guarded live-apply + audit/backup** side.

**Key correction from reading our actual host:** there is **no `config_alts/` and no OLV `switch-config`** here. The live persona lives in `~/ai-character/avatar/Open-LLM-VTuber/conf.yaml → character_config.persona_prompt` (mirrored in `rem-persona-LIVE-conf.txt`), and the proven safe-swap tool is **`rem-armswitch.sh`** (backup → edit → `yaml.safe_load` validate → `systemctl restart rem-avatar` → verify). So all the good deployment patterns below apply to *that* mechanism, not to a hot-reload we don't have.

## 1. Architectural principle (research-backed): keep 3 layers separate
1. **Declared dials** (trait-vector) — validated: Big-Five numeric levels map ~linearly to observable behavior (arXiv 2508.06149; BIG5-CHAT ACL2025; Nature-MI 2025), so our dials have real backing.
2. **Compiled system prompt** (compiler output → the persona_prompt).
3. **User memory** (separate; Letta human-vs-persona blocks).
Plus a **locked canonical identity block** (Rem = made-by-z, her memories, the affectionate-never-cruel guardrail) that is `read_only` — no dial and no nightly-loop edit can ever overwrite it. We already inject guardrails verbatim; formalize the identity as a locked block.

## 2. What's already built + safe (keep)
- `build/compiler.py` (v2.0.0): `compile(vector)→{persona_prompt, sampler, persona_hash=sha256, coherence,...}`, GUARDRAILS verbatim every compile, `emit()` writes **staging-only** to `staged_out/` in a `character_config`-shaped doc (matches the conf.yaml seam). Deterministic (v1→v2 proven to identical hash).
- `build/registry.py` → `preset_registry.jsonl` (compile provenance: vector→hash).
- `build/describe.py`: what-to-expect + the 4-character affinity (rem/cortana/joi/mekahime, fingerprint formula) — cheap, judge-free, deterministic.
- `build/.live_baseline_hashes.txt`: sha256 tripwire of the 3 live files. `panel /apply_live` = 403.

## 3. Integration points — per subsystem (our mechanism + the best-practice to add)
**3a. Live-apply (owner-only, never the loop).** Build the gated apply by copying `rem-armswitch.sh`'s ritual: require an **owner-approval token** (like the loop's `.preflight_tokens/`) → re-verify live files still match `.live_baseline_hashes.txt` (no out-of-band drift) → `cp` backup → **splice only** `character_config.persona_prompt` from `staged_out/<preset>.txt` (never overwrite conf.yaml — it holds live llm/voice/VAD) + mirror to `rem-persona-LIVE-conf.txt` → `yaml.safe_load` validate (restore on fail) → `restart rem-avatar` → verify → **log the apply** {preset, persona_hash, vector, approved_by, ts, backup} → update the baseline-hash tripwire. Add: **remembered last-known-good** for one-step rollback (2d), and **validate-content-before-swap** atomically. Coexists with pause: apply needs REM *running*, so it's an owner **use** action (`rem-resume` → apply → test → optionally `rem-pause`); the loop must never resume+apply.
**3b. Nightly loop.** A preset = a reproducible experiment config (vector+COMPILER_VERSION ⇒ deterministic hash). Flow: `preflight_gate.py --area brain` (already checks persona_kb + brain_testing_kb; BLOCKs settled/dup ≥0.82 unless `--new-lever` — so frame presets as **non-weight prompt levers**, never fine-tune re-runs per DQ #1/#2) → a **research-classified** `night_loop/adapters/<name>.py` (MANIFEST: gate trio + `kind="research"` + `write_scope`=research roots only, **no conf.yaml**) → `classify()` returns research → may auto-run unattended; any conf.yaml write is forced to `implementation` and can never auto-arm (the `impl_write_canary` proves this) → `gate_then_run()` auto-logs via `log_run.py`. **Affinity/rem_likeness = fast judge-free fitness pre-screen** before spending GPU on judge probes.
**3c. Eval rubric.** Point `persona_rubric.md`/`persona_eval.py` "persona under test" at `staged_out/<preset>.txt`. Affinity axes = pre-screen, **not** a substitute for the rubric's 7-dim + trait-fidelity + OOC + closeness score. Promotion gate stays §6: **closeness highest AND beats baseline pairwise p<0.05 AND judge κ≥0.4**, else keep the simpler baseline. Guardrail consistency: compiler GUARDRAILS ↔ rubric §2 auto-fail must match.
**3d. Records/KB.** Slider experiments log through `log_run.py` → EXPERIMENT_REGISTRY.csv + RESEARCH_REGISTRY.md + experiment_registry_kb (like every experiment); `preset_registry.jsonl` stays the compile-provenance ledger; the adapter result must capture which `persona_hash` → which registry row (link the two ledgers). Log **findings** to `persona_kb` (+ methodology_kb) — but `persona_kb` is flagged **drifted (+2), reingest first**. No new `slider_system_kb` until volume justifies it. Settled choices → DECIDED_QUESTIONS under BRAIN as levers ("never promote on affinity alone"; "guardrails non-negotiable/verbatim").
**3e. Auditor + backup.** Auditor (on l3e7, still a plan) should watch: `/apply_live` stays token-gated; the baseline-hash tripwire (alert on unlogged conf.yaml change); classifier integrity (impl_write_canary always implementation, never auto-armed); staged-never-live. **Backup gap:** `sync_records.sh` does **not** cover `slider_system/` — add `preset_registry.jsonl`, `presets/`, `staged_out/`, `.live_baseline_hashes.txt` to the mirror/offsite set.

## 4. Best-practice techniques to fold in (research → our stack)
- **Deterministic compile + JCS(RFC 8785)→SHA-256 input hash** — rigorizes the v1→v2 hash-identity proof (input-hash, not bit-for-bit purity). [P1, ~zero effort]
- **Structural assertion test on the *compiled* prompt** — an offline deterministic check that required safety+identity clauses survive every compile, with the safety slot structurally separate from dial fields. Highest-value safety control for "an edit silently dropped a clause." [P1]
- **Git-immutable per-edit persona files** + **one JSONL line/session** {persona_version, config_hash, experiment_id} = full attribution + the live↔experiment link, zero services. [P1]
- **Pydantic v2 schema + `version` field, Pyrmute migrations** for evolving the trait schema without breaking presets. [P2]
- **Pre-apply promptfoo gate (local, offline)** — deterministic contains/regex for safety + a **human-calibrated** llm-rubric for persona fidelity; gate on exit code. Turn live failures into stored regression cases. [P2]
- **One independent Llama Guard 3 pass** on our GPU that the persona can't disable (guardrails around the model, not only inside the prompt) + cheap regex deny-list. [P3]
- **OVERKILL — do NOT build:** canary/traffic-split/blue-green dual-live, external flag platforms, cloud eval SaaS, full dev→staging→prod/RBAC/lakeFS. Single trusted local user → the surviving principle is **staged-promotion + instant-revert**, not the machinery.

## 5. The "followed-properly" lifecycle (gates tied to our norms)
**P0 QUERY RECORDS FIRST** — read DECIDED_QUESTIONS (#1 fine-tune≈prompt, #2 persona=prompt+mem+data, #13 pause); query persona_kb + experiment_registry_kb.
**P1 GATE** — `preflight_gate.py --area brain --experiment --hypothesis` (frame non-weight lever; BLOCK→drop or genuine `--new-lever`).
**P2 IMPLEMENT STAGED** — compile→emit to `staged_out/` (never live); determinism check; author the research-classified adapter (no conf.yaml in write_scope; `extctl classify`→research).
**P3 VALIDATE (measure-first)** — cheap affinity pre-screen → deep `persona_eval.py` on the staged persona with **held-out rotated probes + a frozen gold set never used for selection** (eval-overlap = our #1 known failure); adapter emits baseline_compare + hypothesis_confirmed; mismatch = flagged, not trusted.
**P4 INTEGRATE + REVALIDATE** — run through `gate_then_run()` (auto-log); research auto-runs, implementation stages; `extctl audit-diff` clean; `revalidate_heavy.sh` green.
**P5 LOG TO KB** — `log_run.py` (automatic); add finding to persona_kb; propose a DECIDED_QUESTIONS patch only when genuinely settled (morning approval).
**P6 (APPROVAL) → LIVE** — owner-only: review staged preset + eval verdict (clears rubric §6) → `rem-resume` → gated apply ritual (§3a) → log + update baseline hashes → live-test → optionally `rem-pause`.

## 6. Build backlog to become integration-ready (prioritized; all staging-until-approved)
1. **Structural-assertion test + JCS content-hash** (compiler) — cheap, high safety value. [do first]
2. **Reingest `persona_kb`** (it's drifted +2) so the gate catches slider-experiment dupes.
3. **Research-classified slider adapter** (`night_loop/adapters/slider_preset.py`, staged-only) + a BACKLOG lever, framed non-weight.
4. **Validation harness** (impl_10 signals: `persona_eval` wired to staged presets first; persona-vector projection rig + InCharacter probes next) — this is what makes "the loop measures whether a preset moved the trait" TRUE. Biggest missing piece.
5. **Extend `sync_records.sh`** to cover the slider ledger/presets/staged_out/baseline-hashes (offsite).
6. **Gated live-apply** (`/apply_live` real impl behind owner token, via the rem-armswitch ritual + last-known-good) — owner-only, never the loop.
7. **Llama Guard 3 output pass** + regex deny-list (independent safety layer).
8. **Auditor checks** for this system (token-gated apply, baseline tripwire, classifier integrity) once the auditor is built.

## 7. Decision / next
This plan needs no changes to `preflight_gate.py` or `log_run.py` (protected, already sufficient). Recommended order: **#1, #2, #3, #4 first** (they make the loop able to *measure* presets safely and unattended — the heart of "properly integrated"), then #5–#8. Live-apply (#6) stays last and owner-gated. Say which slice to build (I'd start with #1+#3+#4 = the loop can research/validate presets on its own, staged), and I'll implement it staging-only.
