#!/usr/bin/env bash
# rollback.sh -- one-command restore of the most recent go_live backups.
#
# Restores conf.yaml + rem-persona-LIVE-conf.txt from the newest timestamped
# backups written by go_live.sh, re-validates the conf YAML, restarts rem-avatar,
# and re-syncs the baseline tripwire to the restored files.
#
#   usage: rollback.sh [--yes]
set -euo pipefail

SLIDER="$HOME/work/slider_system"
BUILD="$SLIDER/build"
GOLIVE="$SLIDER/go_live"
CONF="$HOME/ai-character/avatar/Open-LLM-VTuber/conf.yaml"
MIRROR="$HOME/ai-character/rem-persona-LIVE-conf.txt"
RUBRIC="$HOME/ai-character/training/brain_eval/persona_rubric.md"
BASELINE="$BUILD/.live_baseline_hashes.txt"
BACKUPS="$GOLIVE/backups"
PY="$BUILD/.venv/bin/python"; [ -x "$PY" ] || PY="python3"
sha(){ sha256sum "$1" | awk '{print $1}'; }

CONF_BAK="$(ls -1t "$BACKUPS"/conf.yaml.bak.golive-* 2>/dev/null | head -1 || true)"
MIRROR_BAK="$(ls -1t "$BACKUPS"/rem-persona-LIVE-conf.txt.bak.golive-* 2>/dev/null | head -1 || true)"
[ -n "$CONF_BAK" ] && [ -n "$MIRROR_BAK" ] || { echo "no go_live backups found in $BACKUPS"; exit 1; }

echo "Most recent backups:"
echo "  conf   : $CONF_BAK"
echo "  mirror : $MIRROR_BAK"
if [ "${1:-}" != "--yes" ]; then
  echo "Re-run with --yes to restore these over the live files + restart rem-avatar."
  exit 0
fi

# validate the backup parses before we trust it
"$PY" -c "import yaml; yaml.safe_load(open('$CONF_BAK',encoding='utf-8')); print('backup conf YAML valid')"

cp -a "$CONF_BAK" "$CONF"
cp -a "$MIRROR_BAK" "$MIRROR"
echo "restored conf.yaml + mirror from backups"

sudo systemctl restart rem-avatar
sleep 3
if [ "$(systemctl is-active rem-avatar || true)" != "active" ]; then
  echo "WARNING: rem-avatar not active after restart -- investigate."; exit 2
fi

{ echo "$(sha "$CONF")  $CONF"; echo "$(sha "$MIRROR")  $MIRROR"; echo "$(sha "$RUBRIC")  $RUBRIC"; } > "$BASELINE"
echo "rollback complete; baseline tripwire re-synced. rem-avatar active."
