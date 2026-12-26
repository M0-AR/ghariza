"""Ghariza /v1/systemone server (same request/response shape as the eval client expects).

python3 -m ghariza.serve --ckpt runs/pilot/final --port 18100
python3 -m ghariza.serve --ckpt weights/ghariza-v6 --device cpu   # no GPU: same answers, slower
"""
from __future__ import annotations

import argparse
import json
import math
import threading
import time
from collections import OrderedDict
from pathlib import Path
from typing import Any

import torch
import torch.nn.functional as F
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

from ghariza.model import GUARD_LABELS, NONE_KEY, Ghariza, guard_text, match_text, option_text, turn_text

MAX_TURN, MAX_OPT, MAX_GUARD, MAX_ROUTE, MAX_MATCH = 384, 128, 1024, 512, 512
ROUTE_KEYS = ("small_9b", "large_27b")


class Req(BaseModel):
    state: Any
    questions: dict[str, Any]


class Engine:
    def __init__(self, ckpt: str, cache_size: int = 200_000, rerank_k: int = 10, base: str | None = None,
                 device: str = "cuda"):
        self.device = device
        self.m = Ghariza.load(ckpt, base_dir=base, device=device)
        if device == "cpu":
            self.m.float()  # most CPUs have no fast bfloat16; fp32 gives the same decisions
        self.rerank_k = rerank_k if self.m.has_rel else 0
        calib = Path(ckpt) / "calib.json"  # written by scripts/calibrate.py from our own held-out data
        cal = json.loads(calib.read_text()) if calib.exists() else {}
        self.none_cut = cal.get("none_cut", 0.5)
        self.none_cut_by_k = cal.get("none_cut_by_k", {})  # pool-size-aware cut-offs; see scripts/calibrate.py
        self.last_max_rel = None
        self.lock = threading.Lock()
        self.cache: OrderedDict[tuple[str, str], torch.Tensor] = OrderedDict()
        self.cache_size = cache_size

    def _keys(self, kind: str, texts: list[str]) -> torch.Tensor:
        miss = [t for t in dict.fromkeys(texts) if (kind, t) not in self.cache]
        proj = self.m.tool_k if kind == "tool" else self.m.skill_k
        order = sorted(miss, key=len)
        for i in range(0, len(order), 64):
            chunk = order[i:i + 64]
            k = F.normalize(proj(self.m.encode(chunk, MAX_OPT)), dim=-1).half().cpu()
            for t, v in zip(chunk, k):
                self.cache[(kind, t)] = v
        for t in texts:
            self.cache.move_to_end((kind, t))
        while len(self.cache) > self.cache_size:
            self.cache.popitem(last=False)
        return torch.stack([self.cache[(kind, t)] for t in texts]).to(self.device).float()

    def choose(self, kind: str, state: Any, criteria: dict[str, str]) -> dict[str, Any]:
        qp, lt = (self.m.tool_q, self.m.log_t_tool) if kind == "tool" else (self.m.skill_q, self.m.log_t_skill)
        q = F.normalize(qp(self.m.encode([_turn(state)], MAX_TURN)), dim=-1)
        keys = list(criteria)
        k = self._keys(kind, [option_text(kind, key, str(criteria[key])[:400]) for key in keys])
        p = torch.softmax((q @ k.T)[0] * lt.exp().clamp(1.0, 100.0), dim=0).tolist()
        probs = dict(zip(keys, p))
        if self.rerank_k:
            probs = self._rerank(kind, state, criteria, probs)
        return {"choice": max(probs, key=probs.get), "probabilities": probs}

    def _rerank(self, kind: str, state: Any, criteria: dict[str, str], probs: dict[str, float]) -> dict[str, float]:
        """Top-k real options get P(fits) from the joint reranker; __none__ wins only if no option has P(fits) >= none_cut.
        Returned scores keep that order: top-k by P(fits), none at the cut-off, the rest below, by first-stage score."""
        ranked = sorted((k for k in probs if k != NONE_KEY), key=lambda k: -probs[k])
        top = ranked[: self.rerank_k]
        if not top:
            return probs
        req, prior = (state.get("user_request", ""), state.get("prior_turns")) if isinstance(state, dict) else (str(state), None)
        k = len(ranked)
        self.cut = self.none_cut_by_k.get("1" if k <= 1 else "2" if k == 2 else "3" if k <= 4 else "5", self.none_cut)
        texts = [match_text(kind, str(req), prior, key, str(criteria[key])[:400]) for key in top]
        if self.m.rerank_mode == "listwise":
            return self._rerank_list(kind, str(req), prior, texts, top, ranked, probs)
        rel = torch.sigmoid(self.m.rel_head(self.m.encode(texts, MAX_MATCH)).squeeze(-1)).tolist()
        out = {key: 1e-6 * probs[key] for key in ranked[self.rerank_k:]}
        out.update({key: max(r, 1e-5) for key, r in zip(top, rel)})
        self.last_max_rel = max(rel)
        if NONE_KEY in probs:
            out[NONE_KEY] = self.cut - 1e-9
        z = sum(out.values())
        return {k: v / z for k, v in out.items()}

    def _rerank_list(self, kind, req, prior, texts, top, ranked, probs):
        """Listwise reranker: softmax over [__none__] + top-k. The none logit is shifted by logit(none_cut), so
        __none__ wins iff sigmoid(best option logit - none logit) < none_cut (0.5 = plain argmax).
        last_max_rel = that sigmoid, the same scale scripts/calibrate.py tunes."""
        logit = self.m.rel_head(self.m.encode([match_text(kind, req, prior, NONE_KEY, "")] + texts, MAX_MATCH)).squeeze(-1).float()
        self.last_max_rel = torch.sigmoid(logit[1:].max() - logit[0]).item()
        if NONE_KEY not in probs:
            logit = logit[1:]
            keys = list(top)
        else:
            logit = logit.clone()
            logit[0] += math.log(self.cut / (1 - self.cut))
            keys = [NONE_KEY] + list(top)
        p = torch.softmax(logit, 0).tolist()
        out = {key: 1e-6 * probs[key] for key in ranked[self.rerank_k:]}
        out.update({k: max(v, 1e-7) for k, v in zip(keys, p)})
        z = sum(out.values())
        return {k: v / z for k, v in out.items()}

    def head(self, kind: str, state: Any, criteria: dict[str, str]) -> dict[str, Any]:
        if kind == "guard":
            st = state if isinstance(state, dict) else {"owner_request": str(state)}
            p = torch.softmax(self.m.guard_head(self.m.encode([guard_text(st)], MAX_GUARD))[0], 0).tolist()
            full = dict(zip(GUARD_LABELS, p))
        else:
            p = torch.softmax(self.m.route_head(self.m.encode([_turn(state)], MAX_ROUTE))[0], 0).tolist()
            full = dict(zip(ROUTE_KEYS, p))
        # only the labels the caller asked about, renormalized
        probs = {k: full[k] for k in criteria if k in full} or full
        z = sum(probs.values())
        probs = {k: v / z for k, v in probs.items()}
        return {"choice": max(probs, key=probs.get), "probabilities": probs}

    @torch.inference_mode()
    def answer(self, req: Req) -> dict[str, Any]:
        out = {}
        with self.lock:
            for name, q in req.questions.items():
                crit = q.get("criteria") or {}
                kind = _kind(name, crit)
                out[name] = self.head(kind, req.state, crit) if kind in ("guard", "route") else self.choose(kind, req.state, crit)
        return out


