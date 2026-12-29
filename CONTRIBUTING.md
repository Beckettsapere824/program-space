# Contributing

The most valuable contribution is a **new seed domain**: a problem where
verification is cheap, deterministic, and unambiguous. A domain is one file
in `src/domains/` providing:

- `make_instances(seed)` plus `TRAIN_INSTANCES` / `HELDOUT_INSTANCES`
  (different seeds — held-out discipline is not optional)
- `evaluate(code, instances)` returning `(score, feedback)`, raising on
  invalid candidates
- `SEED_CANDIDATE`: a classical heuristic, so every run starts from an
  honest baseline
- `TASK_DESCRIPTION`: exactly what the proposer is told, nothing more

Then register it in `src/registry.py` with its contract (score semantics,
determinism, cost class, held-out policy, provenance) and add tests.

Ground rules:

- Results without traces are not results. Publish the JSONL.
- Negative results are welcome and reported with the same detail.
- Changes to PROTOCOL.md are dated amendments, never silent edits.
- Candidate code is untrusted: keep it in the sandbox.
