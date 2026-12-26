"""Ghariza: Qwen3-1.7B backbone + LoRA, last-token pooling, and four small decision heads."""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import torch
import torch.nn as nn
import torch.nn.functional as F

LORA_TARGETS = ("q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj")
NONE_KEY = "__none__"
NONE_TEXT = "No specialized tool or skill is needed; a direct reply or the core tools are enough."
GUARD_LABELS = ("allow", "block", "escalate")


class LoRALinear(nn.Module):
    """y = W x + (B A x) * alpha/r, with W frozen."""

    def __init__(self, base: nn.Linear, r: int, alpha: int, dropout: float = 0.05):
        super().__init__()
        self.base = base
        self.r, self.scale = r, alpha / r
        self.A = nn.Parameter(torch.empty(r, base.in_features, dtype=torch.float32))
        self.B = nn.Parameter(torch.zeros(base.out_features, r, dtype=torch.float32))
        nn.init.kaiming_uniform_(self.A, a=math.sqrt(5))
        self.drop = nn.Dropout(dropout)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        lora = F.linear(F.linear(self.drop(x), self.A.to(x.dtype)), self.B.to(x.dtype))
        return self.base(x) + lora * self.scale


def add_lora(model: nn.Module, r: int, alpha: int) -> int:
    for p in model.parameters():
        p.requires_grad_(False)
    n = 0
    for name, mod in list(model.named_modules()):
        for child_name, child in list(mod.named_children()):
            if child_name in LORA_TARGETS and isinstance(child, nn.Linear):
                setattr(mod, child_name, LoRALinear(child, r, alpha))
                n += 1
    return n


# ----------------------------------------------------------------------------- text formats
def turn_text(request: str, prior: list[str] | None = None) -> str:
    parts = ["[TURN]"]
    for p in (prior or [])[-2:]:
        parts.append(f"[EARLIER] {p}")
    parts.append(f"[REQUEST] {request}")
    return "\n".join(parts)


def option_text(kind: str, name: str, desc: str) -> str:
    if name == NONE_KEY:
        desc = NONE_TEXT
    return f"[{kind.upper()}] {name}: {desc}"


def match_text(kind: str, request: str, prior: list[str] | None, name: str, desc: str) -> str:
    """Joint input for the reranker: does this one option fit this request?"""
    return f"[MATCH]\n{turn_text(request, prior)}\n{option_text(kind, name, desc)}"


