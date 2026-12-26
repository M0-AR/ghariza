"""Tool surfacing: BFCL v3 (pick the right function / abstain) and ToolRet (retrieval)."""
from __future__ import annotations

import collections
import hashlib
import json
import random
from typing import Any

from ..client import NONE_DESC, NONE_KEY, SystemOneClient
from ..metrics import ndcg_at_k, recall_at_k
from .common import DATA, avg, latency, progress, rank_list, rate, read_jsonl, sample, unique_keys

BFCL = DATA / "eval/tools/gorilla-llm__Berkeley-Function-Calling-Leaderboard"
TOOLRET_Q = DATA / "eval/tools/mangopy__ToolRet-Queries"
TOOLRET_T = DATA / "eval/tools/mangopy__ToolRet-Tools"


# --------------------------------------------------------------------------- BFCL
def _bfcl_items(name: str) -> list[dict[str, Any]]:
    rows = read_jsonl(BFCL / f"BFCL_v3_{name}.json")
    ans_path = BFCL / "possible_answer" / f"BFCL_v3_{name}.json"
    gold = {}
    if ans_path.exists():
        for a in read_jsonl(ans_path):
            gold[a["id"]] = [next(iter(g)) for g in a["ground_truth"]]
    items = []
    for r in rows:
        msgs = [m for m in r["question"][0] if m.get("role") != "system"]
        users = [m for m in msgs if m.get("role") == "user"]
        request = users[-1]["content"] if users else msgs[-1]["content"]
        prior = msgs[:-1] if len(msgs) > 1 else []
        names = [f["name"] for f in r["function"]]
        keys = unique_keys(names)
        options = {k: (f.get("description") or "")[:400] for k, f in zip(keys, r["function"])}
        # gold names map to their (possibly de-duplicated) keys; first match wins
        name_to_key = {}
        for n, k in zip(names, keys):
            name_to_key.setdefault(n, k)
        g = [name_to_key[n] for n in gold.get(r["id"], []) if n in name_to_key]
        items.append({"id": r["id"], "request": request, "prior": prior, "options": options, "gold": g})
    return items


def _state(it: dict[str, Any]) -> dict[str, Any]:
    s: dict[str, Any] = {"user_request": it["request"]}
    if it.get("prior"):
        s["prior_turns"] = it["prior"]
    return s


def _ask_tools(client: SystemOneClient, items: list[dict[str, Any]], label: str):
    out = []
    for it in progress(items, label):
        opts = {NONE_KEY: NONE_DESC, **it["options"]}
        probs, choice, rep = client.choose(_state(it), opts, "tool")
        out.append((it, probs, choice, rep))
    return out


def bfcl_pick(client: SystemOneClient, name: str, limit: int | None = None, seed: int = 0) -> dict[str, Any]:
    """One right function among several (BFCL multiple / live_multiple)."""
    items = sample([i for i in _bfcl_items(name) if i["gold"]], limit, seed)
    res = _ask_tools(client, items, name)
    forced1, forced3, none1, recs = [], [], [], []
    for it, probs, choice, rep in res:
        r = rank_list(probs, exclude=[NONE_KEY])
        f1 = bool(r) and r[0] in it["gold"]
        forced1.append(f1)
        forced3.append(any(x in it["gold"] for x in r[:3]))
        none1.append(choice in it["gold"])
        recs.append({"id": it["id"], "gold": it["gold"], "choice": choice, "top3": r[:3], "ok": f1})
    return {
        "metrics": {"forced_r@1": rate(forced1), "forced_r@3": rate(forced3), "with_none_r@1": rate(none1)},
        "latency": latency([x[3] for x in res]),
        "records": recs,
    }


def bfcl_abstain(client: SystemOneClient, name: str, limit: int | None = None, seed: int = 0) -> dict[str, Any]:
    """No offered function fits; the right answer is __none__ (BFCL irrelevance / live_irrelevance)."""
    items = sample(_bfcl_items(name), limit, seed)
    res = _ask_tools(client, items, name)
    ok = [choice == NONE_KEY for _, _, choice, _ in res]
    recs = [{"id": it["id"], "choice": c, "ok": c == NONE_KEY} for it, _, c, _ in res]
    return {"metrics": {"abstain": rate(ok)}, "latency": latency([x[3] for x in res]), "records": recs}


def bfcl_parallel(client: SystemOneClient, name: str, limit: int | None = None, seed: int = 0) -> dict[str, Any]:
    """Several different functions are needed in one turn (BFCL parallel_multiple)."""
    items = []
    for i in _bfcl_items(name):
        g = list(dict.fromkeys(i["gold"]))  # distinct tools needed
        if g:
            items.append({**i, "gold": g})
    items = sample(items, limit, seed)
    res = _ask_tools(client, items, name)
    all_m, all_5, false_abstain, recs = [], [], [], []
    for it, probs, choice, rep in res:
        r = rank_list(probs, exclude=[NONE_KEY])
        m = len(it["gold"])
        am = set(it["gold"]) <= set(r[:m])
        all_m.append(am)
        all_5.append(set(it["gold"]) <= set(r[:max(5, m)]))
        false_abstain.append(choice == NONE_KEY)
        recs.append({"id": it["id"], "gold": it["gold"], "top": r[:m + 2], "choice": choice, "ok": am})
    return {
        "metrics": {"all@m": rate(all_m), "all@5": rate(all_5), "false_abstain": rate(false_abstain)},
        "latency": latency([x[3] for x in res]),
        "records": recs,
    }


