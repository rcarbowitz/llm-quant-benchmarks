#!/usr/bin/env python3
"""Score extracted JSON vs ground-truth JSON.

Per-field rules from the schema:
    exact            — string equality after strip
    exact_normalized — case-insensitive, whitespace-collapsed equality
    numeric_exact    — float equality to 2dp
    numeric_tolerance — within tolerance_pct of ground truth (or absolute < 0.01 if ground=0)

Outputs per-doc accuracy, per-template/per-variant rollups, and an overall
Wilson 95% CI on field-level accuracy.

Usage:
    python3 score.py <label> [--corpus corpus]
"""
import argparse
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
SCHEMAS = ROOT / "schemas"
RESULTS = ROOT / "bench-results"


def normalize_str(s: str) -> str:
    return re.sub(r"\s+", " ", str(s).strip().lower())


def to_number(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = re.sub(r"[,$\s£€]", "", str(v))
    try:
        return float(s)
    except ValueError:
        return None


def score_field(spec: dict, expected, actual) -> tuple[bool, str]:
    """Return (correct, reason)."""
    if expected is None:
        if actual is None or actual == "" or actual == 0 and spec.get("nullable"):
            return (actual is None, "null-handling")
    if actual is None and expected is not None:
        return (False, "missing")

    method = spec.get("score", "exact")
    if method == "exact":
        return (str(expected).strip() == str(actual).strip(), method)
    if method == "exact_normalized":
        return (normalize_str(expected) == normalize_str(actual), method)
    if method == "numeric_exact":
        a = to_number(actual)
        e = to_number(expected)
        if a is None or e is None:
            return (False, "non-numeric")
        return (abs(a - e) < 0.01, method)
    if method == "numeric_tolerance":
        a = to_number(actual)
        e = to_number(expected)
        if a is None or e is None:
            return (False, "non-numeric")
        if e == 0:
            return (abs(a) < 0.01, method)
        tol = spec.get("tolerance_pct", 0.05)
        return (abs(a - e) / abs(e) <= tol, method)
    return (False, f"unknown:{method}")


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float, float]:
    if n == 0:
        return 0.0, 0.0, 0.0
    p = k / n
    denom = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denom
    half = (z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / denom
    return p, max(0.0, center - half), min(1.0, center + half)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("--corpus", default="corpus")
    args = ap.parse_args()

    corpus_dir = ROOT / args.corpus
    extract_dir = RESULTS / args.label
    if not extract_dir.exists():
        print(f"!! no extracted results at {extract_dir}", file=sys.stderr)
        return 1

    schemas: dict[str, dict] = {}
    def get_schema(template: str, jurisdiction: str) -> dict:
        key = f"{jurisdiction}/{template}"
        if key not in schemas:
            schemas[key] = yaml.safe_load((SCHEMAS / jurisdiction / f"{template}.yaml").read_text())
        return schemas[key]

    total_fields = 0
    correct_fields = 0
    by_template = defaultdict(lambda: [0, 0])
    by_variant = defaultdict(lambda: [0, 0])
    by_field = defaultdict(lambda: [0, 0])
    parse_failures = 0
    docs_scored = 0

    for jpath in sorted(corpus_dir.glob("*.json")):
        record = json.loads(jpath.read_text())
        out_path = extract_dir / f"{record['id']}.json"
        if not out_path.exists():
            continue
        out = json.loads(out_path.read_text())
        extracted = out.get("extracted") or {}
        if not extracted:
            parse_failures += 1
            continue
        docs_scored += 1
        schema = get_schema(record["template"], record["jurisdiction"])
        gt = record["ground_truth"]
        for fname, spec in schema["fields"].items():
            expected = gt.get(fname)
            actual = extracted.get(fname)
            ok, _ = score_field(spec, expected, actual)
            total_fields += 1
            correct_fields += int(ok)
            by_template[record["template"]][0] += int(ok)
            by_template[record["template"]][1] += 1
            by_variant[f"{record['template']}/{record['variant']}"][0] += int(ok)
            by_variant[f"{record['template']}/{record['variant']}"][1] += 1
            by_field[f"{record['template']}/{fname}"][0] += int(ok)
            by_field[f"{record['template']}/{fname}"][1] += 1

    print(f"\n=== fin-bench scores: {args.label} ===\n")
    print(f"docs scored:      {docs_scored}")
    print(f"parse failures:   {parse_failures}")
    print(f"total field cmp:  {total_fields}")

    if total_fields:
        p, lo, hi = wilson_ci(correct_fields, total_fields)
        half = (hi - lo) / 2 * 100
        print(f"\noverall field accuracy: {p*100:.2f}% (Wilson 95% CI: {lo*100:.2f}-{hi*100:.2f}%, +/-{half:.2f}pp)")

    print("\nby template:")
    for t, (k, n) in sorted(by_template.items()):
        if n:
            print(f"  {t:30s} {k}/{n}  {k/n*100:5.1f}%")

    print("\nby variant:")
    for v, (k, n) in sorted(by_variant.items()):
        if n:
            print(f"  {v:55s} {k}/{n}  {k/n*100:5.1f}%")

    print("\nworst fields (>=3 trials):")
    ranked = [(f, k, n) for f, (k, n) in by_field.items() if n >= 3]
    ranked.sort(key=lambda r: (r[1] / r[2] if r[2] else 0))
    for f, k, n in ranked[:10]:
        print(f"  {f:55s} {k}/{n}  {k/n*100:5.1f}%")

    return 0


if __name__ == "__main__":
    sys.exit(main())
