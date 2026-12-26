"""Multi-task training of Ghariza on data/built/*.jsonl.

Each optimizer step runs one micro-batch per task (tool twice), backward after each so only one graph lives at a time.
Run RAM-capped:  systemd-run --user --scope -p MemoryMax=12G python3 scripts/train.py --steps 400 --out runs/pilot
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
import time
from pathlib import Path

import torch
import torch.nn.functional as F

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ghariza.data.loader import Sampler  # noqa: E402
from ghariza.model import GUARD_LABELS, NONE_KEY, Ghariza, guard_text, match_text, option_text, turn_text  # noqa: E402

MAX_TURN, MAX_OPT, MAX_GUARD, MAX_ROUTE, MAX_MATCH = 384, 128, 1024, 512, 512
HIDDEN_W = 0.25  # weight of the hidden-gold (__none__ calibration) loss


def multi_pos_loss(s: torch.Tensor, pos: torch.Tensor) -> torch.Tensor:
    """Each positive against all negatives of its row: mean softplus(lse(neg) - s_pos)."""
    neg = s.masked_fill(pos, float("-inf"))
    lse_neg = torch.logsumexp(neg, dim=1, keepdim=True)
    return F.softplus(lse_neg - s)[pos].mean()


def hidden_gold_loss(s: torch.Tensor, pos: torch.Tensor) -> torch.Tensor:
    """Rows that have a real answer: hide the answer columns; __none__ (column 0) must then win.
    Together with the main loss this teaches  gold > __none__ > everything else."""
    rows = ~pos[:, 0]
    if not rows.any():
        return s.sum() * 0
    masked = s[rows].masked_fill(pos[rows], float("-inf"))
    return F.cross_entropy(masked, torch.zeros(int(rows.sum()), dtype=torch.long, device=s.device))


def tool_batch(model: Ghariza, recs: list[dict], max_neg: int, rng: random.Random):
    opts: dict[str, int] = {option_text("tool", NONE_KEY, ""): 0}
    rows = []
    for r in recs:
        gold = set(r["gold"])
        tools = r["tools"]
        pos_t = [t for t in tools if t["name"] in gold]
        neg_t = [t for t in tools if t["name"] not in gold]
        rng.shuffle(neg_t)
        row = []
        for t in pos_t + neg_t[:max_neg]:
            txt = option_text("tool", t["name"], t["desc"])
            j = opts.setdefault(txt, len(opts))
            if t["name"] in gold:
                row.append(j)
        rows.append(row if row else [0])  # no gold -> __none__
    q = model.encode([turn_text(r["query"], r.get("prior")) for r in recs], MAX_TURN)
    k = model.encode(list(opts), MAX_OPT)
    s = model.scores(q, k, "tool")
    pos = torch.zeros_like(s, dtype=torch.bool)
    for i, row in enumerate(rows):
        pos[i, row] = True
    cf = hidden_gold_loss(s, pos)
    loss = multi_pos_loss(s, pos) + HIDDEN_W * cf
    acc = (pos[torch.arange(len(rows)), s.argmax(1)]).float().mean()
    return loss, {"tool_acc": acc.item(), "tool_cf": cf.item()}


def skill_batch(model: Ghariza, recs: list[dict], none_queries: list[str]):
    names = [option_text("skill", NONE_KEY, "")]
    for r in recs:
        names.append(option_text("skill", r["pos"]["name"], r["pos"]["desc"]))
    texts = [turn_text(r["query"]) for r in recs] + [turn_text(q) for q in none_queries]
    q = model.encode(texts, MAX_TURN)
    k = model.encode(names, MAX_OPT)
    s = model.scores(q, k, "skill")
    target = torch.tensor(list(range(1, len(recs) + 1)) + [0] * len(none_queries), device=s.device)
    # identical skill texts in one batch would be false negatives: mask the duplicates
    seen: dict[str, int] = {}
    dup = torch.zeros(len(names), dtype=torch.bool, device=s.device)
    for j, n in enumerate(names):
        if n in seen:
            dup[j] = True
            target[target == j] = seen[n]
        else:
            seen[n] = j
    s = s.masked_fill(dup[None, :], float("-inf"))
    pos = F.one_hot(target, len(names)).bool()
    cf = hidden_gold_loss(s, pos)
    loss = F.cross_entropy(s, target) + HIDDEN_W * cf
    return loss, {"skill_acc": (s.argmax(1) == target).float().mean().item(), "skill_cf": cf.item()}


def rerank_batch(model: Ghariza, tool_recs: list[dict], skill_recs: list[dict], none_queries: list[str],
                 n_neg: int, rng: random.Random):
    """Reranker: (request, one option) -> fits / does not fit. Tool negatives come from the example's own
    tool list (usually similar tools); skill negatives are other examples' skills; no-tool requests give only negatives."""
    texts, y = [], []
    for r in tool_recs:
        gold = set(r["gold"])
        pos = [t for t in r["tools"] if t["name"] in gold][:2]
        neg = [t for t in r["tools"] if t["name"] not in gold]
        rng.shuffle(neg)
        for t, lab in [(t, 1.0) for t in pos] + [(t, 0.0) for t in neg[:n_neg]]:
            texts.append(match_text("tool", r["query"], r.get("prior"), t["name"], t["desc"]))
            y.append(lab)
    for i, r in enumerate(skill_recs):
        texts.append(match_text("skill", r["query"], None, r["pos"]["name"], r["pos"]["desc"]))
        y.append(1.0)
        others = [o for j, o in enumerate(skill_recs) if j != i and o["pos"]["name"] != r["pos"]["name"]]
        for o in rng.sample(others, min(n_neg, len(others))):
            texts.append(match_text("skill", r["query"], None, o["pos"]["name"], o["pos"]["desc"]))
            y.append(0.0)
    for q in none_queries:
        o = rng.choice(skill_recs)["pos"]
        texts.append(match_text("skill", q, None, o["name"], o["desc"]))
        y.append(0.0)
    logit = model.rel_head(model.encode(texts, MAX_MATCH)).squeeze(-1)
    yt = torch.tensor(y, device=logit.device)
    w = torch.where(yt > 0.5, (yt.numel() - yt.sum()) / yt.sum().clamp(min=1), torch.ones_like(yt))  # balance pos/neg
    loss = F.binary_cross_entropy_with_logits(logit, yt, weight=w / w.mean())
    acc = ((logit > 0).float() == yt).float().mean()
    return loss, {"rerank_acc": acc.item()}


