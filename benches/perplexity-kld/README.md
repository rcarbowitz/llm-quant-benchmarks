# perplexity-kld

Perplexity (PPL) and KL-divergence (KLD) of every quantization against a Q8
reference, evaluated on WikiText-2 raw (`wiki.test.raw`).

## Files

- `run_ppl.sh` — sweeps quantizations through `llama-perplexity -f wiki.test.raw`.
- `run_kld.sh` — generates Q8 reference logits once, then runs each quant with
  `--kl-divergence-base` to compute mean/median/p95 KLD plus top-token agreement.

## Inputs

- `wikitext-2-raw/wiki.test.raw` at the repo root (fetch via
  `scripts/fetch_datasets.sh`).
- GGUF weights under `models/` (see `scripts/fetch_models.sh`).
- `llama-perplexity` from `./build/bin/` (override with `LLAMA_BIN`).

## Outputs

Logs land in `results/`:

- PPL: `results/ppl_<tag>.log`, aggregated lines in `results/sweep.log`.
- KLD: `results/kld_<tag>.log`, reference at `results/kld_ref_Q8.log`,
  intermediate logits cache `results/q8_logits.bin` (~30 GB, kept for reuse).

## Usage

```sh
bash benches/perplexity-kld/run_ppl.sh
bash benches/perplexity-kld/run_kld.sh
```

Edit the model list at the top of each script before running.
