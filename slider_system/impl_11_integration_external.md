# External best-practice: integrating a persona-control layer (agent a7da5cf7)
NOTE: this agent assumed OLV switch-config/characters/ hot-reload; OUR host has NONE (see INTEGRATION_MAP_internal.md) → apply the PATTERNS to our real mechanism (conf.yaml persona_prompt splice + rem-armswitch.sh + restart rem-avatar).

## Core principle: 3 SEPARATE layers (don't collapse into one field)
1. Declared traits/dials (validated: Big-Five numeric levels ~linearly map to output — arXiv 2508.06149, BIG5-CHAT ACL2025, Nature-MI 2025 → our dials have research backing).
2. Compiled system prompt (compiler output).
3. Learned user memory (SEPARATE — Letta human vs persona blocks).
LOCKED canonical identity block (Rem identity bible) w/ read_only flag the loop can NEVER overwrite (Letta read_only; SillyTavern separates personality/system_prompt/post_history + character_version + late-injection slot to fight drift).

## P1 load-bearing, ~zero effort
1a DETERMINISTIC compile + content-hash provenance: reproducible build (sorted keys, no timestamps) → RFC 8785 JCS canonicalization → SHA-256; hash = {trait-vector+template+compiler-version+params}. ~10 lines, proves v1→v2 hash-identity rigorously. Caveat: full bit-for-bit repro is hard (SLSA dropped it) → input-hash is the 80/20.
1b STRUCTURAL ASSERTION on the COMPILED prompt (HIGHEST-value safety control for "an edit silently dropped a safety/identity clause"): deterministic offline test that rendered prompt still contains/regex-matches required safety+identity clauses; keep safety slot STRUCTURALLY DISTINCT from dial-driven fields so trait content can't overwrite it. (We already inject GUARDRAILS verbatim — ADD the assertion test.)
1c GIT source of truth + IMMUTABLE versions: commit every trait-vector + compiled persona; never edit active file in place → each change = new immutable file (rem_v3.yaml) so prior version byte-restorable.
1d STRUCTURED JSONL session log: per session one line {session_id, ts, persona_name, persona_version, config_hash, model, params, experiment_id, response, tokens, latency} = full "which persona was live + what it did" attribution, zero services; experiment_id = the live-persona↔nightly-run link.

## P2 load-bearing, moderate
2a SCHEMA VERSIONING: Pydantic v2 models w/ explicit version field (v1+v2 side-by-side via pydantic.v1); Pyrmute for semver migration chains (lightweight pip, no server). Skip Dynaconf/Hydra for single user.
2b VALIDATE-BEFORE-SWAP + ATOMIC: fully parse+validate new persona; swap ONLY on success; keep current live on failure; atomic (read-whole→validate→assign under lock) so half-write can't load torn; watch the DIR not the file (K8s ConfigMap pattern); keep oldConfig, revert on failure. [Our mechanism: rem-armswitch already does backup→yaml-validate→restore-on-fail→restart — ADD content-validation + remembered last-known-good.]
2c PERSONA EDIT = DEPLOYMENT GATED BY EVALS: "one-word system-prompt change can shift quality more than a retrain" → gate apply behind eval harness. Use promptfoo LOCAL (MIT, 100% offline, CI exit codes): deterministic contains/regex for safety (1b) + llm-rubric judge for persona/emotion fidelity. CALIBRATE judge vs human labels before it blocks. Turn every live failure into a stored regression case (Braintrust pattern, in promptfoo locally).
2d ROLLBACK = remembered last-known-good, ONE switch (blue-green idle-old principle reduced to: remember prev good file, revert in one step).

## P3 safety, moderate
3a ONE INDEPENDENT OUTPUT CLASSIFIER the persona CAN'T disable: guardrails live AROUND the model not inside the persona prompt (a persona can't police a jailbreak targeting it). LOCAL fit = Llama Guard 3 (open-weight, own GPU, S1-S13, ~1/3 GPT-4 false-positive). Route every generation through it before the avatar. Pair w/ cheap regex deny-lists cheapest-first. Full NeMo/Guardrails-AI/LLM-Guard = OVERKILL for single trusted user.

## P4 optional (mostly DON'T build yet)
Local MLflow Prompt Registry (immutable versions + @prod alias + prompt↔run lineage = best "attribute live persona to nightly run" IF JSONL+Git insufficient); Langfuse (great but Postgres+ClickHouse+Redis, heavy); Agenta (config-as-schema branching); OTel/OpenLLMetry (no standard prompt-version attr yet, pin own); DSPy as compiler (no cross-version repro <3.0 → pin version); Letta .af snapshot.

## OVERKILL — do NOT build for single-user local
Canary/traffic-split/blue-green dual-live (can't send yourself 5%); external flag platforms (LaunchDarkly etc); cloud eval SaaS (PromptLayer/LangSmith/Braintrust/W&B — send data off-box, break offline); full dev→staging→prod + RBAC + lakeFS. Surviving principle = staged-promotion + instant-revert, not the machinery.

## Recommended minimal (whole thing, offline, pip-only + 1 guard model)
1 deterministic compile + JCS→SHA256 input hash (also rigorizes v1→v2 proof). 2 trait-vector+persona = Pydantic v2 +version, Pyrmute migrations, Git immutable per-edit files. 3 pre-apply promptfoo gate (contains/regex safety + calibrated llm-rubric fidelity), gate on exit code. 4 apply = validate-content→atomic→keep-current-on-fail + last-known-good one-step rollback. 5 every generation → Llama Guard 3 un-bypassable. 6 one JSONL line/session w/ persona_version+config_hash+experiment_id.
Caveats: bit-for-bit repro hard (use input-hash); llm-judge must be human-calibrated before blocking; regex guardrails evadable→pair w/ model classifier; DSPy prompts not portable across versions.
