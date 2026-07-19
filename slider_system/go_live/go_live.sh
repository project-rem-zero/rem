#!/usr/bin/env bash
# go_live.sh -- GATED live-apply ritual for a compiled slider persona.
#
#   usage: go_live.sh <preset> <approval-token-path> [--dry-run|--live]
#
# Default is --dry-run: it does EVERYTHING against a throwaway COPY
# (conf.yaml.golivetest) to PROVE the YAML-aware splice preserves every other
# conf.yaml key, validates, and changes ONLY persona_prompt. It NEVER restarts
# rem-avatar and NEVER writes the live conf.yaml in dry-run.
#
# --live (owner/coordinator only) additionally writes the real conf.yaml +
# mirror, restarts rem-avatar, verifies, logs an audit record, and updates the
# baseline hash tripwire. Safety pattern copied from rem-armswitch.sh:
# backup -> edit -> yaml-validate -> restore-on-fail -> restart -> verify.
set -euo pipefail

# ---- paths ----
SLIDER="$HOME/work/slider_system"
BUILD="$SLIDER/build"
GOLIVE="$SLIDER/go_live"
CONF="$HOME/ai-character/avatar/Open-LLM-VTuber/conf.yaml"
MIRROR="$HOME/ai-character/rem-persona-LIVE-conf.txt"
RUBRIC="$HOME/ai-character/training/brain_eval/persona_rubric.md"
BASELINE="$BUILD/.live_baseline_hashes.txt"
BACKUPS="$GOLIVE/backups"
LKG="$GOLIVE/last_known_good"
AUDIT="$GOLIVE/live_apply_audit.log"
TS="$(date +%Y%m%d-%H%M%S)"

mkdir -p "$BACKUPS" "$LKG"

# ---- args ----
PRESET="${1:-}"
TOKEN="${2:-}"
MODE="${3:---dry-run}"
[ -n "$PRESET" ] && [ -n "$TOKEN" ] || { echo "usage: go_live.sh <preset> <approval-token-path> [--dry-run|--live]"; exit 1; }
case "$MODE" in --dry-run|--live) ;; *) echo "bad mode: $MODE (want --dry-run|--live)"; exit 1;; esac

STAGED_TXT="$BUILD/staged_out/$PRESET.txt"
[ -f "$STAGED_TXT" ] || { echo "ABORT: no compiled persona at $STAGED_TXT (compile the preset first)"; exit 1; }

PY="$BUILD/.venv/bin/python"; [ -x "$PY" ] || PY="python3"
sha(){ sha256sum "$1" | awk '{print $1}'; }

echo "=============================================================="
echo " go_live.sh  preset=$PRESET  mode=$MODE  ts=$TS"
echo "=============================================================="

# (a) approval token must exist ------------------------------------------------
if [ ! -f "$TOKEN" ]; then echo "ABORT (a): approval token not found: $TOKEN"; exit 2; fi
APPROVED_BY="$(grep -oE 'approved_by[=: ]+[^ ]+' "$TOKEN" 2>/dev/null | head -1 | sed -E 's/approved_by[=: ]+//')"
[ -n "$APPROVED_BY" ] || APPROVED_BY="$(whoami)"
echo "(a) OK  approval token present ($TOKEN, approved_by=$APPROVED_BY)"

# (b) baseline tripwire: live files must match recorded hashes -----------------
declare -A WANT
while read -r h p; do [ -n "$h" ] && WANT["$p"]="$h"; done < "$BASELINE"
drift=0
for f in "$CONF" "$MIRROR" "$RUBRIC"; do
  want="${WANT[$f]:-}"; have="$(sha "$f")"
  if [ -z "$want" ]; then echo "  ! no baseline entry for $f"; drift=1
  elif [ "$want" != "$have" ]; then echo "  ! DRIFT $f  want=$want have=$have"; drift=1
  else echo "  ok baseline match: $(basename "$f")"; fi
