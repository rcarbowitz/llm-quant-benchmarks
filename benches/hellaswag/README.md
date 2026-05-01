# hellaswag

HellaSwag commonsense multiple-choice accuracy. Two harnesses live here:

- `run_hellaswag.sh` — raw-likelihood `--hellaswag` mode in `llama-perplexity`,
  the standard llama.cpp scoring path. Fast, but unfair to chat/thinking models
  whose templates wrap raw token probabilities.
- `hs_gen_grade.py` — generate-and-grade harness over a llama.cpp
  `/v1/chat/completions` server. Sends each task as a 4-choice MC chat prompt,
  extracts the chosen letter (`Answer: X`, falling back to last `[ABCD]` in
  tail), scores accuracy. Designed for thinking models (Gemma-4, Qwen3-think)
  where raw-likelihood scoring underrates the model.
- `test_hs_gen_grade.py` — pytest unit tests for the answer-extraction logic.

## Inputs

- `hellaswag_val_full.txt` at the repo root (six lines per task: ctx, gold idx,
  four endings — fetch via `scripts/fetch_datasets.sh`).

## Outputs

Logs and JSON in `results/`:

- `results/hs_<tag>.log` (raw-likelihood mode)
- `results/hs_gg_<tag>_run.out`, `results/hs_gg_<tag>_gg.{log,json}` (gen-grade)

## Usage

```sh
# raw-likelihood
bash benches/hellaswag/run_hellaswag.sh

# generate-and-grade against a running server
python3 benches/hellaswag/hs_gen_grade.py \
    --server http://127.0.0.1:8080 \
    --tasks 1000 \
    --out results/hs_gg_<tag>_gg.json

# tests
pytest benches/hellaswag/test_hs_gen_grade.py
```
