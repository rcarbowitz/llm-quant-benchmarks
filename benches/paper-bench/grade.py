#!/usr/bin/env python3
"""Grade paper-bench output by keyword recall, with negation, refusal,
and Unicode-normalization handling. Reports open-book, closed-book, and
the open-minus-closed delta — the delta is the cleanest measure of
paper-comprehension because it cancels memorization priors.

Usage: grade.py <label_dir>

<label_dir> should contain open/ and optionally closed/ subdirectories
produced by run.sh.
"""
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
QUESTIONS = yaml.safe_load((SCRIPT_DIR / "questions.yaml").read_text())

REFUSAL_PATTERNS = [
    r"\bnot in (the )?paper\b",
    r"\bi do not know\b",
    r"\bi don['’]t know\b",
    r"\bcannot (find|determine|answer)\b",
    r"\bno information\b",
    r"\bnot (mentioned|specified|stated|provided|present)\b",
]

NEGATIONS = {"not", "no", "never", "without", "isn't", "doesn't", "don't",
             "aren't", "wasn't", "weren't", "n't", "neither", "nor"}

# Negation must occur within this many characters before the keyword to flip it.
NEG_WINDOW = 60


def normalize(text: str) -> str:
    """Unicode + punctuation normalization for robust matching."""
    t = unicodedata.normalize("NFKC", text)
    # Common math/typography substitutions.
    t = (t.replace("×", "x")     # ×
          .replace("−", "-")     # minus sign
          .replace("–", "-")     # en-dash
          .replace("—", "-")     # em-dash
          .replace("‘", "'").replace("’", "'")
          .replace("“", '"').replace("”", '"')
          .replace(" ", " "))    # nbsp
    t = re.sub(r"\s+", " ", t)
    return t.lower()


def is_refusal(answer: str) -> bool:
    a = normalize(answer)
    return any(re.search(p, a) for p in REFUSAL_PATTERNS)


def keyword_hit(text: str, syn: str) -> bool:
    """Substring match with negation veto.

    A keyword counts only if no negation token appears within NEG_WINDOW
    chars before the match, in the same sentence.
    """
    needle = normalize(syn)
    pos = 0
    while True:
        idx = text.find(needle, pos)
        if idx == -1:
            return False
        # Sentence start = max of start-of-text and last sentence punctuator
        # before idx.
        sent_start = max(
            text.rfind(". ", 0, idx),
            text.rfind("? ", 0, idx),
            text.rfind("! ", 0, idx),
            text.rfind("\n", 0, idx),
            0,
        )
        window_start = max(sent_start, idx - NEG_WINDOW)
        prefix = text[window_start:idx]
        tokens = re.findall(r"[a-z']+", prefix)
        if not any(tok in NEGATIONS for tok in tokens):
            return True
        pos = idx + len(needle)


def score_answer(answer: str, groups: list[list[str]]) -> tuple[int, int, str]:
    """Return (hits, total_groups, status). status ∈ {ok, refusal, empty}."""
    if not answer.strip():
        return 0, len(groups), "empty"
    if is_refusal(answer):
        return 0, len(groups), "refusal"
    norm = normalize(answer)
    hits = sum(1 for grp in groups if any(keyword_hit(norm, s) for s in grp))
    return hits, len(groups), "ok"


def extract_answer(doc: dict) -> str:
    """Handle both /completion ('content') and /v1/chat/completions shapes."""
    if "choices" in doc and doc["choices"]:
        msg = doc["choices"][0].get("message", {})
        return msg.get("content") or doc["choices"][0].get("text", "")
    return doc.get("content", "")


def grade_dir(results_dir: Path):
    rows, per_paper, refused = [], {}, 0
    total_groups = 0
    total_hits = 0
    for slug, items in QUESTIONS.items():
        for i, item in enumerate(items, 1):
            f = results_dir / f"{slug}_q{i}.json"
            if not f.exists():
                continue
            try:
                doc = json.loads(f.read_text())
            except json.JSONDecodeError:
                continue
            answer = extract_answer(doc)
            hits, total, status = score_answer(answer, item["keywords"])
            if status == "refusal":
                refused += 1
            pct = hits / total if total else 0.0
            per_paper.setdefault(slug, []).append(pct)
            total_hits += hits
            total_groups += total
            rows.append((slug, i, hits, total, pct, status,
                         answer[:140].replace("\n", " ")))
    return rows, per_paper, refused, total_hits, total_groups


