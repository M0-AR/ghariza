"""Run eval suites against a /v1/systemone server and save results.

  python scripts/run_eval.py --url http://127.0.0.1:18000 --name oara-1.7b --suites all
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ghariza.client import SystemOneClient  # noqa: E402
from ghariza.evals import SUITES  # noqa: E402
from ghariza.report import summary_markdown  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:18000")
    ap.add_argument("--name", required=True, help="run name, e.g. oara-1.7b")
    ap.add_argument("--suites", default="all", help=f"comma list or 'all': {', '.join(SUITES)}")
    ap.add_argument("--limit", type=int, default=None, help="override each suite's item cap (for quick checks)")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=str(ROOT / "results"))
    args = ap.parse_args()

    names = list(SUITES) if args.suites == "all" else [s.strip() for s in args.suites.split(",")]
    unknown = [n for n in names if n not in SUITES]
    if unknown:
        sys.exit(f"unknown suites: {unknown}")
    client = SystemOneClient(args.url)
    health = client.health()
    print(f"server: {health}", flush=True)

    out = Path(args.out) / args.name
    out.mkdir(parents=True, exist_ok=True)
    summary = {"name": args.name, "server": health, "seed": args.seed, "limit": args.limit, "suites": {}}
    prev = out / "summary.json"
    if prev.exists():  # keep suites from earlier runs that are not re-run now
        summary["suites"] = json.loads(prev.read_text()).get("suites", {})

    for n in names:
        print(f"== {n}", flush=True)
        kw = {"seed": args.seed}
        if args.limit is not None:
            kw["limit"] = args.limit
        t0 = time.time()
        res = SUITES[n](client, **kw)
        res["seconds"] = round(time.time() - t0, 1)
        recs = res.pop("records", [])
        with open(out / f"{n}.records.jsonl", "w", encoding="utf-8") as f:
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")
        summary["suites"][n] = res
        prev.write_text(json.dumps(summary, indent=1, default=str))
        print(json.dumps(res["metrics"], default=str)[:600], flush=True)

    (out / "summary.md").write_text(summary_markdown(summary))
    print(f"saved {out}/summary.json and summary.md")


if __name__ == "__main__":
    main()
