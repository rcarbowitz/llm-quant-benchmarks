#!/bin/bash
set -u
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." &> /dev/null && pwd)
cd "$ROOT"
RES=results
LLAMA_BIN="${LLAMA_BIN:-$ROOT/build/bin}"
WIKI=wikitext-2-raw/wiki.test.raw

run_ppl () {
    local model="$1"
    local tag="$2"
    local extra="${3:-}"
    local log="${RES}/ppl_${tag}.log"
    echo "=== $(date -Iseconds) starting ${tag} ===" | tee -a "${RES}/sweep.log"
    "${LLAMA_BIN}/llama-perplexity" \
        -m "${model}" \
        -f "${WIKI}" \
        -ngl 999 -fa on --no-warmup \
        ${extra} \
        > "${log}" 2>&1
    local ppl=$(grep "Final estimate" "${log}" | tail -1)
    echo "${tag}: ${ppl}" | tee -a "${RES}/sweep.log"
}

# Order: smallest first (fastest)
run_ppl models/Qwen3.6-35B-A3B-heretic-Q3_K_M.gguf      Q3_K_M
run_ppl models/Qwen3.6-35B-A3B-heretic-MXFP4_MOE.gguf   MXFP4_MOE
run_ppl models/Qwen3.6-35B-A3B-heretic-Q4_K_M.gguf      Q4_K_M
run_ppl models/Qwen3.6-35B-A3B-heretic-Q5_K_M.gguf      Q5_K_M

# Q8_0 (35GB) needs partial offload: keep some experts on CPU.
# Try -ngl with reduced layer count first.
run_ppl models/Qwen3.6-35B-A3B-heretic-Q8_0.gguf        Q8_0  "-ngl 32"

echo "=== $(date -Iseconds) sweep complete ===" | tee -a "${RES}/sweep.log"
