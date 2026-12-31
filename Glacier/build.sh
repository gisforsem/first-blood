#!/bin/bash
set -eu
cd "$(dirname "$0")"
if command -v blood >/dev/null; then
    blood test
    blood run
else
    echo "Using the bundled time series calculated by Blood 0.0.28."
fi
if [ ! -x .venv/bin/python ]; then python3 -m venv .venv; fi
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python render.py
