"""Shared helpers for the eval suites."""
from __future__ import annotations

import json
import os
import random
from pathlib import Path
from typing import Any, Callable, Iterable

from ..metrics import mean_ci, percentile, wilson

DATA = Path(os.environ.get("GHARIZA_DATA", "~/datasets/sys1")).expanduser()
LOCAL = Path(__file__).resolve().parents[2] / "data"  # converted files (e.g. RouterBench parquet)


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def sample(items: list, limit: int | None, seed: int) -> list:
    """Deterministic subsample (keeps order stable for a given seed)."""
    if limit is None or len(items) <= limit:
        return list(items)
    idx = sorted(random.Random(seed).sample(range(len(items)), limit))
    return [items[i] for i in idx]


def unique_keys(names: Iterable[str]) -> list[str]:
    """Make option keys unique ("x", "x#2", ...) in the order given."""
    seen: dict[str, int] = {}
    out = []
    for n in names:
        n = (n or "unnamed").strip()[:80] or "unnamed"
        seen[n] = seen.get(n, 0) + 1
        out.append(n if seen[n] == 1 else f"{n}#{seen[n]}")
    return out


def rank_list(probs: dict[str, float], exclude: Iterable[str] = ()) -> list[str]:
    ex = set(exclude)
    return [k for k, _ in sorted(probs.items(), key=lambda kv: -kv[1]) if k not in ex]


def rate(flags: list[bool]) -> dict[str, float]:
    p, lo, hi = wilson(sum(flags), len(flags))
    return {"value": p, "ci95": [lo, hi], "n": len(flags)}


def avg(xs: list[float]) -> dict[str, float]:
    xs = [x for x in xs if x == x]  # drop NaN
    m, lo, hi = mean_ci(xs)
    return {"value": m, "ci95": [lo, hi], "n": len(xs)}


def latency(replies: list) -> dict[str, float]:
    c = [r.client_ms for r in replies]
    s = [r.server_ms for r in replies if r.server_ms is not None]
    return {
        "client_p50_ms": percentile(c, 50),
        "client_p95_ms": percentile(c, 95),
        "server_p50_ms": percentile(s, 50) if s else None,
    }


def progress(it: list, label: str, every: int = 200) -> Iterable:
    for i, x in enumerate(it):
        if i and i % every == 0:
            print(f"  [{label}] {i}/{len(it)}", flush=True)
        yield x


Suite = Callable[..., dict[str, Any]]
