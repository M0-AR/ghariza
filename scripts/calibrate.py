"""Pick the reranker's __none__ cut-off on OUR held-out training split (never on eval data).

For each held-out tool example, the server pipeline gives max P(fits) over the offered tools.
"No tool" examples should land below the cut-off and real-tool examples above it; we choose the
cut-off with the best balanced accuracy and write it to CKPT/calib.json, which the server reads.

python3 scripts/calibrate.py --ckpt runs/v3/final --n 1500
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import torch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ghariza.data.loader import Sampler  # noqa: E402
from ghariza.model import NONE_KEY  # noqa: E402
from ghariza.serve import Engine  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--n", type=int, default=1500)
    ap.add_argument("--drop_src", default="", help="same as train.py --drop_src")
    a = ap.parse_args()
    eng = Engine(a.ckpt)
    drop = {x: 0.0 for x in a.drop_src.split(",") if x}
    dev_none = Sampler(ROOT / "data/built/tool.jsonl", {"none": 1.0}, holdout=0.01, split="dev", seed=7, src_boost=drop)
    dev_tool = Sampler(ROOT / "data/built/tool.jsonl", {"tool": 1.0}, holdout=0.01, split="dev", seed=8, src_boost=drop)
    rows = []  # (max_rel, is_none_example, k bucket)
    with torch.inference_mode():
        for smp, is_none in ((dev_none, True), (dev_tool, False)):
            for r in smp.batch(a.n // 2):
                crit = {NONE_KEY: "none"} | {t["name"]: t["desc"] for t in r["tools"]}
                if len(crit) < 2:
                    continue
                st = {"user_request": r["query"], "prior_turns": r.get("prior") or []}
                eng.choose("tool", st, crit)
                rows.append((eng.last_max_rel, is_none, k_bucket(len(crit) - 1)))
    best = _best(rows)
    out = {"none_cut": best[0], "balanced_acc": round(best[1], 4), "n": len(rows), "acc_at_0.5": round(_bal(rows, 0.5), 4)}
    # pool-size-aware cut-offs (ADAPT, 2026): the best option's score grows with the number of options offered
    by_k = {}
    for b in ("1", "2", "3", "5"):
        sub = [r for r in rows if r[2] == b]
        if sum(r[1] for r in sub) >= 30 and sum(not r[1] for r in sub) >= 30:
            c, acc = _best(sub)
            by_k[b] = c
            out[f"balanced_acc_k{b}"] = round(acc, 4)
    out["none_cut_by_k"] = by_k
    out["balanced_acc_by_k"] = round(_bal_by_k(rows, by_k, best[0]), 4)
    (Path(a.ckpt) / "calib.json").write_text(json.dumps(out, indent=1))
    print(out)


def k_bucket(k: int) -> str:
    """Number of real options offered -> bucket "1", "2", "3" (3-4) or "5" (5+)."""
    return "1" if k <= 1 else "2" if k == 2 else "3" if k <= 4 else "5"


def _best(rows) -> tuple[float, float]:
    """Cut-off with the best balanced accuracy; on a plateau of equal scores take its middle, not its edge."""
    scores = [(c / 100, _bal(rows, c / 100)) for c in range(5, 100)]
    top = max(a for _, a in scores)
    tied = [c for c, a in scores if a >= top - 1e-9]
    return tied[len(tied) // 2], top


def _bal(rows, cut: float) -> float:
    return _bal_by_k(rows, {}, cut)


def _bal_by_k(rows, by_k: dict[str, float], default: float) -> float:
    n_ok = sum(1 for m, z, b in rows if z and m < by_k.get(b, default))
    t_ok = sum(1 for m, z, b in rows if not z and m >= by_k.get(b, default))
    nz = sum(1 for r in rows if r[1]) or 1
    nt = sum(1 for r in rows if not r[1]) or 1
    return 0.5 * (n_ok / nz + t_ok / nt)


if __name__ == "__main__":
    main()
