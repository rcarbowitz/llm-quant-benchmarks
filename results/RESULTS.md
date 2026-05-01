# Bench results — 2026-04-28

Hardware: RTX 5090 (32 GB), 46 GB RAM. llama.cpp @ c78fb909b. See `../journal.md` for methodology and caveats.

## Qwen3.6-35B-A3B-heretic — wikitext-2 PPL (full 580 chunks @ ctx=512)

| Quant | Size | PPL ± stderr | Δ vs Q8 | Fits 32 GB GPU? |
|---|---|---|---|---|
| Q3_K_M    | 16 GB | 7.5813 ± 0.0511 | +8.7%     | full offload |
| MXFP4_MOE | 19 GB | 7.2156 ± 0.0479 | +3.4%     | full offload |
| Q4_K_M    | 20 GB | 7.0655 ± 0.0467 | +1.3%     | full offload |
| Q5_K_M    | 24 GB | 7.0892 ± 0.0471 | +1.6%     | full offload |
| Q8_0      | 35 GB | 6.9763 ± 0.0460 | reference | partial (-ngl 32) |

## Qwen3.6-35B-A3B-heretic — KL-divergence vs Q8_0 (200 chunks)

| Quant | Mean KLD | Median KLD | 99%-tile KLD | Same top-p | RMS Δp |
|---|---|---|---|---|---|
| Q3_K_M    | 0.1117 | 0.0551 | 0.999 | 85.7% | 9.6% |
| MXFP4_MOE | 0.0721 | 0.0306 | 0.738 | 88.6% | —    |
| Q4_K_M    | 0.0446 | 0.0200 | 0.411 | 91.0% | 5.9% |
| Q5_K_M    | 0.0226 | 0.0096 | 0.216 | 93.7% | 4.2% |

PPL ties Q4/Q5; KLD shows Q5 is 2× closer to Q8 (and +2.7 pp top-1 agreement). Q5 is genuinely better.

## HellaSwag — 1000 random tasks, 0-shot, all Q4_K_M unless noted

| Model | Arch | Active | HS acc | 95% CI |
|---|---|---|---|---|
| Qwen3.6-35B-A3B-heretic Q3 | MoE | 3B  | 82.3% | [79.8, 84.5] |
| Qwen3.6-35B-A3B-heretic MXFP4 | MoE | 3B | 81.2% | [78.7, 83.5] |
| Qwen3.6-35B-A3B-heretic Q4 | MoE | 3B  | 82.4% | [79.9, 84.6] |
| Qwen3.6-35B-A3B-heretic Q5 | MoE | 3B  | 82.4% | [79.9, 84.6] |
| Qwen3.6-35B-A3B-heretic Q8 | MoE | 3B  | 82.5% | [80.0, 84.7] |
| Qwen3-32B dense | dense | 32B | 80.9% | [78.3, 83.2] |
| gemma-4-31B-it dense ⚠     | dense | 31B | 60.9% | [57.8, 63.9] |
| gemma-4-26B-A4B-it MoE ⚠   | MoE   | 4B  | 52.3% | [49.2, 55.4] |
| gemma-4-E4B-it             | edge  | ~4B | 65.7% | [62.7, 68.6] |
| gemma-4-E2B-it             | edge  | ~2B | 56.1% | [53.0, 59.1] |

⚠ Gemma-4 is a **thinking model**. Verified by `llama-cli`: prompted with "The capital of France is", it emits `[Start thinking] * Input: "The capital of France is" * Type:` — i.e. a structured internal monologue, not the direct answer. `--hellaswag` scores the raw-likelihood of the direct completion, so thinking models systematically score low. **The Gemma-4 numbers above reflect output format, not model quality.** Re-measured below with generate-and-grade.

## HellaSwag (generate-and-grade) — 200 random tasks, 4-choice MC, seed=1337

Bypasses raw-likelihood scoring: the model receives the context + 4 lettered choices via the chat endpoint, thinks (if it wants to), and emits `Answer: X`. Harness in `bench-results/hs_gen_grade.py` (with unit tests).

| Model | Quant | gen+grade acc | 95% CI | Parse rate | vs `--hellaswag` |
|---|---|---|---|---|---|
| Qwen3.6-35B-A3B-heretic | Q5_K_M       | 97.5% | [95.3, 99.7] | 100% | +15.1 pp (was 82.4%) |
| Gemma-4-31B-it          | Q4_K_M       | 96.0% | [93.3, 98.7] | 99%  | +35.1 pp (was 60.9%) |
| Gemma-4-26B-A4B-it      | UD-Q4_K_M    | 73.0% | [66.8, 79.2] | 77%  | +20.7 pp (was 52.3%) |

- Qwen3.6-A3B and Gemma-4-31B nearly saturate the bench when allowed to reason. The 60.9% number is firmly invalidated.
- **Gemma-4-26B-A4B has a genuine instruction-following problem**, not just a scoring artifact. 23% of prompts ran past 8192 max_tokens without emitting an `Answer:` line — the model gets stuck in thinking. Even granting it the higher conditional rate over only the parsed responses (146/154 = 94.8%) would still be lower than the 31B because real users wouldn't wait through unbounded thinking. The 73% figure (counting unparsed as wrong) is the right end-to-end number.
- The MoE/dense gap inside the Gemma-4 family at this size class (96.0 vs 73.0) is real, not an artifact. The smaller MoE has a usability problem on this prompt format that the larger dense doesn't.

## Headline takeaways

1. **Best quant that fully fits the 5090: Q5_K_M.** Closest to Q8 by KLD; same wikitext PPL as Q4 but consistently more agreement on top tokens.
2. **Q3 is the only quant with a real quality cliff** (~9% PPL, 14% top-1 disagreement). MXFP4_MOE sits between Q3 and Q4 — no reason to prefer it over Q4 at similar size.
3. **HellaSwag cannot distinguish Qwen3.6-A3B quants** — all five overlap in CI. KLD is the only sharp metric for quant comparison on this model.
4. **Qwen3.6-A3B MoE (3B active) ties or beats Qwen3-32B dense on HS** — at far lower inference cost. Trend, not proof (CIs overlap).
5. **Gemma-4 vs Qwen3.6-A3B is roughly tied** on gen-and-grade HellaSwag (96.0 vs 97.5). The original `--hellaswag` cross-family numbers should be discarded for any thinking model.
6. **`--hellaswag` is unsafe for thinking models.** The metric scores raw-likelihood of a direct continuation; models trained to emit a thinking preamble first will systematically underscore. Use generate-and-grade or disable thinking explicitly.
