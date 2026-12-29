"""Proposers: who writes the next candidate program."""

import json
import os
import re
import urllib.request


class MockProposer:
    """Cycles through hand-written variants. Lets the loop run with no API key,
    so the harness and verifier can be tested before compute arrives."""

    VARIANTS = [
        # worst-fit
        "def score(item_size, bin_remaining):\n    return bin_remaining\n",
        # best-fit
        "def score(item_size, bin_remaining):\n    return -bin_remaining\n",
        # prefer bins that end up nearly full, penalise tiny leftovers
        "def score(item_size, bin_remaining):\n"
        "    return -bin_remaining - (50 if 0 < bin_remaining < 10 else 0)\n",
        # quadratic best-fit
        "def score(item_size, bin_remaining):\n    return -(bin_remaining ** 2)\n",
    ]

    def __init__(self):
        self.calls = 0

    def propose(self, task, history):
        code = self.VARIANTS[self.calls % len(self.VARIANTS)]
        self.calls += 1
        return code, {"prompt_tokens": 0, "completion_tokens": 0, "mock": True}


class OpenAICompatibleProposer:
    """Any OpenAI-compatible chat endpoint. Configured by environment:
    HL_API_BASE, HL_API_KEY, HL_MODEL."""

    def __init__(self, base=None, key=None, model=None):
        self.base = (base or os.environ["HL_API_BASE"]).rstrip("/")
        self.key = key or os.environ["HL_API_KEY"]
        self.model = model or os.environ["HL_MODEL"]

    def propose(self, task, history):
        prompt = task + "\n\nCurrent archive (best first; structurally different runners-up included):\n"
        for entry in history:
            prompt += (
                f"\n--- candidate, score {entry['score']} ---\n"
                f"{entry['code']}\nfeedback: {entry['feedback']}\n"
            )
        prompt += "\nWrite a better score() than the best candidate above."
        body = json.dumps({
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
        }).encode()
        req = urllib.request.Request(
            f"{self.base}/chat/completions",
            data=body,
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {self.key}"},
        )
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read())
        text = data["choices"][0]["message"]["content"]
        match = re.search(r"```(?:python)?\n(.*?)```", text, re.S)
        code = match.group(1) if match else text
        usage = data.get("usage", {})
        return code, {
            "prompt_tokens": usage.get("prompt_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0),
        }
