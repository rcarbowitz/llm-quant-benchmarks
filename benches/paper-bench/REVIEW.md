# Gemini review workflow

The bench currently has 100 papers / 300 questions / 450 keyword groups,
all grep-verified against extracted paper text. Grep verification only
catches **false negatives** (keywords that don't appear at all). It
cannot catch:

- **False positives** — keywords that appear in the paper *but in the
  wrong context* (so a wrong answer would still match).
- **Wrong questions** — claims the question assumes that the paper does
  not actually make.
- **Better paraphrases** — synonyms a fluent correct answer would use
  that the current group lacks.

That's what the Gemini review pass is for. It uses Gemini 2.5 Pro's
multimodal PDF reading to audit each paper directly, including figures
and equations the `pdftotext` extraction loses.

## Files

| File                    | Purpose                                                   |
|-------------------------|-----------------------------------------------------------|
| `review-packets/<slug>.md` | One pre-built prompt per paper (all 100 generated)     |
| `_pack_for_review.py`   | Regenerate packets if `questions.yaml` changes            |
| `_apply_review.py`      | Merge Gemini's YAML responses back, with safety checks    |
| `corpus/<slug>.pdf`     | Source PDFs to attach to Gemini alongside the packet      |

## Workflow

For each of the 100 papers:

1. **Open Gemini 2.5 Pro** (gemini.google.com or aistudio).
2. **Attach** `corpus/<slug>.pdf`.
3. **Paste the prompt** from `review-packets/<slug>.md`.
4. **Save Gemini's YAML response** to `reviews/<slug>.yaml`.
5. After all 100 are reviewed: `python3 _apply_review.py reviews/*.yaml`

The merge step is **conservative**:

- A `fix:` block (full keyword-group replacement) is only applied if
  every proposed synonym actually appears in the paper text. Otherwise
  it's logged and skipped — Gemini sometimes hallucinates synonyms.
- An `add_synonyms_to_group:` suggestion only adds synonyms that
  appear in the paper text and aren't already in the group.
- A `questions.yaml.bak` backup is written before any change.
- Use `--dry-run` first to see what would change without writing.

```bash
# Dry run to inspect proposed changes
python3 _apply_review.py --dry-run reviews/*.yaml

# Apply for real (creates questions.yaml.bak)
python3 _apply_review.py reviews/*.yaml
```

## Batching strategy

Reviewing 100 papers is real work. Suggested triage:

1. **Phase 1 — high-stakes papers first.** Start with the 25 fast-tier
   papers (these run in every Round 1 culling pass, so errors here
   compound across all candidate models). After Phase 1, regenerate
   `review-packets/` for the full tier with `_pack_for_review.py`.
2. **Phase 2 — slug/content-mismatched papers.** Several arXiv IDs
   I selected from memory turned out to be different papers than the
   slug suggests (full list in `README.md`). These are the most likely
   to have authoring errors and should be reviewed before the rest:
   - `palm`, `yarn`, `direct-pref-opt-v0`, `self-instruct`, `open-rlhf`,
     `rlaif`, `self-rewarding`, `medusa`, `elucidating`, `a3c`,
     `rainbow`, `sentencepiece`, `deepspeed-moe`, `fid`, `agentbench`,
     `rag-vs-fine`
3. **Phase 3 — remainder.** Sweep the remaining ~60 papers.

If running cost or time is a concern, do Phase 1 + Phase 2 (~40 papers)
and call it done — those papers cover the highest-leverage corrections.

## What "pass" means in Gemini's verdict

- `pass`: question set looks good. No action.
- `fix`: minor — Gemini suggests synonym swaps or additions.
  `_apply_review.py` will merge automatically with safety checks.
- `rewrite`: question is fundamentally wrong about the paper. The
  script does NOT auto-rewrite questions. You'll need to edit
  `questions.yaml` by hand using Gemini's `notes:` field as guidance,
  then re-run `_pack_for_review.py` to refresh that paper's packet.

## After applying reviews

```bash
# Re-verify everything still grep-matches
python3 -c "
import yaml, re
from pathlib import Path
q = yaml.safe_load(open('questions.yaml'))
def n(s): return re.sub(r'\s+', ' ', s).lower()
fails = 0
for slug, items in q.items():
    body = n(Path(f'corpus/{slug}.txt').read_text(errors='replace'))
    for qi, item in enumerate(items, 1):
        for gi, syns in enumerate(item['keywords'], 1):
            if not any(n(s) in body for s in syns):
                fails += 1; print(f'  {slug} q{qi} grp{gi}: {syns}')
print(f'fails={fails}')
"
```

Any new failures point at synonyms Gemini suggested that turned out not
to be in the paper text — the apply-script's verifier should have
caught those before merging, so failures here would indicate a bug.

## Cost rough-out

Gemini 2.5 Pro free tier handles ~50 large PDF + prompt requests/day.
Paid tier is no concern for 100 reviews. A reviewer working through the
packets sequentially (~2 min each including Gemini's response time) takes
~3 hours. If you want to parallelize, open multiple Gemini chats and
work them in batches of 10.