def wilson_ci(hits: int, total: int, z: float = 1.96) -> tuple[float, float]:
    """Wilson 95% CI for a binomial proportion. Better than normal-approx
    at the tails and at small n."""
    if total == 0:
        return (0.0, 0.0)
    p = hits / total
    denom = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / denom
    halfw = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denom
    return (max(0.0, centre - halfw), min(1.0, centre + halfw))


def main() -> int:
    if len(sys.argv) < 2:
        print("usage: grade.py <label_dir>", file=sys.stderr)
        return 2
    label_dir = Path(sys.argv[1])

    summary = {}
    for mode in ("open", "closed"):
        d = label_dir / mode
        if not d.exists():
            continue
        rows, per_paper, refused, t_hits, t_groups = grade_dir(d)
        if not rows:
            continue
        means = {p: sum(v) / len(v) for p, v in per_paper.items() if v}
        overall = sum(means.values()) / len(means) if means else 0.0
        lo, hi = wilson_ci(t_hits, t_groups)
        ci_half = (hi - lo) / 2 * 100

        print(f"\n=== {mode.upper()}-BOOK ===")
        print(f"{'paper':<14} {'q':>2} {'hits':>5} {'pct':>6} {'flag':<8} preview")
        print("-" * 100)
        for slug, qi, hits, total, pct, status, preview in rows:
            flag = "" if status == "ok" else status
            print(f"{slug:<14} {qi:>2} {hits:>2}/{total:<2} {pct*100:>5.0f}%  {flag:<8}{preview}")
        print()
        for p, m in sorted(means.items()):
            print(f"  {p:<14} {m*100:>5.1f}%")
        print(f"  {'OVERALL':<14} {overall*100:>5.1f}%  "
              f"95%CI [{lo*100:>5.1f}, {hi*100:>5.1f}] (±{ci_half:.1f}pp, "
              f"n={t_groups}, refusals={refused})")
        summary[mode] = {
            "per_paper": means, "overall": overall, "refusals": refused,
            "n_trials": t_groups, "hits": t_hits,
            "ci95_low": lo, "ci95_high": hi,
        }

    if "open" in summary and "closed" in summary:
        print("\n=== OPEN - CLOSED (paper-comprehension lift) ===")
        delta_per_paper = {}
        for p in sorted(set(summary["open"]["per_paper"]) | set(summary["closed"]["per_paper"])):
            o = summary["open"]["per_paper"].get(p, 0.0)
            c = summary["closed"]["per_paper"].get(p, 0.0)
            d = o - c
            delta_per_paper[p] = d
            print(f"  {p:<14} open {o*100:>5.1f}%  closed {c*100:>5.1f}%  delta {d*100:>+6.1f}%")
        avg_delta = sum(delta_per_paper.values()) / len(delta_per_paper)

        # Approximate SE on the paired difference. Treat per-paper delta as
        # iid samples of the comprehension-lift signal; report SE of the
        # mean across papers. This captures both within-paper variance and
        # between-paper variance.
        n = len(delta_per_paper)
        if n > 1:
            mu = avg_delta
            var = sum((v - mu) ** 2 for v in delta_per_paper.values()) / (n - 1)
            se = math.sqrt(var / n)
            ci_half = 1.96 * se * 100
            print(f"  {'AVG DELTA':<14}                                  "
                  f"{avg_delta*100:>+6.1f}%   95%CI ±{ci_half:.1f}pp (n_papers={n})")
        else:
            print(f"  {'AVG DELTA':<14}                                  {avg_delta*100:>+6.1f}%")
        summary["delta"] = {"per_paper": delta_per_paper, "avg": avg_delta}

    (label_dir / "score.json").write_text(json.dumps(summary, indent=2))
    print(f"\nWrote {label_dir / 'score.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
