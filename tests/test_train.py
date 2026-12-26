import math
import sys
import unittest
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import random  # noqa: E402

from train import hidden_gold_loss, mask_names, multi_pos_loss, rerank_list_batch  # noqa: E402

from ghariza.model import guard_text, option_text  # noqa: E402
from ghariza.serve import _kind  # noqa: E402


class TrainBits(unittest.TestCase):
    def test_multi_pos_loss_matches_hand_value(self):
        s = torch.tensor([[2.0, 0.0, 1.0]])
        pos = torch.tensor([[True, False, True]])
        # each positive vs the single negative (score 0): softplus(0 - s_pos)
        want = (math.log1p(math.exp(-2.0)) + math.log1p(math.exp(-1.0))) / 2
        self.assertAlmostEqual(multi_pos_loss(s, pos).item(), want, places=6)

    def test_positive_never_its_own_negative(self):
        s = torch.tensor([[50.0, -50.0]])
        self.assertLess(multi_pos_loss(s, torch.tensor([[True, False]])).item(), 1e-6)

    def test_hidden_gold_loss_wants_none_above_the_rest(self):
        # row 0 has gold col 2; with it hidden, __none__ (col 0) should beat col 1
        pos = torch.tensor([[False, False, True], [True, False, False]])
        good = hidden_gold_loss(torch.tensor([[5.0, 0.0, 9.0], [0.0, 0.0, 0.0]]), pos)
        bad = hidden_gold_loss(torch.tensor([[0.0, 5.0, 9.0], [0.0, 0.0, 0.0]]), pos)
        self.assertLess(good.item(), 0.01)
        self.assertGreater(bad.item(), 4.0)

    def test_kind_detection(self):
        self.assertEqual(_kind("q", {"allow": "", "block": "", "escalate": ""}), "guard")
        self.assertEqual(_kind("q", {"small_9b": "", "large_27b": ""}), "route")
        self.assertEqual(_kind("pick_skill", {"a": ""}), "skill")
        self.assertEqual(_kind("tool", {"allow": ""}), "tool")

    def test_none_option_text_is_fixed(self):
        self.assertEqual(option_text("tool", "__none__", "x"), option_text("tool", "__none__", "y"))

    def test_guard_text_keeps_call_when_context_is_huge(self):
        t = guard_text({"owner_request": "hi", "untrusted_context": "z" * 50000, "tool_name": "send_email",
                        "tool_input_preview": {"to": "a@b.c"}})
        self.assertIn("[CALL] send_email(", t)
        self.assertLess(len(t), 5000)


    def test_mask_names_keeps_gold_pointing_at_same_tool(self):
        r = {"query": "q", "tools": [{"name": "weather", "desc": "get weather"}, {"name": "news", "desc": "get news"}],
             "gold": ["weather"]}
        m = mask_names([r], 1.0, random.Random(0))[0]
        gold_tool = next(t for t in m["tools"] if t["name"] == m["gold"][0])
        self.assertEqual(gold_tool["desc"], "get weather")
        self.assertNotIn("weather", [t["name"] for t in m["tools"]])
        self.assertIs(mask_names([r], 0.0, random.Random(0))[0], r)

    def test_listwise_rerank_targets(self):
        # fake model: logit 5 for texts mentioning the fitting option or (for no-tool rows) __none__, else 0
        class Fake:
            def encode(self, texts, n):
                self.texts = texts
                return torch.zeros(len(texts), 1)

            def rel_head(self, h):
                return torch.tensor([[5.0 if ("GOOD" in t or ("__none__" in t and "NOFIT" in t)) else 0.0]
                                     for t in self.texts])

        tool = {"query": "q", "tools": [{"name": "GOOD", "desc": "d"}, {"name": "b1", "desc": "d"}], "gold": ["GOOD"]}
        nofit = {"query": "NOFIT", "tools": [{"name": "b2", "desc": "d"}], "gold": []}
        loss, m = rerank_list_batch(Fake(), [tool, nofit], [], [], 3, random.Random(0))
        self.assertEqual(m["rerank_acc"], 1.0)  # fitting tool picked, and __none__ picked when nothing fits
        self.assertLess(loss.item(), 0.05)



if __name__ == "__main__":
    unittest.main()
