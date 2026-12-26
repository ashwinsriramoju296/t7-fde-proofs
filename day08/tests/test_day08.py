import os
import sys
import json
import unittest
import threading
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

import kuwait_power_watch as kw
import bahrain_crypto_risk as bc
import monaco_demand_api as mo

DATA = os.path.join(ROOT, "data")
NEED = ["nasa_power_kw.json", "coingecko_btc_daily.json", "openmeteo_monaco.json"]


def _fetch_all():
    """Fetch real datasets if missing, so tests pass from a fresh clone."""
    os.makedirs(DATA, exist_ok=True)
    nasa = os.path.join(DATA, "nasa_power_kw.json")
    cg = os.path.join(DATA, "coingecko_btc_daily.json")
    om = os.path.join(DATA, "openmeteo_monaco.json")
    if not os.path.exists(nasa):
        import urllib.request
        urllib.request.urlretrieve(
            "https://power.larc.nasa.gov/api/temporal/daily/point?parameters=T2M,ALLSKY_SFC_SW_DWN,RH2M,WS2M&community=RE&longitude=47.9774&latitude=29.3759&start=20240101&end=20241231&format=JSON",
            nasa)
    if not os.path.exists(om):
        import urllib.request
        urllib.request.urlretrieve(
            "https://api.open-meteo.com/v1/forecast?latitude=43.7384&longitude=7.4246&daily=temperature_2m_max,temperature_2m_min,precipitation_sum,windspeed_10m_max,weathercode&timezone=Europe/Monaco&past_days=90&forecast_days=14",
            om)
    if not os.path.exists(cg):
        import urllib.request, json, datetime
        urllib.request.urlretrieve(
            "https://api.coingecko.com/api/v3/coins/bitcoin/market_chart?vs_currency=usd&days=90",
            os.path.join(DATA, "_cg_raw.json"))
        d = json.load(open(os.path.join(DATA, "_cg_raw.json")))
        by = {}
        for ts, p in d["prices"]:
            dt = datetime.datetime.fromtimestamp(ts / 1000, datetime.timezone.utc).date().isoformat()
            by.setdefault(dt, {})["price"] = p
        for ts, v in d["total_volumes"]:
            dt = datetime.datetime.fromtimestamp(ts / 1000, datetime.timezone.utc).date().isoformat()
            by.setdefault(dt, {})["volume"] = v
        rows = [{"date": k, "price_usd": round(v["price"], 2), "volume_usd": round(v.get("volume", 0), 2)}
                for k, v in sorted(by.items())]
        json.dump(rows, open(cg, "w"), indent=2)
        os.remove(os.path.join(DATA, "_cg_raw.json"))


try:
    _fetch_all()
except Exception:
    pass

HAVE = all(os.path.exists(os.path.join(DATA, f)) for f in NEED)
SKIP = "run fetch_data.sh to build data/"


class TestPowerUnit(unittest.TestCase):
    def test_flag_day_high_z(self):
        rows = [{"T2M": 50.0, "ALLSKY_SFC_SW_DWN": 3.0, "RH2M": 20.0, "WS2M": 3.0}]
        st = {"T2M": {"mean": 30.0, "stdev": 5.0}, "ALLSKY_SFC_SW_DWN": {"mean": 4.0, "stdev": 1.0},
              "RH2M": {"mean": 40.0, "stdev": 10.0}, "WS2M": {"mean": 4.0, "stdev": 1.0}}
        flags = kw.flag_day(rows[0], st)
        params = [f[0] for f in flags]
        self.assertIn("T2M", params)

    def test_load_rows_shape(self):
        if not HAVE:
            self.skipTest(SKIP)
        rows = kw.load_rows(os.path.join(DATA, "nasa_power_kw.json"))
        self.assertEqual(len(rows), 366)
        for r in rows:
            for p in kw.PARAMS:
                self.assertIn(p, r)


class TestPowerData(unittest.TestCase):
    @unittest.skipUnless(HAVE, SKIP)
    def setUp(self):
        self.r = kw.build(os.path.join(DATA, "nasa_power_kw.json"))

    def test_row_count(self):
        self.assertEqual(self.r["rows"], 366)

    def test_flagged_count(self):
        self.assertEqual(self.r["flagged_days"], 26)

    def test_alert_count(self):
        self.assertEqual(self.r["alert_count"], 6)

    def test_flagged_rate(self):
        self.assertAlmostEqual(self.r["flagged_rate"], 0.071, places=3)

    def test_stats_present(self):
        for p in kw.PARAMS:
            self.assertIn(p, self.r["stats"])
            self.assertIn("mean", self.r["stats"][p])


