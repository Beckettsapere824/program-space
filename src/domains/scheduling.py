"""Single-machine scheduling seed domain.

Jobs have processing time p, weight w, due date d. A candidate program
defines priority(p, w, d) -> float; jobs run in descending priority order.
Verifier score = mean weighted tardiness over the instance set. Lower is
better. Classical baselines: WSPT (w/p) and EDD (-d) — see baselines.py.
"""

import math
import random


def make_instances(seed, count=50, jobs_per_instance=40):
    rng = random.Random(seed)
    instances = []
    for _ in range(count):
        jobs = []
        for _ in range(jobs_per_instance):
            p = rng.randint(1, 20)
            w = rng.randint(1, 10)
            d = rng.randint(20, 300)
            jobs.append((p, w, d))
        instances.append(jobs)
    return instances


TRAIN_INSTANCES = make_instances(seed=20261229)
HELDOUT_INSTANCES = make_instances(seed=987654321)


def load_candidate(code):
    namespace = {"__builtins__": {"abs": abs, "min": min, "max": max,
                                  "pow": pow, "round": round}}
    exec(compile(code, "<candidate>", "exec"), namespace)
    fn = namespace.get("priority")
    if not callable(fn):
        raise ValueError("candidate must define priority(p, w, d)")
    return fn


def evaluate(code, instances=TRAIN_INSTANCES):
    fn = load_candidate(code)
    totals = []
    for jobs in instances:
        scored = []
        for p, w, d in jobs:
            s = fn(p, w, d)
            if not isinstance(s, (int, float)) or not math.isfinite(s):
                raise ValueError("priority() must return a finite number")
            scored.append((s, p, w, d))
        scored.sort(key=lambda t: -t[0])
        clock, total = 0, 0
        for _, p, w, d in scored:
            clock += p
            total += w * max(0, clock - d)
        totals.append(total)
    mean = sum(totals) / len(totals)
    return mean, (f"mean weighted tardiness: {mean:.1f} over "
                  f"{len(instances)} instances. Lower is better.")


SEED_CANDIDATE = '''\
def priority(p, w, d):
    # WSPT: highest weight-per-processing-time first.
    return w / p
'''

TASK_DESCRIPTION = """\
You are improving a single-machine scheduling heuristic program.

Each job has processing time p, weight w, and due date d. Your program
defines one function:

    def priority(p, w, d) -> float

Jobs run in descending priority order. The goal is to minimise mean weighted
tardiness: sum over jobs of w * max(0, completion_time - d), averaged over a
fixed set of instances.

You may also define a TABLE literal (dict or list) that priority() reads —
learned constants are part of the program. Reply with only Python code in a
single code block. No imports. Always return a finite number.
"""
