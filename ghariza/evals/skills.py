"""Skill surfacing: SkillRouter-Eval-Core (87 real tasks, large skill catalog) and agent-skill-routing
(46 hand-labelled prompts over 14 skills each, including prompts that need no skill)."""
from __future__ import annotations

import gzip
import json
import random
from typing import Any

from ..client import NONE_KEY, SystemOneClient
from ..metrics import ndcg_at_k, recall_at_k
from .common import DATA, avg, latency, progress, rank_list, rate, read_jsonl, unique_keys

SKILLROUTER = DATA / "eval/skills/pipizhao__SkillRouter-Eval-Core"
ASR = DATA / "eval/skills/alex7604__agent-skill-routing/data"
NONE_SKILL = "No specialized skill is needed for this request."


def _catalog(split: str, size: int, seed: int) -> list[dict[str, str]]:
    """One fixed catalog: every gold and distractor skill plus seeded random pool skills up to `size`."""
    keep, pool = [], []
    for f in sorted((SKILLROUTER / split).glob("*.jsonl.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for line in fh:
                j = json.loads(line)
                rec = {"id": j["skill_id"], "name": j.get("name") or j["skill_id"], "desc": (j.get("description") or "")[:400]}
                (pool if j["source"] == "pool" else keep).append(rec)
    rng = random.Random(seed)
    cat = keep + rng.sample(pool, max(0, min(len(pool), size - len(keep))))
    rng.shuffle(cat)
    return cat


def skillrouter(client: SystemOneClient, limit: int | None = None, seed: int = 0, split: str = "hard",
                size: int = 2000) -> dict[str, Any]:
    tasks = read_jsonl(SKILLROUTER / "tasks.jsonl")
    rel = json.loads((SKILLROUTER / "relevance.json").read_text(encoding="utf-8"))
    cat = _catalog(split, size, seed)
    keys = unique_keys(s["name"] for s in cat)
    key_to_id = {k: s["id"] for k, s in zip(keys, cat)}
    options = {k: s["desc"] for k, s in zip(keys, cat)}
    in_cat = set(key_to_id.values())
    if limit:
        tasks = tasks[:limit]
    m = {"ndcg@10": [], "r@1": [], "r@5": [], "r@10": []}
    replies, recs = [], []
    for t in progress(tasks, f"skillrouter/{split}", every=20):
        gold = [g for g in rel[t["task_id"]]["core_gt_ids"] if g in in_cat]
        if not gold:
            continue
        probs, _, rep = client.choose({"user_request": t["instruction_text"]}, options, "skill")
        replies.append(rep)
        r_ids = [key_to_id[k] for k in rank_list(probs) if k in key_to_id]
        gains = {g: 1.0 for g in gold}
        m["ndcg@10"].append(ndcg_at_k(r_ids, gains, 10))
        m["r@1"].append(float(bool(r_ids) and r_ids[0] in gains))
        m["r@5"].append(recall_at_k(r_ids, gold, 5))
        m["r@10"].append(recall_at_k(r_ids, gold, 10))
        recs.append({"id": t["task_id"], "gold": gold, "top5": r_ids[:5]})
    return {
        "metrics": {k: avg(v) for k, v in m.items()} | {"catalog_size": len(cat)},
        "latency": latency(replies),
        "records": recs,
    }


def skill_routing_small(client: SystemOneClient, limit: int | None = None, seed: int = 0) -> dict[str, Any]:
    skills = read_jsonl(ASR / "skills.jsonl")
    cases = read_jsonl(ASR / "cases.jsonl")
    by_probe: dict[str, dict[str, str]] = {}
    for s in skills:
        by_probe.setdefault(s["probe"], {})[s["name"]] = s["description"][:400]
    hit, abstain_ok, false_abstain, recs, replies = [], [], [], [], []
    for c in progress(cases, "skill_routing_small"):
        opts = {NONE_KEY: NONE_SKILL, **by_probe[c["probe"]]}
        probs, choice, rep = client.choose({"user_request": c["prompt"]}, opts, "skill")
        replies.append(rep)
        if c.get("no_skill_at_all") or not c.get("must_load"):
            abstain_ok.append(choice == NONE_KEY)
            ok = choice == NONE_KEY
        else:
            ok = choice in c["must_load"]
            hit.append(ok)
            false_abstain.append(choice == NONE_KEY)
        recs.append({"id": c["case_id"], "probe": c["probe"], "want": c.get("must_load"), "choice": choice, "ok": ok})
    return {
        "metrics": {"r@1_with_none": rate(hit), "abstain_when_none": rate(abstain_ok), "false_abstain": rate(false_abstain)},
        "latency": latency(replies),
        "records": recs,
    }


SUITES = {
    "skillrouter_hard": lambda c, **kw: skillrouter(c, split="hard", **kw),
    "skillrouter_easy": lambda c, **kw: skillrouter(c, split="easy", **kw),
    "skill_routing_small": skill_routing_small,
}
