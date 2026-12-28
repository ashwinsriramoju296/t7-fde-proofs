import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import service as svc

DATA = os.path.join(HERE, "flood_eu.json")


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


class TestEuFlood(unittest.TestCase):
    def test_high_water(self):
        row = {"station": "s", "label": "L", "town": "t", "river": "r",
               "measure": "m", "time": "x", "value": 1.5, "missing": []}
        d = svc.decision(row)
        self.assertTrue(d["alert"])
        self.assertIn("high_water", d["alerts"])

    def test_missing_fallback(self):
        row = {"station": "s", "label": "L", "town": "t", "river": "r",
               "measure": None, "time": None, "value": None, "missing": ["reading"]}
        d = svc.decision(row)
        self.assertFalse(d["alert"])
        self.assertIn("missing_data_fallback", d["alerts"])
        self.assertIsNone(d["reading"])

    def test_ok_row(self):
        row = {"station": "s", "label": "L", "town": "t", "river": "r",
               "measure": "m", "time": "x", "value": 0.2, "missing": []}
        d = svc.decision(row)
        self.assertFalse(d["alert"])
        self.assertEqual(d["reason"], "ok")

    def test_load_rows_shape(self):
        if not HAVE:
            self.skipTest("no data")
        rows = svc.load_rows()
        self.assertGreaterEqual(len(rows), 1)
        for r in rows:
            self.assertIn("station", r)
            self.assertIn("missing", r)

    def test_build_result(self):
        if not HAVE:
            self.skipTest("no data")
        res = svc.build()
        self.assertIn("rows", res)
        self.assertGreaterEqual(res["rows"], 1)
        self.assertIn("latest_valid_reading", res)
        self.assertIn("pulled_at", res)

    def test_empty_feed(self):
        rows = svc.load_rows([])
        self.assertEqual(rows, [])


if __name__ == "__main__":
    unittest.main()
