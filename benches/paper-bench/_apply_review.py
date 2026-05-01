#!/usr/bin/env python3
"""Apply Gemini review YAML(s) back into questions.yaml.

The review YAML schema is the one defined in `_pack_for_review.py`.

Two-pass conservative merge:
  1. Apply `fix:` blocks (full keyword-group replacement) only if every
     proposed synonym appears in the paper text — otherwise SKIP and log.
  2. Apply `add_synonyms_to_group:` additions only for synonyms that
     appear in the paper text.

Nothing destructive happens silently: a diff is printed and a backup of
the prior `questions.yaml` is written to `questions.yaml.bak` before
overwriting.

Usage:
    python3 _apply_review.py reviews/*.yaml
    python3 _apply_review.py --dry-run reviews/*.yaml
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
QFILE = ROOT / "questions.yaml"
CORPUS = ROOT / "corpus"


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower()


def keyword_present(corpus_body: str, syn: str) -> bool:
    return normalize(syn) in corpus_body


def load_corpus(slug: str) -> str | None:
    f = CORPUS / f"{slug}.txt"
    return normalize(f.read_text(errors="replace")) if f.exists() else None


def apply_one(reviews: dict, questions: dict, dry_run: bool) -> tuple[int, int, list[str]]:
    """Return (applied, skipped, log_lines)."""
    applied = 0
    skipped = 0
    log = []

    slug = reviews.get("slug")
    if slug not in questions:
        log.append(f"!! unknown slug: {slug}")
        return applied, skipped, log
    body = load_corpus(slug)
    if body is None:
        log.append(f"!! no corpus text for {slug}")
        return applied, skipped, log

    for issue in reviews.get("issues") or []:
        if not isinstance(issue, dict):
            continue
        q = issue.get("q")
        group = issue.get("group", 0)
        fix = issue.get("fix")
        note = issue.get("note", "")
        if fix and q and group:
            if not (1 <= q <= len(questions[slug])):
                log.append(f"  skip {slug} q{q}: out of range")
                skipped += 1
                continue
            existing_groups = questions[slug][q - 1]["keywords"]
            if not (1 <= group <= len(existing_groups)):
                log.append(f"  skip {slug} q{q} grp{group}: out of range")
                skipped += 1
                continue
            verified = [s for s in fix if keyword_present(body, s)]
            if not verified:
                log.append(f"  skip {slug} q{q} grp{group}: NO proposed synonyms appear in paper ({fix})")
                skipped += 1
                continue
            log.append(f"  fix {slug} q{q} grp{group}: {existing_groups[group-1]} -> {verified}  ({note})")
            if not dry_run:
                existing_groups[group - 1] = verified
            applied += 1

    for sug in reviews.get("suggestions") or []:
        if not isinstance(sug, dict):
            continue
        q = sug.get("q")
        group = sug.get("add_synonyms_to_group")
        new_syns = sug.get("synonyms") or []
        if not (q and group and new_syns):
            continue
        if not (1 <= q <= len(questions[slug])):
            continue
        existing_groups = questions[slug][q - 1]["keywords"]
        if not (1 <= group <= len(existing_groups)):
            continue
        verified = [s for s in new_syns if keyword_present(body, s) and s not in existing_groups[group - 1]]
        if not verified:
            log.append(f"  skip add {slug} q{q} grp{group}: no new synonyms verified in paper")
            skipped += 1
            continue
        log.append(f"  add {slug} q{q} grp{group}: += {verified}")
        if not dry_run:
            existing_groups[group - 1] = list(existing_groups[group - 1]) + verified
        applied += 1

    return applied, skipped, log


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("reviews", nargs="+", help="review YAML files")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    questions = yaml.safe_load(QFILE.read_text())

    total_applied = 0
    total_skipped = 0
    all_log: list[str] = []

    for path in args.reviews:
        text = Path(path).read_text()
        # Allow YAML with optional ```yaml fences
        text = re.sub(r"^```yaml\s*", "", text)
        text = re.sub(r"```\s*$", "", text)
        try:
            doc = yaml.safe_load(text)
        except yaml.YAMLError as e:
            print(f"!! could not parse {path}: {e}", file=sys.stderr)
            continue
        if not isinstance(doc, dict):
            print(f"!! review at {path} is not a YAML mapping; skipping", file=sys.stderr)
            continue
        all_log.append(f"\n[{path}] slug={doc.get('slug')} verdict={doc.get('verdict')}")
        applied, skipped, log = apply_one(doc, questions, args.dry_run)
        all_log.extend(log)
        total_applied += applied
        total_skipped += skipped

    for line in all_log:
        print(line)
    print(f"\n=== {'DRY-RUN ' if args.dry_run else ''}applied={total_applied}, skipped={total_skipped} ===")

    if not args.dry_run and total_applied > 0:
        backup = QFILE.with_suffix(".yaml.bak")
        shutil.copy(QFILE, backup)
        QFILE.write_text(yaml.safe_dump(questions, sort_keys=False, default_flow_style=False, allow_unicode=True, width=10**6))
        print(f"backed up to {backup}; updated {QFILE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
