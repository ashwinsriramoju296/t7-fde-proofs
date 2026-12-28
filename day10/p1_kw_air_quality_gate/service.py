"""Kuwait industrial-zone air-quality gate (archetype).

Pulls Open-Meteo air quality (PM10, PM2.5, CO, NO2, O3) for Kuwait City
(29.3759 N, 47.9774 E) for the last 7 days, hourly, live, no key.
Applies stated exceedance thresholds and a missing-sensor fallback.
Pure standard library.
"""
import json, urllib.request, datetime, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "air_quality_kw.json")
LOG = os.path.join(HERE, "alarm_log.json")

PARAMS = ["pm10", "pm2_5", "carbon_monoxide", "nitrogen_dioxide", "ozone"]
LAT, LON = 29.3759, 47.9774
THRESH = {"pm2_5": 25.0, "pm10": 50.0, "nitrogen_dioxide": 25.0,
          "ozone": 100.0, "carbon_monoxide": 10000.0}


def fetch_url(days=7):
    return ("https://air-quality-api.open-meteo.com/v1/air-quality"
            f"?latitude={LAT}&longitude={LON}"
            f"&hourly={','.join(PARAMS)}&past_days={days}&forecast_days=1"
            "&timezone=UTC")


def fetch(days=7):
    url = fetch_url(days)
    with urllib.request.urlopen(url, timeout=30) as r:
        raw = json.load(r)
    if not raw.get("hourly", {}).get("time"):
        raise ValueError("short or empty feed")
    with open(DATA, "w") as f:
        json.dump(raw, f)
    return raw


def load_rows(raw=None):
    if raw is None:
        with open(DATA) as f:
            raw = json.load(f)
    h = raw["hourly"]
    times = h["time"]
    rows = []
    for i, t in enumerate(times):
        row = {"time": t}
        missing = []
        for p in PARAMS:
            v = h.get(p, [None] * len(times))[i]
            if v is None:
                row[p] = None
                missing.append(p)
            else:
                row[p] = float(v)
        row["missing"] = missing
        rows.append(row)
    return rows


def valid_rows(rows):
    return [r for r in rows if r["pm2_5"] is not None]


def decision(row):
    if row["pm2_5"] is None:
        return {"time": row["time"], "reading": None, "alert": False,
                "reason": "missing_data_fallback", "alerts": ["missing_data_fallback"]}
    alerts = []
    for p, thr in THRESH.items():
        v = row.get(p)
        if v is not None and v >= thr:
            alerts.append(p + "_exceedance")
    return {"time": row["time"], "reading": row["pm2_5"], "alert": bool(alerts),
            "reason": ",".join(alerts) or "ok", "alerts": alerts}


def alarm_decision(rows):
    return [decision(r) for r in rows]


def build(days=7):
    raw = fetch(days)
    rows = load_rows(raw)
    decs = alarm_decision(rows)
    latest = None
    for r in reversed(rows):
        if r["pm2_5"] is not None:
            latest = r
            break
    res = {
        "client": "Kuwait industrial-zone operator (archetype)",
        "source": "Open-Meteo air quality, Kuwait 29.3759N 47.9774E",
        "licence": "CC BY 4.0 (Open-Meteo)",
        "url": fetch_url(days),
        "rows": len(rows),
        "valid_rows": len(valid_rows(rows)),
        "missing_rows": len(rows) - len(valid_rows(rows)),
        "thresholds": THRESH,
        "latest_valid_reading": (latest["pm2_5"] if latest else None),
        "latest_valid_time": (latest["time"] if latest else None),
        "alerts": sum(1 for d in decs if d["alert"]),
        "decisions": decs[:5],
        "pulled_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    with open(LOG, "w") as f:
        json.dump(res, f, indent=2)
    print(f"Kuwait air quality rows: {res['rows']} valid: {res['valid_rows']} "
          f"missing: {res['missing_rows']} alerts: {res['alerts']}")
    if latest:
        print(f"  latest valid PM2.5 {latest['pm2_5']} at {latest['time']}")
    return res


if __name__ == "__main__":
    build()
