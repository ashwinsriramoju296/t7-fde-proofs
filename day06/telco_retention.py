"""Build 2 (Track 7 day 6): telco retention offer ranker.

Client archetype: Monaco telecom operator care desk. Dataset: Kaggle Telco
Customer Churn (7,043 rows).

Ranks customers by a churn risk score so a care agent sees the top risk
list before the call ends. Pure standard library.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "telco.csv")


def load_rows(path=DATA):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def risk_score(r):
    s = 0
    if r["Contract"] == "Month-to-month":
        s += 3
    try:
        if int(r["tenure"]) <= 12:
            s += 2
    except ValueError:
        pass
    try:
        if float(r["MonthlyCharges"]) >= 70.0:
            s += 1
    except ValueError:
        pass
    if r.get("SeniorCitizen") == "1":
        s += 1
    if r.get("TechSupport") == "No":
        s += 1
    return s


def build(path=DATA):
    rows = load_rows(path)
    n = len(rows)
    churn = sum(1 for r in rows if r["Churn"] == "Yes")
    by_contract = {}
    for r in rows:
        c = r["Contract"]
        by_contract.setdefault(c, [0, 0])
        by_contract[c][1] += 1
        if r["Churn"] == "Yes":
            by_contract[c][0] += 1
    ranked = sorted(rows, key=risk_score, reverse=True)
    top_n = max(1, n // 10)
    top = ranked[:top_n]
    top_churn = sum(1 for r in top if r["Churn"] == "Yes")
    top_rate = top_churn / len(top)
    base_rate = churn / n
    lift = top_rate / base_rate if base_rate else 0.0
    return {
        "rows": n,
        "churn": churn,
        "base_rate": round(base_rate, 4),
        "top_n": len(top),
        "top_churn": top_churn,
        "top_rate": round(top_rate, 4),
        "lift": round(lift, 3),
        "by_contract": {k: {"churn": v[0], "n": v[1],
                            "rate": round(v[0] / v[1], 4) if v[1] else 0.0}
                        for k, v in by_contract.items()},
        "max_score": max(risk_score(r) for r in rows),
    }


def main():
    r = build()
    print("Telco rows:", r["rows"], "churn:", r["churn"], "base rate:", r["base_rate"])
    print("top decile:", r["top_n"], "churn:", r["top_churn"], "rate:", r["top_rate"],
          "lift:", r["lift"])
    print("by contract:", r["by_contract"])


if __name__ == "__main__":
    main()