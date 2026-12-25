import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import cmapss_health as c
import telco_retention as t
import hotel_overbook as h

DATA = os.path.join(ROOT, "data")
NEED = ["train_FD001.txt", "telco.csv", "hotels.csv"]
HAVE = all(os.path.exists(os.path.join(DATA, f)) for f in NEED)
SKIP = "run fetch_data.sh to build data/"


class TestTierUnit(unittest.TestCase):
    def test_tier_boundaries(self):
        self.assertEqual(c.tier_of(128), "P1")
        self.assertEqual(c.tier_of(200), "P2")
        self.assertEqual(c.tier_of(300), "P3")


class TestRiskUnits(unittest.TestCase):
    def test_telco_risk_score_range(self):
        r = {"Contract": "Month-to-month", "tenure": "3", "MonthlyCharges": "80",
             "SeniorCitizen": "1", "TechSupport": "No"}
        self.assertGreaterEqual(t.risk_score(r), 5)
        r2 = {"Contract": "Two year", "tenure": "60", "MonthlyCharges": "20",
              "SeniorCitizen": "0", "TechSupport": "Yes"}
        self.assertLessEqual(t.risk_score(r2), 1)

    def test_hotel_risk_score_range(self):
        r = {"lead_time": "120", "deposit_type": "Non Refund",
             "previous_cancellations": "2", "customer_type": "Transient",
             "booking_changes": "0"}
        self.assertGreaterEqual(h.risk_score(r), 8)


@unittest.skipUnless(HAVE, SKIP)
class TestCmapss(unittest.TestCase):
    def setUp(self):
        self.r = c.build(os.path.join(DATA, "train_FD001.txt"))

    def test_engine_count(self):
        self.assertEqual(self.r["engines"], 100)

    def test_row_count(self):
        self.assertEqual(self.r["rows"], 20631)

    def test_life_range(self):
        self.assertEqual(self.r["life_min"], 128)
        self.assertEqual(self.r["life_max"], 362)

    def test_tiers_sum(self):
        tiers = self.r["tiers"]
        self.assertEqual(tiers["P1"] + tiers["P2"] + tiers["P3"], 100)


@unittest.skipUnless(HAVE, SKIP)
class TestTelco(unittest.TestCase):
    def setUp(self):
        self.r = t.build(os.path.join(DATA, "telco.csv"))

    def test_row_count(self):
        self.assertEqual(self.r["rows"], 7043)

    def test_churn_count(self):
        self.assertEqual(self.r["churn"], 1869)

    def test_base_rate(self):
        self.assertAlmostEqual(self.r["base_rate"], 0.2654, places=3)

    def test_lift_above_one(self):
        self.assertGreater(self.r["lift"], 1.5)

    def test_top_decile_size(self):
        self.assertEqual(self.r["top_n"], 704)


@unittest.skipUnless(HAVE, SKIP)
class TestHotel(unittest.TestCase):
    def setUp(self):
        self.r = h.build(os.path.join(DATA, "hotels.csv"))

    def test_row_count(self):
        self.assertEqual(self.r["rows"], 119390)

    def test_cancellation_count(self):
        self.assertEqual(self.r["cancellations"], 44224)

    def test_base_rate(self):
        self.assertAlmostEqual(self.r["base_rate"], 0.3704, places=3)

    def test_lift_above_one(self):
        self.assertGreater(self.r["lift"], 1.2)

    def test_top_decile_size(self):
        self.assertEqual(self.r["top_n"], 11939)


if __name__ == "__main__":
    unittest.main(verbosity=2)