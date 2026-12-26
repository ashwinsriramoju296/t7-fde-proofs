"""Proof 1 (Track 7 day 8): Kuwait component health / anomaly watcher on NASA POWER.

Client archetype: Kuwait energy EPC / solar asset operator.
Dataset: NASA POWER daily (T2M, ALLSKY_SFC_SW_DWN, RH2M, WS2M) for Kuwait City
(29.3759 N, 47.9774 E), full year 2024, 366 days, via public API, no key.

Anomaly rule: a day is flagged when any parameter is more than 2 standard
deviations from its annual mean (high/low). Alert rule: 3 or more flagged
days inside any rolling 7-day window raises an alert. Run log is stored as
JSON next to the data file.
Pure standard library.
"""
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "nasa_power_kw.json")
LOG = os.path.join(HERE, "run_log_power.json")

PARAMS = ["T2M", "ALLSKY_SFC_SW_DWN", "RH2M", "WS2M"]
LABELS = {
    "T2M": "air temp C",
    "ALLSKY_SFC_SW_DWN": "solar GHI kWh/m2/d",
    "RH2M": "rel humidity %",
    "WS2M": "wind speed m/s",
}


def load_rows(path=DATA):
    with open(path) as f:
        raw = json.load(f)
    props = raw["properties"]["parameter"]
    dates = sorted(props[PARAMS[0]].keys())
    rows = []
    for d in dates:
        row = {"date": d}
        ok = True
        for p in PARAMS:
            v = props[p].get(d)
            if v is None or v == -999:
                ok = False
                break
            row[p] = float(v)
        if ok:
            rows.append(row)
    return rows


def stats(rows):
    out = {}
    for p in PARAMS:
        vals = [r[p] for r in rows]
        out[p] = {
            "mean": round(statistics.fmean(vals), 4),
            "stdev": round(statistics.pstdev(vals), 4),
            "min": round(min(vals), 4),
            "max": round(max(vals), 4),
        }
    return out


def flag_day(row, st):
    flags = []
    for p in PARAMS:
        m = st[p]["mean"]
        s = st[p]["stdev"]
        if s == 0:
            continue
        z = (row[p] - m) / s
        if abs(z) > 2.0:
            flags.append((p, round(z, 2)))
    return flags


def build(path=DATA):
    rows = load_rows(path)
    st = stats(rows)
    flagged = []
    for r in rows:
        f = flag_day(r, st)
        if f:
            flagged.append({"date": r["date"], "params": f, "values": {p: r[p] for p in PARAMS}})
    # rolling 7-day alert: >=3 flagged days in any window
    date_set = {r["date"]: r for r in rows}
    sorted_dates = [r["date"] for r in rows]
    alerts = []
    for i in range(len(sorted_dates)):
        window = sorted_dates[i:i + 7]
        n = sum(1 for d in window if any(x["date"] == d for x in flagged))
        if n >= 3:
            alerts.append({"window_start": window[0], "flagged_in_window": n})
    # dedupe consecutive
    deduped = []
    for a in alerts:
        if not deduped or a["window_start"] != deduped[-1]["window_start"]:
            deduped.append(a)
    # keep first per 7-day block
    compact = []
    last = None
    for a in deduped:
        if last is None or a["window_start"] > last:
            compact.append(a)
            last = a["window_start"]
    result = {
        "dataset": "NASA POWER",
        "location": "Kuwait City 29.3759N 47.9774E",
        "period": f"{rows[0]['date']}..{rows[-1]['date']}",
        "rows": len(rows),
        "params": PARAMS,
        "stats": st,
        "flagged_days": len(flagged),
        "flagged_rate": round(len(flagged) / len(rows), 4),
        "alerts": compact[:20],
        "alert_count": len(compact),
        "top_flagged": flagged[:10],
    }
    with open(LOG, "w") as f:
        json.dump(result, f, indent=2)
    return result


def main():
    r = build()
    print("Kuwait POWER rows:", r["rows"], "flagged:", r["flagged_days"],
          "rate:", r["flagged_rate"], "alerts:", r["alert_count"])
    for a in r["alerts"][:5]:
        print("  alert window", a["window_start"], "flagged", a["flagged_in_window"])
    print("run log:", LOG)


if __name__ == "__main__":
    main()
