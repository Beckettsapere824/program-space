"""Run the loop with the mock proposer. No API key, no compute needed.
Proves the harness + verifier work end to end."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from domains import bin_packing
from harness import run_search
from proposers import MockProposer

if __name__ == "__main__":
    trace = os.path.join(os.path.dirname(__file__), "results", "demo.jsonl")
    if os.path.exists(trace):
        os.remove(trace)
    best_code, best_score, ledgers = run_search(bin_packing, "bin_packing", MockProposer(), 8, trace)
    heldout, _ = bin_packing.evaluate(best_code, bin_packing.HELDOUT_INSTANCES)
    print(f"best train score:   {best_score:.3f} mean bins")
    print(f"best held-out:      {heldout:.3f} mean bins")
    print(f"ledgers:            {ledgers}")
    print(f"trace written to:   {trace}")
