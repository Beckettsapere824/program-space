"""Verifier registry: domains are registered with declared contracts,
not hard-coded into the harness.

Each registration states the score semantics, determinism, cost class, and
held-out policy up front — a verifier whose contract is only implied cannot
be trusted, and a candidate that exploits a verifier bug is an incident to
report, not a score to keep (see PROTOCOL.md).
"""

from domains import bin_packing, scheduling

REGISTRY = {
    "bin_packing": {
        "module": bin_packing,
        "score_semantics": "mean bins used, lower is better",
        "deterministic": True,
        "cost_class": "cheap (milliseconds per candidate)",
        "held_out": "separate seed set, evaluated once per registered run",
        "provenance": "classic online bin packing; instances generated in-repo",
    },
    "scheduling": {
        "module": scheduling,
        "score_semantics": "mean weighted tardiness, lower is better",
        "deterministic": True,
        "cost_class": "cheap (milliseconds per candidate)",
        "held_out": "separate seed set, evaluated once per registered run",
        "provenance": "single-machine scheduling 1||sum w_j T_j; instances in-repo",
    },
}


def get(name):
    if name not in REGISTRY:
        raise KeyError(f"unknown domain {name!r}; registered: {sorted(REGISTRY)}")
    return REGISTRY[name]["module"]