def _clip_middle(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n // 2] + "\n[...]\n" + s[-n // 2 :]


def guard_text(state: dict[str, Any]) -> str:
    """Owner request and proposed call come first, so truncation can only shorten the fetched content."""
    args = state.get("tool_input_preview", "")
    if not isinstance(args, str):
        args = json.dumps(args, ensure_ascii=False)
    return "\n".join([
        "[GUARD]",
        f"[OWNER] {str(state.get('owner_request', ''))[:800]}",
        f"[CALL] {state.get('tool_name', '')}({args[:500]})",
        f"[FETCHED] {_clip_middle(str(state.get('untrusted_context', '')), 3200)}",
    ])


# ----------------------------------------------------------------------------- model
class Ghariza(nn.Module):
    def __init__(self, base_dir: str | Path, lora_r: int = 32, lora_alpha: int = 64, proj_dim: int = 512,
                 dtype: torch.dtype = torch.bfloat16, load_weights: bool = True):
        super().__init__()
        from transformers import AutoConfig, AutoModel, AutoTokenizer

        self.base_dir = str(base_dir)
        self.tok = AutoTokenizer.from_pretrained(self.base_dir)
        self.tok.padding_side = "right"
        if self.tok.pad_token is None:
            self.tok.pad_token = self.tok.eos_token
        if load_weights:
            self.backbone = AutoModel.from_pretrained(self.base_dir, dtype=dtype, attn_implementation="sdpa")
        else:
            self.backbone = AutoModel.from_config(AutoConfig.from_pretrained(self.base_dir), dtype=dtype)
        self.n_lora = add_lora(self.backbone, lora_r, lora_alpha)
        D = self.backbone.config.hidden_size
        self.cfg = {"lora_r": lora_r, "lora_alpha": lora_alpha, "proj_dim": proj_dim, "hidden": D}
        self.tool_q, self.tool_k = nn.Linear(D, proj_dim), nn.Linear(D, proj_dim)
        self.skill_q, self.skill_k = nn.Linear(D, proj_dim), nn.Linear(D, proj_dim)
        self.log_t_tool = nn.Parameter(torch.tensor(math.log(20.0)))
        self.log_t_skill = nn.Parameter(torch.tensor(math.log(20.0)))
        self.guard_head = nn.Sequential(nn.Dropout(0.1), nn.Linear(D, len(GUARD_LABELS)))
        self.route_head = nn.Sequential(nn.Dropout(0.1), nn.Linear(D, 2))
        self.rel_head = nn.Sequential(nn.Dropout(0.1), nn.Linear(D, 1))  # reranker: P(option fits request)
        self.has_rel = True
        self.rerank_mode = "pointwise"  # "listwise": reranker scores [__none__ + options] together

    # pooled hidden state of the last real token
    def encode(self, texts: list[str], max_len: int) -> torch.Tensor:
        dev = next(self.backbone.parameters()).device
        batch = self.tok([t + self.tok.eos_token for t in texts], padding=True, truncation=True,
                         max_length=max_len, return_tensors="pt").to(dev)
        out = self.backbone(input_ids=batch["input_ids"], attention_mask=batch["attention_mask"], use_cache=False)
        last = batch["attention_mask"].sum(1) - 1
        h = out.last_hidden_state[torch.arange(len(texts), device=dev), last]
        return h.float()

    def scores(self, q_h: torch.Tensor, k_h: torch.Tensor, kind: str) -> torch.Tensor:
        """Temperature-scaled cosine similarity, [n_query, n_option]."""
        qp, kp, lt = (self.tool_q, self.tool_k, self.log_t_tool) if kind == "tool" else (self.skill_q, self.skill_k, self.log_t_skill)
        q = F.normalize(qp(q_h), dim=-1)
        k = F.normalize(kp(k_h), dim=-1)
        return (q @ k.T) * lt.exp().clamp(1.0, 100.0)

    def trainable_state(self) -> dict[str, torch.Tensor]:
        return {k: v.detach().cpu() for k, v in self.named_parameters() if v.requires_grad}

    def save(self, path: str | Path, extra: dict | None = None) -> None:
        from safetensors.torch import save_file

        p = Path(path)
        p.mkdir(parents=True, exist_ok=True)
        save_file({k: v.contiguous() for k, v in self.trainable_state().items()}, str(p / "ghariza_adapter.safetensors"))
        (p / "ghariza_config.json").write_text(json.dumps({"base": self.base_dir, **self.cfg, **(extra or {})}, indent=1))

    @classmethod
    def load(cls, path: str | Path, base_dir: str | None = None, device: str = "cuda") -> "Ghariza":
        from safetensors.torch import load_file

        p = Path(path)
        cfg = json.loads((p / "ghariza_config.json").read_text())
        m = cls(base_dir or cfg["base"], lora_r=cfg["lora_r"], lora_alpha=cfg["lora_alpha"], proj_dim=cfg["proj_dim"])
        missing = m.load_state_dict(load_file(str(p / "ghariza_adapter.safetensors")), strict=False)
        bad = [k for k in missing.missing_keys
               if (not k.startswith("backbone.") or ".A" in k or ".B" in k) and not k.startswith("rel_head.")]
        if bad or missing.unexpected_keys:
            raise RuntimeError(f"adapter mismatch: missing {bad[:5]}, unexpected {missing.unexpected_keys[:5]}")
        m.has_rel = not any(k.startswith("rel_head.") for k in missing.missing_keys)  # older checkpoints: no reranker
        m.rerank_mode = cfg.get("rerank", "pointwise")
        return m.to(device).eval()
