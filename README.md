# llm-quant-benchmarks

Benchmark suites and results comparing local-LLM quantizations on a single
workstation. The harness drives `llama.cpp` binaries against:

- **Perplexity** and **KL-divergence** vs. a reference quant (WikiText-2 raw)
- **HellaSwag** accuracy
- **Polyglot** code-completion (cpp / go / java / javascript / python / rust)
- **Cross-family** prompt suites for reasoning models (think on/off, budgeted)
- **fin-bench**: synthetic financial-document extraction with JSON-schema scoring
- **paper-bench**: long-context comprehension over arXiv PDFs, judge-graded

Raw logs and aggregated tables for every run live under `results/`.

## Layout

```
benches/fin-bench/        # synthetic financial doc extraction harness
benches/paper-bench/      # arXiv long-context QA harness
results/                  # logs + JSON + RESULTS.md from real runs
results/polyglot/         # per-language exercise outputs
results/cross-family/     # per-config prompt-suite outputs
results/speed/            # tok/s tables
scripts/fetch_datasets.sh # WikiText-2 + HellaSwag
scripts/fetch_models.sh   # GGUF weights from Hugging Face
docs/journal.md           # running log of experiments
docs/LOCAL-MODEL.md       # local serving notes
```

## Dependencies

This repo does **not** vendor `llama.cpp`. Build it yourself and put the
binaries on `PATH` (or symlink `build/bin/` into this repo).

Pinned upstream commit used to produce the results in `results/`:

```
c78fb909b23758f5e418cf98a69bc8a0ef142fb8   # llama.cpp master, 2026-04
```

Build:

```sh
git clone https://github.com/ggml-org/llama.cpp
cd llama.cpp
git checkout c78fb909b23758f5e418cf98a69bc8a0ef142fb8
cmake -B build -DGGML_CUDA=ON   # or -DGGML_METAL=ON / -DGGML_VULKAN=ON
cmake --build build -j
```

The bench scripts call `./build/bin/llama-perplexity`, `./build/bin/llama-cli`,
`./build/bin/llama-server`, etc. Easiest setup:

```sh
ln -s /path/to/llama.cpp/build ./build
```

Other tools used by individual benches: `pdftotext` (paper-bench), `pytest`,
`cargo`, `npm`, `go`, `java` (polyglot), Python 3.11+ for the fin-bench /
paper-bench scoring scripts.

## Quick start

```sh
./scripts/fetch_datasets.sh                       # ~20 MB
./scripts/fetch_models.sh                         # edit list first; tens of GB
ln -s /path/to/llama.cpp/build ./build

# Reproduce one bench:
bash results/run_hellaswag.sh                     # paths inside this script
                                                  # may need editing for your tree
```

> **Heads-up:** several scripts in `results/` were extracted as-is from a
> larger working tree and contain absolute paths (`cd
> /home/.../llama.cpp`). Treat them as a record of *what was run* — adapt them
> to your layout before re-running.

## Hardware notes

Headline runs in `results/RESULTS.md` were collected on a single workstation
(see `docs/journal.md` for context). Reference runs from other hardware (Mac
M2 Ultra, DGX Spark, Nemotron) are tracked separately in the upstream
llama.cpp tree, not here.

## License

Benchmark scripts and harnesses: MIT (TBD — choose before publishing).
Result data: CC-BY-4.0.
The arXiv corpus fetched by `benches/paper-bench/fetch.sh` retains each
paper's original license.
