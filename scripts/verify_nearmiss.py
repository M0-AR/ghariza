"""Keep only near-miss candidates where a local judge model says none of the offered tools can do the request.

Judge: a local HF instruct model (default ~/models/Qwen3.5-4B, thinking off), batched; it compares the next-token
scores of "YES" and "NO". No paid API. Candidates the judge would serve with a tool are dropped.
python3 scripts/verify_nearmiss.py
Input data/nearmiss_cand.jsonl -> output data/nearmiss.jsonl (only verified "no tool fits" rows)
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]

PROMPT = """You check tool lists for an AI assistant.

User request:
{query}

Available tools:
{tools}

Could the assistant fully handle this request by calling one of these tools (filling in its arguments)?
Answer with one word: YES or NO."""

# quick sanity cases checked before the run: (request, tools, expected)
SANITY = [
    ("I need to figure out my potential mortgage payment for a $425,000 home at 5.25% for 30 years.",
     "- Evaluate Expression: Evaluates a mathematical expression and returns the result", True),
    ("What is the neuronal activity rate with a synaptic input rate of 200 inputs per second?",
     "- getPhotosynthesisRate: Retrieve the rate of photosynthesis for a plant", False),
    ("hi", "- open_asset: Opens a specified asset by name when the user issues a command.", False),
    ("What's the weather in Paris tomorrow?", "- get_forecast: Get the weather forecast for a city and date", True),
    ("I need information about the pet whose ID is 67890", "- team_petstore_getUserByName: team_petstore_getUserByName", False),
]


class Judge:
    def __init__(self, path: str):
        self.tok = AutoTokenizer.from_pretrained(path)
        self.tok.padding_side = "left"
        self.m = AutoModelForCausalLM.from_pretrained(path, dtype=torch.bfloat16, device_map="cuda").eval()
        self.yes = self.tok.encode("YES", add_special_tokens=False)[0]
        self.no = self.tok.encode("NO", add_special_tokens=False)[0]

    @torch.inference_mode()
    def p_yes(self, prompts: list[str]) -> list[float]:
        texts = [self.tok.apply_chat_template([{"role": "user", "content": p}], tokenize=False,
                                              add_generation_prompt=True, enable_thinking=False) for p in prompts]
        b = self.tok(texts, return_tensors="pt", padding=True).to("cuda")
        logits = self.m(**b).logits[:, -1, [self.yes, self.no]].float()
        return torch.softmax(logits, -1)[:, 0].tolist()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=str(Path.home() / "models/Qwen3.5-4B"))
    ap.add_argument("--inp", default=str(ROOT / "data/nearmiss_cand.jsonl"))
    ap.add_argument("--out", default=str(ROOT / "data/nearmiss.jsonl"))
    ap.add_argument("--keep_below", type=float, default=0.2, help="keep a row only if P(YES) is below this")
    ap.add_argument("--bs", type=int, default=16)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    judge = Judge(a.model)
    ps = judge.p_yes([PROMPT.format(query=q, tools=t) for q, t, _ in SANITY])
    for (q, _, want), p in zip(SANITY, ps):
        print(f"sanity  want={'YES' if want else 'NO '}  P(YES)={p:.2f}  {q[:60]}")
    if sum((p >= 0.5) == want for (_, _, want), p in zip(SANITY, ps)) < len(SANITY) - 1:
        raise SystemExit("judge fails the sanity cases; not using it")

    rows = [json.loads(l) for l in open(a.inp)]
    if a.limit:
        rows = rows[: a.limit]
    kept = 0
    with open(a.out, "w") as out:
        for i in range(0, len(rows), a.bs):
            chunk = rows[i:i + a.bs]
            prompts = [PROMPT.format(query=r["query"][:1500],
                                     tools="\n".join(f"- {t['name']}: {t['desc']}" for t in r["tools"])) for r in chunk]
            for r, p in zip(chunk, judge.p_yes(prompts)):
                if p < a.keep_below:
                    out.write(json.dumps({"src": r["src"], "query": r["query"], "tools": r["tools"], "gold_tool": r.get("gold_tool"), "p_yes": round(p, 4)}) + "\n")
                    kept += 1
            if (i // a.bs) % 50 == 0:
                print(f"{i + len(chunk)}/{len(rows)} kept {kept}", flush=True)
    print(f"done: kept {kept} of {len(rows)} (judge P(YES) < {a.keep_below})")


if __name__ == "__main__":
    main()
