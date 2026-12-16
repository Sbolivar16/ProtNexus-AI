#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "=== Installing InteractoTutor AI (macOS) ==="
if command -v uv >/dev/null 2>&1; then
  uv venv --python 3.11 .venv 2>/dev/null || uv venv .venv
  uv pip install --python .venv/bin/python -r requirements.txt
else
  PY_BIN="$(command -v python3.11 || command -v python3)"
  "$PY_BIN" -m venv .venv
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/python -m pip install -r requirements.txt
fi

echo "Installing '/Applications/InteractoTutor AI.app'..."
.venv/bin/python scripts/create_mac_app.py

echo "Done! Open 'InteractoTutor AI' from Applications or Spotlight, or run: .venv/bin/python run_app.py"
