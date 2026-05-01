#!/usr/bin/env bash
# Cross-family bench orchestrator — for each model:
#   1. Start llama-server with model-appropriate args
#   2. Wait for /v1/models readiness
#   3. Run llama-bench (pp512+tg128) standalone (model file, not via server)
#   4. Run polyglot rust via the server
#   5. Stop server
#
# Outputs land in results/cross-family/<tag>/...
#
# Run from anywhere: bash benches/cross-family/run_cross_family.sh <tag>
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$REPO_ROOT"

OUT_BASE="results/cross-family"
mkdir -p "$OUT_BASE"

LLAMA_BIN_DIR="${LLAMA_BIN_DIR:-$REPO_ROOT/build/bin}"
LLAMA_BIN="$LLAMA_BIN_DIR/llama-server"
LLAMA_BENCH="$LLAMA_BIN_DIR/llama-bench"
POLY="$REPO_ROOT/benches/polyglot/polyglot_run.py"

if [[ ! -x "$LLAMA_BIN" ]]; then echo "missing $LLAMA_BIN"; exit 1; fi
if [[ ! -x "$LLAMA_BENCH" ]]; then echo "missing $LLAMA_BENCH"; exit 1; fi

# -------- per-model specs ----------------------------------------------------
# Each spec is: tag|model_path|extra_server_args|poly_extra_flags|n_gpu_layers
# Use 999 for n_gpu_layers when the model fits; lower if not.
# Policy: every model runs in its NATIVE mode (thinking on if the model
# supports it) so the report reflects "as deployed for agentic coding."
# --thinking flag in polyglot_run.py *skips* the enable_thinking=false kwarg,
# letting the model's default chat-template behavior take over.
declare -A SPECS
SPECS[qwen36_a3b_q5]="models/Qwen3.6-35B-A3B-UD-Q5_K_M.gguf|--ctx-size 16384|--max-tokens 16384 --thinking|999"
SPECS[gptoss_20b_q8]="models/gpt-oss-20b-UD-Q8_K_XL.gguf|--ctx-size 16384|--max-tokens 16384 --thinking|999"
SPECS[mistral_small_31_24b_q8]="models/Mistral-Small-3.1-24B-Instruct-2503-Q8_0.gguf|--ctx-size 16384|--max-tokens 8192 --thinking|999"
SPECS[gemma4_31b_q6]="models/gemma-4-31B-it-Q6_K.gguf|--ctx-size 16384|--max-tokens 16384 --thinking|999"

# Heretic Qwen3.6-35B-A3B at 256K context with q4_0 K/V cache and a 64K thinking budget.
# Math: model=24.6GB, KV@256K with q4_0 ≈ 6.5GB, compute ≈ 1GB → ~32GB total, fits 32GB 5090 just.
SPECS[qwen36_a3b_heretic_q5_256k_think]="models/Qwen3.6-35B-A3B-UD-Q5_K_M.gguf|--ctx-size 262144 --cache-type-k q4_0 --cache-type-v q4_0|--max-tokens 65536 --thinking|999"

# Qwen3.6-27B-heretic Q5 with FULL fp16 K/V cache at 64K ctx, thinking on.
# Math: model=19.2GB, KV@64K fp16 ≈ 8GB (64L × 4kvH × 128dim × 2(K+V) × 2B = 128KB/tok),
# compute ≈ 1-2GB → ~28-29GB, fits 32GB 5090 with headroom. 128K would push KV to 16GB → no.
SPECS[qwen36_27b_heretic_q5_64k_fullkv_think]="models/templates/qwen36-27b-heretic/Qwen3.6-27B-Abliterated-Heretic-Uncensored-Q5_K_M.gguf|--ctx-size 65536|--max-tokens 32768 --thinking|999"

# Standard UD-Q5 thinking-OFF on polyglot rust — direct comparison vs heretic Q5 (12/30, 15/30).
SPECS[qwen36_a3b_ud_q5_thinkoff]="models/Qwen3.6-35B-A3B-UD-Q5_K_M.gguf|--ctx-size 16384|--max-tokens 8192|999"

