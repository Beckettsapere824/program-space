"""Sandbox worker: evaluates one candidate in a subprocess.

Candidate code is untrusted (a model wrote it). It never runs in the harness
process: this worker applies CPU/memory limits, the parent enforces a wall
clock timeout, and the only output channel is one JSON line on stdout.
"""

import importlib
import json
import resource
import sys

resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
resource.setrlimit(resource.RLIMIT_AS, (512 * 1024 * 1024,) * 2)

sys.path.insert(0, "src")


def main():
    domain_name = sys.argv[1]
    code = sys.stdin.read()
    domain = importlib.import_module(f"domains.{domain_name}")
    try:
        score, feedback = domain.evaluate(code)
        print(json.dumps({"ok": True, "score": score, "feedback": feedback}))
    except Exception as exc:
        print(json.dumps({"ok": False, "error": f"{type(exc).__name__}: {exc}"}))


if __name__ == "__main__":
    main()
