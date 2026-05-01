#!/usr/bin/env python3
"""Emit TAB-separated (slug, qidx, question) lines from questions.yaml."""
import sys
try:
    import yaml
except ImportError:
    sys.stderr.write("pip install pyyaml\n")
    sys.exit(2)

with open(sys.argv[1]) as f:
    data = yaml.safe_load(f)

for slug, items in data.items():
    for i, item in enumerate(items, 1):
        q = item["q"].replace("\t", " ").replace("\n", " ")
        print(f"{slug}\t{i}\t{q}")
