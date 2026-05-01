#!/bin/bash
set -u
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." &> /dev/null && pwd)
cd "$ROOT"
RES=results
LLAMA_BIN="${LLAMA_BIN:-$ROOT/build/bin}"
HS=hellaswag_val_full.txt
TASKS=1000

run_hs () {
    local model="$1"
    local tag="$2"
    local extra="${3:-}"
    local log="${RES}/hs_${tag}.log"
    echo "=== $(date -Iseconds) HellaSwag ${tag} ===" | tee -a "${RES}/hs.log"
    "${LLAMA_BIN}/llama-perplexity" \
        -m "${model}" \
        -f "${HS}" \
        --hellaswag --hellaswag-tasks ${TASKS} \
        -ngl 999 -fa on --no-warmup \
        ${extra} \
        > "${log}" 2>&1
    local final=$(tail -50 "${log}" | grep -E "^[0-9]+\s" | tail -1)
    echo "${tag}: ${final}" | tee -a "${RES}/hs.log"
}

# --- Qwen3.6-A3B MoE quants (does HS accuracy mirror PPL/KLD ranking?) ---
run_hs models/Qwen3.6-35B-A3B-heretic-Q3_K_M.gguf      qwen36_A3B_Q3
run_hs models/Qwen3.6-35B-A3B-heretic-MXFP4_MOE.gguf   qwen36_A3B_MXFP4
run_hs models/Qwen3.6-35B-A3B-heretic-Q4_K_M.gguf      qwen36_A3B_Q4
run_hs models/Qwen3.6-35B-A3B-heretic-Q5_K_M.gguf      qwen36_A3B_Q5
run_hs models/Qwen3.6-35B-A3B-heretic-Q8_0.gguf        qwen36_A3B_Q8  "-ngl 32"

# --- Cross-family at Q4_K_M ---
run_hs models/dense-qwen3-32b/Qwen3-32B-Q4_K_M.gguf                                qwen3_32B_dense_Q4
run_hs models/gemma-4-31B-it-Q4_K_M.gguf  gemma4_31B_dense_Q4
run_hs models/gemma4/26B-A4B/gemma-4-26B-A4B-it-Q4_K_M.gguf                        gemma4_26B_A4B_MoE_Q4
run_hs models/gemma4/E4B/gemma-4-E4B-it-Q4_K_M.gguf                                gemma4_E4B_Q4
run_hs models/gemma4/E2B/gemma-4-E2B-it-Q4_K_M.gguf                                gemma4_E2B_Q4

echo "=== $(date -Iseconds) HS sweep complete ===" | tee -a "${RES}/hs.log"
