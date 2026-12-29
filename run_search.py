"""Run a model-driven search. Requires HL_API_BASE / HL_API_KEY / HL_MODEL."""

import argparse
import datetime
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

import registry
from harness import run_search
from proposers import OpenAICompatibleProposer

DOMAINS = registry.REGISTRY

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--domain", default="bin_packing", choices=DOMAINS)
    parser.add_argument("--iterations", type=int, default=100)
    args = parser.parse_args()

    domain = registry.get(args.domain)
    run_id = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    trace = os.path.join(os.path.dirname(__file__), "results", f"{run_id}.jsonl")
    best_code, best_score, ledgers = run_search(
        domain, args.domain, OpenAICompatibleProposer(), args.iterations, trace)
    heldout, _ = domain.evaluate(best_code, domain.HELDOUT_INSTANCES)
    print(f"best train score: {best_score:.3f}")
    print(f"best held-out:    {heldout:.3f}")
    print(f"ledgers:          {ledgers}")
    print(f"trace:            {trace}")
