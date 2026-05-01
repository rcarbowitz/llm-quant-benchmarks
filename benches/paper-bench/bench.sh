#!/bin/bash
# Convenience wrapper: run open + closed against a live llama-server, then grade.
# Usage: ./bench.sh <label> [--corpus fast|full] [--url http://host:port]
#
# Default --corpus is fast (25 papers, ~10-20 min/model). Use --corpus full
# (100 papers, ~40-80 min/model) for the ranking pass on your top 2-3
# culled candidates.
set -euo pipefail
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &> /dev/null && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/../.." && pwd)

LABEL="${1:?usage: bench.sh <label> [--corpus fast|full] [--url http://host:port]}"
shift || true

CORPUS_TIER="fast"
PASSTHROUGH=()
while [ $# -gt 0 ]; do
    case "$1" in
        --corpus) CORPUS_TIER="$2"; shift 2 ;;
        *)        PASSTHROUGH+=("$1"); shift ;;
    esac
done

"$SCRIPT_DIR/run.sh" "$LABEL" --mode open   --corpus "$CORPUS_TIER" "${PASSTHROUGH[@]}"
"$SCRIPT_DIR/run.sh" "$LABEL" --mode closed --corpus "$CORPUS_TIER" "${PASSTHROUGH[@]}"
python3 "$SCRIPT_DIR/grade.py" "$REPO_ROOT/bench-results/paper-bench/$LABEL/$CORPUS_TIER"
