import json, datetime, urllib.request, os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data.json")

LAT, LON = 29.3759, 47.9774
START, END = "2023-05-01", "2023-05-22"


def main():
    url = ("https://air-quality-api.open-meteo.com/v1/air-quality"
           f"?latitude={LAT}&longitude={LON}&start_date={START}&end_date={END}"
           "&hourly=pm2_5&timezone=UTC")
    with urllib.request.urlopen(url, timeout=60) as r:
        raw = json.load(r)
    times = raw["hourly"]["time"]
    vals = raw["hourly"]["pm2_5"]
    buckets = defaultdict(list)
    for t, v in zip(times, vals):
        if v is None:
            continue
        day = t[:10]
        buckets[day].append(float(v))
    rows = []
    for day in sorted(buckets):
        vs = buckets[day]
        mean = sum(vs) / len(vs) if vs else None
        rows.append({"period": day, "value": (round(mean, 4) if mean is not None else None),
                     "missing": mean is None})
    obj = {
        "source": "Open-Meteo Air Quality API",
        "indicator_id": "pm2_5 (hourly -> daily mean)",
        "indicator_name": "Particulate Matter PM2.5 daily mean",
        "country": "Kuwait",
        "location": "Kuwait City",
        "lat": LAT, "lon": LON,
        "units": "micrograms/m3",
        "license": "Open-Meteo (CC BY 4.0)",
        "url": url,
        "fetched_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "rows": rows,
    }
    with open(OUT, "w") as f:
        json.dump(obj, f, indent=2)
    print("fetched", len(rows), "rows ->", OUT)


if __name__ == "__main__":
    main()
