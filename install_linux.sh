#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "=== Installing ProtNexus AI (Linux) ==="
if command -v uv >/dev/null 2>&1; then
  uv venv --python 3.11 .venv 2>/dev/null || uv venv .venv
  uv pip install --python .venv/bin/python -r requirements.txt
else
  PY_BIN="$(command -v python3.11 || command -v python3)"
  "$PY_BIN" -m venv .venv
  .venv/bin/python -m pip install --upgrade pip
  .venv/bin/python -m pip install -r requirements.txt
fi

echo "Installing Linux desktop launcher..."
.venv/bin/python scripts/create_linux_desktop.py

echo "Done! Open 'ProtNexus AI' from your application menu or run: .venv/bin/python run_app.py"
