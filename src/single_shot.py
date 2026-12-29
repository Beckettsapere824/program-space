"""Single-shot baseline (protocol H2): best of k independent samples.

The search loop must beat this at equal total token budget, not merely beat
one sample. Samples are independent — the proposer never sees previous
candidates or scores — which is exactly the information the loop adds.
"""

import json
import os
import time

import complexity
from sandbox import sandbox_evaluate


def run_single_shot(domain, domain_name, proposer, samples, trace_path,
                    token_budget=None):
    os.makedirs(os.path.dirname(trace_path) or ".", exist_ok=True)
    best_code, best_score = None, None
    ledgers = {"tokens": 0, "verifier_calls": 0, "seconds": 0.0}
    for i in range(samples):
        if token_budget is not None and ledgers["tokens"] >= token_budget:
            break
        started = time.time()
        code, usage = proposer.propose(domain.TASK_DESCRIPTION, [])
        ledgers["tokens"] += usage.get("prompt_tokens", 0) + usage.get("completion_tokens", 0)
        entry = {"sample": i, "code": code, "usage": usage}
        ok, metrics, reason = complexity.check(code)
        entry["complexity"] = metrics
        if not ok:
            entry.update(score=None, feedback=f"rejected: {reason}")
        else:
            ledgers["verifier_calls"] += 1
            try:
                entry["score"], entry["feedback"] = sandbox_evaluate(domain_name, code)
            except Exception as exc:
                entry.update(score=None, feedback=f"invalid: {exc}")
        entry["seconds"] = round(time.time() - started, 3)
        ledgers["seconds"] += entry["seconds"]
        with open(trace_path, "a") as f:
            f.write(json.dumps(entry) + "\n")
        if entry["score"] is not None and (best_score is None or entry["score"] < best_score):
            best_code, best_score = code, entry["score"]
    return best_code, best_score, ledgers
