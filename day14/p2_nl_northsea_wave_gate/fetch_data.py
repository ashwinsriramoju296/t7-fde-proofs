import json, datetime, urllib.request, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data.json")

LAT, LON = 52.5, 4.0
START, END = "2023-05-01", "2023-05-25"


def main():
    url = ("https://marine-api.open-meteo.com/v1/marine"
           f"?latitude={LAT}&longitude={LON}&start_date={START}&end_date={END}"
           "&daily=wave_height_max&timezone=UTC")
    with urllib.request.urlopen(url, timeout=60) as r:
        raw = json.load(r)
    times = raw["daily"]["time"]
    vals = raw["daily"]["wave_height_max"]
    rows = []
    for t, v in zip(times, vals):
        val = None if v is None else float(v)
        rows.append({"period": t, "value": val, "missing": val is None})
    rows.sort(key=lambda r: r["period"])
    obj = {
        "source": "Open-Meteo Marine Weather API",
        "indicator_id": "wave_height_max",
        "indicator_name": "Daily maximum wave height",
        "country": "Netherlands",
        "location": "North Sea off Dutch coast",
        "lat": LAT, "lon": LON,
        "units": "m",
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
