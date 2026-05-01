#!/bin/bash
# Fetch GGUF model weights referenced by the bench scripts.
#
# These are large (tens of GB). Edit the list below to match the runs you want
# to reproduce. The scripts under results/ expect files under ./models/.
#
# Requires: huggingface-cli (pip install -U "huggingface_hub[cli]") and `hf auth login`
# for any gated repos.
set -euo pipefail
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." &> /dev/null && pwd)
mkdir -p "$ROOT/models"
cd "$ROOT/models"

# Format: "<huggingface repo id>:<file-in-repo>"
# Uncomment / extend to suit. The defaults below match the headline runs in
# results/RESULTS.md.
MODELS=(
    # "unsloth/Qwen3.6-35B-A3B-GGUF:Qwen3.6-35B-A3B-UD-Q5_K_M.gguf"
    # "unsloth/Qwen3.6-27B-GGUF:Qwen3.6-27B-Q5_K_M.gguf"
    # "unsloth/gpt-oss-20b-GGUF:gpt-oss-20b-UD-Q8_K_XL.gguf"
)

if [ "${#MODELS[@]}" -eq 0 ]; then
    cat <<EOF
No models selected. Edit scripts/fetch_models.sh and uncomment the entries you
want, or fetch manually with:

    huggingface-cli download <repo> <file> --local-dir models --local-dir-use-symlinks False

See results/RESULTS.md for the full set of weights used.
EOF
    exit 0
fi

for entry in "${MODELS[@]}"; do
    repo="${entry%%:*}"
    file="${entry##*:}"
    if [ -f "$file" ]; then
        echo "[skip] $file"
        continue
    fi
    echo "[fetch] $repo / $file"
    huggingface-cli download "$repo" "$file" --local-dir . --local-dir-use-symlinks False
done

echo "[done] models under $ROOT/models"
