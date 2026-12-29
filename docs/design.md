# Design: program space as a four-tuple

A program search loop is only a loop if all four parts exist. Missing any
one, it degenerates into something else — prompt sampling, a rule pile, or
an unverifiable claim.

1. **Representation space** — what a candidate program may look like.
   Here: a Python function plus an optional learned `TABLE`, under a
   complexity budget (lines / AST nodes / table entries). The budget is the
   mechanism that answers the expert-system failure mode: a candidate may
   not win by memorising instances in an ever-growing rule pile.
2. **Proposal mechanism** — who writes candidates. An LLM proposer that
   reads the population archive (best candidate plus structurally different
   runners-up), never the held-out set.
3. **Verification mechanism** — who judges. Deterministic local verifiers,
   registered with declared contracts (score semantics, determinism, cost,
   held-out policy) in `src/registry.py`. Search feedback comes from the
   train set; final numbers come from a held-out set evaluated once. The
   gap between the two is itself a reported metric — it measures Goodhart
   pressure on the verifier.
4. **Retention mechanism** — what survives. A diversity-filtered archive
   during the run; the full trace (including rejected candidates and their
   rejection reasons) after it. Lineage is recorded per candidate.

## Budget discipline

Three ledgers — tokens, verifier calls, wall-clock — are recorded per
iteration and can each stop the run. Comparisons are made at equal total
token budget against a single-shot best-of-k baseline, not against one
sample. Classical heuristics are reported next to every result.

## Safety

Candidate code is untrusted. It is evaluated only in a subprocess sandbox
with CPU/memory limits and a wall-clock timeout, never in the harness
process, with no network and no filesystem access beyond the worker itself.

## Relation to prior work

The proposal–evaluation loop follows Heuristic Learning (Weng, 2026),
FunSearch (Romera-Paredes et al., Nature 2024), and AlphaEvolve (2025).
This repository is an independent, small-scale replication with
pre-registered hypotheses (see PROTOCOL.md), not a claim of priority over
the idea itself.
