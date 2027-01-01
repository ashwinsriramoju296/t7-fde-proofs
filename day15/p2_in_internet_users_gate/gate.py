"""Internet users connectivity gate (Telecommunication, industry 39).

Reads the World Bank internet-users (% of population) series for a country
and reports the latest level plus a connectivity band.
Runs locally: python gate.py
"""
import json
import urllib.request

WB_TEMPLATE = ("https://api.worldbank.org/v2/country/{country}/indicator/"
               "IT.NET.USER.ZS?format=json&per_page=10&date=2015:2024")


def fetch_data(country="IND"):
    url = WB_TEMPLATE.format(country=country)
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.load(r)


def parse_series(data):
    rows = (data or [None, []])[1] or []
    out = []
    for r in rows:
        if r.get("value") is not None:
            out.append({"year": r["date"], "value": r["value"]})
    return out


def latest(series):
    if not series:
        return None
    return max(series, key=lambda x: x["year"])


def previous(series):
    if len(series) < 2:
        return None
    ordered = sorted(series, key=lambda x: x["year"])
    return ordered[-2]


def trend(series):
    cur = latest(series)
    prev = previous(series)
    if cur is None or prev is None:
        return "unknown"
    diff = cur["value"] - prev["value"]
    if diff > 1.0:
        return "rising"
    if diff < -1.0:
        return "falling"
    return "flat"


def classify(pct):
    if pct is None:
        return "unknown"
    if pct >= 70:
        return "high"
    if pct >= 40:
        return "moderate"
    return "low"


def run(country="IND"):
    data = fetch_data(country)
    series = parse_series(data)
    cur = latest(series)
    pct = cur["value"] if cur else None
    return {
        "country": country,
        "source": WB_TEMPLATE.format(country=country),
        "latest_year": cur["year"] if cur else None,
        "latest_pct": pct,
        "trend": trend(series),
        "band": classify(pct),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
