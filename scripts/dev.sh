#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=backend
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8001 --no-access-log & api=$!
npm run dev --prefix frontend -- --port 5174 --strictPort & ui=$!
trap 'kill "$api" "$ui" 2>/dev/null || true' EXIT INT TERM
wait -n "$api" "$ui"
