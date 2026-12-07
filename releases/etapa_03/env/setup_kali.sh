#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv .venv_sentinel
PY=.venv_sentinel/bin/python
REQ=$($PY -c 'import sys; print("requirements-py310.txt" if sys.version_info[:2]==(3,10) else "requirements.txt")')
"$PY" -m pip install -r "$REQ"
"$PY" scripts/run_all.py "$@"
