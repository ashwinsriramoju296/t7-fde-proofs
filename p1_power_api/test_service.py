import unittest

from service import anomaly, gaps, latest_valid, load, snapshot, daily_table, SOLAR, TEMP


class TestPower(unittest.TestCase):
    def setUp(self):
        self.p = load("power.json")

    def test_19_days(self):
        self.assertEqual(len(daily_table(self.p, SOLAR)), 19)

    def test_solar_gaps_real(self):
        self.assertEqual(gaps(daily_table(self.p, SOLAR)), ["20261215", "20261216", "20261217", "20261218", "20261219"])

    def test_temp_gaps_real(self):
        self.assertEqual(gaps(daily_table(self.p, TEMP)), ["20261218", "20261219"])

    def test_solar_min_max_real(self):
        a = anomaly(daily_table(self.p, SOLAR), SOLAR)
        self.assertEqual(a["min"]["date"], "20261201")
        self.assertEqual(a["min"]["value"], 0.4726)
        self.assertEqual(a["max"]["date"], "20261210")
        self.assertEqual(a["max"]["value"], 3.6175)
        self.assertEqual(a["drop_pct"], 86.9)
        self.assertEqual(a["flag"], "low_value_outlier")

    def test_latest_valid_skips_gap(self):
        self.assertEqual(latest_valid(daily_table(self.p, SOLAR))["date"], "20261214")

    def test_snapshot_contract(self):
        s = snapshot()
        self.assertEqual(s["days"], 19)
        self.assertEqual(s["solar"]["gaps"], ["20261215", "20261216", "20261217", "20261218", "20261219"])
        self.assertEqual(s["solar"]["mean"], 2.9105)


if __name__ == "__main__":
    unittest.main()
