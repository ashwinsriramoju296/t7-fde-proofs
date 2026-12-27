import os, sys, json, unittest, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
sys.path.insert(0, ROOT)
import service as svc

DATA = os.path.join(HERE, "power_recent.json")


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


class TestAlarmUnit(unittest.TestCase):
    def test_alarm_decision_heat(self):
        rows = [{"date": "20261220", "T2M": 36.0, "ALLSKY_SFC_SW_DWN": 3.0,
                 "RH2M": 40.0, "WS2M": 4.0, "missing": []}]
        decs = svc.alarm_decision(rows)
        self.assertTrue(decs[0]["alert"])
        self.assertIn("heat_stress", decs[0]["alerts"])

    def test_missing_fallback(self):
        rows = [{"date": "20261221", "T2M": None, "ALLSKY_SFC_SW_DWN": None,
                 "RH2M": None, "WS2M": None, "missing": svc.PARAMS}]
        decs = svc.alarm_decision(rows)
        self.assertFalse(decs[0]["alert"])
        self.assertIn("missing_data_fallback", decs[0]["alerts"])
        self.assertIsNone(decs[0]["reading"])

    def test_latest_valid(self):
        rows = [{"date": "a", "T2M": None}, {"date": "b", "T2M": 12.0}]
        self.assertEqual(svc.latest_valid(rows)["date"], "b")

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
        res = svc.build(7)
        self.assertIn("rows", res)
        self.assertGreaterEqual(res["rows"], 1)
        self.assertIn("latest_valid_reading", res)
        self.assertIn("pulled_at", res)


if __name__ == "__main__":
    unittest.main()
