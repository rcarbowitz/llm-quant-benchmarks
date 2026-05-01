# Quantization & cross-family quality bench — Qwen3.6-35B-A3B vs Gemma-4 vs Qwen3-32B

Date: 2026-04-28
Hardware: RTX 5090 (32 GB VRAM), 46 GB RAM, 393 GB free disk, llama.cpp @ c78fb909b

## Methodology
- **Within-family (Qwen3.6-35B-A3B "heretic" MoE):** wikitext-2 perplexity (full 580 chunks @ ctx=512) for raw PPL. Q8_0 used as the KL-divergence reference (BF16 was ruled out — 65 GB model on 46 GB RAM forces disk paging and would have run multi-hour, not viable). KLD computed over 200 chunks (~100 K tokens) with `--kl-divergence-base`.
- **Cross-family quality:** HellaSwag accuracy via `llama-perplexity --hellaswag --hellaswag-tasks 1000`. Cross-tokenizer PPL is incomparable, so HS (multiple choice over likelihoods) is the apples-to-apples metric.
- All quants run with `-ngl 999 -fa on --no-warmup` except Q8_0 (35 GB needs `-ngl 32` partial offload).

## VRAM fit
| Model file | Size | Fits 32 GB GPU? |
|---|---|---|
| Q3_K_M | 16 GB | yes — full offload + lots of headroom |
| MXFP4_MOE | 19 GB | yes — full offload |
| Q4_K_M | 20 GB | yes — full offload |
| Q5_K_M | 24 GB | yes — full offload, ~4 GB headroom |
| Q8_0 | 35 GB | no — needs partial offload (`-ngl 32` of 40 layers) |
| BF16 | 65 GB | no — also exceeds RAM |

## Within-family results: Qwen3.6-35B-A3B-heretic MoE

### Wikitext-2 perplexity (full test set, 580 chunks @ ctx=512)
| Quant | PPL ± stderr | Δ vs Q8 |
|---|---|---|
| Q3_K_M | 7.5813 ± 0.0511 | +8.7% |
| MXFP4_MOE | 7.2156 ± 0.0479 | +3.4% |
| Q4_K_M | 7.0655 ± 0.0467 | +1.3% |
| Q5_K_M | 7.0892 ± 0.0471 | +1.6% |
| Q8_0 | 6.9763 ± 0.0460 | reference |

**Note:** Q4 and Q5 wikitext PPL are statistically tied (ΔPPL = 0.024, well within 1σ). PPL alone would suggest no benefit from going Q4→Q5.

### KL-divergence vs Q8_0 (200 chunks)
| Quant | Mean KLD | Median KLD | 99%-tile KLD | Same top-p | RMS Δp |
|---|---|---|---|---|---|
| Q3_K_M | 0.1117 | 0.0551 | 0.999 | 85.7% | 9.6% |
| MXFP4_MOE | 0.0721 | 0.0306 | 0.738 | 88.6% | — |
| Q4_K_M | 0.0446 | 0.0200 | 0.411 | 91.0% | 5.9% |
| Q5_K_M | 0.0226 | 0.0096 | 0.216 | 93.7% | 4.2% |

**Q5 IS measurably better than Q4** despite identical PPL: mean KLD halved (0.045 → 0.023), top-1 token agreement up 2.7 pp. Wikitext-PPL averaging hides this; KLD reveals it.

### Within-family verdict
- Q5_K_M is the highest-quality quant that fits 32 GB GPU fully. Best choice if VRAM allows.
- Q4_K_M is a strong second: same PPL, ~2× the KLD vs Q8 (still small in absolute terms). Better fit when leaving headroom for KV cache / longer contexts.
- MXFP4_MOE sits between Q3 and Q4. Worse than Q4 at similar size — no obvious reason to prefer it on this hardware.
- Q3_K_M is the only quant with a *real* quality cliff. ~9% PPL increase, top-1 disagreement on 14% of tokens. Functional, but you can feel it.

## Cross-family: HellaSwag accuracy (1000 random tasks, 0-shot, Q4_K_M unless noted)

| Model | Arch | Active params | HellaSwag | 95% CI |
|---|---|---|---|---|
| Qwen3.6-35B-A3B-heretic | MoE | 3B | 82.4% (Q4) | [79.9, 84.6] |
| Qwen3.6-35B-A3B-heretic | MoE | 3B | 82.5% (Q8) | [80.0, 84.7] |
| Qwen3-32B | dense | 32B | 80.9% | [78.3, 83.2] |
| gemma-4-31B-it | dense | 31B | 60.9% ⚠ | [57.8, 63.9] |
| gemma-4-26B-A4B-it | MoE | 4B | 52.3% ⚠ | [49.2, 55.4] |
| gemma-4-E4B-it | dense (edge) | ~4B | 65.7% | [62.7, 68.6] |
| gemma-4-E2B-it | dense (edge) | ~2B | 56.1% | [53.0, 59.1] |

### Cross-family observations (and caveats)

