import os
import unittest
from pathlib import Path

from service import (load, rank_segments, alert, precision_at_rate,
                     recall_at_rate, report, DEFAULT_ALERT_RATE)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "enginead_sample.csv"


class TestEngineADFleet(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load(str(DATA))

    def test_segments_loaded(self):
        self.assertEqual(len(self.rows), 6295)

    def test_labels_binary(self):
        self.assertTrue(all(r["label"] in (0, 1) for r in self.rows))

    def test_rank_descending(self):
        ranked = rank_segments(self.rows)
        scores = [r["score"] for r in ranked]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_alert_count_fixed_rate(self):
        a = alert(self.rows, 0.10)
        self.assertEqual(len(a), 630)

    def test_precision_reported(self):
        p = precision_at_rate(self.rows, 0.10)
        self.assertGreaterEqual(p, 0.0)
        self.assertLessEqual(p, 1.0)
        # real measured value
        self.assertAlmostEqual(p, 0.1079, places=3)

    def test_recall_reported(self):
        r = recall_at_rate(self.rows, 0.10)
        self.assertGreaterEqual(r, 0.0)
        self.assertLessEqual(r, 1.0)

    def test_report_contract(self):
        rep = report(str(DATA))
        self.assertEqual(rep["segments_total"], 6295)
        self.assertEqual(rep["reviewed"], 630)
        self.assertAlmostEqual(rep["precision_at_alert_rate"], 0.1079, places=3)

    def test_deterministic(self):
        r1 = report(str(DATA))
        r2 = report(str(DATA))
        self.assertEqual(r1["precision_at_alert_rate"], r2["precision_at_alert_rate"])


if __name__ == "__main__":
    unittest.main()
