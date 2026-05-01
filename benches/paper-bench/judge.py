#!/usr/bin/env python3
"""Optional LLM-judge cross-check on paper-bench answers.

Asks a llama-server (typically a separate, stronger reference model) to
grade each open-book answer 0/1 against a rubric containing the question
and the keyword groups (used as a fact checklist, not a string match).

This catches keyword-grade errors in two directions:
  - false positives: right keyword in wrong context ("not clipped")
  - false negatives: correct paraphrase using different terms

Usage:
    judge.py <label_dir> [--url http://host:port]

Writes <label_dir>/judge.json and prints overall agreement with grade.py.
"""
import argparse
import json
import sys
import urllib.request
from pathlib import Path

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
QUESTIONS = yaml.safe_load((SCRIPT_DIR / "questions.yaml").read_text())

JUDGE_SYSTEM = (
    "You are a strict grader. Given a QUESTION about a scientific paper, "
    "a CHECKLIST of facts a correct answer must convey, and a CANDIDATE "
    "answer, output a single JSON object: "
    '{"hits": <int>, "total": <int>, "rationale": "<one sentence>"}. '
    "Count a checklist item as a hit only if the candidate clearly conveys "
    "that fact (paraphrase is fine). Do not award partial credit. Do not "
    "output anything outside the JSON object."
)


def call_judge(url: str, question: str, checklist: list[list[str]], answer: str) -> dict:
    checklist_str = "\n".join(
        f"  {i+1}. any of: {grp}" for i, grp in enumerate(checklist)
    )
    user = (
        f"QUESTION: {question}\n\n"
        f"CHECKLIST ({len(checklist)} items):\n{checklist_str}\n\n"
        f"CANDIDATE ANSWER:\n{answer}"
    )
    body = json.dumps({
        "messages": [
            {"role": "system", "content": JUDGE_SYSTEM},
            {"role": "user", "content": user},
        ],
        "max_tokens": 200,
        "temperature": 0.0,
        "seed": 42,
        "response_format": {"type": "json_object"},
    }).encode()
    req = urllib.request.Request(
        f"{url}/v1/chat/completions",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        doc = json.loads(resp.read())
    content = doc["choices"][0]["message"]["content"]
    return json.loads(content)


def extract_answer(doc: dict) -> str:
    if "choices" in doc and doc["choices"]:
        msg = doc["choices"][0].get("message", {})
        return msg.get("content") or doc["choices"][0].get("text", "")
    return doc.get("content", "")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("label_dir")
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--mode", default="open", choices=["open", "closed"])
    args = ap.parse_args()

    label_dir = Path(args.label_dir)
    answers_dir = label_dir / args.mode
    if not answers_dir.exists():
        print(f"no {args.mode}/ dir under {label_dir}", file=sys.stderr)
        return 2

    results = {}
    per_paper: dict[str, list[float]] = {}
    for slug, items in QUESTIONS.items():
        for i, item in enumerate(items, 1):
            f = answers_dir / f"{slug}_q{i}.json"
            if not f.exists():
                continue
            answer = extract_answer(json.loads(f.read_text()))
            try:
                verdict = call_judge(args.url, item["q"], item["keywords"], answer)
            except Exception as e:
                print(f"[judge-error] {slug} q{i}: {e}", file=sys.stderr)
                continue
            hits = int(verdict.get("hits", 0))
            total = int(verdict.get("total", len(item["keywords"])))
            pct = hits / total if total else 0.0
            results[f"{slug}_q{i}"] = {
                "hits": hits, "total": total, "pct": pct,
                "rationale": verdict.get("rationale", "")
            }
            per_paper.setdefault(slug, []).append(pct)
            print(f"{slug:<14} q{i}  {hits}/{total}  {verdict.get('rationale','')}")

    means = {p: sum(v) / len(v) for p, v in per_paper.items() if v}
    overall = sum(means.values()) / len(means) if means else 0.0
    print(f"\nJUDGE OVERALL ({args.mode}): {overall*100:.1f}%")

    out = label_dir / f"judge_{args.mode}.json"
    out.write_text(json.dumps({
        "per_question": results,
        "per_paper": means,
        "overall": overall,
    }, indent=2))
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
