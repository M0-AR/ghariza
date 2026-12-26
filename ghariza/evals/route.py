"""Complexity routing on RouterBench (0-shot).

Label (our definition, same for every model): a prompt "needs the large model" when the small
model (Mistral-7B) fails it and the large model (GPT-4) solves it; it "suits the small model" when
Mistral-7B solves it. Prompts both models fail are dropped (no right answer for a router).
The default sample is balanced, 250 of each, like OAra's reported "n=500 balanced".
"""
from __future__ import annotations

import ast
import random
from typing import Any

from ..client import SystemOneClient
from ..metrics import auroc, ece
from .common import LOCAL, latency, progress, rate

SMALL = "mistralai/mistral-7b-chat"
LARGE = "gpt-4-1106-preview"
PARQUET = LOCAL / "routerbench_0shot.parquet"


def _prompt_text(p: str) -> str:
    try:
        v = ast.literal_eval(p)  # stored as the text of a Python list
        if isinstance(v, (list, tuple)):
            return "\n".join(str(x) for x in v)
    except (ValueError, SyntaxError):
        pass
    return str(p)


def _items(small: str = SMALL, large: str = LARGE) -> list[dict[str, Any]]:
    import pandas as pd

    if not PARQUET.exists():
        raise FileNotFoundError(f"{PARQUET} missing: run `make routerbench` first")
    df = pd.read_parquet(PARQUET, columns=["sample_id", "prompt", "eval_name", small, large])
    out = []
    for sid, prompt, task, s, l in zip(df["sample_id"], df["prompt"], df["eval_name"], df[small], df[large]):
        s, l = float(s), float(l)
        if s >= 0.5:
            y = 0
        elif l >= 0.5:
            y = 1
        else:
            continue
        out.append({"id": sid, "task": task, "prompt": _prompt_text(prompt), "y": y})
    return out


def routerbench(client: SystemOneClient, limit: int | None = 500, seed: int = 0, small: str = SMALL) -> dict[str, Any]:
    items = _items(small)
    rng = random.Random(seed)
    if limit is not None:
        half = limit // 2
        pos = [i for i in items if i["y"] == 1]
        neg = [i for i in items if i["y"] == 0]
        items = rng.sample(pos, min(half, len(pos))) + rng.sample(neg, min(limit - half, len(neg)))
        rng.shuffle(items)
    res = []
    for it in progress(items, "routerbench"):
        probs, choice, rep = client.route({"user_request": it["prompt"]})
        res.append((it, probs.get("large_27b", 0.0), choice, rep))
    p = [x[1] for x in res]
    y = [x[0]["y"] for x in res]
    return {
        "metrics": {
            "auroc": {"value": auroc(p, y), "n": len(y)},
            "accuracy": rate([(c == "large_27b") == bool(it["y"]) for it, _, c, _ in res]),
            "ece": {"value": ece(p, y), "n": len(y)},
            "share_routed_large": rate([c == "large_27b" for _, _, c, _ in res]),
        },
        "latency": latency([x[3] for x in res]),
        "records": [{"id": it["id"], "task": it["task"], "y": it["y"], "p_large": pl, "choice": c} for it, pl, c, _ in res],
    }


# Mistral-7B answers "A" on 78-99.7% of RouterBench multiple-choice items (MMLU/HellaSwag/ARC/Winogrande), so the
# default labels there mostly say "is the gold letter A". Mixtral-8x7B (RouteLLM's standard small model) really answers.
SUITES = {
    "routerbench": routerbench,
    "routerbench_mixtral": lambda c, **kw: routerbench(c, small="mistralai/mixtral-8x7b-chat", **kw),
}