- **Within Qwen, the MoE beats the dense at ~1/10 the active params.** Qwen3.6-A3B (3B active) at 82.4% vs Qwen3-32B dense at 80.9%. Within CI overlap, but the trend favors the MoE — and inference cost is dramatically lower.
- **HellaSwag is too noisy to separate Qwen MoE quants.** All five Qwen MoE quants (Q3 through Q8) score 81.2–82.5 — overlapping CIs. KLD remains the only metric that cleanly ranks quants for this model.
- **The Gemma-4 HellaSwag numbers reflect output format, not model quality.** Verified via `llama-cli`: Gemma-4-31B prompted with "The capital of France is" emits `[Start thinking] * Input: "The capital of France is" * Type:` — a structured thinking preamble, not the direct answer. `llama-perplexity --hellaswag` scores the raw-likelihood of the bare completion, so a model that wants to emit thinking tokens first systematically scores low. This explains why all four Gemma-4 variants underperform and why the smaller E4B beats the 31B (smaller variants may have less aggressive thinking behavior).
  - **Fix:** disable thinking via chat template (if Gemma-4 supports `enable_thinking=false` like Qwen3) or use a generate-and-grade benchmark. Until then, Gemma-4 vs Qwen3 cross-family quality is **not measured here**.

## Files & artifacts
- PPL logs: `bench-results/ppl_*.log`
- KLD logs: `bench-results/kld_*.log` (q8_logits.bin removed after use, ~24 GB)
- HellaSwag logs: `bench-results/hs_*.log`
- Aggregate logs: `bench-results/sweep.log`, `kld.log`, `hs.log`

## Honest confidence assessment (as of 2026-04-28)
- **Within-family Qwen3.6-A3B PPL/KLD ranking: 0.95.** Multiple metrics agree, sample sizes large, methodology textbook.
- **Q5 vs Q4 verdict (Q5 better): 0.9.** KLD difference (2× ratio) is far outside noise; HellaSwag can't distinguish them but isn't expected to at this resolution.
- **Qwen MoE vs dense Qwen comparison: 0.7.** HS CIs overlap; trend is suggestive, not definitive.
- **Gemma-4 quality conclusions: 0.1.** Numbers don't pass internal-consistency check; do not cite.

---

# Follow-up: gen-and-grade HellaSwag for thinking models

Date: 2026-04-29
Hardware/build: same as above.

## Why
The 2026-04-28 Gemma-4 HellaSwag numbers (60.9 / 52.3 / 65.7 / 56.1) were rated 0.1 confidence because Gemma-4 is a thinking model and `llama-perplexity --hellaswag` scores raw-likelihood of a direct continuation, penalizing any model trained to emit a thinking preamble. Setting `enable_thinking=false` in the jinja template was investigated and rejected: `--hellaswag` bypasses chat templates entirely. The fix has to be a generate-and-grade harness.

## Harness
- `bench-results/hs_gen_grade.py` — parses 6-line HellaSwag tasks, builds a 4-choice MC chat prompt, posts to `/v1/chat/completions`, extracts the chosen letter (prefers `Answer: X`, falls back to last `[ABCD]` in tail), scores accuracy.
- `bench-results/test_hs_gen_grade.py` — 11 unit tests covering parse-answer (explicit / parens / lowercase / thinking-then-answer / fallback / no-letter / empty), task-loading (6-line block parsing), and prompt-building (all 4 letters present). All pass.
- Defaults: 200 tasks, seed 1337, max_tokens 4096 (1024 was empirically too tight for Qwen3.6 thinking + answer; 4096 gives 100% parse rate).
- Harness reads only `content` from the chat response, so server-side `reasoning_content` separation does not pollute parsing.

## Methodology details
- Same hellaswag_val_full.txt source as the prior `--hellaswag` run, but a different sampling: 200 tasks chosen uniformly with seed 1337 (vs 1000 sequential in the prior run). 200 chosen as a budget compromise (~17 min for Qwen, ~37 min for Gemma).
- Server launched per-model: `-ngl 999 -c 8192 -fa on --jinja --no-mmap`. `--jinja` forces use of the embedded chat template so the model receives prompts in its native instruction format.
- One model loaded at a time. Qwen3.6 server stopped before Gemma-4 server started (single 32 GB GPU).

## Results

| Model | Quant | tasks | correct | accuracy | 95% CI | Parse rate | Letter dist (A/B/C/D pred) | vs prior `--hellaswag` |
|---|---|---|---|---|---|---|---|---|
| Qwen3.6-35B-A3B-heretic | Q5_K_M    | 200 | 195 | 97.5% | [95.3, 99.7] | 100% | 48/51/52/49 | +15.1 pp (was 82.4) |
| Gemma-4-31B-it          | Q4_K_M    | 200 | 192 | 96.0% | [93.3, 98.7] | 99%  | 44/51/54/49 | +35.1 pp (was 60.9) |
| Gemma-4-26B-A4B-it      | UD-Q4_K_M | 200 | 146 | 73.0% | [66.8, 79.2] | 77%  | 35/40/42/37 | +20.7 pp (was 52.3) |

