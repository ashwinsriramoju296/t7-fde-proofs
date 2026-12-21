import os
import unittest
from pathlib import Path

from service import (load, parse, haversine_km, site_flags, risk_report,
                     SITES, DEFAULT_RADIUS_KM, MIN_CONFIDENCE)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "firms_kw.csv"


class TestFirmsSiteRisk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load(str(DATA))
        cls.hs = parse(cls.rows)

    def test_hotspots_loaded(self):
        self.assertEqual(len(self.rows), 56)
        self.assertEqual(len(self.hs), 56)

    def test_haversine_zero(self):
        self.assertAlmostEqual(haversine_km(29.0, 48.0, 29.0, 48.0), 0.0, places=6)

    def test_haversine_known(self):
        # ~111 km per degree latitude
        self.assertAlmostEqual(haversine_km(29.0, 48.0, 30.0, 48.0), 111.2, places=0)

    def test_site_flags_structure(self):
        f = site_flags(SITES[0], self.hs)
        self.assertIsInstance(f, list)
        for x in f:
            self.assertIn("site", x)
            self.assertIn("distance_km", x)
            self.assertLessEqual(x["distance_km"], DEFAULT_RADIUS_KM)

    def test_confidence_filter(self):
        low = [h for h in self.hs if h.confidence < MIN_CONFIDENCE]
        # ensure filter removes low-conf hotspots from flags
        f = site_flags(SITES[0], self.hs)
        self.assertTrue(all(h.confidence >= MIN_CONFIDENCE for h in self.hs if any(
            x["hotspot"]["lat"] == h.lat and x["hotspot"]["lon"] == h.lon for x in f)))

    def test_report_contract(self):
        r = risk_report(str(DATA))
        self.assertEqual(r["hotspots_total"], 56)
        self.assertEqual(r["radius_km"], DEFAULT_RADIUS_KM)
        self.assertIn("P1", r["sites"])
        self.assertIn("P2", r["sites"])
        self.assertEqual(r["total_flags"], r["sites"]["P1"]["flag_count"] + r["sites"]["P2"]["flag_count"])

    def test_deterministic(self):
        r1 = risk_report(str(DATA))
        r2 = risk_report(str(DATA))
        self.assertEqual(r1["total_flags"], r2["total_flags"])


if __name__ == "__main__":
    unittest.main()
