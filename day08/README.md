# Track 7 — AI-First FDE Engineering — Day 8 (2026-12-26)

Three forward-deployed builds for three buyers. Real datasets, pure Python stdlib,
tests run from a fresh clone with one fetch.

| Piece | Country | Buyer archetype | Dataset | What it does |
|---|---|---|---|---|
| P1 | Kuwait | Energy EPC / solar asset operator | NASA POWER (366 days) | Component health anomaly watcher: 2-sigma flags, rolling 7-day alert rule, run log |
| P2 | Bahrain | Digital bank / wealth desk | CoinGecko BTC daily (91 days) | Transaction anomaly + churn-risk score 0-100, scored output |
| P3 | Monaco | Luxury hotel group revenue manager | Open-Meteo (104 days) | Service-delay risk + demand index, HTTP API endpoint |

## Run

```bash
bash fetch_data.sh          # writes data/*.json
python3 kuwait_power_watch.py
python3 bahrain_crypto_risk.py
python3 monaco_demand_api.py
python3 monaco_demand_api.py serve   # HTTP API on :8000
python3 -m unittest discover -s tests   # 26 tests
```

## Measured on real data (2026-12-26)

- NASA POWER Kuwait 2024: 366 days, 26 flagged (7.1%), 6 alerts.
- CoinGecko BTC: 91 days, 6 anomaly days, max risk score 100.0, avg 30.43.
- Open-Meteo Monaco: 104 days, avg delay risk 8.07, 1 high / 6 moderate / 97 low.

## Honest limits

- No hosted endpoint: no Docker daemon or public URL on this machine. BLOCKED-TOOL logged once.
  The API runs via `python3 monaco_demand_api.py serve` on 0.0.0.0:8000.
- Thresholds are rule-based (2-sigma, hand-weighted scores), not trained models.
- NASA POWER uses 2024 as the reference year; no Kuwait fleet data was seen.
- CoinGecko score is a heuristic; not a validated churn model.
- Open-Meteo forecast horizon is 14 days only.

## Data provenance

- NASA POWER daily API, no key: https://power.larc.nasa.gov/
- CoinGecko public market_chart API, no key: https://api.coingecko.com/
- Open-Meteo forecast API, no key: https://open-meteo.com/

## Thinking skills used

first principles, systems thinking, inversion, second-order thinking, bottleneck analysis,
leverage points, pre-mortem, decision matrix, expected value, marginal thinking.

## Key insight / decision / risk

- Key insight: A 2-sigma rule on climate variables already separates Kuwait's
  26 abnormal days without any model training.
- Decision made: Keep all three builds on pure stdlib so a buyer can run them
  from a clean clone with one fetch.
- Risk killed: Hosting dependency removed by using stdlib http.server and local
  run logs; no external service required to demonstrate value.
