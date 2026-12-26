"""RouterEval pickles -> data/routereval.jsonl route records (labels from 7B-class vs >=35B accuracy).

The pickles only reference numpy array globals (checked with pickletools); a restricted unpickler enforces that.
Label 0 (small model is enough): 7B-class mean accuracy >= 0.6.
Label 1 (needs large):          7B-class mean accuracy <= 0.4 and >=35B mean accuracy >= 0.6.
Everything in between is skipped.  Run with python3 -I.
"""
from __future__ import annotations

import json
import pickle
import re
import sys
import zipfile
from pathlib import Path

import numpy as np

OK = {("numpy._core.multiarray", "_reconstruct"), ("numpy", "ndarray"), ("numpy", "dtype")}
SIZE = re.compile(r"(?<![0-9.])(\d+(?:\.\d+)?)[bB](?![a-zA-Z])")


class SafeUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        module = module.replace("numpy.core", "numpy._core")
        if (module, name) not in OK:
            raise pickle.UnpicklingError(f"blocked global {module}.{name}")
        return super().find_class(module, name)


def size_b(model: str) -> float | None:
    m = SIZE.search(model.split("__", 1)[-1])
    return float(m.group(1)) if m else None


def last_question(prompt: str) -> str:
    """Few-shot prompts: keep only the final block (the item being asked)."""
    parts = [p for p in str(prompt).split("\n\n") if p.strip()]
    return parts[-1].strip() if parts else ""


def convert(obj: dict, bench: str) -> list[dict]:
    out = []
    for split in ("train", "val", "test"):
        prompts = obj["prompt"][f"{split}_prompt"]
        cols: dict[str, np.ndarray] = {}
        for cat in obj["hard"][1000].values():
            scores = cat["data"][f"{split}_score"]
            for j, name in enumerate(cat["model"].tolist()):
                cols.setdefault(name, scores[:, j])
        names = list(cols)
        sizes = np.array([size_b(n) or 0.0 for n in names])
        small = np.stack([cols[n] for n, s in zip(names, sizes) if 6.0 <= s <= 8.5], 1)
        large = np.stack([cols[n] for n, s in zip(names, sizes) if s >= 35], 1)
        s_acc, l_acc = small.mean(1), large.mean(1)
        for i, p in enumerate(prompts):
            text = last_question(p)
            if len(text) < 20:
                continue
            if s_acc[i] >= 0.6:
                label = 0
            elif s_acc[i] <= 0.4 and l_acc[i] >= 0.6:
                label = 1
            else:
                continue
            out.append({"task": "route", "src": f"routereval_{bench}", "text": text[:4000], "label": label,
                        "small_acc": round(float(s_acc[i]), 3), "large_acc": round(float(l_acc[i]), 3)})
    return out


def main() -> None:
    zpath, dst = Path(sys.argv[1]), Path(sys.argv[2])
    n = {}
    with zipfile.ZipFile(zpath) as z, dst.open("w") as f:
        for info in z.infolist():
            if not info.filename.endswith("_router_dataset.pkl"):
                continue
            bench = Path(info.filename).name.replace("_router_dataset.pkl", "")
            with z.open(info) as fh:
                obj = SafeUnpickler(fh).load()
            recs = convert(obj, bench)
            del obj
            for r in recs:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n[bench] = (len(recs), sum(r["label"] for r in recs))
            print(bench, "kept", len(recs), "large", n[bench][1], flush=True)
    print("total", sum(v[0] for v in n.values()))


if __name__ == "__main__":
    main()