# gpt-oss with a real budget — current 7/30 had 16 budget-truncations at 16K max.
SPECS[gptoss_20b_q8_64k_think]="models/gpt-oss-20b-UD-Q8_K_XL.gguf|--ctx-size 65536|--max-tokens 65536 --thinking|999"

# Heretic Q4 thinking-off — verify the prior KLD claim (Q5 measurably better than Q4) translates to Rust correctness.
SPECS[qwen36_a3b_heretic_q4_thinkoff]="models/templates/Qwen3.6-35B-A3B-heretic-Q4_K_M.gguf|--ctx-size 16384|--max-tokens 8192|999"

# Heretic Q5 thinking-off — re-validate prior 12/30, 15/30 result on the actual heretic file (not UD).
SPECS[qwen36_a3b_heretic_q5_thinkoff]="models/templates/Qwen3.6-35B-A3B-heretic-Q5_K_M.gguf|--ctx-size 16384|--max-tokens 8192|999"

# Validation re-runs: same configs as above, fresh tags so output goes to a new dir
SPECS[qwen36_a3b_ud_q5_thinkoff_v2]="models/Qwen3.6-35B-A3B-UD-Q5_K_M.gguf|--ctx-size 16384|--max-tokens 8192|999"
SPECS[qwen36_a3b_heretic_q5_thinkoff_v2]="models/templates/Qwen3.6-35B-A3B-heretic-Q5_K_M.gguf|--ctx-size 16384|--max-tokens 8192|999"

# Heretic Q3 thinking-off — test if prior bench's Q3 quality cliff (PPL +9%, KLD 0.11) shows on Rust.
SPECS[qwen36_a3b_heretic_q3_thinkoff]="models/templates/Qwen3.6-35B-A3B-heretic-Q3_K_M.gguf|--ctx-size 16384|--max-tokens 8192|999"

# Round 4 — three additional probes:
# (A) Qwen3-Coder-30B thinking-ON: generalize the thinking-loop pathology beyond Qwen3.6-A3B/27B?
SPECS[qwen3coder_30b_ablit_thinkon]="models/templates/qwen3-coder-30b-ablit/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated.i1-Q5_K_M.gguf|--ctx-size 16384|--max-tokens 16384 --thinking|999"

# (B) Qwen2.5-Coder-32B-ablit thinking-off: fill the comparison-set hole.
SPECS[qwen25coder_32b_ablit_thinkoff]="models/templates/qwen25-coder-32b-ablit/Qwen2.5-Coder-32B-Instruct-abliterated-Q4_K_M.gguf|--ctx-size 16384|--max-tokens 8192|999"

# (C) Qwen3.6-A3B-UD thinking-ON with reasoning-budget 8K — rescue probe for the thinking-loop pathology.
SPECS[qwen36_a3b_ud_thinkon_budget8k]="models/Qwen3.6-35B-A3B-UD-Q5_K_M.gguf|--ctx-size 16384 --reasoning on --reasoning-budget 8000|--max-tokens 16384 --thinking|999"

# Round 5 — validate rescue + budget sweep
SPECS[qwen36_a3b_ud_thinkon_budget8k_v2]="models/Qwen3.6-35B-A3B-UD-Q5_K_M.gguf|--ctx-size 16384 --reasoning on --reasoning-budget 8000|--max-tokens 16384 --thinking|999"
SPECS[qwen36_a3b_ud_thinkon_budget4k]="models/Qwen3.6-35B-A3B-UD-Q5_K_M.gguf|--ctx-size 16384 --reasoning on --reasoning-budget 4000|--max-tokens 16384 --thinking|999"
SPECS[qwen36_a3b_ud_thinkon_budget16k]="models/Qwen3.6-35B-A3B-UD-Q5_K_M.gguf|--ctx-size 32768 --reasoning on --reasoning-budget 16000|--max-tokens 24000 --thinking|999"