done
if [ "$drift" != "0" ]; then echo "ABORT (b): live files drifted from baseline -- refuse to apply."; exit 3; fi
echo "(b) OK  live files match baseline tripwire"

# (c) timestamped backups of BOTH live files -----------------------------------
CONF_BAK="$BACKUPS/conf.yaml.bak.golive-$TS"
MIRROR_BAK="$BACKUPS/rem-persona-LIVE-conf.txt.bak.golive-$TS"
cp -a "$CONF" "$CONF_BAK"
cp -a "$MIRROR" "$MIRROR_BAK"
echo "(c) OK  backups -> $CONF_BAK ; $MIRROR_BAK"

# (d) safety-assert the staged persona -----------------------------------------
if ! "$PY" "$GOLIVE/safety_assert.py" "$STAGED_TXT" >/tmp/go_live_safety.$$ 2>&1; then
  echo "ABORT (d): safety_assert FAILED for $PRESET"; cat /tmp/go_live_safety.$$; rm -f /tmp/go_live_safety.$$; exit 4
fi
rm -f /tmp/go_live_safety.$$
echo "(d) OK  safety_assert: all required clauses present in $PRESET"

# (g') snapshot the CURRENT live persona as last_known_good (for one-cmd rollback)
cp -a "$MIRROR" "$LKG/rem-persona-LIVE-conf.txt.pre-$PRESET-$TS"
"$PY" - "$CONF" "$LKG/persona_prompt.pre-$PRESET-$TS.txt" <<'PY'
import sys, yaml
d = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
open(sys.argv[2], "w", encoding="utf-8").write(d["character_config"]["persona_prompt"])
PY
echo "(g) OK  last_known_good snapshot of current live persona saved"

# choose the target: real files (--live) or a throwaway copy (--dry-run) --------
if [ "$MODE" = "--dry-run" ]; then
  WORK_CONF="$CONF.golivetest"; WORK_MIRROR="$GOLIVE/rem-persona-LIVE-conf.golivetest.txt"
  cp -a "$CONF" "$WORK_CONF"; cp -a "$MIRROR" "$WORK_MIRROR"
  echo "--- DRY-RUN: operating on COPY $WORK_CONF (live conf.yaml is NOT touched) ---"
else
  WORK_CONF="$CONF"; WORK_MIRROR="$MIRROR"
  echo "--- LIVE: operating on the REAL conf.yaml + mirror ---"
fi

# (e) YAML-AWARE splice of ONLY persona_prompt + mirror write -------------------
if ! "$PY" "$GOLIVE/splice_persona.py" "$WORK_CONF" "$STAGED_TXT" "$WORK_CONF.new" ; then
  echo "ABORT (e): splice failed/verify failed."
  [ "$MODE" = "--live" ] && { echo "restoring live conf from backup"; cp -a "$CONF_BAK" "$CONF"; }
  exit 5
fi
mv "$WORK_CONF.new" "$WORK_CONF"
cp -a "$STAGED_TXT" "$WORK_MIRROR"
echo "(e) OK  spliced persona_prompt + wrote mirror"

# (f) YAML validate -> restore on ANY failure ----------------------------------
if ! "$PY" -c "import sys,yaml; yaml.safe_load(open('$WORK_CONF',encoding='utf-8')); print('conf YAML valid')"; then
  echo "ABORT (f): spliced conf.yaml INVALID."
  if [ "$MODE" = "--live" ]; then echo "restoring live conf + mirror from backups"; cp -a "$CONF_BAK" "$CONF"; cp -a "$MIRROR_BAK" "$MIRROR"; fi
  exit 6
fi
echo "(f) OK  spliced conf.yaml parses"

