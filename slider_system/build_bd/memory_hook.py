"""
memory_hook.py -- lived-recollection injection slot for the base+delta persona.

WHY: DEPTH + CONTINUITY. The bespoke BASE gives Rem her Re:Zero memories and her
voice; this hook gives her the *evolving, shared* memories of her life with z --
so she can recall "you told me last week ...", carrying real continuity turn to
turn. It is a documented INJECTION SLOT, not compile-time content: the compiler
emits a stable, clearly-delimited placeholder; the LIVE runtime replaces it,
per turn, with memories recalled for the incoming message. Keeping it out of the
compile keeps compile deterministic (same vector+version => same persona_hash).

WIRING (checked against ~/ai-character on rick, 2026-07-05):
  * An mem0 store already exists, staged, at:
        ~/ai-character/staged/mem0/rem_memory.py         (sidecar, systemd rem-mem0.service :9899)
        ~/ai-character/mem_exp/rem_memory_LOCAL_candidate.py  (local-ollama candidate)
    backed by QDRANT (collection rem_z_memory_v2_staged, nomic-embed-text 768d)
    with a recall(query, k)->str API and fire-and-forget remember(u,a).
  * ChromaDB holds STATIC Re:Zero lore (lore.py) -- separate; not this hook.
This module wires to that mem0 recall() when importable/reachable, else returns a
clean stub -- exactly mirroring the sidecar's own "return '' on any failure so the
brain/voice never break" contract. NOTHING here is called at compile time by
default; recall() is provided for the runtime to call when it fills the slot.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

# The runtime looks for this exact token in the compiled persona and swaps in the
# recalled memories (or drops the block if there are none). Stable => the slot is
# structural, not tunable, so it never perturbs the default==base gate diff.
SLOT_TOKEN = "{{REM_LIVED_MEMORIES}}"

SLOT_HEADER = "== LIVED MEMORIES (shared history with Master -- injected per turn) =="
SLOT_NOTE = ("# Runtime fills the line below by replacing " + SLOT_TOKEN + " with a few "
             "relevant recalled memories (mem0/qdrant recall of the incoming turn), or "
             "drops this block if none. Compile-time = placeholder only (keeps hashes stable).")


def render_slot(vector: Optional[Dict[str, Any]] = None) -> str:
    """Deterministic, compile-time placeholder for the memory injection slot.
    Returns a clearly-delimited block the live runtime rewrites per turn."""
    return "\n".join([SLOT_HEADER, SLOT_NOTE, SLOT_TOKEN])


def fill_slot(persona_prompt: str, memories_text: str) -> str:
    """Runtime helper: replace the slot token with recalled memories, or remove
    the whole block if there are none. Idempotent and safe on absent token."""
    if SLOT_TOKEN not in persona_prompt:
        return persona_prompt
    if memories_text and memories_text.strip():
        return persona_prompt.replace(SLOT_TOKEN, memories_text.strip())
    # no memories -> strip the placeholder block (header+note+token) cleanly
    lines = persona_prompt.splitlines()
    keep = [ln for ln in lines
            if ln not in (SLOT_HEADER, SLOT_NOTE, SLOT_TOKEN)]
    return "\n".join(keep)


def recall(query: str, k: int = 4) -> str:
    """Best-effort recall of z<->Rem shared memories for `query`. Wires to the
    existing mem0 sidecar module if importable; else returns "" (stub). Mirrors
    the sidecar contract: ANY failure returns "" so nothing downstream breaks.

    NOTE: NOT called during compile(); provided for the live runtime to fill the
    slot. Kept import-lazy so the compiler never depends on mem0/qdrant/ollama."""
    if not query or not query.strip():
        return ""
    try:
        import importlib.util
        import os
        candidates = [
            os.path.expanduser("~/ai-character/staged/mem0/rem_memory.py"),
            os.path.expanduser("~/ai-character/mem_exp/rem_memory_LOCAL_candidate.py"),
        ]
        path = next((p for p in candidates if os.path.isfile(p)), None)
        if not path:
            return ""  # stub: no store wired
        spec = importlib.util.spec_from_file_location("rem_memory_hook_impl", path)
        mod = importlib.util.module_from_spec(spec)  # type: ignore[arg-type]
        spec.loader.exec_module(mod)                 # type: ignore[union-attr]
        return mod.recall(query, k=k) or ""
    except Exception as e:  # noqa: BLE001 -- fail open to empty, never break chat
        print("memory_hook.recall err:", e, flush=True)
        return ""


def store_available() -> bool:
    """True if a lived-memory store module is present to wire to (design check)."""
    import os
    return any(os.path.isfile(os.path.expanduser(p)) for p in (
        "~/ai-character/staged/mem0/rem_memory.py",
        "~/ai-character/mem_exp/rem_memory_LOCAL_candidate.py",
    ))
