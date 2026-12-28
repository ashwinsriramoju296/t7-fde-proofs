import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import service as svc

DATA = os.path.join(HERE, "marine_bh.json")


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


class TestBhMarine(unittest.TestCase):
    def test_exceedance(self):
        row = {"time": "t", "wave_height": 2.0, "sea_surface_temperature": 35.0,
               "wind_wave_height": 0.5, "missing": []}
        d = svc.decision(row)
        self.assertTrue(d["alert"])
        self.assertIn("wave_height_exceedance", d["alerts"])
        self.assertIn("sea_surface_temperature_exceedance", d["alerts"])

    def test_missing_fallback(self):
        row = {"time": "t", "wave_height": None, "sea_surface_temperature": None,
               "wind_wave_height": None, "missing": svc.PARAMS}
        d = svc.decision(row)
        self.assertFalse(d["alert"])
        self.assertIn("missing_data_fallback", d["alerts"])
        self.assertIsNone(d["reading"])

    def test_ok_row(self):
        row = {"time": "t", "wave_height": 0.3, "sea_surface_temperature": 28.0,
               "wind_wave_height": 0.2, "missing": []}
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
        rows = svc.load_rows({"hourly": {"time": [], "wave_height": []}})
        self.assertEqual(rows, [])


if __name__ == "__main__":
    unittest.main()
