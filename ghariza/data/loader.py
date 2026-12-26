"""Lazy, balanced sampling from data/built/*.jsonl without loading the files into RAM.

One pass builds a byte-offset index per (source, label) bucket, cached as .npz next to the file.
Sampling picks a bucket by weight, then a random line in it.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

import numpy as np


def _label(rec: dict) -> str:
    if rec["task"] == "tool":
        return "none" if rec.get("none") else "tool"
    if rec["task"] == "skill":
        return "skill"
    return str(rec["label"])


def build_index(path: Path) -> dict[tuple[str, str], np.ndarray]:
    cache = path.with_suffix(".idx.npz")
    if cache.exists() and cache.stat().st_mtime > path.stat().st_mtime:
        z = np.load(cache)
        return {tuple(k.split("|", 1)): z[k] for k in z.files}
    buckets: dict[tuple[str, str], list[int]] = {}
    with path.open("rb") as f:
        off = 0
        for line in f:
            rec = json.loads(line)
            buckets.setdefault((rec["src"], _label(rec)), []).append(off)
            off += len(line)
    out = {k: np.asarray(v, dtype=np.int64) for k, v in buckets.items()}
    np.savez(cache, **{f"{s}|{l}": v for (s, l), v in out.items()})
    return out


class Sampler:
    """label_share: label -> share. Sources inside a label get size**src_temp shares,
    times src_boost[prefix] for sources whose name starts with that prefix."""

    def __init__(self, path: Path, label_share: dict[str, float] | None = None, src_temp: float = 0.5,
                 holdout: float = 0.0, seed: int = 0, split: str = "train", src_boost: dict[str, float] | None = None):
        self.path = path
        self.f = path.open("rb")
        self.rng = random.Random(seed)
        idx = build_index(path)
        # deterministic holdout: last `holdout` share of each bucket after a fixed shuffle
        self.buckets: dict[tuple[str, str], np.ndarray] = {}
        for k, offs in idx.items():
            perm = np.random.default_rng(_stable(k)).permutation(len(offs))
            n_hold = int(len(offs) * holdout)
            sel = perm[len(offs) - n_hold:] if split == "dev" else perm[: len(offs) - n_hold]
            if len(sel):
                self.buckets[k] = offs[np.sort(sel)]
        labels = sorted({l for _, l in self.buckets})
        share = label_share or {l: 1.0 for l in labels}
        keys, w = [], []
        for l in labels:
            if share.get(l, 0) <= 0:
                continue
            srcs = [k for k in self.buckets if k[1] == l]
            sz = np.array([len(self.buckets[k]) for k in srcs], dtype=np.float64) ** src_temp
            sz *= [next((b for p, b in (src_boost or {}).items() if k[0].startswith(p)), 1.0) for k in srcs]
            for k, s in zip(srcs, sz / sz.sum()):
                keys.append(k)
                w.append(share[l] * s)
        self.keys, self.w = keys, np.array(w) / np.sum(w)

    def sizes(self) -> dict[str, int]:
        return {f"{s}|{l}": len(v) for (s, l), v in sorted(self.buckets.items())}

    def draw(self) -> dict:
        k = self.keys[self.rng.choices(range(len(self.keys)), weights=self.w)[0]]
        offs = self.buckets[k]
        self.f.seek(int(offs[self.rng.randrange(len(offs))]))
        return json.loads(self.f.readline())

    def batch(self, n: int) -> list[dict]:
        return [self.draw() for _ in range(n)]


def _stable(k: tuple[str, str]) -> int:
    import hashlib

    return int(hashlib.md5("|".join(k).encode()).hexdigest()[:8], 16)
