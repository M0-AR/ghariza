"""Near-miss "no tool" candidates: a real request, its own tools removed, 1-3 similar-topic tools from
other examples offered instead (idea from "Small agents should know what their tools do", 2026).

Similarity is TF-IDF cosine between the request's gold tool and pool tools (name + description). Tools that
are too close (likely duplicates that would still fit) are skipped. Our held-out dev records are never used.
Candidates still need checking (scripts/verify_nearmiss.py) before they become training data.

Also writes small-talk "no tool" rows: real first user turns from LMSYS Arena (greetings, chat, general
questions) offered 1-3 unrelated tools (TF-IDF cosine < 0.05), half of them short messages.

python3 scripts/build_nearmiss.py --n 12000 --smalltalk 6000
Output: data/nearmiss_cand.jsonl, data/smalltalk.jsonl
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ghariza.data.loader import Sampler  # noqa: E402

LO, HI = 0.20, 0.60  # similar topic, but not a near-duplicate of the gold tool


def _tool_text(t: dict) -> str:
    return re.sub(r"[_.\-]", " ", t["name"]) + " " + (t.get("desc") or "")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=12000)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=str(ROOT / "data/nearmiss_cand.jsonl"))
    ap.add_argument("--smalltalk", type=int, default=6000)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    path = ROOT / "data/built/tool.jsonl"
    dev = Sampler(path, {"tool": 1.0}, holdout=0.01, split="dev")
    dev_offs = {int(o) for v in dev.buckets.values() for o in v}

    pool: dict[tuple[str, str], dict] = {}
    cands = []
    with path.open("rb") as f:
        off = 0
        for line in f:
            r = json.loads(line)
            if r.get("none") is False and off not in dev_offs:
                for t in r["tools"]:
                    if t.get("desc"):
                        pool.setdefault((t["name"], t["desc"][:400]), {"name": t["name"], "desc": t["desc"][:400]})
                if len(r["gold"]) == 1 and not r.get("prior") and len(r["query"]) < 1200:
                    g = next((t for t in r["tools"] if t["name"] == r["gold"][0] and t.get("desc")), None)
                    if g:
                        cands.append({"src": r["src"], "query": r["query"], "gold_tool": g,
                                      "own": sorted({t["name"] for t in r["tools"]})})
            off += len(line)
    tools = list(pool.values())
    print(f"pool {len(tools):,} tools, {len(cands):,} single-gold first-turn requests", flush=True)
    rng.shuffle(cands)
    cands = cands[: int(a.n * 1.5)]

    vec = TfidfVectorizer(min_df=2, max_features=200_000, sublinear_tf=True, stop_words="english")
    P = vec.fit_transform([_tool_text(t) for t in tools])
    names = np.array([t["name"].lower() for t in tools])
    out, kept = open(a.out, "w"), 0
    for i in range(0, len(cands), 512):
        chunk = cands[i:i + 512]
        S = (vec.transform([_tool_text(c["gold_tool"]) for c in chunk]) @ P.T).toarray()
        for c, s in zip(chunk, S):
            ok = np.where((s >= LO) & (s <= HI))[0]
            own = {n.lower() for n in c["own"]}
            ok = [j for j in ok if names[j] not in own]
            if not ok:
                continue
            ok = sorted(ok, key=lambda j: -s[j])[:20]
            pick = rng.sample(ok, min(len(ok), rng.choice((1, 1, 2, 3))))
            out.write(json.dumps({"src": c["src"], "query": c["query"], "gold_tool": c["gold_tool"],
                                  "tools": [tools[j] for j in pick],
                                  "sims": [round(float(s[j]), 3) for j in pick]}) + "\n")
            kept += 1
            if kept >= a.n:
                break
        if kept >= a.n:
            break
    out.close()
    print(f"wrote {kept:,} candidates -> {a.out}")
    if a.smalltalk:
        smalltalk(vec, P, tools, a.smalltalk, rng)


def smalltalk(vec, P, tools: list[dict], n: int, rng: random.Random) -> None:
    import csv

    csv.field_size_limit(10**9)
    f = Path.home() / "datasets/sys1/train/route/lmsys__lmsys-arena-human-preference-55k/train.csv"
    short, other = [], []
    for row in csv.DictReader(open(f, encoding="utf-8")):
        try:
            q = (json.loads(row["prompt"]) or [""])[0]
        except (json.JSONDecodeError, TypeError):
            continue
        if not isinstance(q, str) or not q.strip() or len(q) > 1000:
            continue
        (short if len(q) <= 80 else other).append(q.strip())
    rng.shuffle(short)
    rng.shuffle(other)
    qs = list(dict.fromkeys(short[: n // 2] + other[: n - min(len(short), n // 2)]))
    out, kept = open(ROOT / "data/smalltalk.jsonl", "w"), 0
    for i in range(0, len(qs), 512):
        chunk = qs[i:i + 512]
        S = (vec.transform(chunk) @ P.T).toarray()
        for q, s in zip(chunk, S):
            far = np.where(s < 0.05)[0]
            pick = {int(far[rng.randrange(len(far))]) for _ in range(rng.choice((1, 1, 2, 3)))}
            out.write(json.dumps({"src": "smalltalk", "query": q, "tools": [tools[j] for j in pick]}) + "\n")
            kept += 1
    out.close()
    print(f"wrote {kept:,} small-talk rows ({min(len(short), n // 2):,} short) -> data/smalltalk.jsonl")


if __name__ == "__main__":
    main()