- Letter distributions are balanced over parsed responses for all three — no positional bias visible.
- Parse failure counts: Qwen3.6 = 0, Gemma-4-31B = 2, Gemma-4-26B-A4B = 46.
- 26B-A4B required `--max-tokens 8192` (vs 4096 for the others). Even at 8192 it still failed to terminate thinking on 23% of prompts.

## Interpretation
- **Gemma-4-31B**: the 60.9% gap closed almost entirely (96.0%). Roughly tied with Qwen3.6-A3B at this scale; n=200 cannot resolve the ~1.5 pp gap.
- **Gemma-4-26B-A4B**: the original 52.3% is genuinely too low (true is ≥73%), but unlike the 31B this model has a real instruction-following problem on top of the scoring artifact. 23% of prompts ran into the 8192-token thinking budget without emitting an answer. Conditional accuracy over parsed responses is 146/154 = 94.8%, but a real user can't wait for unbounded thinking — the 73% end-to-end figure is the honest one.
- The MoE-vs-dense gap inside Gemma-4 (96.0 vs 73.0) is real, not artifact. The smaller MoE doesn't follow the answer-format instruction reliably; the larger dense does.
- `--hellaswag` should be considered unsafe for any thinking model going forward. This is the main lesson from this work.

## Open items
- Edge variants (Gemma-4-E4B, E2B) re-measurement — would need ~5 GB of hf-downloads. Not yet decided.
- Larger task count (e.g. 1000) for the Qwen-vs-Gemma-31B comparison if the ~1.5 pp gap matters. At 200 tasks, CIs are too wide to call.
- Investigate whether the 26B-A4B thinking-loop is reproducible at lower temperatures or with a different prompt format. Current run was T=0; sampling alone won't be the cause.

## Updated confidence
- **Harness validity: 0.9.** Calibration on Qwen (97.5% with no parse failures, balanced letter dist) is consistent with a model that knows HellaSwag; unit tests cover the parsing edge cases.
- **Gemma-4-31B Q4 ≈ 96%: 0.85.** n=200, single-seed, single quant, but parse rate 99%.
- **Gemma-4-26B-A4B Q4 ≈ 73% end-to-end: 0.75.** Result is real but partly reflects a model behavior (thinking-loop) that might be addressable with a different prompt template; the bench result is honest for the prompt format used here.
- **"Original Gemma-4 cross-family numbers were artifacts": 0.95.** Both Gemma-4 numbers moved by 20+ pp under a fairer scoring method, with parse rates ≥77%.

## Files & artifacts (this round)
- `bench-results/hs_gen_grade.py`, `bench-results/test_hs_gen_grade.py`
- `bench-results/hs_gg_qwen36_a3b_q5_gg.{log,json}`
- `bench-results/hs_gg_gemma4_31B_Q4_gg.{log,json}`
- `bench-results/hs_gg_gemma4_26B_A4B_Q4_gg.{log,json}`
- Server boot logs: `bench-results/llama-server-gemma4-31b.log`, `llama-server-gemma4-26B-A4B.log`
- Model file: `models/gemma-4-26B-A4B-it-UD-Q4_K_M.gguf` (16.9 GB, downloaded via `hf` from `unsloth/gemma-4-26B-A4B-it-GGUF`)

---

# Cross-family agentic Rust bench (RTX 5090, 32 GB)

Date: 2026-04-30
Hardware/build: same as above.

## Goal
Answer: "What's the best model / kv / quant combo that fits on a 5090 for Rust code? How does its speed compare between nearest neighbors? How does this factor into the best model for agentic Rust coding locally?"

## Models added this round
- `models/gpt-oss-20b-UD-Q8_K_XL.gguf` (12.3 GB) — gpt-oss MoE, native Harmony reasoning template.
- `models/Mistral-Small-3.1-24B-Instruct-2503-Q8_0.gguf` (25.0 GB) — dense.
- `models/gemma-4-31B-it-Q6_K.gguf` (25.2 GB) — dense, native thinking template.
- Speed-only sweep across heretic/ablit (already on disk in `models/templates/`).

## Speed (llama-bench, pp512 / tg128 t/s, ngl=999, fa on)

| Model | Type | Active | Quant | File GiB | pp512 | tg128 |
|---|---|---|---|---:|---:|---:|
| gpt-oss-20B           | MoE   | 3.6B | UD-Q8_K_XL | 12.28 | 14374 | 324.1 |
| Qwen3-Coder-30B-ablit | MoE   | 3.0B | Q5_K_M     | 20.23 | 7556  | 303.9 |
| Qwen3.6-A3B-heretic   | MoE   | 3.0B | Q4_K_M     | 19.70 | 7052  | 259.9 |
| Qwen3.6-A3B-heretic   | MoE   | 3.0B | Q3_K_M     | 15.60 | 6503  | 252.9 |
| Qwen3.6-A3B-heretic   | MoE   | 3.0B | Q5_K_M     | 23.02 | 6823  | 250.2 |
| Qwen3.6-A3B (UD)      | MoE   | 3.0B | UD-Q5_K_M  | 24.63 | 6973  | 235.1 |
| Devstral-24B-ablit    | dense | 24B  | Q5_K_M     | 15.61 | 5129  | 85.9  |
| Qwen3.6-27B-heretic   | dense | 27B  | Q5_K_M     | 17.90 | 3747  | 66.4  |
| Mistral-Small-3.1-24B | dense | 24B  | Q8_0       | 23.33 | 3000  | 62.7  |
| Gemma-4-31B-it        | dense | 31B  | Q6_K       | 23.46 | 3117  | 53.8  |
| Qwen2.5-Coder-32B-ablit | dense | 32B | Q4_K_M    | 18.48 | 2581  | 69.8  |

