"""Compare two eval runs: python scripts/compare.py results/oara-1.7b results/ghariza-v1"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ghariza.report import compare_markdown  # noqa: E402

a, b = (json.loads((Path(p) / "summary.json").read_text()) for p in sys.argv[1:3])
md = compare_markdown(a, b)
out = Path(sys.argv[2]) / f"vs_{a['name']}.md"
out.write_text(md)
print(md)
print(f"saved {out}")
