# Gemini Pro extraction prompt

Use this to crowdsource ground-truth question + keyword sets for paper-bench.
Drop one PDF per session into Gemini 2.5 Pro along with the prompt below;
paste the YAML output into a scratch file and we'll merge after a sanity
review pass.

## Why a strict prompt

The bench grades by keyword recall. False positives (a "right" keyword that
also appears in wrong contexts) and false negatives (correct paraphrases
that miss the keywords) are the dominant noise sources. The prompt below is
written to minimize both:

- Demands **specific, paper-unique facts** (numbers, names, identifiers)
  rather than generic descriptions that paraphrase loosely.
- Forces **3+ synonyms per keyword group** so deterministic models that
  pick canonical wording vs. abbreviation don't get penalised.
- Forbids generic words like "model", "training", "method" as the only
  match in a group — those leak into nearly every answer.

## The prompt

```
You are extracting fact-grounded comprehension questions for a benchmark
that grades language models by keyword recall. The benchmark stuffs the
attached paper into the prompt and asks 3 questions.

OUTPUT FORMAT (YAML, exact schema):

<slug>:
  - q: "<question text>"
    keywords: [["syn1a", "syn1b", ...], ["syn2a", "syn2b", ...], ...]
  - q: "<question text>"
    keywords: [...]
  - q: "<question text>"
    keywords: [...]

RULES FOR QUESTIONS:
1. Exactly 3 questions per paper.
2. Each question must have a single objectively correct answer derivable
   from the paper text alone, not from general background.
3. Prefer concrete facts: numerical values (dimensions, hyperparameters,
   dataset sizes, performance numbers), specific named techniques the
   paper introduces, architecture choices, ablation findings.
4. Do NOT ask about: motivation, future work, broad related work, author
   opinions, or anything that requires multi-paragraph synthesis to verify.
5. Each question stands alone — no question depends on the previous one.

RULES FOR KEYWORDS:
1. Each question has 1-4 keyword groups. A correct answer must contain at
   least one synonym from EACH group.
2. Each group is a list of 2-6 synonyms covering common surface forms:
   abbreviations, full names, hyphenation variants, ASCII vs Unicode
   (e.g. "16x16", "16×16"), spelled-out vs. digit numbers ("4096", "4,096").
3. Keywords must be SPECIFIC to a correct answer — words that appear in
   roughly any plausible answer to a related question are forbidden. Banned
   generic stems: "model", "training", "method", "approach", "neural",
   "language", "performance", "improve", "better".
4. For numeric facts, the digits are the keyword; do not list the unit
   alone.
5. Slug = paper short name in lowercase-hyphen form (e.g. "flash-attention",
   "llama2", "ddpm").

EXAMPLE (for the Transformer paper):

transformer:
  - q: "What attention mechanism does this paper introduce, and what is the formula's denominator scaling factor?"
    keywords: [["scaled dot-product", "scaled dot product"], ["sqrt(d_k)", "square root", "sqrt", "d_k"], ["softmax"]]
  - q: "How many encoder and decoder layers does the base Transformer model use?"
    keywords: [["6", "six"], ["encoder"], ["decoder"]]
  - q: "What positional information mechanism is used since the model has no recurrence?"
    keywords: [["positional encoding", "positional embedding"], ["sinusoid", "sine", "cosine"]]

After your YAML output, list any keyword groups you flagged as low-confidence
or ambiguous on a single line each, prefixed with "FLAG:". I will resolve
those before merging.

Now extract for the attached paper.
```

## Sanity checklist before merging

When you paste Gemini's YAML back, I will verify:

1. Every slug matches an entry in `papers-fast.txt` or `papers-full.txt`.
2. Numeric keywords match what `pdftotext` actually produced (some papers
   use Unicode digits or weird spacing — quick grep against the .txt file).
3. No banned generic stems leaked through.
4. At least one keyword group per question contains a paper-unique term
   (rejects "deep" / "neural" / "training" as solo identifiers).
5. Apply the negation/refusal grader in dry-run mode against the question
   itself to catch keywords that would auto-match by appearing in the
   question text.

The merge step appends to `questions.yaml`; nothing is overwritten.
