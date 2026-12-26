#!/usr/bin/env bash
# Start the OAra-Instinct baseline server on loopback, with a RAM cap so it cannot starve the desktop.
set -euo pipefail
MODEL="${OARA_DIR:-$HOME/models/OAra-Instinct-1.7B}"
PORT="${PORT:-18000}"
exec systemd-run --user --scope --quiet -p MemoryMax="${MEM:-10G}" \
  python3 "$MODEL/serve_oara_instinct.py" --model "$MODEL" --port "$PORT" --device cuda