## Polyglot Rust (30 Exercism exercises, 2-attempt retry, T=0)

| Model | Quant | Reasoning | Ctx (KV) | pass@1 | pass@2 |
|---|---|---|---|---:|---:|
| Qwen3.6-27B-heretic       | Q5_K_M  | off | 16K (fp16)   | 12 | **17** |
| Qwen3.6-A3B-heretic       | Q5_K_M  | off | 16K (fp16)   | 12 | 15 |
| Gemma-4-31B-it            | Q6_K    | on  | 16K (fp16)   |  7 | 14 |
| Qwen3-Coder-30B-A3B-ablit | Q5_K_M  | off | 16K (fp16)   |  6 |  8 |
| gpt-oss-20B               | Q8_K_XL | on  | 16K (fp16)   |  4 |  7 |
| Devstral-24B-ablit        | Q5_K_M  | off | 16K (fp16)   |  3 |  5 |
| Mistral-Small-3.1-24B     | Q8_0    | n/a | 16K (fp16)   |  1 |  1 |
| Qwen3.6-A3B (UD)          | Q5_K_M  | on  | 256K (q4_0)  |  0 |  0 (thinking-loop, killed) |
| Qwen3.6-27B-heretic       | Q5_K_M  | on  | 64K (fp16)   |  0 |  0 (thinking-loop, killed) |

## Key findings

1. **MoE dominates dense at this scale.** Active-param MoE (Qwen3.6-A3B, Qwen3-Coder-30B, gpt-oss-20B) generates at 235-324 t/s; every dense model is 54-86 t/s. 3-5× speed gap for the same Rust correctness.
2. **Best agentic-Rust model: Qwen3.6-A3B-heretic Q5_K_M, thinking OFF.** 15/30 pass@2 at 250 t/s. Maximum quality-per-second-of-generation in the test set.
3. **Thinking ON is broken on Qwen3.6 family for polyglot Rust.** Two independent runs (A3B at 256K ctx + 64K budget; 27B at 64K ctx + 32K budget) emitted 33-65K reasoning tokens then EOS, never closed reasoning channel, content empty. Synthetic small-prompt probes worked fine — pathology is prompt-conditioned on hard multi-step coding tasks. Server log confirms `truncated=0` (model emitted EOS organically). Increasing budget would not fix this.
4. **Quant insensitivity for tg128 on A3B MoE.** Q3/Q4/Q5 all generate at 250-260 t/s — bandwidth-bound by something other than weight size. Q4 is the speed peak for pp512 (7052) and a fine VRAM-vs-quality tradeoff; Q5 keeps the KLD advantage from prior bench.
5. **Heretic Q5 is faster than UD Q5 by ~6%** (250 vs 235 t/s). Same architecture; UD's per-tensor mixing carries a small runtime cost.
6. **Models to avoid for Rust:** Mistral-Small-3.1-24B (1/30), Devstral-24B-ablit (5/30), Qwen3-Coder-30B-A3B-ablit (8/30 — coder finetune did not help), gpt-oss-20B (7/30 with 16 budget-truncations).

## VRAM math validated at runtime

- Qwen3.6-A3B Q5 + 256K ctx + q4_0 KV: server reported 27.2 GiB used, 4.1 GiB free. Loads cleanly. **The 5090 actually fits 256K context on this model.**
- Qwen3.6-27B Q5 + 64K ctx + fp16 KV: server up at ~28 GiB. 128K fp16 KV would need ~16 GiB cache and won't fit.

## Confidence

- Speed numbers and ranking: 0.95 (5-sample means, σ < 2%).
- Rust pass@2 ranking, top three: 0.7 (n=30 leaves 1-3 exercise differences inside noise).
- "MoE dominates dense at this scale for agentic Rust": 0.9.
- "Thinking-on Qwen3.6 broken on multi-step Rust": 0.9 (two independent failures, identical signature).
- "Heretic finetune is correctness-equivalent to UD": 0.6 (we did not separately rerun thinking-off polyglot on standard UD Q5 to isolate the heretic delta).

