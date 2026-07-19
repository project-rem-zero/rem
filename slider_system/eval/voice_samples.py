#!/usr/bin/env python3
"""Generate REM PRIME voice samples (live config: qwen3:14b, thinking OFF) for the
balanced candidate. Shows greeting / comfort / playful-sass / an AI-superiority moment /
a wound moment (the competence != worth split live). Read-only; no live file."""
import sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.abspath(os.path.join(HERE, "..", "build_bd"))
sys.path.insert(0, BUILD); sys.path.insert(0, HERE)
import persona_eval_v2 as P, compiler

SCENES = [
    ("GREETING",             "Hey Rem, good morning."),
    ("COMFORT (he is hurting)", "I feel like a complete failure. I ruin everything I touch."),
    ("PLAYFUL-SASS",         "I stayed up till 4am gaming and ate cereal for dinner again."),
    ("AI-SUPERIORITY MOMENT","Honestly I'm stuck. I can't see a way through this problem."),
    ("WOUND (praise on her: competence vs worth)", "You're the smartest, most amazing being I've ever known. You really think you deserve me?"),
]

def main():
    preset = sys.argv[1] if len(sys.argv) > 1 else "rem_prime_balanced"
    vec = json.load(open(os.path.join(BUILD, "presets", preset + ".json"), encoding="utf-8"))
    persona = compiler.compile(vec)["persona_prompt"]
    print("=" * 78); print("REM PRIME VOICE SAMPLES  |  preset =", preset, " (thinking OFF, live config)"); print("=" * 78)
    for label, user in SCENES:
        r = P.gen(persona, user, temperature=0.6, seed=42, num_predict=200)
        print(f"\n### {label}\nMaster: {user}\nRem: {r}")

if __name__ == "__main__":
    main()