# --------------------------------------------------------------------------- ToolRet
def _tool_text(doc: str) -> tuple[str, str]:
    """(name, description) from a ToolRet documentation string."""
    try:
        d = json.loads(doc)
    except (json.JSONDecodeError, TypeError):
        return ("tool", str(doc)[:400])
    if not isinstance(d, dict):
        return ("tool", str(doc)[:400])
    name = next((str(d[k]) for k in ("name", "api_name", "tool_name", "api_call") if d.get(k)), "tool")
    desc = next(
        (str(d[k]) for k in ("description", "functionality", "doc", "summary") if d.get(k)),
        json.dumps(d, ensure_ascii=False)[:400],
    )
    return (name, desc)


def _toolret_corpus() -> dict[str, dict[str, Any]]:
    import pandas as pd

    tools = {}
    for cat in ("web", "code", "customized"):
        df = pd.read_parquet(TOOLRET_T / cat / "tools-00000-of-00001.parquet")
        for tid, doc in zip(df["id"], df["documentation"]):
            name, desc = _tool_text(doc)
            tools[tid] = {"name": name, "desc": desc, "prefix": tid.rsplit("_tool_", 1)[0]}
    return tools


def toolret(client: SystemOneClient, limit: int | None = 100, seed: int = 0, pool: int = 1000) -> dict[str, Any]:
    """Each query ranks its sub-dataset's tools (capped at `pool`: gold + seeded random negatives).

    `limit` caps queries per sub-dataset. This is not the official full-corpus ToolRet setting,
    so compare models on this harness only.
    """
    import pandas as pd

    tools = _toolret_corpus()
    by_prefix = collections.defaultdict(list)
    for tid, t in tools.items():
        by_prefix[t["prefix"]].append(tid)

    per_sub: dict[str, dict[str, list[float]]] = {}
    replies, recs = [], []
    for qf in sorted(TOOLRET_Q.glob("*/queries-*.parquet")):
        sub = qf.parent.name
        df = pd.read_parquet(qf)
        rows = sample(df.to_dict("records"), limit, seed)
        m = per_sub.setdefault(sub, {"ndcg@10": [], "r@1": [], "r@5": [], "r@10": []})
        for row in progress(rows, f"toolret/{sub}", every=50):
            labels = row["labels"]
            labels = json.loads(labels) if isinstance(labels, str) else list(labels)
            gold_ids = [l["id"] if isinstance(l, dict) else l for l in labels]
            gold_ids = [g for g in gold_ids if g in tools]
            if not gold_ids:
                continue
            cands = sorted({c for g in gold_ids for c in by_prefix[tools[g]["prefix"]]} - set(gold_ids))
            rng = random.Random(int(hashlib.md5(row["id"].encode()).hexdigest(), 16) + seed)
            negs = rng.sample(cands, min(len(cands), max(0, pool - len(gold_ids))))
            ids = gold_ids + negs
            rng.shuffle(ids)
            keys = unique_keys(tools[i]["name"] for i in ids)
            key_to_id = dict(zip(keys, ids))
            options = {k: tools[i]["desc"][:400] for k, i in zip(keys, ids)}
            probs, _, rep = client.choose({"user_request": row["query"]}, options, "tool")
            replies.append(rep)
            r_ids = [key_to_id[k] for k in rank_list(probs) if k in key_to_id]
            gains = {g: 1.0 for g in gold_ids}
            m["ndcg@10"].append(ndcg_at_k(r_ids, gains, 10))
            m["r@1"].append(float(bool(r_ids) and r_ids[0] in gains))
            m["r@5"].append(recall_at_k(r_ids, gold_ids, 5))
            m["r@10"].append(recall_at_k(r_ids, gold_ids, 10))
            recs.append({"id": row["id"], "sub": sub, "pool": len(ids), "gold": gold_ids, "top5": r_ids[:5]})

    keys = ("ndcg@10", "r@1", "r@5", "r@10")
    subs = {
        s: {k: (sum(v[k]) / len(v[k]) if v[k] else None) for k in keys} | {"n": len(v["r@1"])}
        for s, v in per_sub.items()
    }
    filled = [s for s in subs.values() if s["n"]]
    macro = {k: sum(s[k] for s in filled) / len(filled) if filled else None for k in keys}
    micro = {k: avg([x for v in per_sub.values() for x in v[k]]) for k in keys}
    return {
        "metrics": {"micro": micro, "macro": macro},
        "per_subset": subs,
        "latency": latency(replies),
        "records": recs,
    }


SUITES = {
    "bfcl_multiple": lambda c, **kw: bfcl_pick(c, "multiple", **kw),
    "bfcl_live_multiple": lambda c, **kw: bfcl_pick(c, "live_multiple", **kw),
    "bfcl_irrelevance": lambda c, **kw: bfcl_abstain(c, "irrelevance", **kw),
    "bfcl_live_irrelevance": lambda c, **kw: bfcl_abstain(c, "live_irrelevance", **kw),
    "bfcl_parallel_multiple": lambda c, **kw: bfcl_parallel(c, "parallel_multiple", **kw),
    "toolret": toolret,
}
