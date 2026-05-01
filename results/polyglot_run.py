#!/usr/bin/env python3
"""Aider-style polyglot benchmark runner — minimal, focused on a single language.
Talks to a llama.cpp server's OpenAI-compatible /v1/chat/completions endpoint."""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import argparse
import urllib.request
from pathlib import Path

CODE_BLOCK_RE = re.compile(r"```(?:rust|java|javascript|js|typescript|ts)?\s*\n(.*?)```", re.DOTALL)

LANG_CONFIG = {
    "rust": {
        "solution_file": "src/lib.rs",
        "test_cmd": ["cargo", "test", "--", "--include-ignored"],
        "code_lang": "rust",
    },
    "javascript": {
        "solution_file": None,  # determined per-exercise
        "test_cmd": ["npm", "test"],
        "code_lang": "javascript",
    },
    "java": {
        "solution_file": None,
        "test_cmd": ["./gradlew", "test"],
        "code_lang": "java",
    },
}

def read_exercise(ex_dir: Path, lang: str):
    docs = ex_dir / ".docs" / "instructions.md"
    instructions = docs.read_text() if docs.exists() else ""
    append = ex_dir / ".docs" / "instructions.append.md"
    if append.exists():
        instructions += "\n\n" + append.read_text()
    cfg_path = ex_dir / ".meta" / "config.json"
    cfg = json.loads(cfg_path.read_text())
    sol_files = cfg["files"]["solution"]
    skeletons = {}
    for f in sol_files:
        p = ex_dir / f
        if p.exists():
            skeletons[f] = p.read_text()
    return instructions, skeletons, sol_files

def build_prompt(instructions: str, skeletons: dict, lang: str, error_feedback: str = ""):
    parts = [
        f"You are an expert {lang} programmer. Solve this exercise.",
        "",
        "## Instructions",
        instructions.strip(),
        "",
        "## Files to modify",
    ]
    for f, content in skeletons.items():
        parts.append(f"\n### `{f}`\n```{lang}\n{content}\n```")
    if error_feedback:
        parts.extend(["", "## Previous attempt failed with:", "```", error_feedback[:4000], "```",
                      "", "Fix the issue and provide the corrected file(s)."])
    parts.extend([
        "",
        f"Output the COMPLETE corrected content of each solution file in a separate ```{lang} code block.",
        "If multiple files, prefix each block with the filename in a comment on the first line, e.g.",
        f"```{lang}\n// FILE: src/lib.rs\n... full file content ...\n```",
        "Provide working, idiomatic code that passes all tests.",
    ])
    return "\n".join(parts)

