"""Replay a run trace: best-so-far curve, ledgers, rejection breakdown.

Usage: python3 summarize.py results/<run>.jsonl
"""

import json
import sys
from collections import Counter


def summarize(path):
    entries = [json.loads(line) for line in open(path) if line.strip()]
    best, curve = None, []
    tokens = sum(e.get("usage", {}).get("prompt_tokens", 0)
                 + e.get("usage", {}).get("completion_tokens", 0) for e in entries)
    rejected = Counter()
    for e in entries:
        if e["score"] is None:
            rejected[e["feedback"].split(":")[0]] += 1
        elif best is None or e["score"] < best:
            best = e["score"]
            curve.append((e["iteration"], round(best, 3)))
    print(f"iterations:      {len(entries)}")
    print(f"best score:      {best}")
    print(f"improvements at: {curve}")
    print(f"total tokens:    {tokens}")
    print(f"rejected:        {dict(rejected) or 'none'}")


if __name__ == "__main__":
    summarize(sys.argv[1])
