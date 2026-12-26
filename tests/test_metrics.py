import math
import unittest

from ghariza.metrics import all_at_k, auroc, ece, ndcg_at_k, recall_at_k, wilson


class TestMetrics(unittest.TestCase):
    def test_wilson(self):
        p, lo, hi = wilson(50, 100)
        self.assertAlmostEqual(p, 0.5)
        self.assertAlmostEqual(lo, 0.4038, places=3)
        self.assertAlmostEqual(hi, 0.5962, places=3)
        self.assertTrue(math.isnan(wilson(0, 0)[0]))

    def test_recall_and_all(self):
        self.assertEqual(recall_at_k(["a", "b", "c"], ["a", "c"], 2), 0.5)
        self.assertEqual(all_at_k(["a", "b", "c"], ["a", "c"], 3), 1.0)
        self.assertEqual(all_at_k(["a", "b", "c"], ["a", "c"], 2), 0.0)

    def test_ndcg(self):
        self.assertAlmostEqual(ndcg_at_k(["a", "b"], {"a": 1.0}), 1.0)
        self.assertAlmostEqual(ndcg_at_k(["b", "a"], {"a": 1.0}), 1 / math.log2(3))
        self.assertTrue(math.isnan(ndcg_at_k(["a"], {})))

    def test_auroc(self):
        self.assertEqual(auroc([0.9, 0.8, 0.2, 0.1], [1, 1, 0, 0]), 1.0)
        self.assertEqual(auroc([0.1, 0.2, 0.8, 0.9], [1, 1, 0, 0]), 0.0)
        self.assertEqual(auroc([0.5, 0.5], [1, 0]), 0.5)  # a tie counts half

    def test_ece(self):
        self.assertAlmostEqual(ece([1.0, 0.0], [1, 0]), 0.0)
        self.assertAlmostEqual(ece([0.9, 0.9], [0, 0]), 0.9)


if __name__ == "__main__":
    unittest.main()