def call_model(server_url: str, prompt: str, max_tokens: int = 8192, temperature: float = 0.0, timeout: int = 600, thinking: bool = False):
    body = {
        "model": "local",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "stream": False,
    }
    if not thinking:
        body["chat_template_kwargs"] = {"enable_thinking": False}
    data = json.dumps(body).encode()
    req = urllib.request.Request(server_url + "/v1/chat/completions",
                                 data=data,
                                 headers={"Content-Type": "application/json",
                                          "Authorization": "Bearer none"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        out = json.loads(resp.read())
    return out["choices"][0]["message"]["content"]

def extract_files(response: str, sol_files: list, lang: str):
    """Return dict {filename: content}. Maps code blocks to solution files.
    Strategy: look for `// FILE: <path>` markers; otherwise, if only one solution file, use the last code block."""
    blocks = CODE_BLOCK_RE.findall(response)
    if not blocks:
        # try fenced without language
        m = re.findall(r"```\s*\n(.*?)```", response, re.DOTALL)
        blocks = m
    if not blocks:
        return {}
    files = {}
    for block in blocks:
        first_line = block.lstrip().split("\n", 1)[0]
        marker = re.match(r"\s*(?://|#)\s*FILE\s*:\s*(\S+)", first_line, re.IGNORECASE)
        if marker:
            fname = marker.group(1).strip().rstrip(":")
            content = block.lstrip().split("\n", 1)[1] if "\n" in block else ""
            for sf in sol_files:
                if sf.endswith(fname) or fname.endswith(sf) or fname == sf:
                    files[sf] = content
                    break
            else:
                files[fname] = content
    if not files and len(sol_files) == 1:
        files[sol_files[0]] = blocks[-1]
    elif not files:
        # heuristic: assign blocks in order
        for i, block in enumerate(blocks[: len(sol_files)]):
            files[sol_files[i]] = block
    return files

def write_solution(ex_dir: Path, files: dict):
    for fname, content in files.items():
        p = ex_dir / fname
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)

def run_tests(ex_dir: Path, lang: str, timeout: int = 180):
    cmd = LANG_CONFIG[lang]["test_cmd"]
    try:
        r = subprocess.run(cmd, cwd=ex_dir, capture_output=True, text=True, timeout=timeout)
        passed = r.returncode == 0
        out = (r.stdout or "") + "\n" + (r.stderr or "")
        return passed, out
    except subprocess.TimeoutExpired as e:
        return False, f"TIMEOUT after {timeout}s"
    except Exception as e:
        return False, f"ERROR: {e}"

def snapshot(ex_dir: Path, sol_files: list):
    return {f: (ex_dir / f).read_text() for f in sol_files if (ex_dir / f).exists()}

def restore(ex_dir: Path, snap: dict):
    for f, content in snap.items():
        (ex_dir / f).write_text(content)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", choices=list(LANG_CONFIG.keys()), required=True)
    ap.add_argument("--server", default="http://127.0.0.1:8080")
    ap.add_argument("--bench-dir", default="bench-results/polyglot")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-exercises", type=int, default=0)
    ap.add_argument("--attempts", type=int, default=2)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--thinking", action="store_true", help="Enable thinking mode (default: off for benchmark fairness)")
    args = ap.parse_args()

    base = Path(args.bench_dir) / args.lang / "exercises" / "practice"
    exercises = sorted([p for p in base.iterdir() if p.is_dir()])
    if args.max_exercises > 0:
        exercises = exercises[: args.max_exercises]

    results = []
    for ex_dir in exercises:
        name = ex_dir.name
        print(f"[{len(results)+1}/{len(exercises)}] {name}", flush=True)
        instructions, skeletons, sol_files = read_exercise(ex_dir, args.lang)
        snap = snapshot(ex_dir, sol_files)
        passed = False
        passed_at = 0
        last_err = ""
        try:
            for attempt in range(1, args.attempts + 1):
                prompt = build_prompt(instructions, skeletons if attempt == 1 else snapshot(ex_dir, sol_files),
                                      args.lang, last_err if attempt > 1 else "")
                t0 = time.time()
                try:
                    response = call_model(args.server, prompt, max_tokens=args.max_tokens, thinking=args.thinking)
                except Exception as e:
                    print(f"  attempt {attempt}: model call failed: {e}", flush=True)
                    last_err = str(e)
                    continue
                gen_s = time.time() - t0
                files = extract_files(response, sol_files, args.lang)
                if not files:
                    print(f"  attempt {attempt}: no code extracted (resp len={len(response)})", flush=True)
                    dbg = Path(args.out).parent / f"debug_{name}_a{attempt}.txt"
                    dbg.write_text(response)
                    last_err = "no code block found in response"
                    continue
                write_solution(ex_dir, files)
                ok, out = run_tests(ex_dir, args.lang)
                print(f"  attempt {attempt}: gen={gen_s:.1f}s tests={'PASS' if ok else 'FAIL'}", flush=True)
                if ok:
                    passed = True
                    passed_at = attempt
                    break
                last_err = out[-3000:]
        finally:
            restore(ex_dir, snap)
        results.append({"exercise": name, "passed": passed, "passed_at": passed_at})

    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    summary = {
        "lang": args.lang,
        "total": len(results),
        "pass1": sum(1 for r in results if r["passed_at"] == 1),
        "pass2": sum(1 for r in results if r["passed"]),
        "results": results,
    }
    Path(args.out).write_text(json.dumps(summary, indent=2))
    print(f"\nResults: pass@1={summary['pass1']}/{summary['total']}  pass@{args.attempts}={summary['pass2']}/{summary['total']}")
    print(f"Saved to {args.out}")

if __name__ == "__main__":
    main()