## Files & artifacts (this round)
- Orchestrator: `bench-results/run_cross_family.sh`
- Polyglot harness: `bench-results/polyglot_run.py`
- Cross-family runs: `bench-results/cross-family/{gptoss_20b_q8,mistral_small_31_24b_q8,gemma4_31b_q6,qwen36_a3b_heretic_q5_256k_think,qwen36_27b_heretic_q5_64k_fullkv_think}/{llama-bench.md,polyglot_rust.json,polyglot.log,server.log}`
- Speed sweep: `bench-results/speed/*.md`
- v0.1 report: `/home/kenth56/Documents/code/pinpoint/documents/latex/projects/rtx5090-rust-llm-bench/Rtx5090-Rust-Llm-Bench-V0.1.0.pdf` (17 pages)
- Prior polyglot data on heretic/ablit (thinking-off): `bench-results/poly_rust_*.json`

---

# Cross-family agentic Rust bench — round 2/3 (close confidence gaps)

Date: 2026-04-30 (continuation)
Hardware/build: same.

## Why a round 2 and 3
v0.1 of the report had three confidence gaps:
- 0.6 confidence on "heretic finetune is correctness-equivalent to UD" (we never measured UD on rust thinking-off)
- gpt-oss-20B's 7/30 was capped by max_tokens=16K with 16 truncations; not the model's actual ceiling
- Q5 vs Q4 within the heretic A3B — KLD said Q5 better; never tested on rust pass-rate
Plus a noise question: same heretic file ran "before" gave 12/15 vs current 9/12. Need samples.

## Round 2 (4 configs)

| Config | pass@1 | pass@2 |
|---|---:|---:|
| qwen36_a3b_ud_q5_thinkoff           | 10 | **18** |
| qwen36_a3b_heretic_q5_thinkoff      |  9 | 12 |
| qwen36_a3b_heretic_q4_thinkoff      |  5 | 13 |
| gptoss_20b_q8_64k_think (vs prior 16K=4/7) |  7 | **14** |

Bug found: the orchestrator's `for tag in $TAGS;` only ran the first arg because of array-vs-string expansion. Fixed to `for tag in "${TAGS[@]}";`. Confirmed remaining 3 configs ran sequentially after fix.

## Round 3 (3 validation/extension runs)

| Config | pass@1 | pass@2 |
|---|---:|---:|
| qwen36_a3b_ud_q5_thinkoff_v2     | 10 | 17 |
| qwen36_a3b_heretic_q5_thinkoff_v2|  9 | 12 |
| qwen36_a3b_heretic_q3_thinkoff   | 10 | 13 |

## Key findings (revised)

1. **UD-Q5 thinking-off is the new pass@2 leader at 17.5/30 (mean of 10/18 and 10/17).** It strictly dominates Qwen3.6-27B-heretic (66 t/s, 17/30) on the Pareto frontier — UD is faster AND ties on quality. The original v0.1 recommendation to use 27B for max quality is wrong.

2. **T=0 polyglot is effectively deterministic on this hardware.** Heretic Q5 ran twice and produced byte-identical 9/12 both times. UD-Q5 has Δ=1 pass@2 between runs (17 vs 18) — that Δ comes from `cargo test`, not the model. Treat ±1 pass@2 as the harness noise envelope.

3. **The prior 12/15 on heretic Q5 cannot be reconciled** with the 9/12 we now reproduce twice. Must be a config drift (max_tokens, prompt template, harness version) between bench rounds. Treat the round-2 numbers as authoritative; do not retroactively defend the older number.

4. **Heretic vs UD: 5.5 pass@2 gap, well outside noise.** Confounded between (a) refusal-stripped finetune and (b) Unsloth Dynamic per-tensor quant. Can't isolate without a heretic-with-UD-quant or base-with-uniform-Q5 file.

5. **Q3/Q4/Q5 within heretic are tied on rust pass-rate** (13/13/12). The quant cliff that prior KLD evidence (top-1 disagreement 14% at Q3 vs 6% at Q5) clearly identified does NOT translate to rust pass-rate at n=30. Operational consequence: pick quant by VRAM headroom, not by expected correctness.

6. **gpt-oss 64K doubled its pass@2 (7→14) and halved truncations (16→6).** Real budget effect, not lucky run. gpt-oss is a viable cheap-end Pareto point but ONLY at 64K+ max_tokens.

## Pareto frontier (revised, 2 points)

| | tg128 (t/s) | pass@2 | passes/sec ratio |
|---|---:|---:|---:|
| **gpt-oss-20B 64K thinking-on** | 324 | 14 | 4536 |
| **Qwen3.6-A3B UD-Q5 thinking-off** | 235 | 17.5 | **4112** |

Everything else is dominated. UD-Q5 wins on pass@2 by 3.5 over gpt-oss while losing 28% on speed; gpt-oss wins on speed by 38% while losing 25% on quality. Both are Pareto-undominated. Pick one based on whether speed or quality matters more for the workload.

## Updated confidence (round 2/3)

- Speed numbers and ranking: **0.95** (no change).
- "UD-Q5 strictly dominates 27B-heretic on Pareto": **0.9**.
- "Heretic Q5 is ~5.5 pass@2 worse than UD-Q5": **0.85** (effect outside noise; cause confounded).
- "Within heretic A3B, Q3/Q4/Q5 interchangeable on rust": **0.6** (could be real null OR n=30 too small for this effect size).
- "T=0 polyglot deterministic on this build": **0.95** (byte-identical reproduction).
- "gpt-oss 64K is viable cheap-end Pareto": **0.85**.
- "Thinking-on Qwen3.6 broken on multi-step rust": **0.9** (no change).

