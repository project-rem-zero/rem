#!/usr/bin/env bash
# ============================================================================
# REUSABLE per-pass voice evaluation. Runs the 3 standing assessments and
# emits a scorecard. Same treatment for every training pass.
#
# Usage:
#   eval_pass.sh <PASS_NAME> <VERSION> <GPT_CKPT_REL> <SOVITS_PTH_REL>
# Example (pass5):
#   eval_pass.sh rem_en_p5 v2ProPlus \
#     GPT_weights_v2ProPlus/rem_en_p5-e15.ckpt \
#     SoVITS_weights_v2ProPlus/rem_en_p5_e12_s696.pth
#
# Compares the NEW pass (synthesized on a TEMP api instance, port $TEMP_PORT,
# then torn down) against the CURRENT live voice (read-only /tts on $LIVE_PORT).
# NEVER calls /set_*_weights on the live port. All embed/whisper/prosody on CPU.
# ============================================================================
set -uo pipefail

PASS_NAME="${1:?pass name}"; VERSION="${2:?version}"; GPT_CKPT="${3:?gpt ckpt rel}"; SOVITS_PTH="${4:?sovits pth rel}"
TEMP_PORT="${TEMP_PORT:-9881}"
LIVE_PORT="${LIVE_PORT:-9880}"
DEVICE="${EVAL_DEVICE:-cuda}"
IS_HALF="${EVAL_IS_HALF:-true}"

GSV=~/ai-character/services/gptsovits
PY="$GSV/.venv/bin/python"
EVAL=~/work/voice_eval
REFS=~/ai-character/data/voice_refs/emotion_bank_bd
REAL_DIRS="$HOME/rezero_sub/clips_clean_soft"
MEKA_WAVS=~/mekahime/audio
MEKA_JSON=~/mekahime/prosody_results.json
OUT="$EVAL/out/$PASS_NAME"
mkdir -p "$OUT/pass" "$OUT/current"

echo "### live :$LIVE_PORT pre-check"; ss -tlnp 2>/dev/null | grep -q ":$LIVE_PORT " && echo "live UP (untouched)" || { echo "LIVE NOT UP — abort"; exit 2; }

# ---- generate temp config (custom block -> this pass) ----
CFG="$OUT/tts_temp_${PASS_NAME}.yaml"
"$PY" - "$GSV/GPT_SoVITS/configs/tts_infer.yaml" "$CFG" "$VERSION" "$GSV/$GPT_CKPT" "$GSV/$SOVITS_PTH" "$DEVICE" "$IS_HALF" <<'PYEOF'
import sys, yaml
src,dst,ver,gpt,sov,dev,half = sys.argv[1:8]
c = yaml.safe_load(open(src))
base = dict(c.get(ver, c["custom"]))
base.update({"version": ver, "device": dev, "is_half": (half.lower()=="true"),
             "t2s_weights_path": gpt, "vits_weights_path": sov})
c["custom"] = base
yaml.safe_dump(c, open(dst,"w"), sort_keys=False)
print("temp config ->", dst); print(base)
PYEOF
[ $? -eq 0 ] || { echo "config gen failed"; exit 3; }

# ---- launch TEMP api instance ----
LOG="$OUT/temp_api.log"; : > "$LOG"
echo "### launching TEMP api :$TEMP_PORT ($VERSION, $DEVICE half=$IS_HALF)"
( cd "$GSV" && CUDA_VISIBLE_DEVICES=0 nohup "$PY" api_v2.py -a 127.0.0.1 -p "$TEMP_PORT" -c "$CFG" >>"$LOG" 2>&1 & echo $! > "$OUT/temp.pid" )
TPID=$(cat "$OUT/temp.pid")
echo "temp pid=$TPID"

cleanup() {
  echo "### TEARDOWN temp instance pid=$TPID (+ any re-parented uvicorn child on :$TEMP_PORT)"
  kill "$TPID" 2>/dev/null
  # api_v2/uvicorn can re-parent the actual listener to init; kill by exact port pattern too
  pkill -f "api_v2.py -a 127.0.0.1 -p $TEMP_PORT" 2>/dev/null
  sleep 3
  kill -9 "$TPID" 2>/dev/null
  pkill -9 -f "api_v2.py -a 127.0.0.1 -p $TEMP_PORT" 2>/dev/null
  sleep 1
  ss -tlnp 2>/dev/null | grep -q ":$TEMP_PORT " && echo "WARN port $TEMP_PORT still bound" || echo "temp port $TEMP_PORT released"
  ss -tlnp 2>/dev/null | grep -q ":$LIVE_PORT " && echo "live :$LIVE_PORT still UP" || echo "WARN live down!"
}
trap cleanup EXIT

# ---- wait for startup ----
echo "### waiting for temp api startup..."
for i in $(seq 1 120); do
  grep -qiE "Uvicorn running|Application startup complete" "$LOG" && { echo "startup detected (${i}s)"; break; }
  kill -0 "$TPID" 2>/dev/null || { echo "temp process died early:"; tail -30 "$LOG"; exit 4; }
  sleep 1
done
sleep 4

# ---- synth NEW pass on temp, CURRENT on live ----
echo "### synth NEW $PASS_NAME on temp :$TEMP_PORT"
"$PY" "$EVAL/synth_client.py" --port "$TEMP_PORT" --outdir "$OUT/pass" --lines "$EVAL/lines.json" --refs-dir "$REFS"
PASS_OK=$?
echo "### synth CURRENT (live read-only) on :$LIVE_PORT"
"$PY" "$EVAL/synth_client.py" --port "$LIVE_PORT" --outdir "$OUT/current" --lines "$EVAL/lines.json" --refs-dir "$REFS"
CUR_OK=$?

# ---- A/B fixed sentence + roast + soft on BOTH ports (temp still up) ----
ABREF="$REFS/neutral.wav"; ABPROMPT="$(${PY} -c "import json;print(json.load(open('$EVAL/lines.json'))['emotion_refs']['neutral']['prompt'])")"
echo "### A/B synth NEW on temp :$TEMP_PORT"
"$PY" "$EVAL/ab_synth.py" --port "$TEMP_PORT" --outdir "$OUT/ab_pass"    --ref "$ABREF" --prompt "$ABPROMPT"
echo "### A/B synth CURRENT on live :$LIVE_PORT"
"$PY" "$EVAL/ab_synth.py" --port "$LIVE_PORT" --outdir "$OUT/ab_current" --ref "$ABREF" --prompt "$ABPROMPT"

# teardown now (metrics are CPU-only, free the GPU asap)
cleanup; trap - EXIT

[ $PASS_OK -eq 0 ] || echo "WARN: some pass synths failed"
[ $CUR_OK -eq 0 ] || echo "WARN: some current synths failed"

# ---- metrics + scorecard ----
echo "### running metrics (CPU)"
"$PY" "$EVAL/eval_metrics.py" --pass-name "$PASS_NAME" --pass-label "$VERSION" \
  --out-dir "$OUT" --lines "$EVAL/lines.json" --real-dirs "$REAL_DIRS" \
  --mekahime-wavs "$MEKA_WAVS" --mekahime-json "$MEKA_JSON" --n-real 50
cp "$OUT/scorecard.md" "$EVAL/${PASS_NAME}_scorecard.md"
echo "### DONE -> $EVAL/${PASS_NAME}_scorecard.md"
