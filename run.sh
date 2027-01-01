#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [ ! -d .venv ]; then python3 -m venv .venv; fi
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
mkdir -p data
export SCAMGRAPH_SEED_DEMO=true
export SCAMGRAPH_COOKIE_SECURE=false
python -m uvicorn vercel_app:app --reload --host 127.0.0.1 --port 8000
