# d12_p2 - Bahrain telecom: mobile subscription anomaly gate

Archetype client: Bahrain telecom operator. Country: Bahrain. Industry: Telecommunication.

Client stack: subscriber feed, World Bank mobile subscription pull, anomaly review.

Problem: subscription breaches and missing periods were not flagged per period; missing readings were silently ignored.

Code built: service.py (load_rows, decision, build) + test_service.py.

Dataset: World Bank IT.CEL.SETS.P2, mobile cellular subscriptions (per 100 people), Bahrain, 2005-2024, 20 rows, 0 missing.
License: World Bank Open Data (CC BY 4.0).
Source: https://api.worldbank.org/v2/country/BHR/indicator/IT.CEL.SETS.P2
Fetched: see data.json fetched_at (2026-12-30).

Real reading: latest 2024 = 144.12 mobile subscriptions per 100 people. 1 breach over the 20-period window (z threshold 2.0).

Skill used: ponytail (saved account skill).

Thinking skills: z-score design, missing-data handling, fallback logic, anomaly triage, run logging.

Key insight: a z-score over the recent window flags subscription outliers without a model.

Decision made: flag a period when |z| >= 2.0; missing periods use carry-forward fallback.

Risk killed: false breach from a missing or sentinel reading. Sub-service ID: data-validation-gate.

MCPs used: GitHub (commit), Notion (day 12 page), Google Sheets (row), Linear (issue), Jira (comment), Slack (message).

Price: 3,200 BHD.

Buyer line: Bahrain telecom operator network planning lead; gets a per-period mobile subscription anomaly gate with run log; first outreach message with no call ask.

FDC creative asset reference: FDC spec D12-P2 Bahrain mobile gate, visual: BHD-denominated anomaly dashboard card, 1200x630, teal and white.

Run:
```
cd day12/p2_bh_mobile_subs_gate
python3 service.py
python3 -m pytest -v
```
