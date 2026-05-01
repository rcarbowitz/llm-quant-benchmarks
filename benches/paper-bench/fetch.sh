#!/bin/bash
# Fetch arXiv PDFs listed in papers-fast.txt + papers-full.txt.
# Usage: ./fetch.sh                 # fetches the union of both lists
#        ./fetch.sh fast             # only papers-fast.txt
#        ./fetch.sh full             # both lists (full = fast + extras)
set -euo pipefail
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" &> /dev/null && pwd)
CORPUS="$SCRIPT_DIR/corpus"
mkdir -p "$CORPUS"

mode="${1:-full}"
case "$mode" in
    fast) lists=("papers-fast.txt") ;;
    full) lists=("papers-fast.txt" "papers-full.txt") ;;
    *)    echo "usage: fetch.sh [fast|full]"; exit 2 ;;
esac

for list in "${lists[@]}"; do
    [ -f "$SCRIPT_DIR/$list" ] || { echo "missing $list"; continue; }
    while read -r line; do
        [[ -z "$line" || "$line" =~ ^# ]] && continue
        id=$(awk '{print $1}' <<< "$line")
        slug=$(awk '{print $2}' <<< "$line")
        pdf="$CORPUS/$slug.pdf"
        txt="$CORPUS/$slug.txt"
        if [ ! -f "$pdf" ]; then
            echo "[fetch] $slug ($id)"
            if ! curl -sSL --fail --max-time 60 "https://arxiv.org/pdf/$id" -o "$pdf"; then
                echo "  !! fetch failed for $id" >&2
                rm -f "$pdf"
                continue
            fi
        fi
        if [ ! -f "$txt" ] && [ -f "$pdf" ]; then
            pdftotext -layout "$pdf" "$txt" 2>/dev/null || {
                echo "  !! pdftotext failed for $slug" >&2
                continue
            }
            echo "[extract] $slug ($(wc -w < "$txt") words)"
        fi
    done < "$SCRIPT_DIR/$list"
done

echo "[done] corpus at $CORPUS ($(ls "$CORPUS"/*.txt 2>/dev/null | wc -l) papers)"
