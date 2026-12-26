"""Proof 3 (Track 7 day 8): Monaco / EU hospitality demand and service-delay predictor.

Client archetype: Monaco luxury hotel group revenue manager.
Dataset: Open-Meteo daily (temp max/min, precipitation, wind, weathercode) for
Monaco (43.7384 N, 7.4246 E), 90 past days + 14 forecast days = 104 days,
public API, no key.

Delay risk 0-100 per day from precip, wind, temp extremes and weather code.
Demand index 0-100 is the inverse comfort score. Exposes an HTTP API endpoint
(stdlib http.server): GET /health, GET /predict?date=, GET /forecast.
Pure standard library.
"""
import json
import os
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "openmeteo_monaco.json")
LOG = os.path.join(HERE, "run_log_monaco.json")
PRED = os.path.join(HERE, "predictions_monaco.json")


def load_rows(path=DATA):
    with open(path) as f:
        raw = json.load(f)
    d = raw["daily"]
    rows = []
    for i, dt in enumerate(d["time"]):
        rows.append({
            "date": dt,
            "tmax": float(d["temperature_2m_max"][i]),
            "tmin": float(d["temperature_2m_min"][i]),
            "precip": float(d["precipitation_sum"][i]),
            "wind": float(d["windspeed_10m_max"][i]),
            "wcode": int(d["weathercode"][i]),
        })
    rows.sort(key=lambda x: x["date"])
    return rows


def delay_risk(row):
    score = 0.0
    # precipitation: 0..40
    score += min(40.0, row["precip"] * 2.0)
    # wind: 0..30 above 20 km/h
    if row["wind"] > 20:
        score += min(30.0, (row["wind"] - 20) * 1.5)
    # temp extremes: 0..20
    if row["tmax"] > 32 or row["tmax"] < 5:
        score += 10
    if row["tmin"] < 0 or row["tmin"] > 26:
        score += 10
    # weather code: rain/storm codes
    if row["wcode"] >= 95:
        score += 15
    elif row["wcode"] >= 61:
        score += 8
    elif row["wcode"] >= 51:
        score += 5
    return round(min(100.0, score), 1)


def demand_index(risk):
    return round(max(0.0, 100.0 - risk), 1)


def classify(risk):
    if risk >= 60:
        return "high_delay_risk"
    if risk >= 30:
        return "moderate"
    return "low"


def predict_row(row):
    r = delay_risk(row)
    return {
        "date": row["date"],
        "tmax_c": row["tmax"],
        "tmin_c": row["tmin"],
        "precip_mm": row["precip"],
        "wind_kmh": row["wind"],
        "weathercode": row["wcode"],
        "delay_risk": r,
        "demand_index": demand_index(r),
        "class": classify(r),
    }


def build(path=DATA):
    rows = load_rows(path)
    preds = [predict_row(r) for r in rows]
    risks = [p["delay_risk"] for p in preds]
    import statistics
    result = {
        "dataset": "Open-Meteo",
        "location": "Monaco 43.7384N 7.4246E",
        "period": f"{rows[0]['date']}..{rows[-1]['date']}",
        "rows": len(rows),
        "avg_delay_risk": round(statistics.fmean(risks), 2),
        "max_delay_risk": max(risks),
        "min_delay_risk": min(risks),
        "high_risk_days": sum(1 for r in risks if r >= 60),
        "moderate_days": sum(1 for r in risks if 30 <= r < 60),
        "low_days": sum(1 for r in risks if r < 30),
        "forecast_days": 14,
    }
    with open(LOG, "w") as f:
        json.dump(result, f, indent=2)
    with open(PRED, "w") as f:
        json.dump(preds, f, indent=2)
    return result, preds


def find_prediction(date, preds=None):
    if preds is None:
        _, preds = build()
    for p in preds:
        if p["date"] == date:
            return p
    return None


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, payload):
        body = json.dumps(payload).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/health":
            self._send(200, {"status": "ok", "service": "monaco-demand"})
            return
        if parsed.path == "/forecast":
            _, preds = build()
            self._send(200, {"count": len(preds), "predictions": preds})
            return
        if parsed.path == "/predict":
            qs = urllib.parse.parse_qs(parsed.query)
            date = qs.get("date", [None])[0]
            if not date:
                self._send(400, {"error": "date required YYYY-MM-DD"})
                return
            p = find_prediction(date)
            if p is None:
                self._send(404, {"error": "date not in dataset"})
                return
            self._send(200, p)
            return
        self._send(404, {"error": "not found"})

    def log_message(self, *args):
        pass


def serve(host="0.0.0.0", port=8000):
    httpd = HTTPServer((host, port), Handler)
    print(f"Serving Monaco demand API on http://{host}:{port}")
    httpd.serve_forever()


def main():
    result, preds = build()
    print("Monaco rows:", result["rows"], "avg risk:", result["avg_delay_risk"],
          "high:", result["high_risk_days"], "moderate:", result["moderate_days"],
          "low:", result["low_days"])
    print("run log:", LOG)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "serve":
        serve()
    else:
        main()
