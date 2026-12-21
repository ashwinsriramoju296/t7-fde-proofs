import os
import unittest
from pathlib import Path

from service import (load, linear_fit, predict_life_cycles, service_plan,
                     SERVICE_THRESHOLD_RATIO, EARLY_SWAP_COST_EUR)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "battery_cell.csv"


class TestEVBatteryService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load(str(DATA))

    def test_cycles_loaded(self):
        self.assertEqual(len(self.rows), 9)

    def test_capacity_fade(self):
        self.assertGreater(self.rows[0]["capacity"], self.rows[-1]["capacity"])

    def test_linear_fit_negative_slope(self):
        slope, intercept = linear_fit(self.rows)
        self.assertLess(slope, 0.0)

    def test_predict_life_positive(self):
        life, slope, intercept, initial, threshold = predict_life_cycles(self.rows)
        self.assertIsNotNone(life)
        self.assertGreater(life, 0)
        self.assertGreater(initial, threshold)

    def test_service_plan_contract(self):
        plan = service_plan(str(DATA))
        self.assertEqual(plan["initial_capacity_ah"], 4.9986)
        self.assertLess(plan["fade_slope_ah_per_cycle"], 0)
        self.assertIsNotNone(plan["recommended_swap_cycle"])
        self.assertGreater(plan["early_swap_cost_eur"], 0)
        self.assertEqual(plan["replacement_pack_cost_eur"], EARLY_SWAP_COST_EUR)

    def test_early_swap_cost_stated(self):
        plan = service_plan(str(DATA))
        # 10 cycles * 12 EUR
        self.assertAlmostEqual(plan["early_swap_cost_eur"], 120.0, places=2)

    def test_deterministic(self):
        p1 = service_plan(str(DATA))
        p2 = service_plan(str(DATA))
        self.assertEqual(p1["recommended_swap_cycle"], p2["recommended_swap_cycle"])


if __name__ == "__main__":
    unittest.main()