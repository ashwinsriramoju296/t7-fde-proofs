import unittest

from service import accuracy, row_features, score, train


class TestChurn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = train()

    def test_dataset_size(self):
        self.assertEqual(self.m["n"], 7043)

    def test_base_rate(self):
        self.assertAlmostEqual(self.m["base"][1] / self.m["n"], 0.2654, places=3)

    def test_high_risk_gets_escalate(self):
        r = score(self.m, row_features({"Contract": "Month-to-month", "InternetService": "Fiber optic", "TechSupport": "No", "tenure": "1", "MonthlyCharges": "95"}))
        self.assertEqual(r["band"], "high")
        self.assertEqual(r["action"], "escalate")
        self.assertIn("month-to-month contract", r["reason_codes"])

    def test_two_year_tenured_is_hold(self):
        r = score(self.m, row_features({"Contract": "Two year", "InternetService": "DSL", "TechSupport": "Yes", "tenure": "60", "MonthlyCharges": "25"}))
        self.assertEqual(r["band"], "low")
        self.assertEqual(r["action"], "hold")

    def test_metrics_floor(self):
        a = accuracy(self.m)
        self.assertGreaterEqual(a["accuracy"], 0.70)
        self.assertGreaterEqual(a["recall"], 0.60)


if __name__ == "__main__":
    unittest.main()
