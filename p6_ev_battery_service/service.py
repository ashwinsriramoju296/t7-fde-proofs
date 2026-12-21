"""EU manufacturer (archetype) service-interval recommendation from EV battery data.

Source data: Toyota Research Institute battery data portal data.matr.io (inventory #19),
cell ResVal_000072, cycles 1-9 discharge capacity. Cached real sample: battery_cell.csv.
Pure stdlib. Linear fade model; service at 80% of initial capacity.
"""
import csv
import json
import math
from dataclasses import dataclass

SERVICE_THRESHOLD_RATIO = 0.80
EARLY_SWAP_COST_EUR = 3500.0  # replacement pack, stated assumption
VALUE_PER_CYCLE_EUR = 12.0    # revenue value of one cycle, stated assumption
EARLY_SWAP_CYCLES = 10        # swap this many cycles before predicted life


def load(path="battery_cell.csv"):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for r in rows:
        out.append({"cycle": int(r["cycle"]), "capacity": float(r["discharge_capacity_ah"])})
    return out


def linear_fit(rows):
    xs = [r["cycle"] for r in rows]
    ys = [r["capacity"] for r in rows]
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    slope = sxy / sxx if sxx else 0.0
    intercept = my - slope * mx
    return slope, intercept


def predict_life_cycles(rows, threshold_ratio=SERVICE_THRESHOLD_RATIO):
    slope, intercept = linear_fit(rows)
    initial = rows[0]["capacity"] if rows else 0.0
    threshold = threshold_ratio * initial
    if slope >= 0:
        return None, slope, intercept, initial, threshold
    life = (threshold - intercept) / slope
    return life, slope, intercept, initial, threshold


def service_plan(path="battery_cell.csv", threshold_ratio=SERVICE_THRESHOLD_RATIO,
                 early_cycles=EARLY_SWAP_CYCLES):
    rows = load(path)
    life, slope, intercept, initial, threshold = predict_life_cycles(rows, threshold_ratio)
    recommended_swap_cycle = int(math.floor(life)) if life is not None else None
    early_swap_cycle = (recommended_swap_cycle - early_cycles) if recommended_swap_cycle is not None else None
    early_swap_cost = early_cycles * VALUE_PER_CYCLE_EUR
    return {
        "client": "EU manufacturer (archetype)",
        "source": "data.matr.io (inventory #19), cell ResVal_000072, cycles 1-9",
        "initial_capacity_ah": round(initial, 4),
        "service_threshold_ah": round(threshold, 4),
        "fade_slope_ah_per_cycle": round(slope, 6),
        "predicted_life_cycles": round(life, 2) if life is not None else None,
        "recommended_swap_cycle": recommended_swap_cycle,
        "early_swap_cycle": early_swap_cycle,
        "early_swap_cost_eur": round(early_swap_cost, 2),
        "replacement_pack_cost_eur": EARLY_SWAP_COST_EUR,
    }


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "battery_cell.csv"
    print(json.dumps(service_plan(path), indent=2))