"""Proof 2 (Track 7 day 8): Bahrain financial anomaly and churn-risk service on CoinGecko.

Client archetype: Bahrain digital bank / wealth desk.
Dataset: CoinGecko Bitcoin daily (price + volume), 91 days (2026-09-27..2026-12-26),
aggregated from public market_chart API, no key.

Anomaly: a day is anomalous when its daily return is more than 2 std from
the period mean return. Churn-risk score 0-100 per day: higher when recent
momentum is negative, volatility is high, and volume spikes. Scored output is
stored as JSON.
Pure standard library.
"""
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "coingecko_btc_daily.json")
LOG = os.path.join(HERE, "run_log_crypto.json")


def load_rows(path=DATA):
    with open(path) as f:
        raw = json.load(f)
    rows = []
    for r in raw:
        rows.append({
            "date": r["date"],
            "price": float(r["price_usd"]),
            "volume": float(r["volume_usd"]),
        })
    rows.sort(key=lambda x: x["date"])
    return rows


def returns(rows):
    out = [0.0]
    for i in range(1, len(rows)):
        prev = rows[i - 1]["price"]
        cur = rows[i]["price"]
        out.append((cur - prev) / prev if prev else 0.0)
    return out


def build(path=DATA):
    rows = load_rows(path)
    rets = returns(rows)
    n = len(rows)
    rmean = statistics.fmean(rets[1:]) if n > 1 else 0.0
    rstd = statistics.pstdev(rets[1:]) if n > 1 else 0.0
    # volatility: rolling 7-day std of returns
    vol7 = [0.0] * n
    for i in range(n):
        window = rets[max(0, i - 6):i + 1]
        if len(window) >= 2:
            vol7[i] = statistics.pstdev(window)
    # volume z-score
    vols = [r["volume"] for r in rows]
    vmean = statistics.fmean(vols)
    vstd = statistics.pstdev(vols) if statistics.pstdev(vols) > 0 else 1.0
    volz = [(v - vmean) / vstd for v in vols]

    anomalies = []
    for i, r in enumerate(rows):
        z = (rets[i] - rmean) / rstd if rstd > 0 else 0.0
        if abs(z) > 2.0 and i > 0:
            anomalies.append({"date": r["date"], "return": round(rets[i], 4), "z": round(z, 2)})

    # churn-risk score 0-100: momentum (last 7d) negative + vol + vol-spike
    scores = []
    for i, r in enumerate(rows):
        # momentum: sum of last 7 returns
        mom = sum(rets[max(0, i - 6):i + 1])
        # normalize components
        mom_score = max(0.0, min(1.0, (-mom) * 5))  # negative momentum -> high
        vol_score = max(0.0, min(1.0, vol7[i] * 20))
        spike_score = max(0.0, min(1.0, (volz[i] + 1) / 3.0)) if volz[i] > 0 else 0.0
        score = round(100 * (0.45 * mom_score + 0.35 * vol_score + 0.20 * spike_score), 1)
        scores.append({"date": r["date"], "price": r["price"], "score": score,
                      "momentum7d": round(mom, 4), "vol7": round(vol7[i], 4)})
    scores_sorted = sorted(scores, key=lambda x: x["score"], reverse=True)
    top = scores_sorted[:10]

    result = {
        "dataset": "CoinGecko",
        "asset": "Bitcoin USD",
        "period": f"{rows[0]['date']}..{rows[-1]['date']}",
        "rows": n,
        "return_mean": round(rmean, 6),
        "return_stdev": round(rstd, 6),
        "anomaly_days": len(anomalies),
        "anomalies": anomalies[:20],
        "max_score": top[0]["score"] if top else 0,
        "min_score": min(s["score"] for s in scores) if scores else 0,
        "top_risk": top,
        "avg_score": round(statistics.fmean(s["score"] for s in scores), 2) if scores else 0,
    }
    with open(LOG, "w") as f:
        json.dump(result, f, indent=2)
    # also write scored output
    scored_path = os.path.join(HERE, "scored_crypto.json")
    with open(scored_path, "w") as f:
        json.dump(scores, f, indent=2)
    return result


def risk_score_for(rows_window):
    """Score a single day given list of recent rows (oldest..newest). Returns 0-100."""
    if len(rows_window) < 2:
        return 0.0
    prices = [r["price"] for r in rows_window]
    rets = [(prices[i] - prices[i - 1]) / prices[i - 1] for i in range(1, len(prices))]
    mom = sum(rets)
    vol = statistics.pstdev(rets) if len(rets) >= 2 else 0.0
    mom_score = max(0.0, min(1.0, (-mom) * 5))
    vol_score = max(0.0, min(1.0, vol * 20))
    return round(100 * (0.45 * mom_score + 0.55 * vol_score), 1)


def main():
    r = build()
    print("Crypto rows:", r["rows"], "anomalies:", r["anomaly_days"],
          "max score:", r["max_score"], "avg:", r["avg_score"])
    print("top risk:", r["top_risk"][0] if r["top_risk"] else None)
    print("run log:", LOG)


if __name__ == "__main__":
    main()
