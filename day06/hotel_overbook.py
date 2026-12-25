"""Build 3 (Track 7 day 6): hotel overbooking / cancellation risk board.

Client archetype: EU hotel group revenue manager. Dataset: Kaggle Hotel
Booking Demand (119,390 bookings).

Scores each booking's cancellation risk so the front desk can decide on
overbooking. Pure standard library.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "hotels.csv")


def load_rows(path=DATA):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def risk_score(r):
    s = 0
    try:
        lt = int(r["lead_time"])
        if lt > 90:
            s += 3
        elif lt > 30:
            s += 2
        elif lt > 7:
            s += 1
    except ValueError:
        pass
    if r.get("deposit_type") == "Non Refund":
        s += 2
    try:
        if int(r.get("previous_cancellations", "0")) > 0:
            s += 2
    except ValueError:
        pass
    if r.get("customer_type") == "Transient":
        s += 1
    try:
        if int(r.get("booking_changes", "0")) == 0:
            s += 1
    except ValueError:
        pass
    return s


def build(path=DATA):
    rows = load_rows(path)
    n = len(rows)
    canc = sum(1 for r in rows if r["is_canceled"] == "1")
    base_rate = canc / n
    by_hotel = {}
    for r in rows:
        h = r["hotel"]
        by_hotel.setdefault(h, [0, 0])
        by_hotel[h][1] += 1
        if r["is_canceled"] == "1":
            by_hotel[h][0] += 1
    by_deposit = {}
    for r in rows:
        d = r["deposit_type"]
        by_deposit.setdefault(d, [0, 0])
        by_deposit[d][1] += 1
        if r["is_canceled"] == "1":
            by_deposit[d][0] += 1
    ranked = sorted(rows, key=risk_score, reverse=True)
    top_n = max(1, n // 10)
    top = ranked[:top_n]
    top_canc = sum(1 for r in top if r["is_canceled"] == "1")
    top_rate = top_canc / len(top)
    lift = top_rate / base_rate if base_rate else 0.0
    return {
        "rows": n,
        "cancellations": canc,
        "base_rate": round(base_rate, 4),
        "top_n": len(top),
        "top_cancellations": top_canc,
        "top_rate": round(top_rate, 4),
        "lift": round(lift, 3),
        "by_hotel": {k: {"cancellations": v[0], "n": v[1],
                         "rate": round(v[0] / v[1], 4) if v[1] else 0.0}
                     for k, v in by_hotel.items()},
        "by_deposit": {k: {"cancellations": v[0], "n": v[1],
                           "rate": round(v[0] / v[1], 4) if v[1] else 0.0}
                       for k, v in by_deposit.items()},
        "max_score": max(risk_score(r) for r in rows),
    }


def main():
    r = build()
    print("Hotel rows:", r["rows"], "cancellations:", r["cancellations"],
          "base rate:", r["base_rate"])
    print("top decile:", r["top_n"], "cancellations:", r["top_cancellations"],
          "rate:", r["top_rate"], "lift:", r["lift"])
    print("by hotel:", r["by_hotel"])
    print("by deposit:", r["by_deposit"])


if __name__ == "__main__":
    main()