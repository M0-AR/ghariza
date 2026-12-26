"""Runs every suite on a few items against the stub server: checks loaders, requests and metric shapes."""
import unittest

from ghariza.client import SystemOneClient
from ghariza.evals import SUITES
from ghariza.evals.common import DATA, LOCAL
from tests.stub_server import start


@unittest.skipUnless(DATA.exists(), f"datasets not found at {DATA}")
class TestSuitesOnStub(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv, url = start()
        cls.client = SystemOneClient(url)

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def test_every_suite_runs(self):
        for name, fn in SUITES.items():
            if name == "routerbench" and not (LOCAL / "routerbench_0shot.parquet").exists():
                continue
            with self.subTest(suite=name):
                res = fn(self.client, limit=4 if name != "toolret" else 2, seed=0)
                self.assertIn("metrics", res)
                self.assertTrue(res["records"], f"{name} produced no records")
                self.assertIn("client_p50_ms", res["latency"])


if __name__ == "__main__":
    unittest.main()
