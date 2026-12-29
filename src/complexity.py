"""Complexity budget: the mechanism against degenerating into a rule pile.

A candidate that wins by memorising the instance set in a giant table is not
learning a heuristic. Every candidate is measured before evaluation; over
budget means rejected, recorded, and fed back to the proposer.
"""

import ast

BUDGET = {"lines": 60, "ast_nodes": 400, "table_entries": 200}


def measure(code):
    tree = ast.parse(code)
    table_entries = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "TABLE" for t in node.targets):
            if isinstance(node.value, (ast.Dict, ast.List)):
                table_entries = len(node.value.keys if isinstance(node.value, ast.Dict)
                                    else node.value.elts)
    return {
        "lines": len([l for l in code.splitlines() if l.strip()]),
        "ast_nodes": sum(1 for _ in ast.walk(tree)),
        "table_entries": table_entries,
    }


def check(code, budget=BUDGET):
    """Returns (ok, metrics, reason)."""
    try:
        metrics = measure(code)
    except SyntaxError as exc:
        return False, {}, f"syntax error: {exc}"
    for key, limit in budget.items():
        if metrics[key] > limit:
            return False, metrics, f"complexity budget exceeded: {key} {metrics[key]} > {limit}"
    return True, metrics, ""
