# cross-family

Orchestrator for cross-family reasoning-model prompt suites. For each tagged
config it:

1. Starts `llama-server` with model-appropriate args (context length, KV
   quantization, thinking-mode flags, reasoning budget).
2. Waits for `/v1/models` readiness.
3. Runs `llama-bench` (pp512 + tg128) against the model file directly.
4. Runs the polyglot rust harness (`benches/polyglot/polyglot_run.py`) against
   the live server.
5. Stops the server.

Configs cover think-on / think-off, multiple reasoning budgets (4k / 8k / 16k),
extended-context KV-quantization variants, and several model families
(Qwen3.6, Gemma-4, gpt-oss, Mistral-Small, Aeon, Devstral, …).

## Files

- `run_cross_family.sh` — orchestrator; per-model spec table at the top.

## Outputs

Each tag writes to `results/cross-family/<tag>/`:

- `server.log`, `llama_bench.{log,json}`, `polyglot_rust.json`,
  `polyglot.log`, plus the model's reasoning traces.

## Usage

```sh
LLAMA_BIN_DIR=/path/to/llama.cpp/build/bin \
    bash benches/cross-family/run_cross_family.sh qwen36_a3b_ud_thinkon_budget8k
```

Add new configs by appending a row to the spec table inside the script
(format: `tag|model_path|extra_server_args|poly_extra_flags|n_gpu_layers`).
