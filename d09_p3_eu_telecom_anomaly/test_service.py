import os, sys, json, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import service as svc

DATA = os.path.join(HERE, "telco_churn.csv")


def _fetch():
    if not os.path.exists(DATA):
        try:
            svc.fetch()
        except Exception:
            pass


try:
    _fetch()
except Exception:
    pass

HAVE = os.path.exists(DATA)


class TestTelecomUnit(unittest.TestCase):
    def test_baseline(self):
        row = {"tenure": "24", "Contract": "Two year"}
        self.assertEqual(svc.baseline(row), "healthy")
        row2 = {"tenure": "3", "Contract": "Month-to-month"}
        self.assertEqual(svc.baseline(row2), "at_risk")

    def test_score_range(self):
        row = {"tenure": "24", "Contract": "Two year", "InternetService": "DSL",
               "OnlineSecurity": "Yes", "MonthlyCharges": "50"}
        sc = svc.score(row)
        self.assertGreaterEqual(sc, 0)
        self.assertLessEqual(sc, 100)

    def test_score_rows_shape(self):
        if not HAVE:
            self.skipTest("no data")
        rows = svc.load(DATA)
        scored = svc.score_rows(rows[:10])
        self.assertEqual(len(scored), 10)
        for s in scored:
            self.assertIn("baseline", s)
            self.assertIn("score", s)
            self.assertIn("score_class", s)

    def test_metrics(self):
        if not HAVE:
            self.skipTest("no data")
        rows = svc.load(DATA)
        scored = svc.score_rows(rows)
        m = svc.metrics(rows, scored)
        self.assertEqual(m["rows"], len(rows))
        self.assertGreaterEqual(m["baseline_accuracy"], 0)
        self.assertGreaterEqual(m["score_accuracy"], 0)

    def test_build(self):
        if not HAVE:
            self.skipTest("no data")
        res, scored = svc.build(DATA)
        self.assertIn("metrics", res)
        self.assertEqual(res["rows"], len(scored))


if __name__ == "__main__":
    unittest.main()
