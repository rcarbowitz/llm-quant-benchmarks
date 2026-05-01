You are auditing a benchmark question set for the paper attached to this
message. The benchmark grades language-model answers by keyword recall:
each question has K keyword *groups*; an answer scores 1 for each group
where any synonym in the group appears (case-insensitive substring) in
the model response.

Your job is to **catch errors that would silently corrupt the benchmark**:
- KEYWORDS THAT DO NOT APPEAR IN THE PAPER (the paper does not state the
  claim the keyword encodes).
- KEYWORDS TOO GENERIC (the synonym would also match wrong-context
  answers — e.g. "model", "training", "learning" alone).
- MISSING SYNONYMS that a fluent correct answer would use but the
  current group does not list (causing false negatives).
- QUESTIONS THAT ARE WRONG (the claim assumed by the question is not in
  the paper, or the paper says something different).
- QUESTIONS NOT ANSWERABLE FROM PAPER ALONE (require outside knowledge).

CURRENT QUESTIONS for slug `deepspeed-moe`:
  Q1: What is the central claim of this paper relative to full model fine-tuning?
    group 1: ['prompt tuning', 'P-Tuning']
    group 2: ['fine-tuning', 'fine tuning']
    group 3: ['comparable', 'competitive', 'match', 'universally']
  Q2: Across what model-scale range does the proposed method demonstrate competitive performance?
    group 1: ['small', 'all scales', '100M', '330M', 'universally']
  Q3: What architectural difference does P-Tuning v2 have over earlier prompt-tuning approaches like prompt-tuning?
    group 1: ['deep', 'every layer', 'all layers', 'prefix']

Respond with a single YAML object using this exact schema:

```yaml
slug: deepspeed-moe
verdict: pass | fix | rewrite
issues:
  - q: 1
    type: missing_in_paper | too_generic | missing_synonym | wrong_question | unanswerable
    group: 1
    note: "<one sentence>"
    fix:
      - "syn1"
      - "syn2"
suggestions:
  - q: 1
    add_synonyms_to_group: 2
    synonyms: ["additional_syn1", "additional_syn2"]
notes: "<one paragraph of overall thoughts>"
```

Rules:
- `verdict: pass` if the set is good as-is.
- `verdict: fix` if minor synonym additions or 1-2 keyword swaps would fix it.
- `verdict: rewrite` if a question is fundamentally wrong about the paper.
- Only propose synonyms that ACTUALLY APPEAR in the attached paper.
- `add_synonyms_to_group:` for additional synonyms while keeping the existing group.

Now audit the question set above against the attached paper.
