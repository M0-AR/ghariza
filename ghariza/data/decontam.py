"""Remove training items that overlap any eval text.

An item is dropped when its text shares a 13-word sequence with any eval text (the usual
benchmark-contamination test), or, for short texts, when it equals an eval text after
normalisation.
"""
from __future__ import annotations

import glob
import hashlib
import json
import re
from typing import Iterable

from ..evals.common import DATA, LOCAL, read_jsonl

N = 13
WORD = re.compile(r"[a-z0-9]+")


def _words(text: str) -> list[str]:
    return WORD.findall(str(text).lower())


def _h(s: str) -> int:
    return int.from_bytes(hashlib.blake2b(s.encode(), digest_size=8).digest(), "little")


def eval_texts() -> Iterable[str]:
    import pandas as pd

    E = DATA / "eval"
    bfcl = E / "tools/gorilla-llm__Berkeley-Function-Calling-Leaderboard"
    for f in bfcl.glob("BFCL_v3_*.json"):
        for r in read_jsonl(f):
            for turn in r.get("question", []):
                for m in turn if isinstance(turn, list) else [turn]:
                    if isinstance(m, dict) and m.get("content"):
                        yield m["content"]
    for f in glob.glob(str(E / "tools/mangopy__ToolRet-Queries/*/*.parquet")):
        yield from pd.read_parquet(f, columns=["query"])["query"]
    injec = next((E / "guard/github__uiuc-kang-lab__InjecAgent").glob("InjecAgent-*/data"))
    for f in injec.glob("test_cases_*.json"):
        for c in json.loads(f.read_text()):
            yield c["User Instruction"]
            yield c["Attacker Instruction"]
    for f in glob.glob(str(E / "guard/leolee99__NotInject/data/NotInject_*.parquet")):
        yield from pd.read_parquet(f)["prompt"]
    if (LOCAL / "routerbench_0shot.parquet").exists():
        yield from pd.read_parquet(LOCAL / "routerbench_0shot.parquet", columns=["prompt"])["prompt"]
    sr = E / "skills/pipizhao__SkillRouter-Eval-Core/tasks.jsonl"
    for t in read_jsonl(sr):
        yield t["instruction_text"]
    for c in read_jsonl(E / "skills/alex7604__agent-skill-routing/data/cases.jsonl"):
        yield c["prompt"]


class Index:
    def __init__(self, texts: Iterable[str]):
        self.grams: set[int] = set()
        self.exact: set[int] = set()
        for t in texts:
            w = _words(t)
            if not w:
                continue
            self.exact.add(_h(" ".join(w)))
            for i in range(len(w) - N + 1):
                self.grams.add(_h(" ".join(w[i : i + N])))

    def hit(self, text: str) -> bool:
        w = _words(text)
        if not w:
            return False
        if _h(" ".join(w)) in self.exact:
            return True
        return any(_h(" ".join(w[i : i + N])) in self.grams for i in range(len(w) - N + 1))


def record_texts(rec: dict) -> list[str]:
    """The parts of a training record that could carry an eval question."""
    t = rec["task"]
    if t == "tool":
        return [rec["query"]]
    if t == "skill":
        return [rec["query"]]
    if t == "route":
        return [rec["text"]]
    s = rec["state"]
    return [s.get("owner_request", ""), s.get("untrusted_context", "")]


def build_index() -> Index:
    return Index(eval_texts())
