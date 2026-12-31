# d13_p1 - Kuwait healthcare: health spend gate

Archetype client: Kuwait healthcare operator. Country: Kuwait. Industry: Healthcare.

Problem: health spend (% of GDP) breaches and missing periods were not flagged per period; missing readings were silently ignored.

Code built: service.py (load_rows, decision, build) + test_service.py + fetch_data.py.

Dataset: World Bank SH.XPD.CHEX.GD.ZS (current health expenditure, % of GDP), Kuwait, 2000-2024, 25 rows, 24 non-null.
License: World Bank Open Data (CC BY 4.0).
Source: https://api.worldbank.org/v2/country/KWT/indicator/SH.XPD.CHEX.GD.ZS
Fetched: see data.json fetched_at.

Real reading: latest 2024 value = 4.9631 (% of GDP); 1 breach over window (z threshold 2.0).

Skill used: ponytail (saved account skill).

Thinking skills: z-score design, missing-data handling, carry-forward fallback, anomaly triage, run logging.

Key insight: a z-score over the recent window flags health spend outliers without a model.
Decision made: flag a period when |z| >= 2.0; missing periods use carry-forward fallback.
Risk killed: false breach from a missing or sentinel reading.

Sub-service ID: data-validation-gate.
Pricing: 4,500 KWD setup + 450 KWD/month.

Buyer line: Kuwait healthcare operator CFO; gets a per-period health spend anomaly gate with run log; first outreach message with no call ask.

FDC creative asset reference: FDC spec D13-P1 Kuwait health gate, visual: KWD-denominated anomaly dashboard card, 1200x630, navy and gold.

Run:
```
cd day13/p1_kw_health_spend_gate
python3 service.py
python3 -m pytest -v
```
