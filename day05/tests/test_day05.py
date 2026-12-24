import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import ecg_gate as g  # noqa: E402
import pqa_ground as p  # noqa: E402
import tox_screen as t  # noqa: E402

DATA = os.path.join(ROOT, "data")
NEED = ["mitdb100_6s.json", "tox21_100.csv", "pqa_8q.json"]
HAVE = all(os.path.exists(os.path.join(DATA, f)) for f in NEED)
SKIP = "run fetch_data.sh then make_excerpts.py to build data/"


@unittest.skipUnless(HAVE, SKIP)
class TestEcgGate(unittest.TestCase):
    def setUp(self):
        self.ex = g.load_excerpt(os.path.join(DATA, "mitdb100_6s.json"))

    def test_excerpt_is_real_mitdb(self):
        self.assertEqual(self.ex["record"], "mitdb/100")
        self.assertEqual(self.ex["fs"], 360)
        self.assertEqual(len(self.ex["samples"]), 2160)

    def test_detects_annotated_beats_in_window(self):
        beats = g.detect_beats(self.ex["samples"], self.ex["fs"])
        self.assertGreaterEqual(g.sensitivity(beats, self.ex["beats_in_window"], self.ex["fs"]), 0.85)

    def test_normal_record_is_queue_tier(self):
        out = g.gate(self.ex)
        self.assertEqual(out["tier"], "P3")
        self.assertLess(abs(out["bpm"] - 74.0), 8.0)

    def test_tachycardia_flags(self):
        flags = g.classify(132.0, [0.45, 0.46, 0.44])
        self.assertIn("tachycardia", flags)

    def test_bradycardia_flags(self):
        flags = g.classify(41.0, [1.46, 1.47, 1.45])
        self.assertIn("bradycardia", flags)

    def test_pause_flags_and_escalates(self):
        rr = [0.8, 0.8, 3.4, 0.8]
        self.assertIn("pause", g.classify(72.0, rr))
        ex = dict(self.ex)
        ex["samples"] = [0] * 3600
        self.assertEqual(g.gate(ex)["tier"], "P1")  # no beats means no safe answer

    def test_irregular_rr(self):
        flags = g.classify(80.0, [0.4, 1.2, 0.45, 1.1])
        self.assertIn("irregular", flags)

    def test_sensitivity_zero_for_no_detection(self):
        self.assertEqual(g.sensitivity([], [1, 2, 3], 360), 0.0)


@unittest.skipUnless(HAVE, SKIP)
class TestTox21(unittest.TestCase):
    def setUp(self):
        self.rows = t.load(os.path.join(DATA, "tox21_100.csv"))

    def test_excerpt_shape(self):
        self.assertEqual(len(self.rows), 100)
        self.assertIn("mol_id", self.rows[0])
        for a in t.ASSAYS:
            self.assertIn(a, self.rows[0])

    def test_assay_prevalence_in_range(self):
        stats = t.assay_stats(self.rows)
        for a, s in stats.items():
            self.assertGreater(s["labelled"], 0, a)
            self.assertGreaterEqual(s["prevalence"], 0.0)
            self.assertLessEqual(s["prevalence"], 1.0)

    def test_rare_endpoints_weigh_more(self):
        stats = t.assay_stats(self.rows)
        w = t.weights(stats)
        rare = min((s for s in stats if stats[s]["prevalence"]), key=lambda a: stats[a]["prevalence"])
        common = max((s for s in stats if stats[s]["prevalence"]), key=lambda a: stats[a]["prevalence"])
        self.assertGreater(w[rare], w[common])

    def test_shortlist_is_sorted_and_deterministic(self):
        one = t.shortlist(self.rows)
        two = t.shortlist(self.rows)
        self.assertEqual(one["shortlist"], two["shortlist"])
        scores = [c["risk_score"] for c in one["shortlist"]]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_flag_threshold(self):
        out = t.shortlist(self.rows)
        for c in out["shortlist"]:
            expected = "deprioritise" if c["positives"] >= 3 else "screen normally"
            self.assertEqual(c["flag"], expected)

    def test_check_unknown_compound(self):
        self.assertEqual(t.check("NOPE", self.rows)["error"], "not_found")


@unittest.skipUnless(HAVE, SKIP)
class TestPubMedQA(unittest.TestCase):
    def setUp(self):
        self.d = p.load(os.path.join(DATA, "pqa_8q.json"))
        self.key = list(self.d)[0]

    def test_excerpt_is_real(self):
        self.assertEqual(len(self.d), 8)
        item = self.d[self.key]
        for k in ("QUESTION", "CONTEXTS", "final_decision", "LONG_ANSWER"):
            self.assertIn(k, item)
        self.assertIn(item["final_decision"], ("yes", "no", "maybe"))

    def test_retrieval_beats_baseline(self):
        res = p.evaluate(self.d)
        self.assertEqual(res["questions"], 8)
        self.assertGreater(res["retrieval_gold_coverage"], res["baseline_gold_coverage"])

    def test_answer_is_grounded(self):
        ans = p.answer(self.d[self.key])
        self.assertEqual(ans["decision_from_retrieval"], "abstain")
        self.assertEqual(len(ans["evidence"]), 3)
        for e in ans["evidence"]:
            self.assertTrue(e["text"])

    def test_coverage_bounds(self):
        item = self.d[self.key]
        picked = p.retrieve(item, 3)
        c = p.coverage(item["LONG_ANSWER"], picked)
        self.assertGreaterEqual(c, 0.0)
        self.assertLessEqual(c, 1.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
