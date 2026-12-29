"""Classical baselines. Every search result is reported next to these —
beating a strawman is not a result."""

from domains import bin_packing, scheduling

BIN_PACKING_BASELINES = {
    "best-fit": "def score(item_size, bin_remaining):\n    return -bin_remaining\n",
    "worst-fit": "def score(item_size, bin_remaining):\n    return bin_remaining\n",
}

SCHEDULING_BASELINES = {
    "WSPT (w/p)": "def priority(p, w, d):\n    return w / p\n",
    "EDD (-d)": "def priority(p, w, d):\n    return -d\n",
    "ATC-like": (
        "def priority(p, w, d):\n"
        "    slack = d - p\n"
        "    return (w / p) * (1.0 if slack <= 0 else 1.0 / (1.0 + slack / 50.0))\n"
    ),
}


def report():
    for name, domain, baselines in [
        ("bin_packing", bin_packing, BIN_PACKING_BASELINES),
        ("scheduling", scheduling, SCHEDULING_BASELINES),
    ]:
        print(f"[{name}]")
        for label, code in baselines.items():
            train, _ = domain.evaluate(code)
            held, _ = domain.evaluate(code, domain.HELDOUT_INSTANCES)
            print(f"  {label:14s} train {train:.3f}  held-out {held:.3f}")


if __name__ == "__main__":
    report()
