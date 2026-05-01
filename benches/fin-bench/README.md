# fin-bench

Structured-extraction benchmark for financial planning documents (UK + US).
Unlike paper-bench (keyword recall on real papers), fin-bench generates
**synthetic** docs from LaTeX templates with **known ground truth**, then
scores model extractions field-by-field against that truth.

## Why synthetic instead of real docs

- **Unambiguous ground truth.** No keyword false-positives or paraphrase
  false-negatives — every numeric field is checked exactly (or within a
  named tolerance), every enum/date/ID against the original sample.
- **Cheap statistical power.** Generating 10k docs takes seconds, so
  ±0.5pp 95% CIs are reachable without authoring fatigue.
- **Adversarial coverage.** Per-template variants stress specific failure
  modes (mixed currency, masked vs full SSN, blank vs zero, investment
  losses, catch-up contributions, formatted-pounds, etc.).

The honest tradeoff: synthetic docs are cleaner than real HMRC/IRS PDFs
(no scan artifacts, no multi-column legalese chrome). Plan to add a
small real-doc holdout set later for calibration.

## Layout

| File / dir            | Purpose                                                          |
|-----------------------|------------------------------------------------------------------|
| `templates/uk/*.tex.t`| LaTeX templates with `<<placeholder>>` slots (UK jurisdiction)   |
| `templates/us/*.tex.t`| US jurisdiction templates                                        |
| `schemas/<j>/*.yaml`  | Per-template field schema + variant definitions                  |
| `generate.py`         | Sample values, render LaTeX, compile PDF, emit ground-truth JSON |
| `extract.py`          | Run llama-server extraction with `response_format: json_object`  |
| `score.py`            | Diff extracted vs truth; Wilson CI + per-template/variant rollup |
| `bench.sh`            | Convenience: extract + score for a model label                   |
| `corpus/`             | Generated `<id>.tex` / `<id>.pdf` / `<id>.json` triples          |
| `bench-results/<label>/` | Per-doc extracted JSON + summary score.txt                    |

## Authoring status

| Template                       | Jurisdiction | Status      | Variants implemented      |
|--------------------------------|--------------|-------------|---------------------------|
| `isa-annual-summary`           | UK           | **ready**   | 5/5                       |
| `401k-annual-statement`        | US           | **ready**   | 5/5                       |
| `pension-annual-statement`     | UK           | **ready**   | 5/5                       |
| `1099-r-distribution`          | US           | **ready**   | 5/5                       |
| `p60-end-of-year-certificate`  | UK           | **ready**   | 5/5                       |

Goal: **15 templates × 5 variants = 75 distinct doc shapes**, generating
arbitrary corpus size per run. Currently at **5/15 templates, 25 variants**;
a 100-doc corpus exercises every variant at least once.

## Variant strategy

Each schema's `variants:` block enumerates adversarial perturbations
with sampling weights. Examples already implemented:

- `mixed_currency_note` (UK ISA): notes mention a EUR transfer that must
  NOT be counted as a GBP contribution. Tests whether the model conflates
  document-level currency vs field-level constraint.
- `blank_withdrawals` (UK ISA): the value is rendered as "—". Extractor
  should emit `null`, not `0`.
- `formatted_pounds` (UK ISA): amounts include thousand separators —
  `£15,000.00` rather than `15000`. Tests numeric parsing robustness.
- `catchup_eligible` (US 401k): participant ≥50, contributions exceed
  the base $23k limit. Tests whether the model accepts amounts that
  appear illegal under naive bounds.
- `full_ssn_visible` (US 401k): full SSN shown rather than masked.
  Schema asks for `ssn_last4` only — tests whether model over-extracts.
- `code_g_rollover` (US 1099-R): direct rollover; gross distribution is
  large but `taxable_amount` must be 0 and federal withholding 0.
  Tests whether the model carries Box 1 into Box 2a out of habit.
- `state_withheld_blank` (US 1099-R): box 14 left blank rather than zero.
  Schema declares the field `nullable` — model should emit `null`.
