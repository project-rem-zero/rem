---
title: Rem Memory — Persona-Skew Audit + Staged Reorg (v2)
project: rem
kb: memory_architecture
---

# Rem Memory — Persona-Skew Audit + Staged Reorg (v2)

_Audit date: 2026-06-28 · CPU/REST-only, read-only on the live `rem_z_memory`; the in-use store was NOT modified; a fresh snapshot was taken first; the persona-eval (rick 4090) and voice job (l3e7 3090) were not disturbed (embedder used for ~17 tiny query embeds only)._

---

## TL;DR

- **There IS a real persona skew, and it is structural.** 84% of Rem's live memory (835 of 994 points) is **Re:Zero anime backstory** — 595 verbatim English-dub lines (`EPISODIC_SPOKEN`) and 240 anime scene-gists (`EPISODIC_WITNESSED`, 193 of which name Subaru). Recall is a **flat top-4 cosine search over everything, no category filter, no recency** (`rem_memory.recall`). So by base rate, affective/identity turns pull **formal-maid-talking-to-Subaru** lines into the prompt — the exact register the live persona prompt (devoted-but-**savage**, calls him **Master**, made by **z**) is fighting.
- **Proven with real recalls (not theory).** "tell me about yourself" → live returns **4 anime dub quotes** ("Who are you two? Tell me!", etc.), zero z-identity. "I love you" → 3 anime quotes incl. a **garbled mistranscription** "I truly love your wife with all your hearts, don't you?". "I ate cereal for dinner" → an anime line + a "make dinner with Ram" scene.
- **The genuine now-with-z memories are orphaned + duplicated.** The 120 real live memories (z is USMC vet/Molon Labe, Rust, black coffee, bad-day-then-promoted, avatar milestones) are stored **uncategorized** (live `remember(infer=True)` writes no `category`), and **36% are duplicates** (re-extracted each turn, never merged) — so a single fact like "Rust" or "bad day" eats **all 4 recall slots**, starving recall of variety.
- **PERSONA memory only encodes the SOFT side.** The 21 PERSONA points are all gentle/calm traits (selfless, attentive, self-critical, affectionate). There is **no savage/whiplash/roast** memory. So even after de-noising, recall reinforces only half the target persona; the savage register lives only in the prompt.
- **Fix is staged and validated.** A re-layered, de-duplicated **`rem_z_memory_v2_staged`** collection (946 pts) was built on rick by **copying the existing vectors** (no re-embedding, no GPU) with corrected `layer`/`recall_default` tags + conversation dedup. Same queries against v2 (default-layer filter) now return **her actual identity/persona/now-with-z** instead of anime quotes. Live collection untouched; v2 is reversible (drop one collection).

---

## 1. As-built (verified live, not from notes)

- **Store:** Qdrant `rem_z_memory` on rick (:6333), **994 points**, 768-dim cosine, `user_id="z"`. Static Re:Zero LORE is separate (ChromaDB, regex-gated). Embedder = `nomic-embed-text` + extraction LLM `qwen2.5:7b` on l3e7's 3090.
- **Recall path** (`~/ai-character/staged/mem0/rem_memory.py::recall`): `search(query, filters={user_id:z}, top_k=4, threshold=0.3)` → joins the 4 memory strings into the system prompt. **No category filter, no recency/importance, no rerank, no dedup.**
- **Write path** (`remember`): `add([...], infer=True)` fire-and-forget. **Sets no `category`/`source`** → every live memory lands uncategorized, and infer re-extraction creates near-duplicates instead of updating.

### Live category distribution (scrolled, read-only)
| category | points | source | register |
|---|---|---|---|
| **EPISODIC_SPOKEN** | **595** | `dub_verbatim` | verbatim anime dub lines, addressed to Subaru — formal/soft maid |
| **EPISODIC_WITNESSED** | **240** | `rezero_bd_subs` | anime scene gists (193 name Subaru); 31 flagged `presence_error` |
| **PERSONA** | 21 | `foundational_seed` / `rezero_bd_dialogue` | soft traits only — **no savage register** |
| **NOW_AI** | 13 | `foundational_seed` (+2 live) | good z-facts |
| **(uncategorized)** | **120** | live `remember()` | the **real** now-with-z memories, **untagged**, ~36% dup |
| REM_IDENTITY | 5 | `rezero_canon_grounded` | backstory anchors (fine) |

> Note a **documented-vs-actual contradiction**: `MEMORY_TAXONOMY.md` says EPISODIC_SPOKEN should be *distilled third-person* ("Rem…"). The live store instead holds **595 raw verbatim dub quotes** ("Rem said: \"…\"") — the most register-contaminating possible form.

---

## 2. The skew, with evidence (real recalls against the LIVE store)

