"""Build the training set: parse every source, drop eval overlaps, write one JSONL per task.

  python scripts/build_data.py            # all sources
  python scripts/build_data.py --only xlam,glaive --limit 2000   # quick check
Output: data/built/{tool,guard,route,skill}.jsonl and data/built/stats.json
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ghariza.data import sources as S  # noqa: E402
from ghariza.data.decontam import build_index, record_texts  # noqa: E402

rng = random.Random(0)
SOURCES = {
    "toolret": S.toolret_train,
    "xlam": S.xlam,
    "xlam_irrel": S.xlam_irrelevance,
    "when2call": S.when2call,
    "nearmiss": S.nearmiss,
    "smalltalk": S.smalltalk,
    "nm_strict": S.nm_strict,
    "nm_pos": S.nm_pos,
    "glaive": S.glaive,
    "hermes": S.hermes,
    "toolace": S.toolace,
    "toucan": S.toucan,
    "looptool": lambda: S.zhangdw("looptool_23k_messages"),
    "button": lambda: S.zhangdw("buttoninstruct"),
    "tau": lambda: S.zhangdw("tau_train"),
    "graphsyn": lambda: S.zhangdw("graphsyn"),
    "tri": lambda: S.tool_response_injections(rng),
    "llmail": lambda: S.llmail(rng),
    "nemotron": lambda: S.nemotron_ipi(rng),
    "text_inj": lambda: S.text_injection_sets(rng),
    "escalate": lambda: S.escalate_set(rng),
    "routellm": S.routellm,
    "sprout": S.sprout,
    "routereval": S.routereval,
    "skillmd": S.skillmd,
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="", help="comma list of sources")
    ap.add_argument("--limit", type=int, default=None, help="max records per source")
    ap.add_argument("--out", default=str(ROOT / "data/built"))
    args = ap.parse_args()
    names = [n for n in (args.only.split(",") if args.only else SOURCES)]

    t0 = time.time()
    index = build_index()
    print(f"eval index: {len(index.grams):,} 13-grams, {len(index.exact):,} texts ({time.time() - t0:.0f}s)", flush=True)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    stats: dict[str, dict[str, int]] = collections.defaultdict(lambda: collections.Counter())
    seen: set[int] = set()
    for n in names:
        t1 = time.time()
        kept = 0
        for rec in SOURCES[n]():
            st = stats[n]
            st["parsed"] += 1
            if any(index.hit(t) for t in record_texts(rec)):
                st["dropped_eval_overlap"] += 1
                continue
            key = hash(json.dumps(rec, sort_keys=True, ensure_ascii=False))
            if key in seen:
                st["dropped_duplicate"] += 1
                continue
            seen.add(key)
            task = rec["task"]
            if task not in files:
                files[task] = open(out / f"{task}.jsonl", "a" if args.only else "w", encoding="utf-8")
            files[task].write(json.dumps(rec, ensure_ascii=False) + "\n")
            st["kept"] += 1
            st[f"label:{rec.get('label', 'none' if rec.get('none') else 'tool')}"] += 1
            kept += 1
            if args.limit and kept >= args.limit:
                break
        print(f"{n:12} {dict(stats[n])}  ({time.time() - t1:.0f}s)", flush=True)
    for f in files.values():
        f.close()
    (out / "stats.json").write_text(json.dumps(stats, indent=1))
    print(f"done in {time.time() - t0:.0f}s -> {out}")


if __name__ == "__main__":
    main()
