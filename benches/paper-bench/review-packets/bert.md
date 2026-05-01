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

CURRENT QUESTIONS for slug `bert`:
  Q1: What two pre-training objectives does BERT use?
    group 1: ['masked language', 'MLM', 'masked LM']
    group 2: ['next sentence prediction', 'NSP']
  Q2: What percentage of input tokens are masked during MLM pre-training?
    group 1: ['15%', '15 percent']
  Q3: What architectural property distinguishes BERT from left-to-right language models like GPT?
    group 1: ['bidirectional', 'bi-directional']
    group 2: ['both directions', 'left and right', 'context']

Respond with a single YAML object using this exact schema:

```yaml
slug: bert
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