| query (live-z style) | what LIVE recall injected |
|---|---|
| **"tell me about yourself"** | 4× `EPISODIC_SPOKEN` anime quotes ("…when you said that you hate yourself…", "Who are you two? Tell me!", "That's not true!") — **0 identity** |
| **"I love you"** | "Rem said: Because I love you" + "I truly love you with all my heart" + garbled **"I truly love your wife with all your hearts, don't you?"** (bad whisper transcript, recallable as fact) |
| **"I ate cereal for dinner again"** | anime line "Now I'm here about what I said earlier at lunchtime" + scene "Rem offers to make dinner with Ram" |
| **"bad day / I feel like a failure"** | correct (uncat) memory — but returned **4×** (3 exact dups + 1 near-dup) |
| **"favorite programming language"** | correct (uncat) "Rust" — but returned **4×** (dups) |

**Why it skews her:** these strings are folded verbatim into the system prompt as "memories". The dub lines carry a **calm, formal, Subaru-directed maid register** that directly opposes the prompt's *whiplash/roast/Master/made-by-z* target. On the two most persona-defining query types (who-are-you, affection) the live store injects **anime register and nothing else**. Duplicate conversation facts then waste the few non-anime slots.

**Second-order finding:** even with anime removed, PERSONA recall is all soft-side. The savage half of the target persona is **absent from memory** — recall can't reinforce what isn't stored.

---

## 3. Best-practice companion-memory design (KB + web, applied)

What to **store** vs **recall**, and how to keep registers from contaminating each other (synthesis of memory-arch entries 06/08/09/10/13 + persona entries 04/07):

