# polyglot

Aider-style polyglot code-completion benchmark. For each Exercism exercise the
harness sends the prompt + stub to a llama.cpp `/v1/chat/completions` server,
writes the model's code into the solution file, and runs the language's test
command. Scores = exercises whose tests pass on attempt 1 / attempt 2.

## Files

- `polyglot_run.py` — harness; one language per invocation.
- `cpp/`, `go/`, `java/`, `javascript/`, `python/`, `rust/` — Exercism exercise
  corpora (see `CORPUS.md` for source attribution and licensing).
- `CORPUS.md` — original Aider polyglot README, kept for attribution.

## Inputs

- A running llama.cpp server (`llama-server`) reachable at `--server`.
- Language toolchains for whichever track you run: `cargo` (rust), `cmake` +
  C++ compiler (cpp), `go`, `mvn` (java), `npm` (javascript), `pytest`
  (python).

## Outputs

Per-run JSON written to `--out` (e.g. `results/poly_rust_<tag>.json`) and a log
file alongside it. The cross-family orchestrator stages these under
`results/cross-family/<tag>/`.

## Usage

```sh
# default --bench-dir is benches/polyglot, so this just works from the repo root
python3 benches/polyglot/polyglot_run.py \
    --lang rust \
    --server http://127.0.0.1:8080 \
    --out results/poly_rust_<tag>.json
```

`--max-exercises N` caps the run for smoke tests; `--thinking` enables
reasoning-model thinking mode (default off for fairness).
