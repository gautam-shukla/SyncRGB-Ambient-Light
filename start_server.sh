#!/usr/bin/env bash
set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_PYTHON="$DIR/.venv/bin/python"

if [ ! -x "$VENV_PYTHON" ]; then
    echo "Virtual environment not found. Running setup first..."
    "$DIR/setup.sh"
fi

echo "============================================="
echo "        Starting SyncRGB Ambient Light       "
echo "============================================="

# Offload execution on hybrid GPU systems if prime-run is available
if command -v prime-run &>/dev/null && [ -n "$PRIME_RUN" ]; then
    exec prime-run "$VENV_PYTHON" "$DIR/server_fast.py" "$@"
else
    exec "$VENV_PYTHON" "$DIR/server_fast.py" "$@"
fi