class TestCryptoUnit(unittest.TestCase):
    def test_risk_score_for_low(self):
        rows = [{"price": 100.0}, {"price": 101.0}, {"price": 102.0}]
        s = bc.risk_score_for(rows)
        self.assertGreaterEqual(s, 0)
        self.assertLessEqual(s, 100)

    def test_risk_score_for_high_vol(self):
        rows = [{"price": 100.0}, {"price": 80.0}, {"price": 110.0}, {"price": 70.0}]
        s = bc.risk_score_for(rows)
        self.assertGreater(s, 0)


class TestCryptoData(unittest.TestCase):
    @unittest.skipUnless(HAVE, SKIP)
    def setUp(self):
        self.r = bc.build(os.path.join(DATA, "coingecko_btc_daily.json"))

    def test_row_count(self):
        self.assertEqual(self.r["rows"], 91)

    def test_anomaly_days(self):
        self.assertEqual(self.r["anomaly_days"], 6)

    def test_max_score(self):
        self.assertEqual(self.r["max_score"], 100.0)

    def test_min_score(self):
        self.assertEqual(self.r["min_score"], 0.0)

    def test_avg_score(self):
        self.assertAlmostEqual(self.r["avg_score"], 30.43, places=2)


class TestMonacoUnit(unittest.TestCase):
    def test_delay_risk_range(self):
        row = {"tmax": 20.0, "tmin": 12.0, "precip": 0.0, "wind": 10.0, "wcode": 0}
        r = mo.delay_risk(row)
        self.assertGreaterEqual(r, 0)
        self.assertLessEqual(r, 100)

    def test_delay_risk_high_precip(self):
        row = {"tmax": 20.0, "tmin": 12.0, "precip": 30.0, "wind": 50.0, "wcode": 95}
        r = mo.delay_risk(row)
        self.assertGreaterEqual(r, 60)

    def test_classify(self):
        self.assertEqual(mo.classify(70), "high_delay_risk")
        self.assertEqual(mo.classify(40), "moderate")
        self.assertEqual(mo.classify(10), "low")

    def test_demand_index(self):
        self.assertEqual(mo.demand_index(40), 60.0)


class TestMonacoData(unittest.TestCase):
    @unittest.skipUnless(HAVE, SKIP)
    def setUp(self):
        self.result, self.preds = mo.build(os.path.join(DATA, "openmeteo_monaco.json"))

    def test_row_count(self):
        self.assertEqual(self.result["rows"], 104)

    def test_high_risk_days(self):
        self.assertEqual(self.result["high_risk_days"], 1)

    def test_moderate_days(self):
        self.assertEqual(self.result["moderate_days"], 6)

    def test_low_days(self):
        self.assertEqual(self.result["low_days"], 97)

    def test_forecast_days(self):
        self.assertEqual(self.result["forecast_days"], 14)

    def test_predict_row_keys(self):
        p = self.preds[0]
        for k in ("date", "delay_risk", "demand_index", "class"):
            self.assertIn(k, p)

    def test_find_prediction(self):
        d = self.preds[5]["date"]
        p = mo.find_prediction(d, self.preds)
        self.assertIsNotNone(p)
        self.assertEqual(p["date"], d)


class TestMonacoAPI(unittest.TestCase):
    @unittest.skipUnless(HAVE, SKIP)
    def test_http_endpoints(self):
        # build data first
        mo.build(os.path.join(DATA, "openmeteo_monaco.json"))
        httpd = __import__("http.server", fromlist=["HTTPServer"]).HTTPServer(("127.0.0.1", 0), mo.Handler)
        port = httpd.server_port
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health") as r:
                self.assertEqual(r.status, 200)
                body = json.loads(r.read())
                self.assertEqual(body["status"], "ok")
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/forecast") as r:
                body = json.loads(r.read())
                self.assertEqual(body["count"], 104)
        finally:
            httpd.shutdown()


if __name__ == "__main__":
    unittest.main(verbosity=2)
