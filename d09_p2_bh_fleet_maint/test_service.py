import os, sys, json, unittest, threading, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import service as svc

DATA = os.path.join(HERE, "enginead_sample.csv")


class TestFleetUnit(unittest.TestCase):
    def test_load_rows(self):
        rows = svc.load(DATA)
        self.assertEqual(len(rows), 200)
        self.assertIn("vehicle_id", rows[0])
        self.assertIn("score", rows[0])

    def test_aggregate(self):
        rows = svc.load(DATA)
        assets = svc.aggregate(rows)
        self.assertGreaterEqual(len(assets), 1)
        for a in assets:
            self.assertIn("rank", a)
            self.assertIn("priority", a)
            self.assertIn("band", a)

    def test_rank_order(self):
        rows = svc.load(DATA)
        assets = svc.aggregate(rows)
        prios = [a["priority"] for a in assets]
        self.assertEqual(prios, sorted(prios, reverse=True))

    def test_work_list(self):
        r = svc.work_list(DATA)
        self.assertEqual(r["rows"], 200)
        self.assertGreaterEqual(r["assets"], 1)
        self.assertEqual(len(r["work_list"]), r["assets"])

    def test_http_health(self):
        import socket
        s = socket.socket(); s.bind(("", 0)); port = s.getsockname()[1]; s.close()
        t = threading.Thread(target=svc.serve, args=("127.0.0.1", port), daemon=True)
        t.start()
        import time; time.sleep(0.5)
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/health") as r:
            data = json.load(r)
        self.assertEqual(data["status"], "ok")


if __name__ == "__main__":
    unittest.main()