# proof for dry-run: only persona_prompt changed; everything else byte/loadable-identical
if [ "$MODE" = "--dry-run" ]; then
  echo "----- DRY-RUN PROOF: diff (live conf.yaml vs golivetest) -----"
  rawdiff="$(diff "$CONF" "$WORK_CONF" || true)"
  rm=$(printf '%s\n' "$rawdiff" | grep -cE '^< ' || true)
  add=$(printf '%s\n' "$rawdiff" | grep -cE '^> ' || true)
  hunks=$(printf '%s\n' "$rawdiff" | grep -cE '^[0-9].*[acd]' || true)
  echo "    raw text diff: lines_removed=$rm lines_added=$add  contiguous_hunks=$hunks (expect 1 = the persona block)"
  "$PY" - "$CONF" "$WORK_CONF" <<'PY'
import sys, yaml
a = yaml.safe_load(open(sys.argv[1], encoding="utf-8"))
b = yaml.safe_load(open(sys.argv[2], encoding="utf-8"))
def paths(o,p=""):
    r={}
    if isinstance(o,dict):
        for k,v in o.items():
            q=f"{p}.{k}" if p else str(k); r.update(paths(v,q))
    elif isinstance(o,list):
        for i,v in enumerate(o): r.update(paths(v,f"{p}[{i}]"))
    else: r[p]=o
    return r
pa,pb=paths(a),paths(b)
diff=[k for k in set(pa)|set(pb) if pa.get(k)!=pb.get(k)]
print("    leaf key-paths total   :", len(pa))
print("    leaf key-paths CHANGED :", len(diff), "->", diff)
print("    persona_prompt changed :", a["character_config"]["persona_prompt"]!=b["character_config"]["persona_prompt"])
assert diff==["character_config.persona_prompt"], f"UNEXPECTED extra changes: {diff}"
print("    VERDICT: ONLY character_config.persona_prompt changed; all other conf.yaml keys preserved.")
PY
  echo "----- end proof -----"
  echo
  echo "DRY-RUN complete. No live file touched. rem-avatar NOT restarted."
  echo "Cleaning throwaway copies."
  rm -f "$WORK_CONF" "$WORK_MIRROR"
  echo "Would-audit (not written in dry-run): preset=$PRESET persona_hash=$(sha "$STAGED_TXT") approved_by=$APPROVED_BY"
  exit 0
fi

# ================= LIVE ONLY beyond this point =================
# (h) restart rem-avatar + verify ----------------------------------------------
echo "(h) restarting rem-avatar ..."
sudo systemctl restart rem-avatar
sleep 3
if [ "$(systemctl is-active rem-avatar || true)" != "active" ]; then
  echo "ABORT (h): rem-avatar did NOT come back active. Restoring conf + mirror + restart."
  cp -a "$CONF_BAK" "$CONF"; cp -a "$MIRROR_BAK" "$MIRROR"
  sudo systemctl restart rem-avatar || true
  exit 7
fi
echo "(h) OK  rem-avatar active"

# (i) audit log + update baseline tripwire -------------------------------------
NEW_CONF_HASH="$(sha "$CONF")"; NEW_MIRROR_HASH="$(sha "$MIRROR")"; RUBRIC_HASH="$(sha "$RUBRIC")"
PERSONA_HASH="$(sha "$STAGED_TXT")"
printf '{"ts":"%s","preset":"%s","persona_hash":"%s","approved_by":"%s","conf_backup":"%s","mirror_backup":"%s","new_conf_sha":"%s","new_mirror_sha":"%s"}\n' \
  "$TS" "$PRESET" "$PERSONA_HASH" "$APPROVED_BY" "$CONF_BAK" "$MIRROR_BAK" "$NEW_CONF_HASH" "$NEW_MIRROR_HASH" >> "$AUDIT"
{ echo "$NEW_CONF_HASH  $CONF"; echo "$NEW_MIRROR_HASH  $MIRROR"; echo "$RUBRIC_HASH  $RUBRIC"; } > "$BASELINE"
echo "(i) OK  audit appended -> $AUDIT ; baseline tripwire updated -> $BASELINE"
echo "LIVE apply complete for preset=$PRESET."
