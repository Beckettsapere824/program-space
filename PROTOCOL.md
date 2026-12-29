# Pre-registered experiment protocol

Registered before any model-driven run. Changes after registration are
appended as dated amendments, never edited in place.

## Question

Can an LLM proposer, guided only by verifier scores, iteratively improve an
explicit heuristic program beyond (a) classical hand-written heuristics and
(b) what the same model produces in a single shot with the same total token
budget?

## Hypotheses

- **H1**: After N iterations, the best program found by the search loop beats
  the best classical baseline (best-fit decreasing) on held-out instances.
- **H2**: At equal total token budget, the search loop beats single-shot
  generation (best of k independent samples, same total tokens).
- **Falsification**: If neither holds at the registered budget, the result is
  reported as negative. No domain shopping after the fact.

## Domains

1. **Bin packing** (live): items packed in given order; candidate program is a
   scoring function `score(item_size, bin_remaining) -> float`; the packer
   places each item in the fitting bin with the highest score, else opens a
   new bin. Score = mean bins used over the instance set; lower is better.
2. **Game strategy** (planned): domain and verifier specified in an amendment
   before the run.
3. **9×9 Go** (planned): candidate program plays against a fixed opponent;
   score = win rate over a fixed game set.

## Instances and held-out discipline

- Instance sets are generated from fixed seeds, published with the code.
- Search uses the *train* set only. Final numbers are reported on a *held-out*
  set generated from different seeds, evaluated once per registered run.
- A program that crashes, times out, or returns a non-finite score on any
  instance is scored as invalid for that iteration, not silently repaired.

## Budget accounting

- Every proposer call logs prompt tokens, completion tokens, and wall time in
  the run trace. The headline budget is total tokens, input + output.
- Baselines get the same total token budget (H2) — not the same number of
  calls.
- Classical baselines (first-fit, best-fit, first-fit decreasing, best-fit
  decreasing) are reported alongside every result.

## Reporting

- Code, traces (including rejected candidates), and instance seeds are
  published with each result.
- Negative results are published with the same detail as positive ones.
- Donated compute is credited by name in the write-up.

## Amendments

- **2026-12-29 (before any model-driven run)**: second seed domain
  (single-machine scheduling, weighted tardiness) implemented ahead of
  schedule; domain list above updated accordingly. Complexity budget
  (60 lines / 400 AST nodes / 200 table entries) and sandboxed evaluation
  added to the harness; budget accounting extended to three ledgers
  (tokens, verifier calls, wall-clock). No hypothesis or reporting rule
  changed.
