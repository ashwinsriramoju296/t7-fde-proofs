"""Netherlands North Sea wave height gate (archetype client).

Pulls Open-Meteo marine daily wave_height_max for a point off the Dutch
coast, flags z-score breaches, carries forward on missing periods, appends
every run to a JSONL run log. Pure standard library.
"""
import argparse
import json
import os
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data.json")
LOG = os.path.join(HERE, "run_log.jsonl")

Z_THRESHOLD = 2.0
CLIENT = "Netherlands offshore marine operator (archetype)"
DATASET = "Open-Meteo Marine wave_height_max (daily maximum wave height)"
SOURCE = "Open-Meteo Marine Weather API"


def load_rows(raw=None):
    if raw is None:
        with open(DATA) as f:
            raw = json.load(f)
    rows = []
    for r in raw["rows"]:
        v = r.get("value")
        v = None if v in (None, "") else float(v)
        rows.append({"period": str(r["period"]), "value": v,
                     "missing": r.get("missing", v is None)})
    rows.sort(key=lambda r: r["period"])
    return rows, raw


def _stats(values):
    vals = [v for v in values if v is not None]
    if not vals:
        return 0.0, 0.0
    mean = sum(vals) / len(vals)
    var = sum((v - mean) ** 2 for v in vals) / len(vals)
    return mean, var ** 0.5


def decision(row, z=None):
    period = row.get("period")
    value = row.get("value")
    missing = row.get("missing", value is None)
    if value is None or missing:
        return {"period": period, "value": None, "z": None,
                "alert": False, "reason": "missing_data_carry_forward",
                "alerts": ["missing_data_carry_forward"]}
    alerts = []
    if z is not None and abs(z) >= Z_THRESHOLD:
        alerts.append("zscore_breach")
    return {"period": period, "value": value,
            "z": (round(z, 4) if z is not None else None),
            "alert": bool(alerts), "reason": (",".join(alerts) or "ok"),
            "alerts": alerts}


def build():
    rows, raw = load_rows()
    filled = []
    last = None
    actuals = [r["value"] for r in rows if r["value"] is not None]
    mean_all = (sum(actuals) / len(actuals)) if actuals else 0.0
    for r in rows:
        v = r["value"]
        fallback = False
        if v is None:
            v = last if last is not None else mean_all
            fallback = True
        else:
            last = v
        filled.append({"period": r["period"], "value": v, "missing": r["missing"],
                       "fallback": fallback})
    actual = [r["value"] for r in filled if not r["fallback"]]
    mean, std = _stats(actual)
    zs = []
    for r in filled:
        if r["fallback"] or std == 0:
            zs.append(None)
        else:
            zs.append((r["value"] - mean) / std)
    decs = []
    for i, r in enumerate(filled):
        d = decision(r, z=zs[i])
        if r["fallback"]:
            d["alert"] = False
            d["alerts"] = ["missing_data_carry_forward"]
            d["reason"] = "missing_data_carry_forward"
        decs.append(d)
    valid_count = sum(1 for r in filled if not r["fallback"])
    latest = filled[-1] if filled else None
    res = {
        "client": CLIENT,
        "dataset": DATASET,
        "source": raw.get("source", SOURCE),
        "indicator_id": raw.get("indicator_id"),
        "license": raw.get("license"),
        "rows": len(filled),
        "valid_rows": valid_count,
        "missing_rows": len(filled) - valid_count,
        "z_threshold": Z_THRESHOLD,
        "mean": round(mean, 4),
        "std": round(std, 4),
        "breaches": sum(1 for d in decs if d["alert"]),
        "latest_period": (latest["period"] if latest else None),
        "latest_value": (latest["value"] if latest else None),
        "decisions": decs,
        "pulled_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "data_fetched_at": raw.get("fetched_at"),
    }
    entry = {"run_at": res["pulled_at"], "rows": res["rows"],
             "valid_rows": res["valid_rows"], "missing_rows": res["missing_rows"],
             "z_threshold": res["z_threshold"], "breaches": res["breaches"],
             "latest_period": res["latest_period"], "latest_value": res["latest_value"]}
    with open(LOG, "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"Netherlands marine rows: {res['rows']} valid: {res['valid_rows']} "
          f"missing: {res['missing_rows']} breaches: {res['breaches']}")
    if latest:
        print(f"  latest {latest['period']} value {latest['value']}")
    return res


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("build")
    sub.add_parser("fetch")
    args = p.parse_args()
    if args.cmd == "fetch":
        import fetch_data
        fetch_data.main()
    else:
        build()


if __name__ == "__main__":
    main()
