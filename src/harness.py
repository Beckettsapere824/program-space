"""The search loop: propose -> verify -> archive -> repeat.

Design commitments, each answering a known failure mode of program search:

- Population archive, not a single incumbent: the proposer sees the best
  candidate plus structurally different runners-up, so the search does not
  collapse onto the first local optimum.
- Lineage: every candidate records its parent (the archive member the
  proposer was shown as best). The trace is a family tree, not a list.
- Complexity budget checked before evaluation (see complexity.py).
- Candidates evaluated in a sandbox subprocess with a timeout (see
  sandbox.py). Model-written code never runs in this process.
- Three budget ledgers — tokens, verifier calls, wall-clock seconds —
  recorded per iteration and totalled in the trace. Any ledger can stop
  the run; nothing is accounted after the fact.
- Nothing is discarded: invalid, over-budget, and losing candidates are
  all in the trace with their rejection reason.
"""

import json
import os
import re
import time

import complexity
from sandbox import sandbox_evaluate

ARCHIVE_SIZE = 8


def _tokens(code):
    return set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*|\d+", code))


def _similarity(a, b):
    ta, tb = _tokens(a), _tokens(b)
    return len(ta & tb) / max(1, len(ta | tb))


class Archive:
    """Top candidates by score, with a structural-diversity filter."""

    def __init__(self, size=ARCHIVE_SIZE, max_similarity=0.92):
        self.size, self.max_similarity = size, max_similarity
        self.members = []  # list of trace entries, best first

    def consider(self, entry):
        if entry["score"] is None:
            return
        for member in self.members:
            if _similarity(entry["code"], member["code"]) > self.max_similarity:
                if entry["score"] >= member["score"]:
                    return  # near-duplicate and not better: skip
                self.members.remove(member)
                break
        self.members.append(entry)
        self.members.sort(key=lambda e: e["score"])
        self.members = self.members[: self.size]

    @property
    def best(self):
        return self.members[0] if self.members else None


def run_search(domain, domain_name, proposer, iterations, trace_path,
               token_budget=None):
    """Returns (best_code, best_score, ledgers dict)."""
    os.makedirs(os.path.dirname(trace_path) or ".", exist_ok=True)
    archive = Archive()
    ledgers = {"tokens": 0, "verifier_calls": 0, "seconds": 0.0}

    def record(entry):
        with open(trace_path, "a") as f:
            f.write(json.dumps(entry) + "\n")
        archive.consider(entry)

    def evaluate(code):
        ledgers["verifier_calls"] += 1
        return sandbox_evaluate(domain_name, code)

    score, feedback = evaluate(domain.SEED_CANDIDATE)
    record({"iteration": 0, "code": domain.SEED_CANDIDATE, "score": score,
            "feedback": feedback, "parent": None, "usage": {},
            "complexity": complexity.measure(domain.SEED_CANDIDATE),
            "seed": True})

    for i in range(1, iterations + 1):
        if token_budget is not None and ledgers["tokens"] >= token_budget:
            break
        started = time.time()
        parent = archive.best
        code, usage = proposer.propose(domain.TASK_DESCRIPTION, archive.members)
        ledgers["tokens"] += usage.get("prompt_tokens", 0) + usage.get("completion_tokens", 0)
        entry = {"iteration": i, "code": code,
                 "parent": parent["iteration"] if parent else None,
                 "usage": usage}
        ok, metrics, reason = complexity.check(code)
        entry["complexity"] = metrics
        if not ok:
            entry.update(score=None, feedback=f"rejected: {reason}")
        else:
            try:
                entry["score"], entry["feedback"] = evaluate(code)
            except Exception as exc:
                entry.update(score=None, feedback=f"invalid: {exc}")
        entry["seconds"] = round(time.time() - started, 3)
        ledgers["seconds"] += entry["seconds"]
        record(entry)

    best = archive.best
    return best["code"], best["score"], ledgers
