"""Bahrain telecom operator (archetype) churn scoring. Trained on IBM Telco sample."""
import csv
import json
import math
from collections import defaultdict

FEATURES = ["Contract", "InternetService", "TechSupport", "tenure_band", "MonthlyCharges_band"]


def tenure_band(t):
    t = float(t)
    return "0-6" if t <= 6 else ("7-24" if t <= 24 else "25+")


def charge_band(c):
    c = float(c)
    return "low" if c < 40 else ("mid" if c < 80 else "high")


def row_features(row):
    return {"Contract": row["Contract"], "InternetService": row["InternetService"], "TechSupport": row["TechSupport"], "tenure_band": tenure_band(row["tenure"]), "MonthlyCharges_band": charge_band(row["MonthlyCharges"])}


def train(path="telco.csv"):
    counts = {f: defaultdict(lambda: [0, 0]) for f in FEATURES}
    base = [0, 0]
    n = 0
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            y = 1 if row["Churn"] == "Yes" else 0
            base[y] += 1
            n += 1
            feats = row_features(row)
            for f in FEATURES:
                counts[f][feats[f]][y] += 1
    return {"n": n, "base": base, "counts": {f: dict(v) for f, v in counts.items()}}


def score(model, feats):
    log0 = math.log(model["base"][0] / model["n"])
    log1 = math.log(model["base"][1] / model["n"])
    for f in FEATURES:
        c = model["counts"][f].get(feats[f])
        if not c:
            continue
        k = len(model["counts"][f])
        log0 += math.log((c[0] + 1) / (model["base"][0] + k))
        log1 += math.log((c[1] + 1) / (model["base"][1] + k))
    diff = log1 - log0
    p = 1 / (1 + math.exp(-diff)) if diff > -700 else 0.0
    band = "high" if p >= 0.65 else ("watch" if p >= 0.35 else "low")
    reasons = []
    if feats["Contract"] == "Month-to-month":
        reasons.append("month-to-month contract")
    if feats["TechSupport"] == "No":
        reasons.append("no tech support")
    if feats["tenure_band"] == "0-6":
        reasons.append("tenure under 6 months")
    if feats["MonthlyCharges_band"] == "high":
        reasons.append("high monthly charge")
    action = "escalate" if band == "high" and feats["MonthlyCharges_band"] == "high" else ("offer" if band in ("high", "watch") else "hold")
    return {"score": round(p, 4), "band": band, "action": action, "reason_codes": reasons[:3]}


def accuracy(model, path="telco.csv"):
    hit = total = tp = fp = fn = 0
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            y = 1 if row["Churn"] == "Yes" else 0
            pred = 1 if score(model, row_features(row))["band"] in ("high", "watch") else 0
            hit += pred == y
            total += 1
            tp += pred == 1 and y == 1
            fp += pred == 1 and y == 0
            fn += pred == 0 and y == 1
    prec = tp / (tp + fp) if tp + fp else 0
    rec = tp / (tp + fn) if tp + fn else 0
    return {"n": total, "accuracy": round(hit / total, 4), "precision": round(prec, 4), "recall": round(rec, 4)}


if __name__ == "__main__":
    m = train()
    print(json.dumps({"base": m["base"], "metrics": accuracy(m)}, indent=2))
