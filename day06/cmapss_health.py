"""Build 1 (Track 7 day 6): turbofan engine health gate.

Client archetype: Bahrain aerospace MRO line. Dataset: NASA C-MAPSS
(Turbofan Engine Degradation Simulation Data Set), FD001 training split.

The build turns a run-to-failure trajectory file into a per-engine health
tier so a planner can see which engines are short-lived before they fail.
Pure standard library: a client MRO box has no numpy.
"""
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "train_FD001.txt")


def load_engines(path=DATA):
    """Return {engine_id: [cycle numbers]} from the FD001 text file."""
    engines = {}
    with open(path) as f:
        for line in f:
            parts = line.split()
            if len(parts) < 26:
                continue
            eid = int(parts[0])
            cyc = int(parts[1])
            engines.setdefault(eid, []).append(cyc)
    return engines


def life_cycles(engines):
    return {eid: max(cycs) for eid, cycs in engines.items()}


def tier_of(life):
    if life <= 150:
        return "P1"
    if life <= 250:
        return "P2"
    return "P3"


def build(path=DATA):
    engines = load_engines(path)
    lives = life_cycles(engines)
    tiers = {t: 0 for t in ("P1", "P2", "P3")}
    for life in lives.values():
        tiers[tier_of(life)] += 1
    life_list = sorted(lives.values())
    return {
        "engines": len(engines),
        "rows": sum(len(v) for v in engines.values()),
        "life_min": min(life_list),
        "life_max": max(life_list),
        "life_mean": round(statistics.mean(life_list), 2),
        "life_median": statistics.median(life_list),
        "tiers": tiers,
        "shortest_engine": min(lives, key=lambda e: lives[e]),
        "longest_engine": max(lives, key=lambda e: lives[e]),
    }


def main():
    r = build()
    print("C-MAPSS FD001 engines:", r["engines"], "rows:", r["rows"])
    print("life cycles min/max/mean/median:", r["life_min"], r["life_max"],
          r["life_mean"], r["life_median"])
    print("tiers (P1<=150cyc, P2<=250cyc, P3>250cyc):", r["tiers"])
    print("shortest engine:", r["shortest_engine"], "longest engine:", r["longest_engine"])


if __name__ == "__main__":
    main()