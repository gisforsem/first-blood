#!/bin/bash
set -eu
cd "$(dirname "$0")"
if [[ " $* " != *" --from-blood "* ]] && command -v blood >/dev/null 2>&1; then
    blood run -- --table
fi
if [ ! -x .venv/bin/python ]; then python3 -m venv .venv; fi
if ! cmp -s requirements.txt .venv/installed; then
    .venv/bin/python -m pip install -q -r requirements.txt
    cp requirements.txt .venv/installed
fi
.venv/bin/python -u render.py "$@"