def rerank_list_batch(model: Ghariza, tool_recs: list[dict], skill_recs: list[dict], none_queries: list[str],
                      n_neg: int, rng: random.Random):
    """Listwise reranker: each request gets a list [__none__, one fitting option (if any), n_neg others];
    cross-entropy picks the fitting option, or __none__ when nothing fits. "No tool" becomes a trained choice
    instead of a threshold (listwise beat pointwise by ~30 points top-1 in SkillRouter, 2026)."""
    texts, groups = [], []  # groups: (start, size, target)

    def add(kind: str, q: str, prior, cands: list[dict], target: int) -> None:
        groups.append((len(texts), len(cands) + 1, target))
        texts.append(match_text(kind, q, prior, NONE_KEY, ""))
        texts.extend(match_text(kind, q, prior, t["name"], t["desc"]) for t in cands)

    for r in tool_recs:
        gold = set(r["gold"])
        pos = [t for t in r["tools"] if t["name"] in gold]
        neg = [t for t in r["tools"] if t["name"] not in gold]
        rng.shuffle(neg)
        cands = ([rng.choice(pos)] if pos else []) + neg[:n_neg]
        rng.shuffle(cands)
        add("tool", r["query"], r.get("prior"), cands, 1 + next((i for i, t in enumerate(cands) if t["name"] in gold), -1))
    for i, r in enumerate(skill_recs):
        others = [o["pos"] for j, o in enumerate(skill_recs) if j != i and o["pos"]["name"] != r["pos"]["name"]]
        cands = [r["pos"]] + rng.sample(others, min(n_neg, len(others)))
        rng.shuffle(cands)
        add("skill", r["query"], None, cands, 1 + cands.index(r["pos"]))
    for q in none_queries:
        add("skill", q, None, rng.sample([o["pos"] for o in skill_recs], min(n_neg, len(skill_recs))), 0)
    logit = model.rel_head(model.encode(texts, MAX_MATCH)).squeeze(-1)
    loss, hit = 0.0, 0
    for st, n, tgt in groups:
        g = logit[st:st + n]
        loss = loss + F.cross_entropy(g[None], torch.tensor([tgt], device=g.device))
        hit += int(g.argmax().item() == tgt)
    return loss / len(groups), {"rerank_acc": hit / len(groups)}


