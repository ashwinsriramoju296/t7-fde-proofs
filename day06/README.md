# Track 7 — AI-First FDE — Day 6 (2026-12-25)

Three forward-deployed builds for three buyers. Real datasets, pure Python
standard library, tests run from a fresh clone with one fetch.

| Piece | Country | Buyer archetype | Dataset | What it does |
|---|---|---|---|---|
| B1 | Bahrain | aerospace MRO line | NASA C-MAPSS FD001 (20,631 rows) | engine health gate: run-to-failure trajectories to P1/P2/P3 tiers |
| B2 | Monaco | telecom care desk | Kaggle Telco Customer Churn (7,043 rows) | retention offer ranker: top-decile churn lift 2.62x |
| B3 | EU | hotel group revenue manager | Kaggle Hotel Booking Demand (119,390 rows) | cancellation risk board: top-decile lift 2.70x |

## Measured on real data (2026-12-25)

C-MAPSS FD001: 100 engines, 20,631 rows. Life in cycles: min 128, max 362,
mean 206.31, median 199.0. Tiers by total life: P1 (<=150 cyc) 7 engines,
P2 (<=250 cyc) 76 engines, P3 (>250 cyc) 17 engines. Shortest engine 39,
longest engine 69.

Telco: 7,043 rows, 1,869 churn (0.2654). By contract: Month-to-month 0.4271
(3,875 rows), One year 0.1127 (1,473), Two year 0.0283 (1,695). Top decile
(704 customers) holds 490 churners, rate 0.696, lift 2.623x.

Hotel: 119,390 bookings, 44,224 cancellations (0.3704). City Hotel 0.4173,
Resort Hotel 0.2776. Non Refund deposits cancel at 0.9936. Top decile
(11,939 bookings) holds 11,934 cancellations, rate 0.9996, lift 2.699x.

## Run

```
bash fetch_data.sh                 # writes data/train_FD001.txt, data/telco.csv, data/hotels.csv
python3 cmapss_health.py
python3 telco_retention.py
python3 hotel_overbook.py
python3 -m unittest discover -s tests   # 17 tests
```

## Honest limits

- C-MAPSS tiers use total life in the training split as a proxy. No RUL model is
  trained; the test split and RUL labels are not used. No Kuwait/Bahrain fleet
  data was seen.
- Telco score is a hand-weighted rule, not a trained model. Lift is measured
  in-sample on the same 7,043 rows.
- Hotel score is a hand-weighted rule. Non Refund deposits cancel at 0.9936, so
  the top decile is dominated by that single feature; the lift is not a measure
  of model skill.
- No hosted endpoint: no Docker daemon and no public URL on this machine.
  BLOCKED-TOOL, logged once.

## Data provenance

- NASA C-MAPSS (Turbofan Engine Degradation Simulation Data Set), FD001 train,
  via public mirror https://github.com/cyrilli/TurboEngine_Dataset_NASA
- Kaggle Telco Customer Churn, IBM mirror
- Kaggle Hotel Booking Demand, tidytuesday mirror