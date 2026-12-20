"""Kuwait refinery energy telemetry API. Reads NASA POWER daily point payload."""
import json

MISSING = -900.0
SOLAR = "ALLSKY_SFC_SW_DWN"
TEMP = "T2M"


def load(path="power.json"):
    with open(path) as f:
        return json.load(f)["properties"]["parameter"]


def daily_table(param, name):
    out = []
    for day, val in sorted(param[name].items()):
        out.append({"date": day, "value": None if val <= MISSING else round(val, 4)})
    return out


def gaps(rows):
    return [r["date"] for r in rows if r["value"] is None]


def latest_valid(rows):
    for r in reversed(rows):
        if r["value"] is not None:
            return r
    return None


def mean(rows):
    vals = [r["value"] for r in rows if r["value"] is not None]
    return round(sum(vals) / len(vals), 4) if vals else None


def anomaly(rows, name):
    valid = [r for r in rows if r["value"] is not None]
    if len(valid) < 2:
        return {"flag": "insufficient_data", "name": name}
    lo = min(valid, key=lambda r: r["value"])
    hi = max(valid, key=lambda r: r["value"])
    drop = round(100 * (hi["value"] - lo["value"]) / hi["value"], 1) if hi["value"] else 0.0
    return {
        "name": name,
        "min": lo,
        "max": hi,
        "drop_pct": drop,
        "flag": "low_value_outlier" if drop >= 50 else "normal_range",
        "gaps": gaps(rows),
    }


def snapshot(path="power.json"):
    p = load(path)
    solar = daily_table(p, SOLAR)
    temp = daily_table(p, TEMP)
    return {
        "client": "Kuwait refinery (archetype)",
        "source": "NASA POWER daily point 29.37N 47.98E",
        "days": len(solar),
        "solar": {"latest_valid": latest_valid(solar), "mean": mean(solar), "gaps": gaps(solar), "anomaly": anomaly(solar, SOLAR)},
        "temp": {"latest_valid": latest_valid(temp), "mean": mean(temp), "gaps": gaps(temp), "anomaly": anomaly(temp, TEMP)},
    }


if __name__ == "__main__":
    print(json.dumps(snapshot(), indent=2))
