"""Parent side of candidate evaluation: subprocess + timeout."""

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sandbox_evaluate(domain_name, code, timeout=15):
    """Returns (score, feedback). Raises ValueError on invalid/timeout."""
    try:
        proc = subprocess.run(
            [sys.executable, os.path.join(ROOT, "src", "_eval_worker.py"), domain_name],
            input=code, capture_output=True, text=True, timeout=timeout, cwd=ROOT,
        )
    except subprocess.TimeoutExpired:
        raise ValueError(f"evaluation timed out after {timeout}s")
    lines = [l for l in proc.stdout.strip().splitlines() if l.strip()]
    if not lines:
        raise ValueError(f"evaluator crashed: {proc.stderr.strip()[-300:]}")
    result = json.loads(lines[-1])
    if not result["ok"]:
        raise ValueError(result["error"])
    return result["score"], result["feedback"]
