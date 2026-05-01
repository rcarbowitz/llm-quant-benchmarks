#!/usr/bin/env python3
"""Run structured extraction against a llama-server for every doc in corpus/.

Hits /v1/chat/completions with response_format=json_object, asks the model to
emit a JSON matching the schema for that doc's template.

Usage:
    python3 extract.py <label> [--corpus corpus] [--url http://127.0.0.1:8080]
"""
import argparse
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
SCHEMAS = ROOT / "schemas"
RESULTS = ROOT / "bench-results"


def load_schema(template: str, jurisdiction: str) -> dict:
    return yaml.safe_load((SCHEMAS / jurisdiction / f"{template}.yaml").read_text())


def schema_to_field_spec(schema: dict) -> str:
    lines = []
    for name, spec in schema["fields"].items():
        bits = [f"  - {name}: {spec['type']}"]
        if spec.get("nullable"):
            bits.append("(nullable)")
        if spec.get("pattern"):
            bits.append(f"pattern={spec['pattern']}")
        if "values" in spec:
            bits.append(f"one of {spec['values']}")
        if spec.get("description"):
            bits.append(f"-- {spec['description']}")
        lines.append(" ".join(bits))
    return "\n".join(lines)


def build_prompt(doc_text: str, schema: dict) -> tuple[str, str]:
    field_spec = schema_to_field_spec(schema)
    system = (
        "You extract structured data from financial planning documents. "
        "Read the document carefully and output ONLY a JSON object whose "
        "keys exactly match the requested schema. Use null for fields not "
        "present in the document. Do not invent values. Numeric fields must "
        "be JSON numbers (no currency symbols, no thousands separators). "
        "Date fields must be ISO 8601 (YYYY-MM-DD)."
    )
    user = (
        f"Schema fields (one JSON object, exactly these keys):\n{field_spec}\n\n"
        f"Document:\n{doc_text}\n\n"
        "Emit the JSON object now."
    )
    return system, user


def call_server(url: str, system: str, user: str, timeout: int = 120) -> str | None:
    payload = {
        "model": "local",
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": 0.0,
        "top_p": 1.0,
        "seed": 42,
        "max_tokens": 800,
        "cache_prompt": True,
        "response_format": {"type": "json_object"},
    }
    req = urllib.request.Request(
        f"{url.rstrip('/')}/v1/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read())
        return data["choices"][0]["message"]["content"]
    except (urllib.error.URLError, KeyError, json.JSONDecodeError) as e:
        print(f"!! server call failed: {e}", file=sys.stderr)
        return None


def parse_json(raw: str) -> dict | None:
    raw = re.sub(r"^```json\s*", "", raw.strip())
    raw = re.sub(r"```\s*$", "", raw)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if m:
            try:
                return json.loads(m.group(0))
            except json.JSONDecodeError:
                pass
    return None


def pdf_to_text(pdf_path: Path) -> str:
    proc = subprocess.run(
        ["pdftotext", "-layout", str(pdf_path), "-"],
        capture_output=True, text=True, timeout=30,
    )
    return proc.stdout


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("label", help="model label for output dir")
    ap.add_argument("--corpus", default="corpus")
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--limit", type=int, default=0, help="0 = all")
    args = ap.parse_args()

    corpus_dir = ROOT / args.corpus
    out_dir = RESULTS / args.label
    out_dir.mkdir(parents=True, exist_ok=True)

    docs = sorted(corpus_dir.glob("*.json"))
    if args.limit:
        docs = docs[: args.limit]

    ok = 0
    bad = 0
    for jpath in docs:
        record = json.loads(jpath.read_text())
        pdf = corpus_dir / f"{record['id']}.pdf"
        if not pdf.exists():
            print(f"!! missing PDF: {pdf}", file=sys.stderr)
            bad += 1
            continue
        text = pdf_to_text(pdf)
        schema = load_schema(record["template"], record["jurisdiction"])
        system, user = build_prompt(text, schema)
        raw = call_server(args.url, system, user)
        extracted = parse_json(raw) if raw else None
        out_path = out_dir / f"{record['id']}.json"
        out_path.write_text(json.dumps({
            "id": record["id"],
            "template": record["template"],
            "variant": record["variant"],
            "raw": raw,
            "extracted": extracted,
        }, indent=2, default=str))
        if extracted is None:
            bad += 1
            print(f"  {record['id']}: parse-fail")
        else:
            ok += 1
            print(f"  {record['id']}: ok")

    print(f"\nextract done: {ok} ok / {bad} failed -> {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
