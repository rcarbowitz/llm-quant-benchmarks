# paper-bench

Lightweight benchmark for scientific-paper comprehension. Stuffs an arXiv
paper into the prompt, asks three fact-grounded questions per paper, and
scores by keyword recall — deterministic, no LLM judge required (one is
available optionally for cross-check).

## Two-tier corpus

| Tier   | Papers | Use case                                | ~Wall clock per model |
|--------|-------:|-----------------------------------------|----------------------:|
| `fast` |     25 | Round 1 culling — rank candidates       | 10–20 min             |
| `full` |    100 | Round 2 ranking — top 2–3 candidates    | 40–80 min             |

Drives off `papers-fast.txt` and `papers-full.txt` (the latter contains
the 75 additional papers loaded only in `full` tier). Pick the tier at
runtime with `--corpus fast|full`. Default is `fast`.

## Statistical power

Per binary keyword-group trial, Wilson 95% CI half-width on overall accuracy:

| Authored papers   | Trials | 95% CI |
|------------------:|-------:|-------:|
| 25 (fast tier)    |   141  | ±8.3 pp |
| **100 (full tier, current)** | **450** | **±4.6 pp** |

Hitting ±2 pp would require ~2,400 trials (~800 questions, ~265 papers
of high-confidence ground truth) — impractical to author by hand without
silently introducing keyword errors that would degrade the bench faster
than the extra n improves it.

## Why a closed-book baseline matters

Models have already memorized canonical papers (Transformer, BERT,
ResNet) but not newer ones (DPO, Mixtral). Open-book scores alone
conflate *prior memorization* with *paper comprehension*. The reported
**delta** (open − closed) cancels priors and isolates the comprehension
signal — it's the headline metric you should rank models by.

## Layout

| File                  | Purpose                                                     |
|-----------------------|-------------------------------------------------------------|
| `papers-fast.txt`     | 25 arXiv IDs (culling tier)                                 |
| `papers-full.txt`     | 75 additional arXiv IDs (ranking tier)                      |
| `questions.yaml`      | Authored questions + keyword ground truth                   |
| `gemini-prompt.md`    | Strict prompt for Gemini-Pro PDF → questions.yaml extraction |
| `fetch.sh`            | Download PDFs and extract text via `pdftotext`              |
| `_prep_paper.py`      | Trim references / appendix / acknowledgements before prompt |
| `run.sh`              | One mode (`--mode open|closed --corpus fast|full`)          |
| `bench.sh`            | Convenience: runs open + closed, then grades                |
| `grade.py`            | Wilson-CI scoring + negation/refusal + open–closed delta    |
| `judge.py`            | Optional LLM-judge cross-check                              |

Outputs: `bench-results/paper-bench/<label>/<corpus>/<mode>/<slug>_q<idx>.json`

## Authoring status

**100 of 100 papers authored** (300 questions, 450 keyword groups). Every
keyword group is grep-confirmed against the actual `pdftotext` output.

A second-pass audit by Gemini 2.5 Pro is recommended before reporting
final scores — see `REVIEW.md` for the workflow. Per-paper review
packets are pre-generated in `review-packets/` (one Markdown file per
slug containing the exact prompt and current question set). Gemini's
YAML responses can be merged back via `_apply_review.py`, which
silently rejects any proposed synonym that doesn't actually appear in
the paper text (Gemini hallucinates occasionally).

### Slug ↔ content mismatches to flag for the reviewer

Several arXiv IDs I selected from memory turned out to point at
different papers than the slug suggests. The questions are written for
the **actual** content under each slug; the bench works regardless,
but flagging the mismatches because they're the highest-leverage
papers to review first:

| slug                  | actual paper title                                              |
|-----------------------|-----------------------------------------------------------------|
| `palm`                | Reducing Activation Recomputation in Large Transformer Models   |
| `yarn`                | Ring Attention with Blockwise Transformers                       |
| `direct-pref-opt-v0`  | Scaling Data-Constrained Language Models                        |
| `self-instruct`       | Unified Scaling Laws for Routed Language Models                 |
| `open-rlhf`           | UltraChat                                                       |
| `rlaif`               | Zephyr (Direct Distillation of LM Alignment)                    |
| `self-rewarding`      | Secrets of RLHF in Large Language Models Part II                |
| `medusa`              | Lightning Attention-2                                           |
| `elucidating`         | ROME (Locating and Editing Factual Associations in GPT)         |
| `a3c`                 | UNREAL (RL with Unsupervised Auxiliary Tasks)                   |
| `rainbow`             | Soft Actor-Critic Algorithms and Applications                   |
| `sentencepiece`       | Three Mechanisms of Weight Decay Regularization                 |
| `deepspeed-moe`       | P-Tuning v2                                                     |
| `p-tuning-v2`         | Towards a Unified View of Parameter-Efficient Transfer Learning |
| `fid`                 | ANCE (Approximate Nearest Neighbor Negative Contrastive)        |
| `agentbench`          | AgentVerse                                                      |
| `rag-vs-fine`         | Retrieval Meets Long Context                                    |

