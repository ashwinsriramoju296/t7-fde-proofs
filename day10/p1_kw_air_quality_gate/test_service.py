import os, sys, json, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import service as svc

DATA = os.path.join(HERE, "air_quality_kw.json")


def _fetch():
    try:
        svc.fetch(7)
    except Exception:
        pass


try:
    _fetch()
except Exception:
    pass

HAVE = os.path.exists(DATA)


class TestKwAir(unittest.TestCase):
    def test_exceedance(self):
        row = {"time": "t", "pm2_5": 30.0, "pm10": 10.0, "carbon_monoxide": 100.0,
               "nitrogen_dioxide": 10.0, "ozone": 10.0, "missing": []}
        d = svc.decision(row)
        self.assertTrue(d["alert"])
        self.assertIn("pm2_5_exceedance", d["alerts"])

    def test_missing_fallback(self):
        row = {"time": "t", "pm2_5": None, "pm10": None, "carbon_monoxide": None,
               "nitrogen_dioxide": None, "ozone": None, "missing": svc.PARAMS}
        d = svc.decision(row)
        self.assertFalse(d["alert"])
        self.assertIn("missing_data_fallback", d["alerts"])
        self.assertIsNone(d["reading"])

    def test_ok_row(self):
        row = {"time": "t", "pm2_5": 5.0, "pm10": 10.0, "carbon_monoxide": 100.0,
               "nitrogen_dioxide": 5.0, "ozone": 10.0, "missing": []}
        d = svc.decision(row)
        self.assertFalse(d["alert"])
        self.assertEqual(d["reason"], "ok")

    def test_load_rows_shape(self):
        if not HAVE:
            self.skipTest("no data")
        rows = svc.load_rows()
        self.assertGreaterEqual(len(rows), 1)
        for r in rows:
            self.assertIn("time", r)
            self.assertIn("missing", r)

    def test_build_result(self):
        if not HAVE:
            self.skipTest("no data")
        res = svc.build(7)
        self.assertIn("rows", res)
        self.assertGreaterEqual(res["rows"], 1)
        self.assertIn("latest_valid_reading", res)
        self.assertIn("pulled_at", res)

    def test_empty_feed(self):
        rows = svc.load_rows({"hourly": {"time": [], "pm2_5": []}})
        self.assertEqual(rows, [])


if __name__ == "__main__":
    unittest.main()