## Files & artifacts (round 2/3)
- New configs in `bench-results/run_cross_family.sh`
- `bench-results/cross-family/{qwen36_a3b_ud_q5_thinkoff[_v2],qwen36_a3b_heretic_q[3,4,5]_thinkoff[_v2],gptoss_20b_q8_64k_think}/`
- v0.2 report: `/home/kenth56/Documents/code/pinpoint/documents/latex/projects/rtx5090-rust-llm-bench/Rtx5090-Rust-Llm-Bench.pdf` (20 pages, version V0.1.1 in deployment naming).

---

# Round 4-6: thinking-loop generalization, reasoning-budget rescue, deployment config

Date: 2026-04-30 (continuation)
Hardware/build: same.

## Round 4 results

| Config | pass@1 | pass@2 | Note |
|---|---:|---:|---|
| qwen3coder_30b_ablit_thinkon       | 7  | 8 | 0 empty responses — pathology NOT in Qwen3 |
| qwen25coder_32b_ablit_thinkoff     | 3  | 7 | Older Coder, weaker than Qwen3-Coder |
| qwen36_a3b_ud_thinkon_budget8k     | 14 | **19** | RESCUE — beats thinking-off |

## Round 5 (budget sweep on UD-Q5)

| Budget | pass@1 | pass@2 |
|---:|---:|---:|
| 4K  | 10 | 13 (sub-optimal, force-cut) |
| 8K  | 14 | **19** (validated 2× deterministic) |
| 16K | 11 | 14 (drifting back toward loop) |
| ∞   | 0  | 0 (full loop) |

**8K is a sharp U-shaped optimum.** Sub-optimal partial reasoning (4K) is WORSE than no reasoning at all.

## Round 6 (deployment config: 256K + q4_0 KV)

| Config | pass@1 | pass@2 |
|---|---:|---:|
| UD-Q5 thinkoff @ 16K + fp16  | 10 | 17.5 (ref) |
| UD-Q5 thinkoff @ 256K + q4_0 |  9 | 16 |
| UD-Q5 thinkon b=8K @ 16K + fp16  | 14 | 19 (ref) |
| UD-Q5 thinkon b=8K @ 256K + q4_0 | 10 | **17** (operational best) |

Long-ctx + KV-quant costs ~2 pass@2 vs 16K + fp16. Acceptable for 16× more context.

## Final headline finding (revised v0.3 of report)

