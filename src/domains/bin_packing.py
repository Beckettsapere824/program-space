"""Bin packing seed domain.

A candidate program defines:

    def score(item_size, bin_remaining) -> float

Items arrive in a fixed order. Each item is placed in the open bin that fits
it and maximises score(item, remaining_after_placement); if no bin fits, a new
bin is opened. The verifier score is the mean number of bins used over the
instance set. Lower is better.
"""

import math
import random

BIN_CAPACITY = 100


def make_instances(seed, count=50, items_per_instance=60):
    """Deterministic instance set. Train and held-out differ only by seed."""
    rng = random.Random(seed)
    instances = []
    for _ in range(count):
        # Mix of small and large items so heuristics actually differ.
        items = []
        for _ in range(items_per_instance):
            if rng.random() < 0.5:
                items.append(rng.randint(5, 35))
            else:
                items.append(rng.randint(30, 70))
        instances.append(items)
    return instances


TRAIN_INSTANCES = make_instances(seed=20261229)
HELDOUT_INSTANCES = make_instances(seed=987654321)


def pack(items, score_fn):
    """Pack one instance with a candidate scoring function. Returns bin count."""
    remaining = []  # remaining capacity of each open bin
    for item in items:
        best_bin, best_score = None, None
        for i, rem in enumerate(remaining):
            if rem >= item:
                s = score_fn(item, rem - item)
                if not isinstance(s, (int, float)) or not math.isfinite(s):
                    raise ValueError("score() must return a finite number")
                if best_score is None or s > best_score:
                    best_bin, best_score = i, s
        if best_bin is None:
            remaining.append(BIN_CAPACITY - item)
        else:
            remaining[best_bin] -= item
    return len(remaining)


def load_candidate(code):
    """Compile candidate code in a restricted namespace, return its score()."""
    namespace = {"__builtins__": {"abs": abs, "min": min, "max": max,
                                  "pow": pow, "round": round}}
    exec(compile(code, "<candidate>", "exec"), namespace)
    fn = namespace.get("score")
    if not callable(fn):
        raise ValueError("candidate must define score(item_size, bin_remaining)")
    return fn


def evaluate(code, instances=TRAIN_INSTANCES):
    """Verifier. Returns (mean_bins, feedback). Raises on invalid candidates."""
    fn = load_candidate(code)
    counts = [pack(items, fn) for items in instances]
    mean_bins = sum(counts) / len(counts)
    feedback = (
        f"mean bins used: {mean_bins:.3f} over {len(instances)} instances "
        f"(min {min(counts)}, max {max(counts)}). Lower is better."
    )
    return mean_bins, feedback


SEED_CANDIDATE = '''\
def score(item_size, bin_remaining):
    # Best-fit: prefer the bin left with the least room after placement.
    return -bin_remaining
'''

TASK_DESCRIPTION = """\
You are improving a bin-packing heuristic program.

Items arrive in a fixed order and must be packed into bins of capacity 100.
Your program defines one function:

    def score(item_size, bin_remaining) -> float

For each item, the packer places it in the open bin that fits and maximises
score(item_size, remaining capacity after placement). If no open bin fits,
a new bin is opened. The goal is to minimise the mean number of bins used
over a fixed set of instances.

You may also define a TABLE literal (dict or list) that score() reads —
learned constants are part of the program, subject to a size budget.
Reply with only Python code in a single code block. No imports.
The function must always return a finite number.
"""