# Round 6 — match the user's actual deployment config (≥150K ctx with q4_0 KV).
# (D) UD-Q5 thinking-OFF at 256K + q4_0 KV — does long-ctx + KV-quant hurt code pass-rate?
SPECS[qwen36_a3b_ud_thinkoff_256k_q4kv]="models/Qwen3.6-35B-A3B-UD-Q5_K_M.gguf|--ctx-size 262144 --cache-type-k q4_0 --cache-type-v q4_0|--max-tokens 8192|999"

# (E) UD-Q5 thinking-ON budget=8K at 256K + q4_0 KV — the likely best operational deployment config.
SPECS[qwen36_a3b_ud_thinkon_budget8k_256k_q4kv]="models/Qwen3.6-35B-A3B-UD-Q5_K_M.gguf|--ctx-size 262144 --cache-type-k q4_0 --cache-type-v q4_0 --reasoning on --reasoning-budget 8000|--max-tokens 16384 --thinking|999"

# Round 7 — quantify the "heretic cost" with reasoning-on:
# (F) Heretic A3B Q5 thinking-ON with budget=8K — does the rescue work for heretic too? Compare to heretic-off (9/12) and UD-on-budget (14/19).
SPECS[qwen36_a3b_heretic_q5_thinkon_budget8k]="models/templates/Qwen3.6-35B-A3B-heretic-Q5_K_M.gguf|--ctx-size 16384 --reasoning on --reasoning-budget 8000|--max-tokens 16384 --thinking|999"

# (G) Heretic 27B Q5 thinking-ON with budget=8K — does the dense get the same rescue?
SPECS[qwen36_27b_heretic_q5_thinkon_budget8k]="models/templates/qwen36-27b-heretic/Qwen3.6-27B-Abliterated-Heretic-Uncensored-Q5_K_M.gguf|--ctx-size 16384 --reasoning on --reasoning-budget 8000|--max-tokens 16384 --thinking|999"

# (H) Non-heretic Qwen3.6-27B Q5_K_M (uniform quant, same scheme as heretic) — clean heretic-vs-base delta on dense.
SPECS[qwen36_27b_q5_thinkoff]="models/Qwen3.6-27B-Q5_K_M.gguf|--ctx-size 16384|--max-tokens 8192|999"
SPECS[qwen36_27b_q5_thinkon_budget8k]="models/Qwen3.6-27B-Q5_K_M.gguf|--ctx-size 16384 --reasoning on --reasoning-budget 8000|--max-tokens 16384 --thinking|999"

# Round 8 — 27B base at deployment ctx (256K q4_0) thinking-on b=8K. Math: model 18.2GB + KV~6.5GB = ~25GB, fits 32GB easily.
SPECS[qwen36_27b_q5_thinkon_budget8k_256k_q4kv]="models/Qwen3.6-27B-Q5_K_M.gguf|--ctx-size 262144 --cache-type-k q4_0 --cache-type-v q4_0 --reasoning on --reasoning-budget 8000|--max-tokens 16384 --thinking|999"

# Round 9 — Youssofal MPOA-abliterated variants (newer two-stage method that preserves L2 norms).
# Tests whether a less-destructive abliteration recovers the thinking-on quality lost by huihui's heretic.
# Direct comparison: Youssofal-27B-Q5 think-on b=8K vs huihui-27B-Q5 (15/30) vs base-27B-Q5 (22/30).
SPECS[youssofal_27b_q5_thinkon_budget8k]="models/templates/youssofal-27b/Qwen3.6-27B-Abliterated-Heretic-Uncensored-Q5_K_M.gguf|--ctx-size 16384 --reasoning on --reasoning-budget 8000|--max-tokens 16384 --thinking|999"
# A3B has no Q5_K_M in the Youssofal repo — using Q4_K_M (within-heretic Q3=Q4=Q5 on Rust per round 4-6).
SPECS[youssofal_a3b_q4_thinkon_budget8k]="models/templates/youssofal-a3b/Qwen3.6-35B-A3B-Abliterated-Heretic-Q4_K_M/Qwen3.6-35B-A3B-Abliterated-Heretic-Q4_K_M.gguf|--ctx-size 16384 --reasoning on --reasoning-budget 8000|--max-tokens 16384 --thinking|999"

