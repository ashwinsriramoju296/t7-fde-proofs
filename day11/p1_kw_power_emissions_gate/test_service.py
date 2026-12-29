import os, sys, json, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import service as svc

DATA = os.path.join(HERE, "ember_kw_total.json")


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


class TestKwPower(unittest.TestCase):
    def test_surge(self):
        row = {"date": "2025-02", "generation_twh": 110.0, "emissions_mtco2e": 100.0,
               "missing": []}
        d = svc.decision(row, prev_gen=100.0, prev_em=100.0)
        self.assertTrue(d["alert"])
        self.assertIn("generation_surge", d["alerts"])

    def test_missing_fallback(self):
        row = {"date": "2025-02", "generation_twh": None, "emissions_mtco2e": 100.0,
               "missing": ["generation"]}
        d = svc.decision(row, prev_gen=100.0, prev_em=100.0)
        self.assertFalse(d["alert"])
        self.assertIn("missing_data_fallback", d["alerts"])
        self.assertIsNone(d["gen_mom_pct"])

    def test_ok_row(self):
        row = {"date": "2025-02", "generation_twh": 101.0, "emissions_mtco2e": 100.0,
               "missing": []}
        d = svc.decision(row, prev_gen=100.0, prev_em=100.0)
        self.assertFalse(d["alert"])
        self.assertEqual(d["reason"], "ok")

    def test_load_rows_shape(self):
        if not HAVE:
            self.skipTest("no data")
        rows = svc.load_rows()
        self.assertGreaterEqual(len(rows), 1)
        for r in rows:
            self.assertIn("date", r)
            self.assertIn("missing", r)

    def test_build_result(self):
        if not HAVE:
            self.skipTest("no data")
        res = svc.build()
        self.assertIn("rows", res)
        self.assertGreaterEqual(res["rows"], 1)
        self.assertIn("latest_date", res)
        self.assertIn("pulled_at", res)
        self.assertGreaterEqual(res["alerts"], 0)

    def test_empty_feed(self):
        rows = svc.load_rows([])
        self.assertEqual(rows, [])

    def test_mom_pct(self):
        self.assertEqual(svc._mom_pct(110.0, 100.0), 10.0)
        self.assertIsNone(svc._mom_pct(100.0, None))


if __name__ == "__main__":
    unittest.main()
