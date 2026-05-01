#!/usr/bin/env python3
"""Generate-and-grade HellaSwag harness.

Reads tasks from hellaswag_val_full.txt (6 lines per task: ctx, gold_idx, 4
endings). For each task, sends a 4-choice multiple-choice prompt to a llama.cpp
/v1/chat/completions endpoint, extracts the chosen letter, scores accuracy.

Designed for thinking models (Gemma-4) where raw-likelihood --hellaswag scoring
is unfair. The chat endpoint applies the model's chat template, so models that
emit a thinking preamble can do so naturally before answering.
"""
import argparse
import json
import random
import re
import sys
import time
import urllib.request
from pathlib import Path

LETTERS = ["A", "B", "C", "D"]

# Match the LAST occurrence of a final-answer letter. We scan the whole reply
# (including any thinking preamble) and prefer explicit "Answer: X" patterns,
# falling back to the last standalone A/B/C/D in the tail.
ANSWER_PATTERNS = [
    re.compile(r"\bAnswer\s*[:\-]?\s*\(?([ABCD])\)?", re.IGNORECASE),
    re.compile(r"\bfinal\s+answer\s*[:\-]?\s*\(?([ABCD])\)?", re.IGNORECASE),
    re.compile(r"\b(?:option|choice)\s*\(?([ABCD])\)?", re.IGNORECASE),
]
TAIL_LETTER_RE = re.compile(r"\b([ABCD])\b")


def load_tasks(path: Path):
    lines = path.read_text().splitlines()
    if len(lines) % 6 != 0:
        print(f"warning: {path} has {len(lines)} lines, not a multiple of 6", file=sys.stderr)
    tasks = []
    for i in range(0, len(lines) - 5, 6):
        ctx = lines[i].strip()
        try:
            gold = int(lines[i + 1].strip())
        except ValueError:
            continue
        endings = [lines[i + 2 + j].strip() for j in range(4)]
        if not ctx or not all(endings):
            continue
        tasks.append({"ctx": ctx, "gold": gold, "endings": endings})
    return tasks


def build_prompt(task):
    lines = [
        "You are completing a sentence. Read the context, then pick the ending (A, B, C, or D) that most plausibly continues it.",
        "",
        "Context:",
        task["ctx"],
        "",
        "Choices:",
    ]
    for letter, ending in zip(LETTERS, task["endings"]):
        lines.append(f"{letter}. {ending}")
    lines.extend([
        "",
        'Respond with the single most plausible continuation. End your reply with a line in the exact form: "Answer: X" where X is one of A, B, C, D.',
    ])
    return "\n".join(lines)


def parse_answer(reply: str):
    if not reply:
        return None
    for pat in ANSWER_PATTERNS:
        matches = pat.findall(reply)
        if matches:
            return matches[-1].upper()
    # Fallback: last standalone letter in the last 200 chars.
    tail = reply[-200:]
    matches = TAIL_LETTER_RE.findall(tail)
    if matches:
        return matches[-1].upper()
    return None


def call_model(server_url, prompt, max_tokens, temperature, timeout):
    body = {
        "model": "local",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "stream": False,
    }
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        server_url.rstrip("/") + "/v1/chat/completions",
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return payload["choices"][0]["message"]["content"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server", default="http://127.0.0.1:8080")
    ap.add_argument("--hs-file", default="hellaswag_val_full.txt")
    ap.add_argument("--tasks", type=int, default=200)
    ap.add_argument("--seed", type=int, default=1337)
    ap.add_argument("--max-tokens", type=int, default=4096,
                    help="Generous default so thinking models can fit a preamble + answer. "
                         "Smoke-tested: 1024 truncates Qwen3.6 thinking; 4096 gives 100%% parse rate.")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--tag", required=True, help="Output filename tag (e.g. gemma4_31B_Q4).")
    ap.add_argument("--out-dir", default="bench-results")
    args = ap.parse_args()

    tasks = load_tasks(Path(args.hs_file))
    if not tasks:
        print(f"no tasks loaded from {args.hs_file}", file=sys.stderr)
        sys.exit(1)

    rng = random.Random(args.seed)
    chosen = rng.sample(tasks, min(args.tasks, len(tasks)))

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    log_path = out_dir / f"hs_gg_{args.tag}.log"
    json_path = out_dir / f"hs_gg_{args.tag}.json"
    log = log_path.open("w")

    correct = 0
    parsed = 0
    by_letter = {l: 0 for l in LETTERS}
    records = []
    t0 = time.time()

    for i, task in enumerate(chosen, 1):
        prompt = build_prompt(task)
        gold_letter = LETTERS[task["gold"]]
        t_start = time.time()
        try:
            reply = call_model(args.server, prompt, args.max_tokens, args.temperature, args.timeout)
            err = None
        except Exception as e:
            reply = ""
            err = str(e)
        dt = time.time() - t_start
        pred = parse_answer(reply)
        if pred is not None:
            parsed += 1
            by_letter[pred] = by_letter.get(pred, 0) + 1
        ok = pred == gold_letter
        if ok:
            correct += 1
        line = f"[{i}/{len(chosen)}] gold={gold_letter} pred={pred} {'OK' if ok else 'NO'} {dt:.1f}s"
        if err:
            line += f" ERR={err}"
        print(line)
        log.write(line + "\n")
        log.flush()
        records.append({
            "idx": i,
            "gold": gold_letter,
            "pred": pred,
            "correct": ok,
            "gen_seconds": round(dt, 2),
            "reply_len": len(reply),
            "error": err,
        })

    elapsed = time.time() - t0
    n = len(chosen)
    acc = correct / n if n else 0.0
    # 95% Wilson interval is more honest for small n, but normal approx
    # is consistent with the prior journal entries.
    se = (acc * (1 - acc) / n) ** 0.5 if n else 0.0
    lo = max(0.0, acc - 1.96 * se)
    hi = min(1.0, acc + 1.96 * se)

    summary = {
        "tag": args.tag,
        "tasks": n,
        "correct": correct,
        "accuracy": acc,
        "ci95": [lo, hi],
        "parsed": parsed,
        "parse_rate": parsed / n if n else 0.0,
        "by_letter_predicted": by_letter,
        "elapsed_seconds": round(elapsed, 1),
        "seed": args.seed,
        "server": args.server,
        "hs_file": args.hs_file,
    }
    log.write("\n=== SUMMARY ===\n")
    log.write(json.dumps(summary, indent=2) + "\n")
    log.close()
    json_path.write_text(json.dumps({"summary": summary, "records": records}, indent=2))

    print()
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
