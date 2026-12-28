"""EU (UK) flood-risk gate (archetype).

Pulls UK Environment Agency flood-monitoring stations and their latest water
level readings, live, no key. Applies a stated high-water threshold and a
missing-reading fallback. Pure standard library.
"""
import json, urllib.request, datetime, os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "flood_eu.json")
LOG = os.path.join(HERE, "alarm_log.json")

STATIONS_URL = ("https://environment.data.gov.uk/flood-monitoring/id/stations"
                "?_limit=8")
HIGH_WATER_M = 1.0


def station_readings_url(station_id):
    return ("https://environment.data.gov.uk/flood-monitoring/id/stations/"
            f"{station_id}/readings?latest")


def fetch_stations():
    with urllib.request.urlopen(STATIONS_URL, timeout=30) as r:
        d = json.load(r)
    return d.get("items", [])


def fetch_readings(station_id):
    url = station_readings_url(station_id)
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            d = json.load(r)
        return d.get("items", [])
    except Exception:
        return []


def fetch():
    stations = fetch_stations()
    if not stations:
        raise ValueError("short or empty feed")
    combined = []
    for s in stations:
        sid = s.get("stationReference") or s.get("notation")
        rds = fetch_readings(sid) if sid else []
        combined.append({"station": s, "readings": rds})
    with open(DATA, "w") as f:
        json.dump(combined, f)
    return combined


def load_rows(raw=None):
    if raw is None:
        with open(DATA) as f:
            raw = json.load(f)
    rows = []
    for entry in raw:
        s = entry.get("station", {})
        sid = s.get("stationReference") or s.get("notation")
        town = s.get("town", "")
        river = s.get("riverName", "")
        label = s.get("label", sid)
        rds = entry.get("readings", [])
        if not rds:
            rows.append({"station": sid, "label": label, "town": town,
                         "river": river, "measure": None, "time": None,
                         "value": None, "missing": ["reading"]})
            continue
        for rd in rds:
            meas = rd.get("measure", "")
            qual = meas.split("/")[-1] if "/" in meas else meas
            rows.append({"station": sid, "label": label, "town": town,
                         "river": river, "measure": qual,
                         "time": rd.get("dateTime"), "value": rd.get("value"),
                         "missing": (["reading"] if rd.get("value") is None else [])})
    return rows


def valid_rows(rows):
    return [r for r in rows if r["value"] is not None]


def decision(row):
    if row["value"] is None:
        return {"station": row["station"], "label": row["label"],
                "reading": None, "alert": False,
                "reason": "missing_data_fallback", "alerts": ["missing_data_fallback"]}
    alerts = []
    if row["value"] >= HIGH_WATER_M:
        alerts.append("high_water")
    return {"station": row["station"], "label": row["label"],
            "reading": row["value"], "alert": bool(alerts),
            "reason": ",".join(alerts) or "ok", "alerts": alerts}


def alarm_decision(rows):
    return [decision(r) for r in rows]


def build():
    raw = fetch()
    rows = load_rows(raw)
    decs = alarm_decision(rows)
    latest = None
    for r in reversed(rows):
        if r["value"] is not None:
            latest = r
            break
    res = {
        "client": "EU flood-risk operator (archetype)",
        "source": "UK Environment Agency flood monitoring",
        "licence": "Open Government Licence v3",
        "url": STATIONS_URL,
        "stations": len(raw),
        "rows": len(rows),
        "valid_rows": len(valid_rows(rows)),
        "missing_rows": len(rows) - len(valid_rows(rows)),
        "threshold_m": HIGH_WATER_M,
        "latest_valid_reading": (latest["value"] if latest else None),
        "latest_valid_station": (latest["station"] if latest else None),
        "alerts": sum(1 for d in decs if d["alert"]),
        "decisions": decs[:8],
        "pulled_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    with open(LOG, "w") as f:
        json.dump(res, f, indent=2)
    print(f"EU flood rows: {res['rows']} valid: {res['valid_rows']} "
          f"missing: {res['missing_rows']} alerts: {res['alerts']} "
          f"stations: {res['stations']}")
    if latest:
        print(f"  latest valid reading {latest['value']} m at {latest['station']}")
    return res


if __name__ == "__main__":
    build()
