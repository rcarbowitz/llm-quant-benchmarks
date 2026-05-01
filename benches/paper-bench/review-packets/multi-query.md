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

CURRENT QUESTIONS for slug `multi-query`:
  Q1: What modification to multi-head attention does multi-query attention propose?
    group 1: ['single', 'shared', 'one']
    group 2: ['key', 'value', 'KV']
  Q2: What inference-time bottleneck does multi-query attention primarily address?
    group 1: ['memory bandwidth', 'memory-bandwidth', 'memory']
    group 2: ['incremental', 'decoding', 'decode', 'inference']
  Q3: What is the typical quality vs. speed trade-off reported?
    group 1: ['small', 'minor', 'modest', 'slight']
    group 2: ['degradation', 'loss', 'drop']
    group 3: ['speedup', 'faster']

Respond with a single YAML object using this exact schema:

```yaml
slug: multi-query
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
