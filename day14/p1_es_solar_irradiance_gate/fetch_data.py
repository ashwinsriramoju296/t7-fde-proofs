import json, datetime, urllib.request, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data.json")

LAT, LON = 40.4168, -3.7038
START, END = "20230501", "20230525"


def main():
    url = ("https://power.larc.nasa.gov/api/temporal/daily/point"
           f"?parameters=ALLSKY_SFC_SW_DWN&community=RE&longitude={LON}"
           f"&latitude={LAT}&start={START}&end={END}&format=JSON")
    with urllib.request.urlopen(url, timeout=60) as r:
        raw = json.load(r)
    param = raw["properties"]["parameter"]["ALLSKY_SFC_SW_DWN"]
    rows = []
    for k, v in param.items():
        y, m, d = k[:4], k[4:6], k[6:8]
        val = None if v == -999.0 else float(v)
        rows.append({"period": f"{y}-{m}-{d}", "value": val,
                     "missing": val is None})
    rows.sort(key=lambda r: r["period"])
    obj = {
        "source": "NASA POWER Daily API",
        "indicator_id": "ALLSKY_SFC_SW_DWN",
        "indicator_name": "All Sky Surface Shortwave Downward Irradiance",
        "country": "Spain",
        "location": "Madrid",
        "lat": LAT, "lon": LON,
        "units": "kW-hr/m^2/day",
        "license": "NASA POWER (public, no key)",
        "url": url,
        "fetched_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "rows": rows,
    }
    with open(OUT, "w") as f:
        json.dump(obj, f, indent=2)
    print("fetched", len(rows), "rows ->", OUT)


if __name__ == "__main__":
    main()
