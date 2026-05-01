#!/usr/bin/env bash
# Convenience wrapper: extract + score for a model label.
# Assumes a llama-server is already running.
#
# Usage:
#   ./bench.sh <label> [--url http://127.0.0.1:8080] [--corpus corpus]
set -euo pipefail
cd "$(dirname "$0")"

if [ $# -lt 1 ]; then
    echo "usage: $0 <label> [--url URL] [--corpus DIR]" >&2
    exit 1
fi

LABEL="$1"; shift
python3 extract.py "$LABEL" "$@"
python3 score.py "$LABEL" "$@" | tee "bench-results/${LABEL}/score.txt"