## Accuracy decisions

Every choice below trades complexity for measurement validity:

1. **`/v1/chat/completions`, not `/completion`.** Instruction-tuned
   models need their native chat template; raw completion silently
   tanks Qwen-Instruct, Mistral-Instruct, Gemma-it scores.
2. **Closed-book baseline run.** Subtract memorized priors from
   open-book scores; report the delta.
3. **Smart truncation.** `_prep_paper.py` drops `References`,
   `Bibliography`, `Acknowledgements`, `Appendix`, and supplementary
   sections before applying the 120 KB budget — preserves
   abstract + methods + results.
4. **Unicode normalization.** `16×16` → `16x16`, smart quotes →
   straight, em-dashes → hyphens, NBSPs → spaces. Removes a class of
   silent false negatives.
5. **Negation veto.** A keyword inside a sentence containing `not`,
   `never`, `without`, `n't`, etc. within 60 chars before the match
   does not count. Catches "PPO does not clip" matching "clip".
6. **Refusal detection.** Answers like "NOT IN PAPER" or "I do not
   know" are flagged in output and counted as zeros, but distinguished
   so you can see when a model abstains vs. confabulates.
7. **Wilson 95% CI** on every reported overall (better than normal-approx
   at the tails and at small n) plus an SE on the open–closed delta
   computed across papers.
8. **Fully deterministic decode.** `temperature: 0.0`, `top_p: 1.0`,
   `seed: 42`, `cache_prompt: true` so re-runs are free and reproducible.
9. **Per-paper pre-flight verification.** Every keyword set authored
   here was grep-verified against the actual `pdftotext` output —
   catches things like Hinton's distillation paper using "cumbersome
   model" rather than the now-canonical "teacher/student" terminology.

## Usage

```bash
# 1. Fetch corpus (one time; can run for fast or full)
cd benches/paper-bench
./fetch.sh full

# 2. Start a llama-server with the model under test (8k+ context recommended)
../../build/bin/llama-server -m <model.gguf> -ngl 999 -c 32768 --fa &

# 3. Round 1 — culling pass on all candidates
./bench.sh qwen36_a3b_q5            # default --corpus fast
./bench.sh gemma4_31b_q4
./bench.sh nemotron_v2_q5
# ... compare overall and delta scores; pick top 2–3.

# 4. Round 2 — ranking pass on the survivors
./bench.sh qwen36_a3b_q5  --corpus full
./bench.sh gemma4_31b_q4  --corpus full

# 5. (optional) cross-check the winner with an LLM judge
python3 judge.py ../../bench-results/paper-bench/qwen36_a3b_q5/full \
    --url http://127.0.0.1:8081
```

## Reading the report

`grade.py` prints three sections:

- **OPEN-BOOK** — per-question detail, refusal flags, per-paper %, overall % with 95% CI
- **CLOSED-BOOK** — same shape; how much the model already knew without the paper
- **OPEN − CLOSED** — per-paper delta and average ± 95% CI. **This is the metric to rank by.**

A model with a high open-book score but small delta (e.g. open 80%,
closed 75%, delta +5%) is being scored mostly on memorization and may
fail on novel papers. A model with delta > 30% genuinely reads the
supplied text.

## Known caveats

- Keyword recall, even with negation veto, will miss some correct
  paraphrases and credit some keyword-stuffed nonsense. Run `judge.py`
  on the top few candidates before making final calls.
- The corpus skews toward LLM/ML/RL papers because that's where the
  authored ground truth has high confidence. Bias is acceptable for
  pinpoint-agent's intended workload (LLM-related arXiv triage); if
  you're benching for a different domain, swap `papers-*.txt` and
  re-author.
- Statistical power notes above are for the overall scalar. Per-paper
  scores have much wider CIs (only 3 questions per paper); don't
  over-interpret single-paper rankings.
