#!/bin/bash
# Fetch public eval datasets used by the perplexity / KLD / hellaswag runners.
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." &> /dev/null && pwd)
cd "$ROOT"

# WikiText-2 raw — used by benches/perplexity-kld/run_{ppl,kld}.sh
if [ ! -f wikitext-2-raw/wiki.test.raw ]; then
    echo "[fetch] wikitext-2-raw"
    curl -sSL --fail -o wikitext-2-raw-v1.zip \
        https://s3.amazonaws.com/research.metamind.io/wikitext/wikitext-2-raw-v1.zip
    unzip -q wikitext-2-raw-v1.zip
    rm wikitext-2-raw-v1.zip
fi

# HellaSwag validation set — used by benches/hellaswag/run_hellaswag.sh
# llama.cpp expects the format documented in tools/perplexity/README.md
if [ ! -f hellaswag_val_full.txt ]; then
    echo "[fetch] hellaswag_val_full.txt"
    curl -sSL --fail -o hellaswag_val_full.txt \
        https://raw.githubusercontent.com/klosax/hellaswag_text_data/main/hellaswag_val_full.txt
fi

echo "[done] datasets ready under $ROOT"
