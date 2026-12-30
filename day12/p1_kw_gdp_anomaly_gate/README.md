# d12_p1 - Kuwait oil and petrochemical: GDP anomaly gate

Archetype client: Kuwait oil and petrochemical operator. Country: Kuwait. Industry: Oil and Petrochemical.

Client stack: monthly finance feed, World Bank GDP pull, anomaly review.

Problem: GDP breaches and missing periods were not flagged per period; missing readings were silently ignored.

Code built: service.py (load_rows, decision, build) + test_service.py.

Dataset: World Bank NY.GDP.MKTP.CD, GDP (current US$), Kuwait, 2005-2024, 20 rows, 0 missing.
License: World Bank Open Data (CC BY 4.0).
Source: https://api.worldbank.org/v2/country/KWT/indicator/NY.GDP.MKTP.CD
Fetched: see data.json fetched_at (2026-12-30).

Real reading: latest 2024 GDP = 160,903,106,639.233 USD. 0 breaches over the 20-period window (z threshold 2.0).

Skill used: ponytail (saved account skill).

Thinking skills: z-score design, missing-data handling, fallback logic, anomaly triage, run logging.

Key insight: a z-score over the recent window flags GDP outliers without a model.

Decision made: flag a period when |z| >= 2.0; missing periods use carry-forward fallback.

Risk killed: false breach from a missing or sentinel reading. Sub-service ID: data-validation-gate.

MCPs used: GitHub (commit), Notion (day 12 page), Google Sheets (row), Linear (issue), Jira (comment), Slack (message).

Price: 4,500 KWD.

Buyer line: Kuwait oil and petrochemical operator CFO; gets a per-period GDP anomaly gate with run log; first outreach message with no call ask.

FDC creative asset reference: FDC spec D12-P1 Kuwait GDP gate, visual: KWD-denominated anomaly dashboard card, 1200x630, navy and gold.

Run:
```
cd day12/p1_kw_gdp_anomaly_gate
python3 service.py
python3 -m pytest -v
```
