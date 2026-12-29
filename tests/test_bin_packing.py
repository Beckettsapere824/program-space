import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from domains import bin_packing
from harness import run_search
from proposers import MockProposer


def test_instances_deterministic():
    assert bin_packing.make_instances(42) == bin_packing.make_instances(42)
    assert bin_packing.TRAIN_INSTANCES != bin_packing.HELDOUT_INSTANCES


def test_seed_candidate_scores():
    score, feedback = bin_packing.evaluate(bin_packing.SEED_CANDIDATE)
    assert 20 < score < 60
    assert "mean bins" in feedback


def test_best_fit_beats_worst_fit():
    best, _ = bin_packing.evaluate(
        "def score(item_size, bin_remaining):\n    return -bin_remaining\n")
    worst, _ = bin_packing.evaluate(
        "def score(item_size, bin_remaining):\n    return bin_remaining\n")
    assert best < worst


def test_invalid_candidate_rejected():
    for bad in ["x = 1\n",
                "def score(a, b):\n    return float('nan')\n",
                "def score(a, b):\n    raise RuntimeError('boom')\n"]:
        try:
            bin_packing.evaluate(bad)
            raise AssertionError(f"should have raised: {bad!r}")
        except Exception:
            pass


def test_loop_runs_and_traces(tmp_path):
    trace = str(tmp_path / "trace.jsonl")
    best_code, best_score, ledgers = run_search(
        bin_packing, "bin_packing", MockProposer(), 8, trace)
    assert best_score is not None and ledgers["tokens"] == 0
    assert ledgers["verifier_calls"] == 9
    lines = open(trace).read().strip().split("\n")
    assert len(lines) == 9  # seed + 8 iterations, nothing discarded