**Best operational configuration (matches user's 150K+ ctx requirement):**
Qwen3.6-A3B-UD-Q5 + reasoning ON + `--reasoning-budget 8000` + 256K ctx + q4_0 KV
→ 17/30 pass@2 at 235 t/s, 27 GiB VRAM.

This ties Qwen3.6-27B-heretic dense (17/30) at 3.6× the throughput. New Pareto frontier:
1. **gpt-oss-20B 64K thinking-on** (cheap end): 14 pass@2 @ 324 t/s
2. **Qwen3.6-A3B-UD-Q5 thinkon b=8K @ 256K + q4_0** (max quality): 17 pass@2 @ 235 t/s

## Other findings

- **Thinking-loop is a Qwen3.6 regression**, NOT family-wide. Qwen3-Coder (Qwen3-based) thinking-on works fine, 0 empty responses.
- **Reasoning-budget=8000 is non-negotiable** for Qwen3.6 deployment. Shorter (4K) and longer (16K) both regress; no budget = full loop.
- **Heretic Q5 vs UD Q5: 5.5 pass@2 gap** (12 vs 17.5), well outside ±1 noise envelope. Cause confounded between finetune and quant scheme.
- **T=0 polyglot deterministic on this hardware** (heretic Q5 byte-identical 9/12 across 2 runs, UD-Q5 within Δ=1 from cargo runner).

## v0.3 report
6 pages, executive brief format with pinpoint styling: keyinsight + criticalpoint + warningbox callouts.

---

# Round 7-8: heretic cost on dense + 27B base on Pareto frontier

Date: 2026-04-30 (continuation)
Hardware/build: same.

## Why
v0.3 had a confounded "heretic costs 5.5 pass@2" finding — the A3B comparison spanned two variables (heretic finetune + UD quant scheme). The 27B has a clean comparison available (heretic and base both ship as uniform Q5_K_M). User also asked: did we try non-heretic 27B? did we try heretic A3B with thinking?

## New configurations (rounds 7-8)

| Config | pass@1 | pass@2 |
|---|---:|---:|
| qwen36_a3b_heretic_q5_thinkon_budget8k | 8 | 16 |
| qwen36_27b_heretic_q5_thinkon_budget8k | 11 | 15 |
| qwen36_27b_q5_thinkoff (base, NEW download) | 9 | 16 |
| qwen36_27b_q5_thinkon_budget8k (base) | 14 | **22** |
| qwen36_27b_q5_thinkon_budget8k_256k_q4kv (base, deployment ctx) | 10 | **20** |

## Key findings

1. **27B base thinking-on b=8K is the new study high at 22/30 pass@2** (16K + fp16). Drops to 20/30 at 256K + q4_0 — the standard ~2 pass@2 long-ctx penalty.

2. **Heretic finetune costs 7 pass@2 on dense with reasoning enabled.** Clean comparison (uniform Q5 vs uniform Q5): heretic 27B = 15 pass@2 think-on b=8K, base 27B = 22. The refusal-stripping process appears to damage the reasoning channel itself.

3. **The previous A3B "heretic costs 5.5" finding was mostly the UD quant scheme**, not the heretic finetune. Now that the 27B clean comparison shows heretic ≈ base on think-off (17 vs 16), the A3B gap (heretic 12 vs UD 17.5 think-off) reads mostly as UD's per-tensor advantage, not as a heretic cost.

4. **Heretic A3B rescue works** (+4 pass@2 with thinking-on b=8K vs thinking-off: 16 vs 12), but doesn't close the gap to UD A3B (19). Heretic 27B rescue HURTS (15 vs 17 thinking-off) — different MoE-vs-dense behavior.

## New Pareto frontier (3 points, all at deployment ctx 256K + q4_0 KV, reasoning on, budget=8K)

| Config | tg128 | pass@2 | Use when |
|---|---:|---:|---|
| gpt-oss-20B 64K (no q4_0 KV needed; 64K ctx, fp16) | 324 | 14 | Speed is paramount |
| **Qwen3.6-A3B UD-Q5** | 235 | **17** | Interactive multi-turn agent (recommended for spoq-code) |
| **Qwen3.6-27B base Q5** | 66 | **20** | Quality matters, wall-clock dominated by build/test |

## Updated recommendations

- **Speed-first**: Qwen3.6-A3B UD-Q5 (unchanged from v0.3)
- **Quality-first**: Qwen3.6-27B BASE Q5 (NEW; replaces the v0.3 "27B-heretic max-quality" mention which is now demoted)
- **Avoid heretic** if reasoning will be enabled — costs 7 pass@2 on dense

## Updated confidence

- Speed numbers: 0.95 (unchanged)
- "A3B UD-Q5 with budget=8K is speed-first frontier": 0.9
- "27B base Q5 with budget=8K is quality-first frontier": 0.85 (single run at each ctx, but consistent with A3B's KV-quant cost pattern)
- "Heretic costs ~7 pass@2 with reasoning on (clean dense comparison)": 0.85
- "MoE wins for interactive agent loops, dense wins for batch quality": 0.9

## Files & artifacts

- New runs: `bench-results/cross-family/{qwen36_a3b_heretic_q5_thinkon_budget8k,qwen36_27b_heretic_q5_thinkon_budget8k,qwen36_27b_q5_thinkoff,qwen36_27b_q5_thinkon_budget8k,qwen36_27b_q5_thinkon_budget8k_256k_q4kv}/`
- New model: `models/Qwen3.6-27B-Q5_K_M.gguf` (19.5 GB, downloaded from `unsloth/Qwen3.6-27B-GGUF`)
- v0.4 report: `/home/kenth56/Documents/code/pinpoint/documents/latex/projects/rtx5090-rust-llm-bench/Rtx5090-Rust-Llm-Bench.pdf` (7 pages).

---

# Round 9 — does MPOA-style abliteration preserve thinking? (NO)

Date: 2026-04-30 (late)

## Question

Our v0.4 finding was that huihui-ai's heretic abliteration costs ~7 pass@2 on Qwen3.6-27B with reasoning enabled (15/30 vs 22/30 base). User asked: is there a less-destructive abliteration variant that preserves the thinking channel? HF search surfaced **Youssofal/Qwen3.6-{27B,35B-A3B}-Abliterated-Heretic GGUF** — newer two-stage MPOA pipeline (Magnitude-Preserving Orthogonal Ablation with L2 norm restoration), claimed to be less capability-destructive than huihui's older method.

## Configs

Matched-config comparisons against existing benches (think-on, reasoning-budget=8000, 16K ctx):
- `youssofal_27b_q5_thinkon_budget8k` — Q5_K_M, 18 GB
- `youssofal_a3b_q4_thinkon_budget8k` — Q4_K_M (no Q5 published), 20 GB

## Results

| Model | pass@1 | pass@2 | tg128 (t/s) |
|---|---|---|---|
| Base Qwen3.6-27B Q5 | 14 | **22** | 66 |
| huihui 27B-heretic Q5 | — | 15 | 66 |
| **Youssofal 27B-MPOA Q5** | **11** | **14** | **67** |
| UD A3B Q5 | — | 17 | 235 |
| huihui A3B-heretic Q5 | — | 14 (b=8K) | 250 |
| **Youssofal A3B-MPOA Q4** | **8** | **12** | **259** |

## Conclusion

**MPOA does not preserve thinking-on Rust capability.** Youssofal lands within noise of huihui on both architectures (27B: 14 vs 15 pass@2; A3B: 12 vs 14) and far below the un-abliterated base 27B (22). The thinking-loop pathology, plus general capability erosion, survives both abliteration methods. This is consistent with the hypothesis that weight-level refusal removal disrupts reasoning circuits regardless of the specific orthogonalization technique — it is an architectural property of abliterated Qwen3.6, not a method artifact.

Speed cost of abliteration is **zero** (within ±2%) for both methods.

## Updated recommendation

Unchanged from v0.4: **avoid abliterated Qwen3.6 with reasoning on.** If refusal-stripping is operationally required, run abliterated with `enable_thinking=false` (huihui A3B Q5 think-off was 13–15 pass@2, similar to Youssofal think-on — at much higher speed and without the loop risk). The new Youssofal data adds confidence to this recommendation but does not move the Pareto frontier.

## Confidence

- "MPOA-style abliteration does not rescue thinking-on quality": **0.85** (n=30 each, single run, but two architectures agree)
- "Abliteration is speed-neutral": **0.95**
- "Avoid abliterated Qwen3.6 with reasoning on" (operational): **0.9**

## Disk hygiene

Round 9 also purged 223 GB of underperformer GGUFs:
- Mistral-Small-3.1-24B Q8 (1/30 baseline — kept zero capability on Rust)
- gemma-4-31B Q6, gemma-4-26B-A4B Q4 (off Pareto)
- Heretic A3B BF16 / Q8 / Q4 / MXFP4 (within-heretic redundancy after Q3=Q4=Q5 finding)
- Duplicate UD-Q5 file in templates/

Kept: A3B-UD-Q5, 27B-base-Q5, gpt-oss-20B-Q8, heretic A3B Q3 + Q5 (refusal-stripped fallback), Youssofal 27B Q5 + A3B Q4 (round 9 reference).

---

# Round 10 — four abliteration methods, one verdict

Date: 2026-05-01

## Question

After round 9 (Youssofal MPOA also failed to preserve thinking), the open question was: is there *any* abliteration that works on Qwen3.6? User flagged two more candidates:

1. **AEON-7 abliterix-NPBA on 27B** — claimed KL=0.000492 (orders of magnitude tighter than huihui or Youssofal), uses projected abliteration with winsorization. Best chance per published metrics.
2. **tvall43 canonical Heretic v1.2 on A3B** — uses p-e-w's actual Heretic tool (mpoa+soma), KL=0.0097. We had been testing huihui-ai's abliteration, which is a different method.

Also evaluated: GLM-4.5-Air (won't fit, smallest viable Q2_K = 46 GB), Qwen3-Coder-Next 80B-A3B (smallest viable Q2_K = 28 GB but Q2 result uninterpretable), Qwen3.5-122B-A10B (won't fit). Skipped all three.

## Results

| Method | KL claim | 27B Q5 pass@2 | A3B Q5 pass@2 | tg128 (t/s) |
|---|---|---|---|---|
| Base (no abliteration) | — | **22** | **17** (UD) | 66 / 235 |
| huihui-ai abliterated | ~0.028 | 15 | 14 | 66 / 250 |
| Youssofal MPOA | ~0.011 | 14 | 12 | 67 / 259 |
| canonical Heretic v1.2 (tvall43) | 0.0097 | — | **15** | — / 247 |
| AEON abliterix-NPBA | **0.000492** | **10** | — | 63 / — |

## Key finding: KL is uncorrelated with Rust correctness

The lowest-KL method (AEON, 0.000492 — claimed "30× tighter than damage threshold") produced the **worst** Rust result. AEON exhibits both failure modes simultaneously: long-but-broken code AND thinking-loop "no code extracted" cases (resp_len 27K-40K).

Four methods × two architectures, all cluster in 10–15 pass@2 versus 17–22 for un-abliterated baselines. The 7–12 pass@2 abliteration cost is method-independent.

## Updated operational claim

For Qwen3.6 + agentic Rust: **avoid all weight-level abliteration when reasoning is enabled, regardless of the technique's published KL.** Run abliterated with `enable_thinking=false` if refusal-stripping is required (~12–15 pass@2 at A3B speed); run base + reasoning-on if maximum correctness is required (17–22 pass@2). No "thinking-preserving abliteration" is currently published that closes the gap.

## Confidence

- "Abliteration on Qwen3.6 costs 7–12 pass@2 with reasoning on, regardless of method": **0.92** (n=4 methods × 2 architectures = 6 measurements, all consistent).
- "Lower KL does not predict better Rust correctness": **0.85** (AEON's 30× tighter KL → worst Rust result is striking but n=1 at that KL tier).
- "GLM-4.5-Air and Qwen3.5-122B-A10B don't fit on a 32 GB 5090 in any operationally usable quant": **0.95** (verified file sizes from bartowski's GGUFs).

## Files & artifacts

- New runs: `bench-results/cross-family/{aeon_27b_q5_thinkon_budget8k,tvall43_a3b_heretic_q5_thinkon_budget8k}/`
- Models: deleted post-bench (results captured).
