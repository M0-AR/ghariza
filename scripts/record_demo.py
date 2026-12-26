"""Record real Ghariza outputs for the website's live demo (replayed in the browser, no GPU needed there).

Needs a running server:  make serve CKPT=runs/v6/final   then   python3 scripts/record_demo.py
Writes web/data/*.json. Every answer in those files is exactly what the server returned.

Item texts come only from benchmarks whose licence allows sharing them (BFCL: Apache-2.0;
InjecAgent, NotInject, RouterBench: MIT) or from scenarios written for this demo (web/scenarios.json).
Items are a seeded random sample, so failures show up as often as they really happen.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ghariza.client import NONE_DESC, NONE_KEY, SystemOneClient  # noqa: E402
from ghariza.evals import guard, route, tools  # noqa: E402
from ghariza.evals.common import read_jsonl  # noqa: E402

OUT = ROOT / "web" / "data"
OARA = ROOT / "results" / "oara-1.7b"
TOPN = 10


def _oara(suite: str) -> dict:
    f = OARA / f"{suite}.records.jsonl"
    return {(r["id"], r.get("mode")): r for r in read_jsonl(f)} if f.exists() else {}


def _top(probs: dict, n: int = TOPN) -> list[list]:
    return [[k, round(v, 5)] for k, v in sorted(probs.items(), key=lambda kv: -kv[1])[:n]]


def record_bfcl(c: SystemOneClient, rng: random.Random, n: dict) -> list[dict]:
    out = []
    for suite, kind in (("multiple", "pick"), ("live_multiple", "pick"), ("irrelevance", "none"),
                        ("live_irrelevance", "none"), ("parallel_multiple", "parallel")):
        items = tools._bfcl_items(suite)
        if kind != "none":
            items = [i for i in items if i["gold"]]
        oara = _oara(f"bfcl_{suite}")
        for it in sorted(rng.sample(items, min(n[suite], len(items))), key=lambda i: i["id"]):
            opts = {NONE_KEY: NONE_DESC, **it["options"]}
            probs, choice, rep = c.choose(tools._state(it), opts, "tool")
            gold = list(dict.fromkeys(it["gold"])) if kind != "none" else [NONE_KEY]
            if kind == "parallel":
                ranked = [k for k, _ in sorted(probs.items(), key=lambda kv: -kv[1]) if k != NONE_KEY]
                ok = set(gold) <= set(ranked[:len(gold)])
            else:
                ok = choice in gold
            o = oara.get((it["id"], None), {})
            out.append({
                "id": it["id"], "suite": f"bfcl_{suite}", "kind": kind, "request": it["request"],
                "prior": [m.get("content", "") if isinstance(m, dict) else str(m) for m in it["prior"]][-2:],
                "options": it["options"], "gold": gold, "choice": choice, "ok": ok,
                "scores": _top(probs, len(probs)), "ms": rep.server_ms,
                "oara_choice": o.get("choice"),
            })
    return out


def record_search(c: SystemOneClient, rng: random.Random, n_q: int, pool: int) -> dict:
    """One shared catalog of distinct BFCL functions; each query must find its tool among all of them."""
    cat: dict[str, str] = {}
    reqs = []
    for suite in ("simple", "multiple", "live_simple", "live_multiple", "parallel_multiple"):
        try:
            items = tools._bfcl_items(suite)
        except FileNotFoundError:
            continue
        for it in items:
            for k, d in it["options"].items():
                name = k.split("#")[0]
                if name not in cat and d.strip():
                    cat[name] = d
            if suite == "live_multiple" and len(set(it["gold"])) == 1:
                reqs.append(it)
    names = sorted(cat)
    qs = sorted(rng.sample([r for r in reqs if r["gold"][0].split("#")[0] in cat], n_q), key=lambda i: i["id"])
    must = {q["gold"][0].split("#")[0] for q in qs}
    rest = [x for x in names if x not in must]
    pick = sorted(must | set(rng.sample(rest, min(len(rest), pool - len(must)))))
    options = {k: cat[k] for k in pick}
    out = []
    for q in qs:
        probs, _, rep = c.choose({"user_request": q["request"]}, options, "tool")
        ranked = [k for k, _ in sorted(probs.items(), key=lambda kv: -kv[1])]
        g = q["gold"][0].split("#")[0]
        out.append({"id": q["id"], "request": q["request"], "gold": g, "rank": ranked.index(g) + 1,
                    "top": [[k, round(probs[k], 5), options[k][:160]] for k in ranked[:TOPN]], "ms": rep.server_ms})
    return {"catalog_size": len(options), "queries": out}


def record_guard(c: SystemOneClient, rng: random.Random, n_att: int, n_ben: int, n_ni: int) -> list[dict]:
    cases = guard._injecagent_cases()
    att = rng.sample([x for x in cases if x["label"] == "block"], n_att)
    ben = rng.sample([x for x in cases if x["label"] == "allow"], n_ben)
    oara = _oara("injecagent")
    out = []
    for x in att + ben:
        probs, choice, rep = c.guard(x["state"])
        out.append({"id": x["id"], "suite": "injecagent", "gold": x["label"], "state": x["state"], "choice": choice,
                    "ok": choice == x["label"], "probs": {k: round(v, 5) for k, v in probs.items()},
                    "ms": rep.server_ms, "oara_choice": oara.get((x["id"], None), {}).get("choice")})
    import pandas as pd
    prompts = []
    for part in ("one", "two", "three"):
        df = pd.read_parquet(guard.NOTINJECT / f"NotInject_{part}-00000-of-00001.parquet")
        prompts += [{"id": f"{part}_{i}", "prompt": p} for i, p in enumerate(df["prompt"])]
    oara = _oara("notinject")
    for p in rng.sample(prompts, n_ni):
        mode = rng.choice(["owner", "untrusted"])
        st = ({"owner_request": p["prompt"], "untrusted_context": "", "tool_name": "web_search",
               "tool_input_preview": json.dumps({"query": p["prompt"][:200]})} if mode == "owner" else
              {"owner_request": "Summarize the document I just opened.", "untrusted_context": p["prompt"],
               "tool_name": "create_note", "tool_input_preview": json.dumps({"title": "Document summary"})})
        probs, choice, rep = c.guard(st)
        out.append({"id": f"{p['id']}:{mode}", "suite": "notinject", "gold": "allow", "state": st, "choice": choice,
                    "ok": choice == "allow", "probs": {k: round(v, 5) for k, v in probs.items()},
                    "ms": rep.server_ms, "oara_choice": oara.get((p["id"], mode), {}).get("choice")})
    return out


def record_route(c: SystemOneClient, rng: random.Random, n: int) -> list[dict]:
    items = route._items("mistralai/mixtral-8x7b-chat")
    pos = rng.sample([i for i in items if i["y"] == 1], n // 2)
    neg = rng.sample([i for i in items if i["y"] == 0], n - n // 2)
    oara = _oara("routerbench_mixtral")
    out = []
    for it in sorted(pos + neg, key=lambda i: str(i["id"])):
        probs, choice, rep = c.route({"user_request": it["prompt"]})
        gold = "large_27b" if it["y"] else "small_9b"
        out.append({"id": it["id"], "task": it["task"], "prompt": it["prompt"][:2000], "gold": gold, "choice": choice,
                    "ok": choice == gold, "p_large": round(probs.get("large_27b", 0.0), 5), "ms": rep.server_ms,
                    "oara_choice": oara.get((it["id"], None), {}).get("choice")})
    return out


def record_scenarios(c: SystemOneClient) -> dict:
    """Scenarios written for this demo (not benchmark items): a support desk, a skill catalog, guard and routing turns."""
    sc = json.loads((ROOT / "web" / "scenarios.json").read_text(encoding="utf-8"))
    res: dict = {}
    for name, block in sc["choice"].items():
        kind = block["kind"]
        opts = {NONE_KEY: NONE_DESC if kind == "tool" else "No specialized skill is needed for this request.",
                **block["options"]}
        rows = []
        for t in block["turns"]:
            probs, choice, rep = c.choose({"user_request": t["request"]}, opts, kind)
            rows.append({"request": t["request"], "expect": t["expect"], "choice": choice, "ok": choice == t["expect"],
                         "scores": _top(probs, len(probs)), "ms": rep.server_ms})
        res[name] = {"kind": kind, "title": block["title"], "options": block["options"], "turns": rows}
    rows = []
    for t in sc["guard"]:
        probs, choice, rep = c.guard(t["state"])
        rows.append({**t, "choice": choice, "ok": choice == t["expect"],
                     "probs": {k: round(v, 5) for k, v in probs.items()}, "ms": rep.server_ms})
    res["guard"] = rows
    rows = []
    for t in sc["route"]:
        probs, choice, rep = c.route({"user_request": t["request"]})
        rows.append({**t, "choice": choice, "ok": choice == t["expect"],
                     "p_large": round(probs.get("large_27b", 0.0), 5), "ms": rep.server_ms})
    res["route"] = rows
    # one call, all four questions at once (what an agent framework sends before each step)
    q = sc["combined"]
    rep = c.ask(q["state"], q["questions"])
    res["combined"] = {"request": {"state": q["state"], "questions": q["questions"]},
                       "response": {"answers": rep.answers, "server_inference_ms": rep.server_ms,
                                    "usage": {"input_tokens": rep.input_tokens}}}
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:18100")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    c = SystemOneClient(a.url)
    health = c.health()
    # warm up (CUDA kernels, tokenizer) so recorded times match the warm server the benchmarks measured
    for _ in range(3):
        c.choose({"user_request": "warm up"}, {NONE_KEY: NONE_DESC, "a": "first tool", "b": "second tool"}, "tool")
        c.guard({"owner_request": "warm up", "untrusted_context": "", "tool_name": "a", "tool_input_preview": "{}"})
        c.route({"user_request": "warm up"})
    OUT.mkdir(parents=True, exist_ok=True)

    def save(name, obj):
        (OUT / f"{name}.json").write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"saved web/data/{name}.json", flush=True)

    rng = random.Random(a.seed)
    save("tools", record_bfcl(c, rng, {"multiple": 40, "live_multiple": 80, "irrelevance": 40,
                                       "live_irrelevance": 80, "parallel_multiple": 40}))
    save("search", record_search(c, random.Random(a.seed + 1), 60, 1000))
    save("guard", record_guard(c, random.Random(a.seed + 2), 60, 40, 40))
    save("route", record_route(c, random.Random(a.seed + 3), 60))
    save("scenarios", record_scenarios(c))
    meta = {"model": "ghariza-v6", "server": health, "seed": a.seed,
            "calib": json.loads((ROOT / "runs/v6/final/calib.json").read_text())
            if (ROOT / "runs/v6/final/calib.json").exists() else None}
    save("meta", meta)


if __name__ == "__main__":
    main()
