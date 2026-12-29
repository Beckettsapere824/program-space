import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import complexity
from domains import scheduling
from sandbox import sandbox_evaluate


def test_complexity_budget_rejects_table_bloat():
    code = "TABLE = {" + ",".join(f"{i}:{i}" for i in range(500)) + "}\n" \
           "def score(a, b):\n    return -b\n"
    ok, metrics, reason = complexity.check(code)
    assert not ok and metrics["table_entries"] == 500


def test_complexity_budget_accepts_seed():
    ok, _, _ = complexity.check(scheduling.SEED_CANDIDATE)
    assert ok


def test_scheduling_seed_and_baselines_order():
    wspt, _ = scheduling.evaluate(scheduling.SEED_CANDIDATE)
    edd, _ = scheduling.evaluate("def priority(p, w, d):\n    return -d\n")
    assert wspt > 0 and edd > 0 and wspt != edd


def test_sandbox_evaluates_and_rejects():
    score, _ = sandbox_evaluate("bin_packing",
                                "def score(a, b):\n    return -b\n")
    assert 20 < score < 60
    try:
        sandbox_evaluate("bin_packing", "def score(a, b):\n    raise RuntimeError('x')\n")
        raise AssertionError("should have raised")
    except ValueError:
        pass


def test_sandbox_timeout():
    try:
        sandbox_evaluate("bin_packing",
                         "def score(a, b):\n    while True:\n        pass\n",
                         timeout=3)
        raise AssertionError("should have timed out")
    except ValueError as exc:
        assert "timed out" in str(exc) or "crash" in str(exc)


def test_single_shot_baseline(tmp_path):
    from proposers import MockProposer
    from single_shot import run_single_shot
    from domains import bin_packing
    trace = str(tmp_path / "ss.jsonl")
    code, score, ledgers = run_single_shot(
        bin_packing, "bin_packing", MockProposer(), 4, trace)
    assert score is not None and ledgers["verifier_calls"] == 4


def test_registry_contracts():
    import registry
    for name, entry in registry.REGISTRY.items():
        for key in ("module", "score_semantics", "deterministic",
                    "cost_class", "held_out", "provenance"):
            assert key in entry, (name, key)
