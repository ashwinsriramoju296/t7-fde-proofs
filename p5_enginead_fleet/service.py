"""Bahrain logistics operator (archetype) fleet downtime alert from EngineAD.

Source data: EngineAD vehicle engine anomaly detection dataset (inventory #18),
McGill/Preteckt, CC BY-NC 4.0. A cached real sample of 6295 segments from one
vehicle (truck 12) is shipped as enginead_sample.csv: segment_id, vehicle_id,
label (0 normal, 1 anomaly), score (mean abs of 8 principal components).
Pure stdlib.
"""
import csv
import json
import math
from dataclasses import dataclass

DEFAULT_ALERT_RATE = 0.10
REVIEW_BUDGET = 630  # segments reviewed per run at 10% of 6295


def load(path="enginead_sample.csv"):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["segment_id"] = int(r["segment_id"])
        r["label"] = int(r["label"])
        r["score"] = float(r["score"])
    return rows


def rank_segments(rows):
    return sorted(rows, key=lambda r: r["score"], reverse=True)


def alert(rows, alert_rate=DEFAULT_ALERT_RATE):
    if not rows:
        return []
    k = max(1, int(round(alert_rate * len(rows))))
    ranked = rank_segments(rows)
    return ranked[:k]


def precision_at_rate(rows, alert_rate=DEFAULT_ALERT_RATE):
    a = alert(rows, alert_rate)
    if not a:
        return 0.0
    tp = sum(1 for r in a if r["label"] == 1)
    return tp / len(a)


def recall_at_rate(rows, alert_rate=DEFAULT_ALERT_RATE):
    a = alert(rows, alert_rate)
    total_pos = sum(1 for r in rows if r["label"] == 1)
    if total_pos == 0:
        return 0.0
    tp = sum(1 for r in a if r["label"] == 1)
    return tp / total_pos


def report(path="enginead_sample.csv", alert_rate=DEFAULT_ALERT_RATE):
    rows = load(path)
    a = alert(rows, alert_rate)
    return {
        "client": "Bahrain logistics operator (archetype)",
        "source": "EngineAD (inventory #18), truck 12 sample, 6295 segments",
        "segments_total": len(rows),
        "anomalies_total": sum(1 for r in rows if r["label"] == 1),
        "alert_rate": alert_rate,
        "reviewed": len(a),
        "precision_at_alert_rate": round(precision_at_rate(rows, alert_rate), 4),
        "recall_at_alert_rate": round(recall_at_rate(rows, alert_rate), 4),
        "top_segment": a[0] if a else None,
    }


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "enginead_sample.csv"
    print(json.dumps(report(path), indent=2))
