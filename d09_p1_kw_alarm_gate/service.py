"""Kuwait energy plant operator (archetype): live-feed alarm gate.

Pulls NASA POWER daily (T2M, ALLSKY_SFC_SW_DWN, RH2M, WS2M) for Kuwait
City (29.3759 N, 47.9774 E) for the last 7 days + today, live, no key.
Applies a heat-stress threshold to T2M and a low-solar threshold.
Writes an alert decision and a fallback when a reading is missing (-999).
Pure standard library.
"""
import json
import urllib.request
import datetime
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "power_recent.json")
LOG = os.path.join(HERE, "alarm_log.json")

PARAMS = ["T2M", "ALLSKY_SFC_SW_DWN", "RH2M", "WS2M"]
LAT, LON = 29.3759, 47.9774
HEAT_THRESHOLD_C = 35.0
LOW_SOLAR_THRESHOLD = 1.0
HIGH_WIND_THRESHOLD = 8.0


def fetch_url(days=7):
    today = datetime.date.today()
    start = (today - datetime.timedelta(days=days)).strftime("%Y%m%d")
    end = today.strftime("%Y%m%d")
    return ("https://power.larc.nasa.gov/api/temporal/daily/point"
            f"?parameters={','.join(PARAMS)}&community=RE"
            f"&longitude={LON}&latitude={LAT}&start={start}&end={end}&format=JSON")


def fetch(days=7):
    url = fetch_url(days)
    with urllib.request.urlopen(url, timeout=30) as r:
        raw = json.load(r)
    with open(DATA, "w") as f:
        json.dump(raw, f)
    return raw


def load_rows(raw=None):
    if raw is None:
        with open(DATA) as f:
            raw = json.load(f)
    props = raw["properties"]["parameter"]
    dates = sorted(props[PARAMS[0]].keys())
    rows = []
    for d in dates:
        row = {"date": d}
        missing = []
        for p in PARAMS:
            v = props[p].get(d)
            if v is None or v == -999:
                row[p] = None
                missing.append(p)
            else:
                row[p] = float(v)
        row["missing"] = missing
        rows.append(row)
    return rows


def valid_rows(rows):
    return [r for r in rows if r["T2M"] is not None]


def alarm_decision(rows):
    decisions = []
    for r in rows:
        alerts = []
        if r["T2M"] is None:
            alerts.append("missing_data_fallback")
            decisions.append({"date": r["date"], "reading": None,
                              "alert": False, "reason": "missing data: fallback to last valid",
                              "alerts": alerts})
            continue
        if r["T2M"] >= HEAT_THRESHOLD_C:
            alerts.append("heat_stress")
        if r.get("ALLSKY_SFC_SW_DWN") is not None and r["ALLSKY_SFC_SW_DWN"] < LOW_SOLAR_THRESHOLD:
            alerts.append("low_solar")
        if r.get("WS2M") is not None and r["WS2M"] >= HIGH_WIND_THRESHOLD:
            alerts.append("high_wind")
        decisions.append({"date": r["date"], "reading": r["T2M"],
                          "alert": len(alerts) > 0, "reason": ",".join(alerts) or "ok",
                          "alerts": alerts})
    return decisions


def latest_valid(rows):
    for r in reversed(rows):
        if r["T2M"] is not None:
            return r
    return None


def build(days=7):
    raw = fetch(days)
    rows = load_rows(raw)
    decs = alarm_decision(rows)
    latest = latest_valid(rows)
    result = {
        "client": "Kuwait energy plant operator (archetype)",
        "source": "NASA POWER daily, Kuwait 29.3759N 47.9774E",
        "licence": "Public domain (NASA open data)",
        "url": fetch_url(days),
        "rows": len(rows),
        "valid_rows": len(valid_rows(rows)),
        "missing_rows": len(rows) - len(valid_rows(rows)),
        "thresholds": {"heat_c": HEAT_THRESHOLD_C, "low_solar": LOW_SOLAR_THRESHOLD,
                       "high_wind_ms": HIGH_WIND_THRESHOLD},
        "latest_valid_reading": (latest["T2M"] if latest else None),
        "latest_valid_date": (latest["date"] if latest else None),
        "alerts": sum(1 for d in decs if d["alert"]),
        "decisions": decs,
        "pulled_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    with open(LOG, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Kuwait POWER rows: {result['rows']} valid: {result['valid_rows']} "
          f"missing: {result['missing_rows']} alerts: {result['alerts']}")
    if latest:
        print(f"  latest valid reading {latest['T2M']} C on {latest['date']}")
    return result


if __name__ == "__main__":
    build()
