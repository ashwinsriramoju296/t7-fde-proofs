# d11_p3 - EU retail: turnover anomaly gate

Archetype client: EU retail operator. Country: EU. Industry: Banking and Financial Services (fusion 2 = Retail and E-commerce, fusion 3 = Insurance).

Client stack: retail turnover feed, monthly Eurostat pull, anomaly review.

Problem: turnover breaches were not flagged per period; missing periods were silently ignored.

Code built: service.py (fetch, load_rows, decision, build) + test_service.py.

Dataset: Eurostat sts_trtu_m, NETTUR, EU27 2020, NACE G47, unit I21, seasonally adjusted, last 12 periods (2025-12 to 2026-11).
Licence: Eurostat free data (CC BY 4.0).
Source: https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sts_trtu_m
Skill used: ponytail (saved account skill).
Thinking skills: z-score design, missing-data handling, fallback logic, anomaly triage, run logging.
Key insight: a z-score over the recent window flags turnover outliers without a model.
Decision made: flag a period when |z| >= 2.0; missing periods use carry-forward fallback.
Risk killed: false breach from a missing or sentinel reading.
MCPs used: GitHub (commit), Notion.
Price: 5,500 EUR.

Run:
```
cd day11/p3_eu_retail_anomaly_gate
python3 service.py
python3 -m unittest test_service -v
```
