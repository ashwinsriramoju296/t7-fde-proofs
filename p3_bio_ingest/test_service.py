import unittest

from service import check, from_file, ingest


class TestGate(unittest.TestCase):
    def test_real_file_counts(self):
        r = from_file()
        self.assertEqual(r["n_in"], 303)
        self.assertEqual(r["n_held"], 6)
        self.assertEqual(r["n_accepted"], 297)

    def test_held_rows_are_missing_ca_or_thal(self):
        r = from_file()
        probs = [p for h in r["held"] for p in h["problems"]]
        self.assertEqual(probs.count("missing:ca"), 4)
        self.assertEqual(probs.count("missing:thal"), 2)

    def test_bad_range_rejected(self):
        line = ["60", "1", "1", "120", "999", "0", "2", "150", "0", "1.0", "2", "0", "3", "0"]
        rec = dict(zip("age sex cp trestbps chol fbs restecg thalach exang oldpeak slope ca thal num".split(), line))
        self.assertIn("out_of_range:chol=999.0", check(rec))

    def test_clean_row_accepted(self):
        r = ingest([["63.0", "1.0", "1.0", "145.0", "233.0", "1.0", "2.0", "150.0", "0.0", "2.3", "3.0", "0.0", "6.0", "0"]])
        self.assertEqual(r["n_accepted"], 1)
        self.assertEqual(r["n_held"], 0)


if __name__ == "__main__":
    unittest.main()