def _turn(state: Any) -> str:
    if isinstance(state, dict):
        return turn_text(str(state.get("user_request", "")), state.get("prior_turns"))
    return turn_text(str(state))


def _kind(name: str, crit: dict) -> str:
    keys = set(crit)
    if name in ("tool", "skill", "guard", "route"):
        return name
    if {"allow", "block"} <= keys:
        return "guard"
    if set(ROUTE_KEYS) <= keys:
        return "route"
    return "skill" if "skill" in name else "tool"


def make_app(engine: Engine) -> FastAPI:
    app = FastAPI(title="Ghariza")

    @app.get("/health")
    def health():
        return {"status": "ok", "model": "ghariza", "cuda": torch.cuda.is_available(), "device": engine.device}

    @app.post("/v1/systemone")
    def systemone(req: Req):
        t0 = time.perf_counter()
        answers = engine.answer(req)
        ms = (time.perf_counter() - t0) * 1000
        st = req.state if isinstance(req.state, str) else str(req.state)
        with engine.lock:  # the fast tokenizer is not safe to share between threads
            n_tok = len(engine.m.tok(st[:20000])["input_ids"])
        return {"answers": answers, "server_inference_ms": round(ms, 2), "usage": {"input_tokens": n_tok}}

    return app


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ckpt", required=True)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=18100)
    ap.add_argument("--rerank_k", type=int, default=10, help="0 = first stage only")
    ap.add_argument("--base", default=None, help="base model folder or Hugging Face id (default: the one in ghariza_config.json)")
    ap.add_argument("--device", choices=("cuda", "cpu"), default="cuda" if torch.cuda.is_available() else "cpu",
                    help="default: cuda when a GPU is available, else cpu (same answers, slower)")
    a = ap.parse_args()
    eng = Engine(a.ckpt, rerank_k=a.rerank_k, base=a.base, device=a.device)
    print(f"device: {a.device}, reranker: {'top-' + str(eng.rerank_k) if eng.rerank_k else 'off'}, none cut-off {eng.none_cut}, by pool size {eng.none_cut_by_k or '-'}", flush=True)
    print("READY", flush=True)
    uvicorn.run(make_app(eng), host=a.host, port=a.port, log_level="warning")


if __name__ == "__main__":
    main()
