#!/bin/bash
# Run paper-bench against a running llama-server.
# Usage: ./run.sh <model_label> [--mode open|closed] [--corpus fast|full] [--url http://host:port]
#
#   open   (default): paper text is provided as system context
#   closed:           paper is omitted; measures memorization-only baseline
#   fast (default):   25-paper culling tier (papers-fast.txt)
#   full:             100-paper ranking tier (papers-fast.txt + papers-full.txt)
#
# Uses /v1/chat/completions so instruction-tuned models receive their
# native chat template (large accuracy effect vs raw /completion).
#
# Output: bench-results/paper-bench/<label>/<corpus>/<mode>/<slug>_q<idx>.json
set -euo pipefail

SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &> /dev/null && pwd)
REPO_ROOT=$(cd "$SCRIPT_DIR/../.." && pwd)

LABEL=""
MODE="open"
CORPUS_TIER="fast"
URL="http://127.0.0.1:8080"
while [ $# -gt 0 ]; do
    case "$1" in
        --mode)   MODE="$2";         shift 2 ;;
        --corpus) CORPUS_TIER="$2";  shift 2 ;;
        --url)    URL="$2";          shift 2 ;;
        -*)       echo "unknown flag: $1"; exit 2 ;;
        *)        LABEL="$1";        shift ;;
    esac
done
[ -n "$LABEL" ] || { echo "usage: run.sh <label> [--mode open|closed] [--corpus fast|full] [--url ...]"; exit 2; }
[ "$MODE" = "open" ] || [ "$MODE" = "closed" ] || { echo "mode must be open|closed"; exit 2; }
[ "$CORPUS_TIER" = "fast" ] || [ "$CORPUS_TIER" = "full" ] || { echo "corpus must be fast|full"; exit 2; }

OUT="$REPO_ROOT/bench-results/paper-bench/$LABEL/$CORPUS_TIER/$MODE"
mkdir -p "$OUT"

CORPUS="$SCRIPT_DIR/corpus"
[ -d "$CORPUS" ] || { echo "Run fetch.sh first."; exit 1; }

# Build the active slug allowlist for this corpus tier.
ACTIVE_SLUGS=$(mktemp)
trap 'rm -f "$ACTIVE_SLUGS"' EXIT
case "$CORPUS_TIER" in
    fast) cat "$SCRIPT_DIR/papers-fast.txt" ;;
    full) cat "$SCRIPT_DIR/papers-fast.txt" "$SCRIPT_DIR/papers-full.txt" ;;
esac | awk '!/^[[:space:]]*#/ && NF >= 2 { print $2 }' > "$ACTIVE_SLUGS"

SYSTEM_OPEN="You are reviewing a scientific paper. Answer the user's question using only the paper text supplied. Be specific: cite concrete numbers, names, and terminology from the paper. If the answer is not present, reply exactly: NOT IN PAPER."
SYSTEM_CLOSED="You are answering a factual question about a well-known scientific paper. Be specific: cite concrete numbers, names, and terminology. If you do not know, reply exactly: I DO NOT KNOW."

python3 "$SCRIPT_DIR/_iter_questions.py" "$SCRIPT_DIR/questions.yaml" \
| while IFS=$'\t' read -r slug qidx question; do
    grep -qx "$slug" "$ACTIVE_SLUGS" || continue

    out_file="$OUT/${slug}_q${qidx}.json"
    [ -f "$out_file" ] && { echo "[skip] $LABEL/$CORPUS_TIER/$MODE :: $slug q$qidx"; continue; }

    paper_txt="$CORPUS/$slug.txt"
    [ -f "$paper_txt" ] || { echo "missing $paper_txt"; continue; }

    if [ "$MODE" = "open" ]; then
        paper=$(python3 "$SCRIPT_DIR/_prep_paper.py" "$paper_txt")
        user_msg=$(printf 'PAPER:\n%s\n\nQUESTION: %s' "$paper" "$question")
        system_msg="$SYSTEM_OPEN"
    else
        paper_name=$(basename "$paper_txt" .txt)
        user_msg=$(printf 'Paper slug: %s\n\nQUESTION: %s' "$paper_name" "$question")
        system_msg="$SYSTEM_CLOSED"
    fi

    body=$(jq -n \
        --arg sys "$system_msg" \
        --arg usr "$user_msg" \
        '{
            messages: [
                {role: "system", content: $sys},
                {role: "user",   content: $usr}
            ],
            max_tokens: 400,
            temperature: 0.0,
            top_p: 1.0,
            seed: 42,
            cache_prompt: true
        }')

    echo "[run] $LABEL/$CORPUS_TIER/$MODE :: $slug q$qidx"
    curl -sS -X POST "$URL/v1/chat/completions" \
        -H "Content-Type: application/json" \
        -d "$body" > "$out_file"
done

echo "[done] outputs in $OUT"
echo "Grade with: python3 $SCRIPT_DIR/grade.py $REPO_ROOT/bench-results/paper-bench/$LABEL/$CORPUS_TIER"
