#!/usr/bin/env python3
"""Smart truncation for paper text.

Drops References / Bibliography / Acknowledgements / Appendix sections,
which rarely contain answers and consume context budget. Trims to a
character budget that covers abstract + intro + methods + main results
on every paper in the default corpus.
"""
import re
import sys
from pathlib import Path

# Order matters: stop at the first match.
TAIL_HEADERS = [
    r"\nReferences\s*\n",
    r"\nReference\s*\n",
    r"\nBibliography\s*\n",
    r"\nAcknowledg(e?)ments?\s*\n",
    r"\nAcknowledg(e?)ment\s*\n",
    r"\nAppendix\s*[A-Z]?\s*\n",
    r"\nSupplementary\s+(Material|Information)\s*\n",
]

DEFAULT_BUDGET = 120_000  # chars


def trim(text: str, budget: int = DEFAULT_BUDGET) -> str:
    cut = len(text)
    for pat in TAIL_HEADERS:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m and m.start() < cut:
            cut = m.start()
    body = text[:cut]
    if len(body) > budget:
        body = body[:budget]
    return body


def main() -> int:
    if len(sys.argv) < 2:
        sys.stderr.write("usage: _prep_paper.py <text-file> [budget]\n")
        return 2
    path = Path(sys.argv[1])
    budget = int(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_BUDGET
    sys.stdout.write(trim(path.read_text(errors="replace"), budget))
    return 0


if __name__ == "__main__":
    sys.exit(main())
