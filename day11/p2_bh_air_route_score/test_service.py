import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import service as svc

FIXTURE_A = os.path.join(HERE, "airports_fixture.dat")
FIXTURE_R = os.path.join(HERE, "routes_fixture.dat")
DATA_A = os.path.join(HERE, "airports.dat")
DATA_R = os.path.join(HERE, "routes.dat")


def _fetch():
    try:
        svc.fetch()
    except Exception:
        pass


try:
    _fetch()
except Exception:
    pass

HAVE = os.path.exists(DATA_A) and os.path.exists(DATA_R)


class TestBhAir(unittest.TestCase):
    def test_load_airports(self):
        rows = svc.load_airports(FIXTURE_A)
        self.assertGreaterEqual(len(rows), 1)
        for r in rows:
            self.assertIn("iata", r)
            self.assertIn("country", r)

    def test_bahrain_airports(self):
        airports = svc.load_airports(FIXTURE_A)
        bhr = svc.bahrain_airports(airports)
        self.assertGreaterEqual(len(bhr), 1)
        self.assertTrue(any(a["country"].lower() == "bahrain" for a in bhr))

    def test_score_fixture(self):
        rep = svc.score(FIXTURE_A, FIXTURE_R)
        self.assertIn("bahrain_airports", rep)
        self.assertIn("links", rep)
        self.assertGreaterEqual(len(rep["links"]), 1)
        self.assertGreaterEqual(rep["link_count"], 1)

    def test_rank_links_sorted(self):
        rep = svc.score(FIXTURE_A, FIXTURE_R)
        links = rep["links"]
        for i in range(len(links) - 1):
            self.assertGreaterEqual(links[i]["coverage_rank_score"],
                                    links[i + 1]["coverage_rank_score"])

    def test_build_result(self):
        if not HAVE:
            self.skipTest("no data")
        res = svc.build()
        self.assertIn("bahrain_airports", res)
        self.assertIn("links", res)
        self.assertGreaterEqual(len(res["bahrain_airports"]), 1)

    def test_empty_feed(self):
        self.assertEqual(svc.load_airports("/no/such/file.dat"), [])
        self.assertEqual(svc.load_routes("/no/such/file.dat"), [])

    def test_pulled_at(self):
        rep = svc.score(FIXTURE_A, FIXTURE_R)
        self.assertIn("pulled_at", rep)


if __name__ == "__main__":
    unittest.main()
