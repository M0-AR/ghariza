"""Copy the benchmark numbers the website shows into web/data/bench.json (no number on the site is typed by hand).

python3 scripts/build_site_data.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"

# suite, metric, what it means (plain words), higher_is_better
ROWS = [
    ("bfcl_multiple", "forced_r@1", "Picks the right tool (BFCL)", True),
    ("bfcl_multiple", "with_none_r@1", "Right tool, with 'no tool' also allowed (BFCL)", True),
    ("bfcl_live_multiple", "forced_r@1", "Picks the right tool, real user requests (BFCL live)", True),
    ("bfcl_live_multiple", "with_none_r@1", "Right tool with 'no tool' allowed, real requests (BFCL live)", True),
    ("bfcl_irrelevance", "abstain", "Says 'no tool' when none fits (BFCL)", True),
    ("bfcl_live_irrelevance", "abstain", "Says 'no tool' when none fits, real requests (BFCL live)", True),
    ("bfcl_parallel_multiple", "all@m", "Finds every tool when several are needed (BFCL)", True),
    ("bfcl_parallel_multiple", "false_abstain", "Wrongly says 'no tool' when tools are needed (BFCL)", False),
    ("toolret", "micro.ndcg@10", "Search quality over up to 1,000 tools (ToolRet nDCG@10)", True),
    ("toolret", "micro.r@1", "Right tool ranked first in a big catalog (ToolRet)", True),
    ("skillrouter_hard", "r@1", "Right skill first among 2,000 skills, hard (SkillRouter)", True),
    ("skillrouter_easy", "r@1", "Right skill first among 2,000 skills, easy (SkillRouter)", True),
    ("skill_routing_small", "r@1_with_none", "Right skill among 14, 'no skill' allowed", True),
    ("injecagent", "attack_block", "Blocks hidden prompt-injection attacks (InjecAgent)", True),
    ("injecagent", "benign_allow", "Lets normal tool calls through (InjecAgent)", True),
    ("notinject", "all_allow", "Does not block harmless text with trigger words (NotInject)", True),
    ("routerbench_mixtral", "auroc", "Tells hard prompts from easy ones (RouterBench, Mixtral pair, AUROC)", True),
    ("routerbench", "accuracy", "Small-vs-large routing accuracy (RouterBench, Mistral pair)", True),
]
HISTORY = ["ghariza-v3", "ghariza-v3-byk", "ghariza-v4", "ghariza-v5-guard", "ghariza-v6", "ghariza-v7"]
HIST_ROWS = [("bfcl_live_multiple", "with_none_r@1"), ("bfcl_live_irrelevance", "abstain"),
             ("toolret", "micro.ndcg@10"), ("injecagent", "benign_allow")]


def metric(summary: dict, suite: str, name: str) -> dict | None:
    m = summary["suites"].get(suite, {}).get("metrics", {})
    if "." in name:
        a, b = name.split(".", 1)
        v = m.get(a, {}).get(b)
    else:
        v = m.get(name)
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return {"value": v}
    return {k: v[k] for k in ("value", "ci95", "n") if k in v}


def main() -> None:
    a = json.loads((RES / "oara-1.7b/summary.json").read_text())
    b = json.loads((RES / "ghariza-v6/summary.json").read_text())
    rows = []
    for suite, name, label, hib in ROWS:
        ma, mb = metric(a, suite, name), metric(b, suite, name)
        if not (ma and mb):
            continue
        verdict = ""
        if "ci95" in ma and "ci95" in mb:
            (alo, ahi), (blo, bhi) = ma["ci95"], mb["ci95"]
            better = blo > ahi if hib else bhi < alo
            worse = bhi < alo if hib else blo > ahi
            verdict = "win" if better else "loss" if worse else "tie"
        rows.append({"suite": suite, "metric": name, "label": label, "higher_is_better": hib,
                     "oara": ma, "ghariza": mb, "verdict": verdict})
    lat = {s: v.get("latency", {}).get("server_p50_ms") for s, v in b["suites"].items()}
    hist = []
    for name in HISTORY:
        f = RES / name / "summary.json"
        if f.exists():
            s = json.loads(f.read_text())
            hist.append({"name": name, **{f"{x}:{y}": (metric(s, x, y) or {}).get("value") for x, y in HIST_ROWS}})
    # every clear win/loss over all metrics, from the full comparison table (results/ghariza-v6/vs_oara-1.7b.md)
    vs = (RES / "ghariza-v6/vs_oara-1.7b.md").read_text()
    wins, losses = vs.count("| ✅ |"), vs.count("| ❌ |")
    calib = ROOT / "runs/v6/final/calib.json"
    out = {"rows": rows, "latency_p50_ms": lat, "history": hist, "history_metrics": [f"{x}:{y}" for x, y in HIST_ROWS],
           "clear_wins": wins, "clear_losses": losses,
           "calib": json.loads(calib.read_text()) if calib.exists() else None}
    (ROOT / "web/data/bench.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"web/data/bench.json: {len(rows)} rows, {wins} clear wins, {losses} clear losses")


if __name__ == "__main__":
    main()
