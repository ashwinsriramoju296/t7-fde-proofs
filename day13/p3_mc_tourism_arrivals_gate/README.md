# d13_p3 - Monaco tourism: arrivals gate

Archetype client: Monaco tourism operator. Country: Monaco. Industry: Tourism and Hospitality.

Problem: international tourist arrivals breaches and missing periods were not flagged per period; missing readings were silently ignored.

Code built: service.py (load_rows, decision, build) + test_service.py + fetch_data.py.

Dataset: World Bank ST.INT.ARVL (international tourist arrivals), Monaco, 1990-2024, 35 rows, 26 non-null.
License: World Bank Open Data (CC BY 4.0).
Source: https://api.worldbank.org/v2/country/MCO/indicator/ST.INT.ARVL
Fetched: see data.json fetched_at.

Real reading: latest 2024 value = 159000 (arrivals); 1 breach over window (z threshold 2.0).

Skill used: ponytail (saved account skill).

Thinking skills: z-score design, missing-data handling, carry-forward fallback, anomaly triage, run logging.

Key insight: a z-score over the recent window flags tourism arrival outliers without a model.
Decision made: flag a period when |z| >= 2.0; missing periods use carry-forward fallback.
Risk killed: false breach from a missing or sentinel reading.

Sub-service ID: data-validation-gate.
Pricing: 6,000 EUR setup + 600 EUR/month.

Buyer line: Monaco tourism operator director; gets a per-period arrivals anomaly gate with run log; first outreach message with no call ask.

FDC creative asset reference: FDC spec D13-P3 Monaco tourism gate, visual: EUR-denominated anomaly dashboard card, 1200x630, navy and gold.

Run:
```
cd day13/p3_mc_tourism_arrivals_gate
python3 service.py
python3 -m pytest -v
```