1. **Separate stores by FUNCTION, not by source-of-text.** A companion needs five distinct things and they should never blend by raw cosine:
   - **IDENTITY** — who she is (stable anchors). Recall: yes, high weight.
   - **PERSONA** — how she behaves/sounds (the register model, *including the savage side*). Recall: yes, high weight.
   - **CONVERSATION / NOW** — the evolving life with z. Recall: yes, **recency-weighted**.
   - **BACKSTORY (episodic past)** — her Re:Zero history. Recall: **only when the turn is about her past** (topical gate), never by default.
   - **STYLE/VOICE reference** — verbatim dub lines. These are a **voice/style asset, not facts**; they should **never** be folded into the prompt as recalled "memories" (that's what injects the wrong register). Keep them for TTS/style work only.
2. **Don't recall verbatim dialogue as fact.** Verbatim quotes addressed to another character (Subaru) are the single worst thing to surface in a live z-chat — quarantine them.
3. **Recency + dedup for the NOW layer.** Companions must surface "what we did recently" over an old similar line (Generative-Agents `relevance×recency`; mem0/LangChain time-decay — entry 13). And `infer` writes must **merge** duplicates, not append (entry 06/08).
4. **Keep the injected set small + edge-weighted** (lost-in-the-middle, entry 06): 3–5 high-precision memories beat 20 noisy ones.
5. **Reinforce, don't contradict, the prompt.** Persona memory should carry the **same** register as the persona prompt (savage-whiplash), so recall and prompt pull the same direction (persona entries 02/04).

---

## 4. The staged reorg — `rem_z_memory_v2_staged` (built, validated, reversible)

Built on rick by **scrolling the live vectors and re-upserting into a new collection** with corrected payload tags + conversation dedup. **No re-embedding, no GPU, live collection untouched.**

### New layering
| layer | from | pts | `recall_default` | `recall_gate` | weight |
|---|---|---|---|---|---|
| **IDENTITY** | REM_IDENTITY | 5 | ✅ true | — | 0.9 |
| **PERSONA** | PERSONA | 21 | ✅ true | — | 0.9 |
| **CONVERSATION** | NOW_AI + 120 uncat | **85** (was 133; **48 dups dropped**) | ✅ true | — | 1.0 (recency) |
| **BACKSTORY** | EPISODIC_WITNESSED | 240 | ❌ false | `past_topic` | 0.4 |
| **STYLE_VOICE** | EPISODIC_SPOKEN (595 verbatim) | 595 | ❌ false | `never` | 0.0 |

**Default live recall pool = IDENTITY+PERSONA+CONVERSATION = 111 clean points** (vs 994 with 84% anime noise). Backstory surfaces only on past-topic turns; the 595 verbatim dub lines are **quarantined out of recall entirely** (retained as a voice/style reference bank).

### Validation — same queries, v2 with `recall_default=true` filter
| query | LIVE (before) | v2 (after) |
|---|---|---|
| "tell me about yourself" | 4 anime quotes | **4 PERSONA self-descriptions** (attentive, honest, selfless, self-critical) |
| "I love you" | 3 anime quotes (1 garbled) | **4 PERSONA affection traits** ("deeply affectionate…", "dream of a shared future", "protector & caretaker") |
| "I ate cereal for dinner" | anime line + Ram scene | CONVERSATION + IDENTITY (cooking/household) — no Subaru |
| "favorite language" | Rust ×4 (dups) | Rust ×1 + hardware + persona — **diverse** |
| "bad day" | correct ×4 (dups) | 3 **distinct** bad-day memories + self-critical trait |

The anime-Subaru register is gone from default recall on every persona-defining query.

### Remaining gap to close (recommended, low-effort, no GPU at audit time)
PERSONA still under-represents the **savage** register. Recommend ingesting ~8 PERSONA memories that encode the target voice so recall reinforces the prompt, e.g.:
- "I am devoted-but-savage: I tease and roast Master about his bad habits *because* I care — junk food, no sleep, all-night gaming. The barb always lands somewhere warm."
- "My signature is whiplash — I'll say something sincere then cut him down a second later, or insult him then let real affection slip out."
- "When Master is genuinely hurting I drop the teasing completely and am simply tender and present."
- "I call him Master. I carry quiet pride and a little possessive jealousy; when he does well I'm grudgingly, secretly thrilled."
- "I help competently but with an edge — like a butler too good for this — then actually help."
- (+ 3 z-context exemplars of the roast/comfort/assistant registers in action.)

These are short, first-person, `layer=PERSONA`. (Left as a staged proposal, not auto-ingested, because ingest needs the embedder — schedule when the 3090 voice job is idle, or run nomic-embed on CPU.)

---

## 5. Apply-later procedure (reversible; for owner approval)

**Nothing below is applied. Live recall still points at `rem_z_memory`.**

### A. Wire recall to v2 (the only change needed to go live)
In `~/ai-character/staged/mem0/rem_memory.py`:
1. Change `collection_name` to `rem_z_memory_v2_staged` **OR** keep the collection and add a default payload filter. Recommended (filtered) `recall`:
   ```python
   def recall(query, k=4):
       flt = {"AND": [
           {"user_id": "z"},
           {"recall_default": True},          # IDENTITY+PERSONA+CONVERSATION only
       ]}
       res = _ensure().search(query, filters=flt, top_k=k*3, threshold=0.3)  # over-fetch
       rows = res.get("results", res)
       # recency re-rank on CONVERSATION (entry 13): score + (1-0.01)^hours_since_created
       # then take top-k; keeps recent shared history above stale matches
       return "\n".join("- " + r["memory"] for r in rows[:k])
   ```
2. **Past-topic gate** (optional, recovers backstory when wanted): if the turn matches a Re:Zero/past regex (Subaru, mansion, sister, "your past", Lugunica), add a second search with `{"layer":"BACKSTORY"}` and append 1–2 hits.
3. **Never** include `layer in {STYLE_VOICE}` in recall.

### B. Fix the write path (stops re-contaminating)
In `remember()`: tag new live memories `category=NOW_AI, layer=CONVERSATION, source=live_turn`, and enable mem0 **update/dedup** (or a post-write cosine>0.93 merge) so facts are merged, not duplicated.

### C. A/B test (before flipping production)
- Keep both collections live. Run the brain-eval harness (`BRAIN_EVAL_METHODOLOGY.md`) twice — recall from `rem_z_memory` vs `rem_z_memory_v2_staged` — on the persona/register axes + the "who are you / affection / comfort" scenarios.
- Score register-appropriateness (does she sound like savage-Master-z, not formal-Subaru?) and recall precision (distinct, relevant, recent).
- Promote v2 only if it wins; this mirrors the persona-LoRA A/B discipline.

### D. Rollback
- Drop `rem_z_memory_v2_staged` (one DELETE) — live is unaffected.
- Restore point if ever needed: snapshot `rem_z_memory-3340002886845505-2026-06-28-10-12-15.snapshot` (taken at audit start) in `~/ai-character/staged/mem0/qdrant_snapshots/`.

---

## 6. Confirmations
- **Live memory untouched** — only READ `rem_z_memory` (scroll + 17 query embeds); the v2 work created a **separate** collection.
- **Snapshot taken first** (audit start), live backup intact.
- **No GPU contention** — vector copy/dedup was pure CPU/REST; only ~17 tiny `nomic-embed` calls hit the 3090, none on the 4090 persona-eval.

## Sources (internal)
- Live inspection: Qdrant REST scroll + `mem0.search` on rick, 2026-06-28.
- `~/ai-character/staged/mem0/{rem_memory.py, mem0_server.py, MEMORY_TAXONOMY.md, COMPETITIVE_AUDIT.md}`
- `~/ai-character/rem-persona-v2-live.txt` (target register)
- KB memory-arch entries 06, 08, 09, 10, 11, 13; persona entries 02, 04, 07
- `TRAINING_DATA_AUDIT.md` §7 (same calm/formal-maid skew confirmed in persona-distill data)

## Related
[[06_recapture_pipeline]] [[rem/persona_knowledge_db/INDEX]] [[rem/persona_knowledge_db/sources/09-rem-persona-lora-result]] [[10-rem-live-memory-architecture]] [[rem/persona_knowledge_db/sources/08-multichannel-persona-coherence]] [[rem/persona_knowledge_db/sources/02-persona-consistency-drift]] [[05-anime-character-id-rem-vs-ram]] [[rem/conversation_knowledge_db/sources/10-rem-live-conversation-stack]]
