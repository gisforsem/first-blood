#!/bin/bash
set -eu
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  python3 -c "import sys; assert sys.version_info >= (3,10), 'Install Python 3.10 or newer first'"
  python3 -m venv .venv
fi
if ! cmp -s requirements.txt .venv/installed.txt; then
  .venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
  cp requirements.txt .venv/installed.txt
fi
.venv/bin/python app.py "$@"