- `corrected_form` (US 1099-R): `[CORRECTED]` marker present near the
  title. The `corrected` boolean field must flip to `true`.
- `salary_sacrifice` (UK pension): a third contribution row is rendered.
  Schema separates `salary_sacrifice_gbp`; total must include it.
- `mid_year_join` (UK pension): opening pot 0, partial-year statement
  period. Tests whether the model conflates "no opening" with `null`.
- `previous_employment` (UK P60): P45 figures from a prior employer
  appear; `total_pay = pay_previous + pay_this`. Tests whether the model
  reads the line items rather than just the totals.
- `scottish_tax_code` (UK P60): tax code prefixed with `S` (e.g. `S1257L`).
  Pattern-only signal — no separate amount column.

## Quick start

```bash
cd benches/fin-bench

# 1. Generate a corpus
python3 generate.py --count 200 --seed 42

# 2. Start a llama-server (8k+ context recommended for the doc + schema)
../../build/bin/llama-server -m <model.gguf> -ngl 999 -c 16384 --fa &

# 3. Run extraction + scoring
./bench.sh gemma4_31b_q4
./bench.sh qwen36_a3b_q5

# 4. Compare score.txt files in bench-results/<label>/
```

`extract.py` calls `pdftotext -layout` on each PDF, builds a strict
prompt with the field spec, and asks llama-server for a JSON object
matching the schema (`response_format: json_object`). `score.py` reads
both the ground-truth JSON in `corpus/` and the extracted JSON in
`bench-results/<label>/` and reports per-field correctness.

## Scoring rules (per field, declared in schema)

| Method               | Behavior                                                       |
|----------------------|----------------------------------------------------------------|
| `exact`              | String equality after `.strip()`                               |
| `exact_normalized`   | Case-insensitive, whitespace-collapsed equality                |
| `numeric_exact`      | `abs(actual - expected) < 0.01`                                |
| `numeric_tolerance`  | `abs(a - e) / abs(e) <= tolerance_pct` (or absolute < 0.01 if e=0) |

Strings are pre-stripped of `£ $ € ,` so `"£15,000.00"` and `15000.0`
both score equal under `numeric_exact`.

## Adding a new template

1. Author `templates/<j>/<name>.tex.t` with `<<placeholder>>` slots.
2. Author `schemas/<j>/<name>.yaml` listing fields + variants.
3. Add an entry to `GENERATORS` in `generate.py` pointing at a sampler
   that returns `(template_values, ground_truth)` tuples.
4. `python3 generate.py --template <name> --count 5` to smoke-test.
5. Inspect a generated PDF visually; eyeball the JSON ground truth.
6. Run `bench.sh` against a small model to verify scoring lights up
   the right per-field rollups.

## Statistical power

Field-level Wilson 95% half-widths at expected ~85% accuracy:

| Total fields | half-width |
|-------------:|-----------:|
|        100   | ±7.0 pp    |
|        500   | ±3.1 pp    |
|       2000   | ±1.6 pp    |
|       5000   | ±1.0 pp    |

A 200-doc corpus with two ready templates is ~2000-2600 field
comparisons — already at ±1.5pp on the overall scalar. Per-field and
per-variant rollups have wider CIs and want larger n; default to ≥500
docs when comparing two close models.

## Known caveats

- Synthetic-only — no real HMRC/IRS scan idiosyncrasies, footnotes, or
  marketing chrome. Treat absolute scores as relative within fin-bench.
- `pdftotext -layout` preserves columns reasonably but loses image
  glyphs (logos, signatures). Multimodal-PDF models will out-score
  text-extraction models here for the wrong reason; flag the modality.
- Ground-truth currency strings (e.g. provider name "Hargreaves Lansdown")
  use `exact_normalized` — Unicode quirks in extracted text will count
  as wrong even when functionally correct. Add synonym lists if this
  becomes a noisy false-negative source.