# Round 10 — third abliteration method (abliterix NPBA, KL=0.000492 — 30x tighter than huihui/Youssofal).
# Direct test: does the lowest-KL abliteration preserve thinking-on quality? Compare to base 27B (22/30) and prior heretic (15/30, 14/30).
SPECS[aeon_27b_q5_thinkon_budget8k]="models/templates/aeon-27b/Qwen3.6-27B-AEON-Ultimate-Uncensored-Q5_K_M.gguf|--ctx-size 16384 --reasoning on --reasoning-budget 8000|--max-tokens 16384 --thinking|999"
# Round 10 — canonical Heretic v1.2 tool (p-e-w mpoa+soma) on A3B, vs huihui's "abliterated" (different method) we tested earlier.
SPECS[tvall43_a3b_heretic_q5_thinkon_budget8k]="models/templates/tvall43-a3b/qwen3.6-35b-a3b-heretic-q5_k_m.gguf|--ctx-size 16384 --reasoning on --reasoning-budget 8000|--max-tokens 16384 --thinking|999"

run_model () {
    local tag="$1"
    local spec="${SPECS[$tag]:-}"
    if [[ -z "$spec" ]]; then echo "no spec for $tag"; return 1; fi
    IFS='|' read -r MODEL SRV_EXTRA POLY_EXTRA NGL <<< "$spec"

    local out="$OUT_BASE/$tag"
    mkdir -p "$out"

    if [[ ! -f "$MODEL" ]]; then
        echo "$tag: model $MODEL missing — skipping"; return 0
    fi

    echo "=== $tag: $MODEL ==="

    # --- 1. llama-bench (independent of server) ---
    echo "[$tag] running llama-bench..."
    "$LLAMA_BENCH" -m "$MODEL" -p 512 -n 128 -ngl "$NGL" -fa 1 \
        -o md > "$out/llama-bench.md" 2> "$out/llama-bench.err" \
        || echo "[$tag] llama-bench failed (continuing)"

    # --- 2. start llama-server ---
    echo "[$tag] starting llama-server..."
    "$LLAMA_BIN" -m "$MODEL" -ngl "$NGL" -fa on --no-mmap --jinja \
        --host 127.0.0.1 --port 8080 \
        $SRV_EXTRA > "$out/server.log" 2>&1 &
    local SRV_PID=$!
    echo "[$tag] server pid=$SRV_PID"

    # --- 3. wait for readiness ---
    local READY=0
    for i in $(seq 1 90); do
        if curl -s -m 2 http://127.0.0.1:8080/v1/models > /dev/null 2>&1; then
            READY=1; break
        fi
        sleep 5
    done
    if [[ $READY -eq 0 ]]; then
        echo "[$tag] server failed to come up in 450s"
        kill -TERM "$SRV_PID" 2>/dev/null || true
        wait "$SRV_PID" 2>/dev/null || true
        return 1
    fi
    echo "[$tag] server ready after ~$((i*5))s"

    # --- 4. polyglot rust ---
    echo "[$tag] running polyglot rust..."
    python3 "$POLY" --lang rust \
        --bench-dir benches/polyglot \
        --out "$out/polyglot_rust.json" \
        $POLY_EXTRA > "$out/polyglot.log" 2>&1 \
        || echo "[$tag] polyglot run errored (continuing)"

    # --- 5. stop server ---
    echo "[$tag] stopping server..."
    kill -TERM "$SRV_PID" 2>/dev/null || true
    wait "$SRV_PID" 2>/dev/null || true
    sleep 3
    echo "=== $tag DONE ==="
}

# Default: run all known specs in size order (smallest first to fail-fast on gpt-oss).
if [[ $# -gt 0 ]]; then
    TAGS=("$@")
else
    TAGS=(gptoss_20b_q8 mistral_small_31_24b_q8 gemma4_31b_q6 qwen36_a3b_q5)
fi
for tag in "${TAGS[@]}"; do
    run_model "$tag" || echo "warn: $tag returned non-zero, continuing"
done

echo "All runs complete. Results under $OUT_BASE/"
