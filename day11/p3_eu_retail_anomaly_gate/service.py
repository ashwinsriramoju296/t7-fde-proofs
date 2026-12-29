"""EU retail turnover anomaly gate (archetype).

Pulls the Eurostat short-term statistics series sts_trtu_m (net turnover in
retail trade, monthly, EU27, seasonally adjusted, index 2021=100), flags
z-score breaches, carries forward on missing periods, and appends every run
to a JSONL run log. Pure standard library.
"""
import json
import os
import urllib.request
import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "eurostat_retail.json")
LOG = os.path.join(HERE, "run_log.jsonl")

SOURCE_URL = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
              "sts_trtu_m?geo=EU27_2020&nace_r2=G47&unit=I21&s_adj=SCA"
              "&indic_bt=NETTUR&lastTimePeriod=12&format=JSON")

Z_THRESHOLD = 2.0


def fetch_url():
    return SOURCE_URL


def fetch():
    with urllib.request.urlopen(SOURCE_URL, timeout=60) as r:
        raw = json.load(r)
    if not raw.get("value"):
        raise ValueError("short or empty feed")
    with open(DATA, "w") as f:
        json.dump(raw, f)
    return raw


def load_rows(raw=None):
    if raw is None:
        with open(DATA) as f:
            raw = json.load(f)
    if isinstance(raw, list):
        rows = []
        for r in raw:
            if not isinstance(r, dict):
                continue
            v = r.get("value", r.get("reading"))
            v = None if v in (None, "") else float(v)
            rows.append({
                "period": r.get("period", r.get("date")),
                "value": v,
                "missing": v is None,
            })
        return rows
    if not isinstance(raw, dict):
        return []
    time_dim = raw.get("dimension", {}).get("time", {}).get("category", {})
    index_map = time_dim.get("index", {})
    pos_to_period = {v: k for k, v in index_map.items()}
    values = raw.get("value", {})
    n = len(index_map) if index_map else 0
    rows = []
    for pos in range(n):
        period = pos_to_period.get(pos)
        v = values.get(str(pos))
        v = None if v is None else float(v)
        rows.append({"period": period, "value": v, "missing": v is None})
    rows.sort(key=lambda r: (r["period"] is None, r["period"] or ""))
    return rows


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
    missing = row.get("missing", [])
    if value is None or missing:
        return {
            "period": period,
            "value": None,
            "z": None,
            "alert": False,
            "reason": "missing_data_fallback",
            "alerts": ["missing_data_fallback"],
        }
    alerts = []
    if z is not None and abs(z) >= Z_THRESHOLD:
        alerts.append("zscore_breach")
    return {
        "period": period,
        "value": value,
        "z": (round(z, 4) if z is not None else None),
        "alert": bool(alerts),
        "reason": ",".join(alerts) or "ok",
        "alerts": alerts,
    }


def build():
    raw = fetch()
    rows = load_rows(raw)
    filled = []
    last = None
    actual_vals = [r["value"] for r in rows if r["value"] is not None]
    mean_all = (sum(actual_vals) / len(actual_vals)) if actual_vals else 0.0
    for r in rows:
        v = r["value"]
        fallback = False
        if v is None:
            v = last if last is not None else mean_all
            fallback = True
        else:
            last = v
        filled.append({
            "period": r["period"],
            "value": v,
            "missing": r["missing"],
            "fallback": fallback,
        })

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
            d["alerts"] = ["missing_data_fallback"]
            d["reason"] = "missing_data_fallback"
        decs.append(d)

    valid_count = sum(1 for r in filled if not r["fallback"])
    latest = filled[-1] if filled else None
    res = {
        "client": "EU retail turnover operator (archetype)",
        "dataset": "Eurostat sts_trtu_m (NETTUR)",
        "source": "Eurostat dissemination API",
        "licence": "Eurostat free data (CC BY 4.0)",
        "url": SOURCE_URL,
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
    }
    entry = {
        "run_at": res["pulled_at"],
        "rows": res["rows"],
        "valid_rows": res["valid_rows"],
        "missing_rows": res["missing_rows"],
        "z_threshold": res["z_threshold"],
        "mean": res["mean"],
        "std": res["std"],
        "breaches": res["breaches"],
        "latest_period": res["latest_period"],
        "latest_value": res["latest_value"],
    }
    with open(LOG, "a") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"EU retail rows: {res['rows']} valid: {res['valid_rows']} "
          f"missing: {res['missing_rows']} breaches: {res['breaches']}")
    if latest:
        print(f"  latest {latest['period']} value {latest['value']}")
    return res


if __name__ == "__main__":
    build()
