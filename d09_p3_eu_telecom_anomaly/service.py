"""EU telecom / 5G operator (archetype): subscriber health scorer.

Dataset: IBM Telco Customer Churn, 7,043 rows, public CSV.
Computes a baseline rule and a weighted health score on the same rows.
Shows baseline and score side by side. Pure standard library.
"""
import csv, json, os, statistics, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "telco_churn.csv")
LOG = os.path.join(HERE, "telecom_log.json")

URL = ("https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/"
       "master/data/Telco-Customer-Churn.csv")


def fetch():
    with urllib.request.urlopen(URL, timeout=60) as r:
        data = r.read()
    with open(DATA, "wb") as f:
        f.write(data)
    return DATA


def load(path=DATA):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def baseline(row):
    tenure = int(row.get("tenure", 0) or 0)
    contract = row.get("Contract", "")
    if tenure >= 12 and contract in ("One year", "Two year"):
        return "healthy"
    return "at_risk"


def score(row):
    s = 0.0
    tenure = int(row.get("tenure", 0) or 0)
    s += min(tenure, 60) / 60.0 * 40.0
    contract = row.get("Contract", "")
    if contract == "Two year":
        s += 30
    elif contract == "One year":
        s += 15
    internet = row.get("InternetService", "")
    if internet == "No":
        s += 10
    elif internet == "DSL":
        s += 5
    for col in ("OnlineSecurity", "OnlineBackup", "DeviceProtection", "TechSupport"):
        if row.get(col) == "Yes":
            s += 5
    try:
        charges = float(row.get("MonthlyCharges", 0) or 0)
    except ValueError:
        charges = 0.0
    if charges < 50:
        s += 10
    elif charges < 80:
        s += 5
    return round(min(100.0, s), 1)


def classify(score_val):
    if score_val >= 60:
        return "healthy"
    if score_val >= 35:
        return "watch"
    return "at_risk"


def score_rows(rows):
    out = []
    for r in rows:
        sc = score(r)
        out.append({
            "customerID": r.get("customerID"),
            "tenure": int(r.get("tenure", 0) or 0),
            "contract": r.get("Contract"),
            "monthly_charges": r.get("MonthlyCharges"),
            "churn_actual": r.get("Churn"),
            "baseline": baseline(r),
            "score": sc,
            "score_class": classify(sc),
        })
    return out


def metrics(rows, scored):
    actual = [1 if r.get("Churn") == "No" else 0 for r in rows]
    base_pred = [1 if s["baseline"] == "healthy" else 0 for s in scored]
    score_pred = [1 if s["score_class"] == "healthy" else 0 for s in scored]
    def acc(pred):
        correct = sum(1 for a, p in zip(actual, pred) if a == p)
        return round(correct / len(actual), 4) if actual else 0.0
    return {
        "rows": len(rows),
        "actual_retained": sum(actual),
        "actual_churned": len(actual) - sum(actual),
        "baseline_accuracy": acc(base_pred),
        "score_accuracy": acc(score_pred),
        "avg_score": round(statistics.fmean([s["score"] for s in scored]), 2),
    }


def build(path=DATA):
    if not os.path.exists(path):
        fetch()
    rows = load(path)
    scored = score_rows(rows)
    m = metrics(rows, scored)
    result = {
        "client": "EU telecom / 5G operator (archetype)",
        "dataset": "IBM Telco Customer Churn",
        "licence": "IBM sample data, public",
        "url": URL,
        "rows": len(rows),
        "metrics": m,
        "sample": scored[:5],
        "built_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
    }
    with open(LOG, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Telecom rows: {m['rows']} avg score: {m['avg_score']} "
          f"baseline acc: {m['baseline_accuracy']} score acc: {m['score_accuracy']}")
    return result, scored


if __name__ == "__main__":
    build()
