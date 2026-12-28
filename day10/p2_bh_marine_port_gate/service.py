"""Bahrain port and marine-operations gate (archetype).

Pulls Open-Meteo marine (wave height, sea surface temperature, wind wave
height) for Bahrain (26.0667 N, 50.5577 E) for the last 7 days, hourly,
live, no key. Applies stated thresholds and a missing-sensor fallback.
Pure standard library.
"""
import json, urllib.request, datetime, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "marine_bh.json")
LOG = os.path.join(HERE, "alarm_log.json")

PARAMS = ["wave_height", "sea_surface_temperature", "wind_wave_height"]
LAT, LON = 26.0667, 50.5577
THRESH = {"wave_height": 1.5, "wind_wave_height": 1.0,
          "sea_surface_temperature": 34.0}


def fetch_url(days=7):
    return ("https://marine-api.open-meteo.com/v1/marine"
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
    return [r for r in rows if r["wave_height"] is not None]


def decision(row):
    if row["wave_height"] is None:
        return {"time": row["time"], "reading": None, "alert": False,
                "reason": "missing_data_fallback", "alerts": ["missing_data_fallback"]}
    alerts = []
    for p, thr in THRESH.items():
        v = row.get(p)
        if v is not None and v >= thr:
            alerts.append(p + "_exceedance")
    return {"time": row["time"], "reading": row["wave_height"], "alert": bool(alerts),
            "reason": ",".join(alerts) or "ok", "alerts": alerts}


def alarm_decision(rows):
    return [decision(r) for r in rows]


def build(days=7):
    raw = fetch(days)
    rows = load_rows(raw)
    decs = alarm_decision(rows)
    latest = None
    for r in reversed(rows):
        if r["wave_height"] is not None:
            latest = r
            break
    res = {
        "client": "Bahrain port and marine operator (archetype)",
        "source": "Open-Meteo marine, Bahrain 26.0667N 50.5577E",
        "licence": "CC BY 4.0 (Open-Meteo)",
        "url": fetch_url(days),
        "rows": len(rows),
        "valid_rows": len(valid_rows(rows)),
        "missing_rows": len(rows) - len(valid_rows(rows)),
        "thresholds": THRESH,
        "latest_valid_reading": (latest["wave_height"] if latest else None),
        "latest_valid_time": (latest["time"] if latest else None),
        "alerts": sum(1 for d in decs if d["alert"]),
        "decisions": decs[:5],
        "pulled_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    with open(LOG, "w") as f:
        json.dump(res, f, indent=2)
    print(f"Bahrain marine rows: {res['rows']} valid: {res['valid_rows']} "
          f"missing: {res['missing_rows']} alerts: {res['alerts']}")
    if latest:
        print(f"  latest valid wave height {latest['wave_height']} m at {latest['time']}")
    return res


if __name__ == "__main__":
    build()
