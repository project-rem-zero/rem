#!/usr/bin/env python3
"""
splice_persona.py -- YAML-AWARE splice of ONLY character_config.persona_prompt.

Unlike a blind sed, this:
  * structurally locates the `persona_prompt:` block scalar under character_config
    (by key indentation), replacing ONLY that block's content lines;
  * preserves EVERY other byte of conf.yaml verbatim -- all other keys, values,
    comments, ordering, block styles (llm/voice/VAD config untouched);
  * after writing, RE-PARSES the result and PROVES the parsed mapping is identical
    to the original everywhere except character_config.persona_prompt, and that
    persona_prompt now equals the staged persona text. Any mismatch -> exit 2.

usage: splice_persona.py <conf_in> <persona_txt> <conf_out>
Prints a machine-readable summary line and a human diff summary.
"""
from __future__ import annotations
import sys, re, copy
import yaml

SENTINEL = "\x00__PERSONA_SENTINEL__\x00"


def leading_spaces(s: str) -> int:
    return len(s) - len(s.lstrip(" "))


def find_persona_block(lines):
    """Return (key_idx, content_start, content_end_exclusive, key_indent, content_indent)."""
    key_idx = None
    for i, ln in enumerate(lines):
        m = re.match(r"^(\s*)persona_prompt:\s*(\|-?|\|\+?|>-?)?\s*$", ln)
        if m:
            key_idx = i
            key_indent = len(m.group(1))
            style = m.group(2) or ""
            break
    if key_idx is None:
        raise SystemExit("splice: could not find a 'persona_prompt:' block-scalar key line")
    if "|" not in style:
        raise SystemExit(f"splice: persona_prompt is not a literal block scalar (style={style!r}); refusing")
    # content runs from key_idx+1 while blank OR indented deeper than the key
    j = key_idx + 1
    content_indent = None
    while j < len(lines):
        ln = lines[j]
        if ln.strip() == "":
            j += 1
            continue
        ind = leading_spaces(ln)
        if ind <= key_indent:
            break
        if content_indent is None:
            content_indent = ind
        j += 1
    if content_indent is None:
        content_indent = key_indent + 2
    return key_idx, key_idx + 1, j, key_indent, content_indent


def structural_equal_except_persona(orig: dict, new: dict) -> bool:
    a = copy.deepcopy(orig)
    b = copy.deepcopy(new)
    for d in (a, b):
        d.get("character_config", {})["persona_prompt"] = SENTINEL
    return a == b


def main():
    if len(sys.argv) != 4:
        raise SystemExit("usage: splice_persona.py <conf_in> <persona_txt> <conf_out>")
    conf_in, persona_txt_path, conf_out = sys.argv[1:4]

    with open(conf_in, encoding="utf-8") as fh:
        raw = fh.read()
    orig = yaml.safe_load(raw)
    if not isinstance(orig, dict) or "character_config" not in orig \
            or "persona_prompt" not in orig["character_config"]:
        raise SystemExit("splice: conf_in has no character_config.persona_prompt")

    with open(persona_txt_path, encoding="utf-8") as fh:
        persona = fh.read()
    # a literal block scalar |- carries no trailing newline; normalise the target.
    persona_body = persona.rstrip("\n")

    keep_nl = raw.endswith("\n")
    lines = raw.split("\n")
    if keep_nl and lines and lines[-1] == "":
        lines = lines[:-1]  # drop the artefact empty trailing element

    key_idx, cstart, cend, key_indent, content_indent = find_persona_block(lines)

    pad = " " * content_indent
    new_block = []
    for pl in persona_body.split("\n"):
        new_block.append("" if pl == "" else pad + pl)

    new_lines = lines[:cstart] + new_block + lines[cend:]
    new_raw = "\n".join(new_lines) + ("\n" if keep_nl else "")

    # ---- verification (fail-closed) ----
    new = yaml.safe_load(new_raw)
    if not structural_equal_except_persona(orig, new):
        raise SystemExit("splice: VERIFY FAILED -- a key OTHER than persona_prompt changed. Aborting.")
    got = new["character_config"]["persona_prompt"]
    if got != persona_body:
        raise SystemExit("splice: VERIFY FAILED -- new persona_prompt does not match staged text. Aborting.")

    with open(conf_out, "w", encoding="utf-8") as fh:
        fh.write(new_raw)

    changed = orig["character_config"]["persona_prompt"] != persona_body
    orig_keys = sorted(_all_paths(orig))
    new_keys = sorted(_all_paths(new))
    print(f"SPLICE_OK conf_out={conf_out} persona_changed={changed} "
          f"other_keys_preserved={structural_equal_except_persona(orig, new)} "
          f"orig_block_lines={cend-cstart} new_block_lines={len(new_block)} "
          f"total_keys_orig={len(orig_keys)} total_keys_new={len(new_keys)} "
          f"key_indent={key_indent} content_indent={content_indent}")
    print(f"HUMAN: replaced persona_prompt block (lines {cstart+1}..{cend} of conf_in) "
          f"with {len(new_block)} staged lines; all {len(orig_keys)} other key-paths identical.")


def _all_paths(obj, prefix=""):
    out = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{prefix}.{k}" if prefix else str(k)
            out.append(p)
            out.extend(_all_paths(v, p))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            p = f"{prefix}[{i}]"
            out.append(p)
            out.extend(_all_paths(v, p))
    return out


if __name__ == "__main__":
    main()
