import json, datetime, urllib.request, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data.json")

def main():
    code, name, ind, iname, rng = "BHR", "Bahrain", "FD.AST.PRVT.GD.ZS", "Domestic credit to private sector (% of GDP)", "1990:2024"
    url = f"https://api.worldbank.org/v2/country/{code}/indicator/{ind}?format=json&per_page=100&date={rng}"
    with urllib.request.urlopen(url, timeout=40) as r:
        raw = json.loads(r.read())
    rows = [{"year": int(x["date"]), "value": (None if x.get("value") is None else float(x["value"]))} for x in raw[1]]
    rows.sort(key=lambda r: r["year"])
    obj = {"source": "World Bank Open Data API", "indicator_id": ind, "indicator_name": iname,
           "country": name, "country_code": code, "fetched_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
           "license": "CC BY 4.0 (World Bank)", "url": url, "rows": rows}
    with open(OUT, "w") as f:
        json.dump(obj, f, indent=2)
    print("fetched", len(rows), "rows ->", OUT)

if __name__ == "__main__":
    main()
