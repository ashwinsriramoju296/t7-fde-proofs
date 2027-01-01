"""Earthquake activity gate (Earth Observation / GIS, industry 34).

Reads the USGS M4.5+ past-week feed and turns it into a simple activity band.
Runs locally: python gate.py
"""
import json
import urllib.request

USGS_FEED_URL = "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_week.geojson"


def fetch_feed(url=USGS_FEED_URL):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def parse_quakes(data):
    out = []
    for f in (data or {}).get("features", []):
        props = f.get("properties") or {}
        out.append({
            "mag": props.get("mag"),
            "place": props.get("place"),
            "time": props.get("time"),
        })
    return out


def summarize(quakes):
    mags = [q["mag"] for q in quakes if isinstance(q.get("mag"), (int, float))]
    count = len(quakes)
    max_mag = max(mags) if mags else None
    avg_mag = round(sum(mags) / len(mags), 3) if mags else None
    strong = sum(1 for m in mags if m >= 6.0)
    return {"count": count, "max_mag": max_mag, "avg_mag": avg_mag, "strong_count": strong}


def classify(count, max_mag):
    if max_mag is None:
        return "unknown"
    if max_mag >= 7.0 or count >= 100:
        return "high"
    if max_mag >= 6.0 or count >= 50:
        return "moderate"
    return "low"


def run(url=USGS_FEED_URL):
    data = fetch_feed(url)
    quakes = parse_quakes(data)
    s = summarize(quakes)
    return {"source": url, "band": classify(s["count"], s["max_mag"]), **s}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
