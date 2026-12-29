# program-space

**An open replication of Heuristic Learning**: an LLM iteratively writes
explicit programs, a local verifier decides which revisions survive, and a
complexity budget keeps the result a heuristic instead of a rule pile.

The loop is the whole idea:

```
proposer (LLM) → candidate program → verifier (local, deterministic)
      ↑                                        │
      └──────── score + feedback ──────────────┘
```

## Status

- ✅ Search harness runnable end to end with a mock proposer (no API key needed)
- ✅ Two seed domains live: bin packing and single-machine scheduling,
  each with a deterministic verifier and classical baselines
- ✅ Population archive with diversity filter, candidate lineage,
  complexity budget, sandboxed evaluation, three budget ledgers
  (tokens / verifier calls / wall-clock)
- ✅ Experiment protocol pre-registered in [PROTOCOL.md](PROTOCOL.md)
- ⏳ Model-driven runs pending inference compute (grant application in progress)
- ⏳ Further seed domains planned: a game-strategy domain, 9×9 Go
- ✅ Single-shot equal-budget baseline runner (protocol H2)
- ✅ Verifier registry with declared contracts; CI on every push

Nothing here is a result yet. The harness and verifier are built and tested so
that the day compute arrives, the first real run starts immediately — and so
that anyone can check the setup before believing any number that comes out of it.

## Quick start

```bash
python3 run_demo.py          # mock proposer, no key, ~1 second
python3 -m pytest tests/ -q  # verifier + harness tests
```

With an OpenAI-compatible endpoint:

```bash
export HL_API_BASE="https://your-endpoint/v1"
export HL_API_KEY="..."
export HL_MODEL="your-model-id"
python3 run_search.py --domain bin_packing --iterations 100
```

Every run appends a full trace (candidate code, score, feedback) to
`results/<run-id>.jsonl`. Traces are published with results, including the
rejected candidates — the failures are part of the data.

## Why bin packing first

Verification is cheap, deterministic, and unambiguous: a candidate heuristic
either packs the items into fewer bins or it does not. There is no judge model,
no human rating, no ambiguity about what "better" means. That makes it the
right first domain to validate the loop itself before spending compute on
harder ones.

## Layout

```
src/harness.py            search loop, archive, lineage, budget ledgers
src/complexity.py         complexity budget (anti rule-pile)
src/sandbox.py            subprocess evaluation with timeout + limits
src/baselines.py          classical baselines, reported with every result
src/proposers.py          mock proposer + OpenAI-compatible proposer
src/domains/              bin_packing.py, scheduling.py — instances, seeds, verifiers
PROTOCOL.md               pre-registered experiment protocol
docs/design.md            the four-tuple design and its failure modes
tests/                    verifier and harness tests
results/                  run traces (JSONL)
```

## License

MIT. If this work uses donated compute, the provider is credited in the
results write-up.
