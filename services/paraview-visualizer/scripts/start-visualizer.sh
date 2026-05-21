#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-8093}"
HOST="${HOST:-0.0.0.0}"
DATA_DIR="${DATA_DIR:-/data/case}"
LOAD_FILE="${LOAD_FILE:-HM10k03_kEpsilonC1p44_final_0p06.foam}"
TIMEOUT="${TIMEOUT:-3600}"
PV_HOME="${PV_HOME:-/opt/paraview}"
VIS_HOME="${VIS_HOME:-/opt/paraview/share/paraview-5.6/web/visualizer}"

if [[ ! -d "$DATA_DIR" ]]; then
  echo "ERROR: DATA_DIR does not exist: $DATA_DIR" >&2
  exit 1
fi

if [[ ! -f "$DATA_DIR/$LOAD_FILE" ]]; then
  echo "ERROR: LOAD_FILE not found: $DATA_DIR/$LOAD_FILE" >&2
  echo "Available .foam files:" >&2
  find "$DATA_DIR" -maxdepth 1 -name '*.foam' -print >&2 || true
  exit 1
fi

exec "$PV_HOME/bin/pvpython" \
  -dr "$VIS_HOME/server/pvw-visualizer.py" \
  --content "$VIS_HOME/www" \
  --host "$HOST" \
  --port "$PORT" \
  --data "$DATA_DIR" \
  --load-file "$LOAD_FILE" \
  --viewport-max-width "${VIEWPORT_MAX_WIDTH:-1920}" \
  --viewport-max-height "${VIEWPORT_MAX_HEIGHT:-1080}" \
  --timeout "$TIMEOUT"
