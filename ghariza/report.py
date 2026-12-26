"""Markdown tables for one run, and for comparing two runs metric by metric."""
from __future__ import annotations

from typing import Any

LOWER_IS_BETTER = {"false_abstain", "ece"}


def flatten(summary: dict[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    """{(suite, metric): {"value", "ci95"?, "n"?}} from a summary.json."""
    rows = {}
    for suite, res in summary.get("suites", {}).items():
        def walk(prefix: str, m: Any) -> None:
            if isinstance(m, dict) and "value" in m:
                rows[(suite, prefix)] = m
            elif isinstance(m, dict):
                for k, v in m.items():
                    walk(f"{prefix}.{k}" if prefix else k, v)
            elif isinstance(m, (int, float)) and m is not None:
                rows[(suite, prefix)] = {"value": m}
        walk("", res.get("metrics", {}))
    return rows


def _fmt(m: dict[str, Any] | None) -> str:
    if not m or m.get("value") is None:
        return "–"
    v = m["value"]
    if isinstance(v, float) and v != v:
        return "n/a"
    s = f"{v:.3f}" if isinstance(v, float) else str(v)
    if "ci95" in m:
        s += f" [{m['ci95'][0]:.3f}, {m['ci95'][1]:.3f}]"
    return s


def summary_markdown(summary: dict[str, Any]) -> str:
    lines = [f"# Eval: {summary['name']}", "", f"Server: `{summary.get('server')}`  seed={summary.get('seed')}", "",
             "| Suite | Metric | Value [95% CI] | n |", "|---|---|---|---|"]
    for (suite, metric), m in flatten(summary).items():
        lines.append(f"| {suite} | {metric} | {_fmt(m)} | {m.get('n', '')} |")
    lines += ["", "| Suite | client p50 ms | client p95 ms | server p50 ms | seconds |", "|---|---|---|---|---|"]
    for suite, res in summary.get("suites", {}).items():
        lat = res.get("latency", {})
        sp = lat.get("server_p50_ms")
        lines.append(f"| {suite} | {lat.get('client_p50_ms', 0):.1f} | {lat.get('client_p95_ms', 0):.1f} | "
                     f"{'' if sp is None else f'{sp:.1f}'} | {res.get('seconds', '')} |")
    return "\n".join(lines) + "\n"


def compare_markdown(a: dict[str, Any], b: dict[str, Any]) -> str:
    """B against A. 'clear' means the 95% intervals do not overlap."""
    fa, fb = flatten(a), flatten(b)
    lines = [f"# {b['name']} vs {a['name']}", "",
             "Delta is B − A. A ✅ marks B clearly better, ❌ clearly worse (95% intervals do not overlap).", "",
             f"| Suite | Metric | {a['name']} | {b['name']} | Delta | |", "|---|---|---|---|---|---|"]
    wins = losses = 0
    for key in [k for k in fa if k in fb]:
        ma, mb = fa[key], fb[key]
        va, vb = ma.get("value"), mb.get("value")
        if not isinstance(va, (int, float)) or not isinstance(vb, (int, float)) or va != va or vb != vb:
            continue
        d = vb - va
        better = d < 0 if key[1].split(".")[-1] in LOWER_IS_BETTER else d > 0
        mark = ""
        if "ci95" in ma and "ci95" in mb:
            sep = mb["ci95"][0] > ma["ci95"][1] or mb["ci95"][1] < ma["ci95"][0]
            if sep:
                mark = "✅" if better else "❌"
                wins += better
                losses += not better
        lines.append(f"| {key[0]} | {key[1]} | {_fmt(ma)} | {_fmt(mb)} | {d:+.3f} | {mark} |")
    lines += ["", f"Clear wins: {wins}, clear losses: {losses}."]
    return "\n".join(lines) + "\n"
