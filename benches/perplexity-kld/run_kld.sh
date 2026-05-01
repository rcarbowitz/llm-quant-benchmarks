#!/bin/bash
set -u
ROOT=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." &> /dev/null && pwd)
cd "$ROOT"
RES=results
LLAMA_BIN="${LLAMA_BIN:-$ROOT/build/bin}"
WIKI=wikitext-2-raw/wiki.test.raw
REF="${RES}/q8_logits.bin"
CHUNKS=200   # caps logits file at ~30 GB

# Step 1: generate Q8 reference logits (Q8 is 35GB, partial offload to GPU)
if [ ! -f "${REF}" ]; then
    echo "=== $(date -Iseconds) generating Q8 reference logits ===" | tee -a "${RES}/kld.log"
    "${LLAMA_BIN}/llama-perplexity" \
        -m models/Qwen3.6-35B-A3B-heretic-Q8_0.gguf \
        -f "${WIKI}" --chunks ${CHUNKS} \
        -ngl 32 -fa on --no-warmup \
        --kl-divergence-base "${REF}" \
        > "${RES}/kld_ref_Q8.log" 2>&1
    echo "Q8 ref: $(grep "Final estimate" ${RES}/kld_ref_Q8.log | tail -1)" | tee -a "${RES}/kld.log"
fi

# Step 2: KLD for each smaller quant against the Q8 reference
run_kld () {
    local model="$1"
    local tag="$2"
    local log="${RES}/kld_${tag}.log"
    echo "=== $(date -Iseconds) KLD ${tag} vs Q8 ===" | tee -a "${RES}/kld.log"
    "${LLAMA_BIN}/llama-perplexity" \
        -m "${model}" \
        -f "${WIKI}" --chunks ${CHUNKS} \
        -ngl 999 -fa on --no-warmup \
        --kl-divergence --kl-divergence-base "${REF}" \
        > "${log}" 2>&1
    grep -E "Mean KLD|Maximum KLD|Same top|Final estimate" "${log}" | tee -a "${RES}/kld.log"
}

run_kld models/Qwen3.6-35B-A3B-heretic-Q3_K_M.gguf      Q3_K_M
run_kld models/Qwen3.6-35B-A3B-heretic-MXFP4_MOE.gguf   MXFP4_MOE
run_kld models/Qwen3.6-35B-A3B-heretic-Q4_K_M.gguf      Q4_K_M
run_kld models/Qwen3.6-35B-A3B-heretic-Q5_K_M.gguf      Q5_K_M

echo "=== $(date -Iseconds) KLD sweep complete ===" | tee -a "${RES}/kld.log"
