# d12_p3 - France port operator: container throughput anomaly gate

Archetype client: France port operator. Country: France. Industry: Maritime and Port.

Client stack: port operations feed, World Bank container throughput pull, anomaly review.

Problem: throughput breaches and missing periods were not flagged per period; missing readings were silently ignored.

Code built: service.py (load_rows, decision, build) + test_service.py.

Dataset: World Bank IS.SHP.GOOD.TU, container port traffic (TEU), France, 2010-2024, 15 rows, 0 missing.
License: World Bank Open Data (CC BY 4.0).
Source: https://api.worldbank.org/v2/country/FRA/indicator/IS.SHP.GOOD.TU
Fetched: see data.json fetched_at (2026-12-30).

Real reading: latest 2024 = 5,371,045 TEU. 0 breaches over the 15-period window (z threshold 2.0).

Skill used: ponytail (saved account skill).

Thinking skills: z-score design, missing-data handling, fallback logic, anomaly triage, run logging.

Key insight: a z-score over the recent window flags throughput outliers without a model.

Decision made: flag a period when |z| >= 2.0; missing periods use carry-forward fallback.

Risk killed: false breach from a missing or sentinel reading. Sub-service ID: data-validation-gate.

MCPs used: GitHub (commit), Notion (day 12 page), Google Sheets (row), Linear (issue), Jira (comment), Slack (message).

Price: 5,800 EUR.

Buyer line: France port operator operations director; gets a per-period container throughput anomaly gate with run log; first outreach message with no call ask.

FDC creative asset reference: FDC spec D12-P3 France port gate, visual: EUR-denominated anomaly dashboard card, 1200x630, blue and white.

Run:
```
cd day12/p3_fr_port_throughput_gate
python3 service.py
python3 -m pytest -v
```
