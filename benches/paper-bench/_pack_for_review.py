#!/usr/bin/env python3
"""Bundle each paper + its current questions into a per-paper review packet
for Gemini Pro to audit.

Writes one Markdown file per paper to `review-packets/<slug>.md`. Each
packet contains:
  1. The paper PDF reference (Gemini Pro should be given the PDF directly
     for figure/equation context, not just the extracted text).
  2. The 3 current questions and keyword groups.
  3. The exact review prompt (also at the bottom of every packet so
     Gemini can be invoked one-shot per paper without separate prompt).

The output of each Gemini review is expected to be a small YAML block
that gets piped to `_apply_review.py` for merging.

Usage:
    python3 _pack_for_review.py [slug ...]   # pack all if no slugs given
"""
import sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent
QUESTIONS = yaml.safe_load((ROOT / "questions.yaml").read_text())
OUT_DIR = ROOT / "review-packets"
OUT_DIR.mkdir(exist_ok=True)

REVIEW_PROMPT_TEMPLATE = """\
You are auditing a benchmark question set for the paper attached to this
message. The benchmark grades language-model answers by keyword recall:
each question has K keyword *groups*; an answer scores 1 for each group
where any synonym in the group appears (case-insensitive substring) in
the model's response.

Your job is to **catch errors that would silently corrupt the benchmark**:
- KEYWORDS THAT DO NOT APPEAR IN THE PAPER (the paper does not actually
  state the claim the keyword encodes).
- KEYWORDS TOO GENERIC (the synonym would also match wrong-context
  answers — e.g. "model", "training", "learning" alone).
- MISSING SYNONYMS that a fluent correct answer would naturally use but
  the current group does not list (causing false negatives).
- QUESTIONS THAT ARE WRONG (the claim assumed by the question is not in
  the paper, or the paper says something different).
- QUESTIONS NOT ANSWERABLE FROM PAPER ALONE (require outside knowledge).

CURRENT QUESTIONS for this paper:
{questions_block}

Respond with a single YAML object using this exact schema:

```yaml
slug: {slug}
verdict: pass | fix | rewrite
issues:
  - q: 1                  # question number 1, 2, or 3
    type: missing_in_paper | too_generic | missing_synonym | wrong_question | unanswerable
    group: 1              # which keyword group, or 0 if it's the question itself
    note: "<one sentence>"
    fix:                  # OPTIONAL — full replacement keyword group as YAML list
      - "syn1"
      - "syn2"
suggestions:
  - q: 1
    add_synonyms_to_group: 2
    synonyms: ["additional_syn1", "additional_syn2"]
notes: "<one paragraph of overall thoughts on this paper's question set>"
```

Rules:
- `verdict: pass` if the set is good as-is.
- `verdict: fix` if minor synonym additions or 1-2 keyword swaps would
  make it solid.
- `verdict: rewrite` if a question is fundamentally wrong about the paper.
- Use `fix:` to propose a full replacement for a specific keyword group.
  Only propose synonyms that ACTUALLY APPEAR in the attached paper —
  verify before suggesting.
- Use `add_synonyms_to_group:` to propose ADDITIONAL synonyms for a
  group that should still be kept.
- `notes:` is for context that doesn't fit the structured form.

Now audit the question set above against the attached paper.
"""


def format_questions(items: list) -> str:
    out = []
    for i, item in enumerate(items, 1):
        out.append(f"  Q{i}: {item['q']}")
        for gi, group in enumerate(item["keywords"], 1):
            out.append(f"    group {gi}: {group}")
    return "\n".join(out)


def build_packet(slug: str, items: list) -> str:
    questions_block = format_questions(items)
    return REVIEW_PROMPT_TEMPLATE.format(slug=slug, questions_block=questions_block)


def main() -> int:
    requested = set(sys.argv[1:])
    targets = list(QUESTIONS.keys()) if not requested else [s for s in QUESTIONS if s in requested]
    if requested:
        missing = requested - set(QUESTIONS)
        if missing:
            print(f"unknown slugs: {missing}", file=sys.stderr)
            return 2
    for slug in targets:
        items = QUESTIONS[slug]
        packet = build_packet(slug, items)
        (OUT_DIR / f"{slug}.md").write_text(packet)
    print(f"wrote {len(targets)} packets to {OUT_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
