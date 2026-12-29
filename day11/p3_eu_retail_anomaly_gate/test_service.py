import os, sys, json, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import service as svc

DATA = os.path.join(HERE, "eurostat_retail.json")


def _fetch():
    try:
        svc.fetch()
    except Exception:
        pass


try:
    _fetch()
except Exception:
    pass

HAVE = os.path.exists(DATA)


class TestEuRetail(unittest.TestCase):
    def test_breach(self):
        row = {"period": "2026-01", "value": 130.0, "missing": []}
        d = svc.decision(row, z=2.5)
        self.assertTrue(d["alert"])
        self.assertIn("zscore_breach", d["alerts"])

    def test_missing_fallback(self):
        row = {"period": "2026-01", "value": None, "missing": ["value"]}
        d = svc.decision(row)
        self.assertFalse(d["alert"])
        self.assertIn("missing_data_fallback", d["alerts"])
        self.assertIsNone(d["z"])

    def test_ok_row(self):
        row = {"period": "2026-01", "value": 124.0, "missing": []}
        d = svc.decision(row, z=0.5)
        self.assertFalse(d["alert"])
        self.assertEqual(d["reason"], "ok")

    def test_load_rows_shape(self):
        if not HAVE:
            self.skipTest("no data")
        rows = svc.load_rows()
        self.assertGreaterEqual(len(rows), 1)
        for r in rows:
            self.assertIn("period", r)
            self.assertIn("missing", r)

    def test_build_result(self):
        if not HAVE:
            self.skipTest("no data")
        res = svc.build()
        self.assertIn("rows", res)
        self.assertGreaterEqual(res["rows"], 1)
        self.assertIn("latest_period", res)
        self.assertIn("pulled_at", res)
        self.assertIn("breaches", res)

    def test_empty_feed(self):
        rows = svc.load_rows([])
        self.assertEqual(rows, [])

    def test_z_threshold(self):
        self.assertEqual(svc.Z_THRESHOLD, 2.0)


if __name__ == "__main__":
    unittest.main()
