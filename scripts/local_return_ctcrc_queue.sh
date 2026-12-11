#!/usr/bin/env bash
# Local-return CTCRC→… queue (bash mirror). ENABLE=false. Stop on gate fail.
# Prefer scripts/local_return_ctcrc_queue.ps1 on Windows C:\workspace\a6cow.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
export PYTHONPATH="$ROOT/lib"
export A6COW_ENABLE=false
export A6COW_ALLOW_SEND=false

PY=python3
command -v python3 >/dev/null 2>&1 || PY=python

ARGS=(lib/a6research/scripts/run_local_return_ctcrc_queue_v1.py)
if [[ "${1:-}" == "--preflight-only" ]]; then
  ARGS+=(--preflight-only)
fi

echo "=== a6cow local-return CTCRC queue ==="
echo "workspace: $ROOT"
echo "ENABLE=false  AllowSend=false  cloud_ops_day_rate_headroom=0"
"$PY" "${ARGS[@]}"
echo "Evidence: research/evidence/local_return_ctcrc_unblock_2026_12_11/"