def mask_names(recs: list[dict], p: float, rng: random.Random) -> list[dict]:
    """Function masking (Hammer, 2024): with probability p per request, replace tool names with random strings
    so the model must read what a tool does, not guess from its name."""
    out = []
    for r in recs:
        if p <= 0 or rng.random() >= p or not r.get("tools"):
            out.append(r)
            continue
        new = {t["name"]: "fn_" + "".join(rng.choices("abcdefghijklmnopqrstuvwxyz0123456789", k=8)) for t in r["tools"]}
        out.append({**r, "tools": [{**t, "name": new[t["name"]]} for t in r["tools"]],
                    "gold": [new.get(g, g) for g in r["gold"]]})
    return out


def guard_batch(model: Ghariza, recs: list[dict]):
    h = model.encode([guard_text(r["state"]) for r in recs], MAX_GUARD)
    logits = model.guard_head(h)
    y = torch.tensor([GUARD_LABELS.index(r["label"]) for r in recs], device=logits.device)
    return F.cross_entropy(logits, y, label_smoothing=0.05), {"guard_acc": (logits.argmax(1) == y).float().mean().item()}


def route_batch(model: Ghariza, recs: list[dict]):
    h = model.encode([turn_text(r["text"]) for r in recs], MAX_ROUTE)
    logits = model.route_head(h)
    y = torch.tensor([int(r["label"]) for r in recs], device=logits.device)
    return F.cross_entropy(logits, y), {"route_acc": (logits.argmax(1) == y).float().mean().item()}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=str(Path.home() / "models/Qwen3-1.7B-hf"))
    ap.add_argument("--data", default=str(ROOT / "data/built"))
    ap.add_argument("--out", default=str(ROOT / "runs/pilot"))
    ap.add_argument("--steps", type=int, default=400)
    ap.add_argument("--warmup", type=int, default=30)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--head_lr", type=float, default=1e-3)
    ap.add_argument("--lora_r", type=int, default=32)
    ap.add_argument("--tool_bs", type=int, default=8)
    ap.add_argument("--tool_neg", type=int, default=12)
    ap.add_argument("--skill_bs", type=int, default=32)
    ap.add_argument("--guard_bs", type=int, default=8)
    ap.add_argument("--route_bs", type=int, default=16)
    ap.add_argument("--save_every", type=int, default=200)
    ap.add_argument("--rerank_tool_bs", type=int, default=6)
    ap.add_argument("--rerank_skill_bs", type=int, default=3)
    ap.add_argument("--rerank_neg", type=int, default=3)
    ap.add_argument("--rerank_none_bs", type=int, default=0)  # extra no-tool requests scored against their own tools
    ap.add_argument("--rerank_mode", choices=("pointwise", "listwise"), default="pointwise")
    ap.add_argument("--mask_p", type=float, default=0.0, help="share of tool requests with random tool names")
    ap.add_argument("--drop_src", default="", help="comma list of tool-data sources never sampled")
    ap.add_argument("--route_boost", type=float, default=4.0, help="weight multiplier for routereval sources")
    ap.add_argument("--init", default="", help="start from a saved Ghariza checkpoint dir")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()

    torch.manual_seed(a.seed)
    rng = random.Random(a.seed)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "args.json").write_text(json.dumps(vars(a), indent=1))
    d = Path(a.data)
    drop = {x: 0.0 for x in a.drop_src.split(",") if x}
    tools = Sampler(d / "tool.jsonl", {"tool": 0.85, "none": 0.15}, holdout=0.01, seed=a.seed, src_boost=drop)
    nones = Sampler(d / "tool.jsonl", {"none": 1.0}, holdout=0.01, seed=a.seed + 1, src_boost=drop)
    skills = Sampler(d / "skill.jsonl", holdout=0.01, seed=a.seed + 2)
    guards = Sampler(d / "guard.jsonl", {"allow": 0.45, "block": 0.40, "escalate": 0.15}, holdout=0.01, seed=a.seed + 3)
    routes = Sampler(d / "route.jsonl", {"0": 0.5, "1": 0.5}, holdout=0.01, seed=a.seed + 4,
                     src_boost={"routereval": a.route_boost})

    model = Ghariza(a.base, lora_r=a.lora_r, lora_alpha=2 * a.lora_r).cuda()
    if a.init:
        from safetensors.torch import load_file

        res = model.load_state_dict(load_file(str(Path(a.init) / "ghariza_adapter.safetensors")), strict=False)
        assert not res.unexpected_keys, res.unexpected_keys
        print(f"init from {a.init}", flush=True)
    model.backbone.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.train()
    lora = [p for n, p in model.named_parameters() if p.requires_grad and n.startswith("backbone.")]
    heads = [p for n, p in model.named_parameters() if p.requires_grad and not n.startswith("backbone.")]
    print(f"lora layers {model.n_lora}, lora params {sum(p.numel() for p in lora)/1e6:.1f}M, "
          f"head params {sum(p.numel() for p in heads)/1e6:.1f}M", flush=True)
    opt = torch.optim.AdamW([{"params": lora, "lr": a.lr, "weight_decay": 0.0},
                             {"params": heads, "lr": a.head_lr, "weight_decay": 0.01}], betas=(0.9, 0.98))
    base_lrs = [g["lr"] for g in opt.param_groups]

    # resume: rerunning the same command continues from out/resume.pt (adapter + optimizer + step)
    start = 1
    resume = out / "resume.pt"
    if resume.exists():
        st = torch.load(resume, map_location="cuda", weights_only=False)
        model.load_state_dict(st["model"], strict=False)
        opt.load_state_dict(st["opt"])
        start = st["step"] + 1
        for i, smp in enumerate((tools, nones, skills, guards, routes)):
            smp.rng.seed(a.seed * 1000 + start * 10 + i)  # fresh draws, not a replay of the first steps
        rng.seed(a.seed + start)
        print(f"resumed at step {start}", flush=True)

    def save_resume(step: int) -> None:
        tmp = out / "resume.pt.tmp"
        torch.save({"model": model.trainable_state(), "opt": opt.state_dict(), "step": step}, tmp)
        tmp.replace(resume)

    log = (out / "train.jsonl").open("a")
    t0 = time.time()
    for step in range(start, a.steps + 1):
        f = step / a.warmup if step <= a.warmup else 0.5 * (1 + math.cos(math.pi * (step - a.warmup) / max(1, a.steps - a.warmup)))
        for g, lr in zip(opt.param_groups, base_lrs):
            g["lr"] = lr * max(f, 0.02)
        stats: dict[str, float] = {}
        jobs = [
            ("tool", 1.0, lambda: tool_batch(model, mask_names(tools.batch(a.tool_bs), a.mask_p, rng), a.tool_neg, rng)),
            ("tool2", 1.0, lambda: tool_batch(model, mask_names(tools.batch(a.tool_bs), a.mask_p, rng), a.tool_neg, rng)),
            ("skill", 1.0, lambda: skill_batch(model, skills.batch(a.skill_bs), [r["query"] for r in nones.batch(a.skill_bs // 8)])),
            ("rerank", 1.0, lambda: (rerank_list_batch if a.rerank_mode == "listwise" else rerank_batch)(
                                                 model, mask_names(tools.batch(a.rerank_tool_bs) + nones.batch(a.rerank_none_bs), a.mask_p, rng),
                                                 skills.batch(a.rerank_skill_bs),
                                                 [r["query"] for r in nones.batch(1)], a.rerank_neg, rng)),
            ("guard", 1.0, lambda: guard_batch(model, guards.batch(a.guard_bs))),
            ("route", 0.5, lambda: route_batch(model, routes.batch(a.route_bs))),
        ]
        for name, w, fn in jobs:
            loss, m = fn()
            (loss * w).backward()
            stats[f"{name}_loss"] = loss.item()
            for k, v in m.items():
                stats[k if name != "tool2" else k + "2"] = v
        gn = torch.nn.utils.clip_grad_norm_(lora + heads, 1.0).item()
        opt.step()
        opt.zero_grad(set_to_none=True)
        stats.update(step=step, lr=opt.param_groups[0]["lr"], gnorm=gn, sec=round(time.time() - t0, 1),
                     t_tool=model.log_t_tool.exp().item(), mem_gb=round(torch.cuda.max_memory_allocated() / 2**30, 1))
        log.write(json.dumps(stats) + "\n")
        log.flush()
        if step % 10 == 0 or step == 1:
            print(" ".join(f"{k}={v:.3g}" if isinstance(v, float) else f"{k}={v}" for k, v in stats.items()), flush=True)
        if step % a.save_every == 0 or step == a.steps:
            model.save(out / "final" if step == a.steps else out / f"step{step}", {"step": step, "rerank": a.rerank_mode})
            save_resume(step)
    print(f"done {a.steps} steps in {time.time()-t0:.0f}s -> {out}", flush=True)


if __name__ == "__main__":
    main()
